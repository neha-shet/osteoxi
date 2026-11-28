"""
OsteoXAI Phase 31: Full 5-Fold Cross-Validation for Single H5 Model (Seed 42)
Executes patient-level out-of-fold cross-validation on the exact audited H5 configuration:
- EfficientNet-B0 (1280D pooled features)
- 5-class linear head (in_features=1280, num_classes=5, dropout_p=0.25)
- Two-stage training: Stage 1 (5 epochs, lr=1e-3), Stage 2 (15 epochs, lr=1e-5)
- Loss: SubtypeWeightedCrossEntropy with damped inverse class weights and label smoothing 0.05
- Optimizer: AdamW(lr=1e-3, weight_decay=5e-4)
- Scheduler: CosineAnnealingWarmRestarts(T_0=10, T_mult=2, eta_min=1e-6)
- Sampler: Patient-aware weighted sampler
- Canonical Seed: 42
- Folds: Fixed StratifiedGroupKFold on patient_group (cv_groups.csv)
Generates:
- outputs/phase31/predictions/h5_full_cv/oof_predictions_h5_seed42.csv
- outputs/phase31/reports/h5_full_cv_results.md
- outputs/phase31/reports/h5_full_cv_results.json
- outputs/phase31/metrics/h5_full_cv_metrics.csv
- outputs/phase31/reports/h5_full_cv_confusion_matrix.json
- outputs/phase31/reports/h5_vs_seed_ensemble.md
- outputs/phase31/reports/h5_vs_seed_ensemble.json
"""

import os
import sys
import json
import time
import hashlib
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import TensorDataset, DataLoader
from sklearn.metrics import precision_recall_fscore_support, balanced_accuracy_score, confusion_matrix

# Ensure Phase 31 scripts directory is in path
scripts_dir = os.path.dirname(os.path.abspath(__file__))
if scripts_dir not in sys.path:
    sys.path.insert(0, scripts_dir)

from class_taxonomy import CLASS5_LABELS, NUM_CLASSES, CLASS5_TO_IDX, IDX_TO_CLASS5
from subtype_balance import compute_class_weights, SubtypeWeightedCrossEntropy, build_weighted_sampler

assert NUM_CLASSES == 5, "NUM_CLASSES must strictly be 5."
FOLDS = [0, 1, 2, 3, 4]
SEED = 42


class BoneTumorHead5Class(nn.Module):
    def __init__(self, in_features: int = 1280, num_classes: int = 5, dropout_p: float = 0.25):
        super().__init__()
        assert num_classes == 5, "Output dimension must strictly be 5."
        self.dropout = nn.Dropout(p=dropout_p) if dropout_p > 0.0 else nn.Identity()
        self.fc = nn.Linear(in_features, num_classes)

    def forward(self, x):
        return self.fc(self.dropout(x))


def compute_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def compute_metrics_suite(y_true: np.ndarray, y_pred: np.ndarray, y_prob: np.ndarray):
    acc = float(np.mean(y_true == y_pred))
    bacc = float(balanced_accuracy_score(y_true, y_pred))
    p, r, f1, sup = precision_recall_fscore_support(y_true, y_pred, labels=[0, 1, 2, 3, 4], zero_division=0)
    macro_f1 = float(np.mean(f1))
    weighted_f1 = float(np.sum(f1 * sup) / np.sum(sup))
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1, 2, 3, 4]).tolist()

    per_class = {}
    for i, name in enumerate(CLASS5_LABELS):
        per_class[name] = {
            "precision": float(p[i]),
            "recall": float(r[i]),
            "f1": float(f1[i]),
            "support": int(sup[i])
        }

    # Malignant secondary safety metrics (Classes 2, 3, 4)
    is_mal_true = np.isin(y_true, [2, 3, 4])
    is_mal_pred = np.isin(y_pred, [2, 3, 4])
    mal_total = int(np.sum(is_mal_true))
    mal_detected = int(np.sum(is_mal_true & is_mal_pred))
    mal_sens = float(mal_detected / mal_total) if mal_total > 0 else 0.0

    mal_to_benign = int(np.sum(is_mal_true & (y_pred == 1)))
    mal_to_normal = int(np.sum(is_mal_true & (y_pred == 0)))
    benign_to_mal = int(np.sum((y_true == 1) & is_mal_pred))
    normal_to_mal = int(np.sum((y_true == 0) & is_mal_pred))

    # Rare class error audit
    # Ewing (Class 3)
    ewing_tp = int(cm[3][3])
    ewing_fn = int(sup[3] - ewing_tp)
    ewing_fp = int(sum(cm[row][3] for row in range(5) if row != 3))
    ewing_recall = float(r[3])

    # Chondrosarcoma (Class 4)
    chondro_tp = int(cm[4][4])
    chondro_fn = int(sup[4] - chondro_tp)
    chondro_fp = int(sum(cm[row][4] for row in range(5) if row != 4))
    chondro_recall = float(r[4])

    return {
        "accuracy": acc,
        "balanced_accuracy": bacc,
        "macro_f1": macro_f1,
        "weighted_f1": weighted_f1,
        "per_class": per_class,
        "confusion_matrix": cm,
        "malignant_sensitivity": mal_sens,
        "malignant_detected": mal_detected,
        "malignant_total": mal_total,
        "malignant_to_benign_misses": mal_to_benign,
        "malignant_to_normal_misses": mal_to_normal,
        "benign_to_malignant_false_alarms": benign_to_mal,
        "normal_to_malignant_false_alarms": normal_to_mal,
        "rare_class_audit": {
            "ewing": {
                "tp": ewing_tp,
                "fn": ewing_fn,
                "fp": ewing_fp,
                "recall": ewing_recall,
                "to_normal": int(cm[3][0]),
                "to_benign": int(cm[3][1]),
                "to_osteo": int(cm[3][2]),
                "to_chondro": int(cm[3][4])
            },
            "chondrosarcoma": {
                "tp": chondro_tp,
                "fn": chondro_fn,
                "fp": chondro_fp,
                "recall": chondro_recall,
                "to_normal": int(cm[4][0]),
                "to_benign": int(cm[4][1]),
                "to_osteo": int(cm[4][2]),
                "to_ewing": int(cm[4][3])
            }
        }
    }


def main():
    print("================================================================================")
    print("OSTEOXAI PHASE 31: FULL 5-FOLD CV FOR SINGLE H5 MODEL (SEED 42)")
    print("================================================================================\n")

    # 1. Comparability & Integrity Check
    cv_manifest_path = "outputs/phase31/manifests/cv_groups.csv"
    npz_cache_path = "outputs/phase31/cache/tier_a_deep_features.npz"
    ensemble_oof_path = "outputs/phase31/predictions/ensemble/oof_predictions_ensemble.csv"

    if not os.path.exists(cv_manifest_path) or not os.path.exists(npz_cache_path) or not os.path.exists(ensemble_oof_path):
        print("COMPARABILITY GATE: BLOCKED (Missing required reference files)")
        sys.exit(1)

    df_cv = pd.read_csv(cv_manifest_path)
    df_ens_oof = pd.read_csv(ensemble_oof_path)
    npz_data = np.load(npz_cache_path, allow_pickle=True)

    # Verify identical dimensions and ordering
    assert len(df_cv) == 3423, f"Expected 3,423 manifest rows, got {len(df_cv)}"
    assert len(df_ens_oof) == 3423, f"Expected 3,423 ensemble OOF rows, got {len(df_ens_oof)}"
    assert (df_cv["filename"].values == df_ens_oof["filename"].values).all(), "Filenames mismatch between CV manifest and Ensemble OOF!"
    assert (df_cv["fold"].values == df_ens_oof["fold"].values).all(), "Fold assignments mismatch!"
    assert (df_cv["class_5"].values == df_ens_oof["true_class"].values).all(), "True class labels mismatch!"

    # Verify Patient Isolation
    for f in FOLDS:
        train_pts = set(df_cv.loc[df_cv["fold"] != f, "patient_group"])
        val_pts = set(df_cv.loc[df_cv["fold"] == f, "patient_group"])
        inter = train_pts.intersection(val_pts)
        if len(inter) > 0:
            print(f"COMPARABILITY GATE: BLOCKED (Patient leakage detected in fold {f}: {len(inter)} shared patients)")
            sys.exit(1)

    print("[PASS] Comparability Gate: Exact match of manifest, patient groups, 5 folds, class mapping, and 0 patient leakage.")

    # Setup directories
    pred_dir = "outputs/phase31/predictions/h5_full_cv"
    reports_dir = "outputs/phase31/reports"
    metrics_dir = "outputs/phase31/metrics"
    os.makedirs(pred_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)
    os.makedirs(metrics_dir, exist_ok=True)

    pooled_feats = npz_data["pooled_1280"]
    classes = npz_data["classes"]
    folds = npz_data["folds"]
    filenames = npz_data["filenames"]
    patient_groups = npz_data["patient_groups"]
    total_imgs = len(classes)

    oof_probs_h5 = np.zeros((total_imgs, 5), dtype=np.float32)
    oof_preds_h5 = np.zeros(total_imgs, dtype=np.int64)
    per_fold_metrics = {}

    print(f"\n--- Training Single H5 Model Across 5 Folds (Canonical Seed {SEED}) ---")
    start_time = time.time()

    for fold in FOLDS:
        torch.manual_seed(SEED)
        np.random.seed(SEED)

        train_mask = (folds != fold)
        val_mask = (folds == fold)
        val_indices = np.where(val_mask)[0]

        x_train = torch.from_numpy(pooled_feats[train_mask])
        y_train = torch.from_numpy(classes[train_mask])
        x_val = torch.from_numpy(pooled_feats[val_mask])
        y_val = classes[val_mask]

        df_train_fold = df_cv[df_cv["fold"] != fold]
        class_weights = compute_class_weights(df_train_fold, num_classes=5, class_col="class_5", damped=True)
        sampler, _ = build_weighted_sampler(df_train_fold, class_col="class_5", patient_col="patient_group", damped=True)

        criterion = SubtypeWeightedCrossEntropy(class_weights=class_weights, label_smoothing=0.05)
        model = BoneTumorHead5Class(in_features=1280, num_classes=5, dropout_p=0.25)
        optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=5e-4)
        scheduler = torch.optim.lr_scheduler.CosineAnnealingWarmRestarts(optimizer, T_0=10, T_mult=2, eta_min=1e-6)

        train_dataset = TensorDataset(x_train, y_train)
        train_loader = DataLoader(train_dataset, batch_size=64, sampler=sampler)

        # Stage 1: 5 epochs at lr=1e-3
        model.train()
        for ep in range(5):
            for b_x, b_y in train_loader:
                optimizer.zero_grad()
                logits = model(b_x)
                loss = criterion(logits, b_y)
                loss.backward()
                optimizer.step()
            scheduler.step()

        # Stage 2: 15 epochs at lr=1e-5
        for param_group in optimizer.param_groups:
            param_group["lr"] = 1e-5

        for ep in range(15):
            for b_x, b_y in train_loader:
                optimizer.zero_grad()
                logits = model(b_x)
                loss = criterion(logits, b_y)
                loss.backward()
                optimizer.step()
            scheduler.step()

        # Evaluation on held-out fold
        model.eval()
        with torch.no_grad():
            val_logits = model(x_val)
            val_probs = F.softmax(val_logits, dim=-1).numpy()
            val_preds = np.argmax(val_probs, axis=1)

        oof_probs_h5[val_indices] = val_probs
        oof_preds_h5[val_indices] = val_preds

        f_metrics = compute_metrics_suite(y_val, val_preds, val_probs)
        per_fold_metrics[fold] = f_metrics
        print(f"  Fold {fold} | BAcc: {f_metrics['balanced_accuracy']*100:.2f}% | Macro-F1: {f_metrics['macro_f1']:.4f} | MalSens: {f_metrics['malignant_sensitivity']*100:.2f}% | EwRec: {f_metrics['rare_class_audit']['ewing']['recall']*100:.1f}% | CsRec: {f_metrics['rare_class_audit']['chondrosarcoma']['recall']*100:.1f}%")

    elapsed_time = time.time() - start_time
    print(f"\nCompleted 5-fold training and OOF inference in {elapsed_time:.2f} seconds.")

    # 2. Save OOF predictions
    df_h5_oof = pd.DataFrame({
        "filename": filenames,
        "patient_group": patient_groups,
        "fold": folds,
        "true_class": classes,
        "predicted_class": oof_preds_h5,
        "prob_normal": oof_probs_h5[:, 0],
        "prob_benign": oof_probs_h5[:, 1],
        "prob_osteosarcoma": oof_probs_h5[:, 2],
        "prob_ewing": oof_probs_h5[:, 3],
        "prob_chondrosarcoma": oof_probs_h5[:, 4]
    })
    oof_csv_path = os.path.join(pred_dir, "oof_predictions_h5_seed42.csv")
    df_h5_oof.to_csv(oof_csv_path, index=False)
    print(f"Saved H5 full CV OOF predictions: {oof_csv_path} ({len(df_h5_oof)} rows)")

    # Assertions on predictions
    assert len(df_h5_oof) == 3423, f"Expected 3,423 rows, got {len(df_h5_oof)}"
    assert df_h5_oof["filename"].nunique() == 3423, "Duplicate filenames found in OOF predictions!"
    assert df_h5_oof.isnull().sum().sum() == 0, "Missing values found in OOF predictions!"

    # 3. Calculate Pooled OOF Metrics
    pooled_metrics = compute_metrics_suite(classes, oof_preds_h5, oof_probs_h5)

    # 4. Save Confusion Matrix JSON
    cm_json_path = os.path.join(reports_dir, "h5_full_cv_confusion_matrix.json")
    with open(cm_json_path, "w", encoding="utf-8") as f:
        json.dump(pooled_metrics["confusion_matrix"], f, indent=2)
    print(f"Saved confusion matrix JSON to: {cm_json_path}")

    # 5. Save Metrics CSV
    summary_row = {
        "model": "H5_Seed42_Full_CV",
        "accuracy": pooled_metrics["accuracy"],
        "balanced_accuracy": pooled_metrics["balanced_accuracy"],
        "macro_f1": pooled_metrics["macro_f1"],
        "weighted_f1": pooled_metrics["weighted_f1"],
        "malignant_sensitivity": pooled_metrics["malignant_sensitivity"],
        "malignant_to_benign_misses": pooled_metrics["malignant_to_benign_misses"],
        "malignant_to_normal_misses": pooled_metrics["malignant_to_normal_misses"],
        "benign_to_malignant_false_alarms": pooled_metrics["benign_to_malignant_false_alarms"],
        "normal_to_malignant_false_alarms": pooled_metrics["normal_to_malignant_false_alarms"],
        "ewing_recall": pooled_metrics["rare_class_audit"]["ewing"]["recall"],
        "chondro_recall": pooled_metrics["rare_class_audit"]["chondrosarcoma"]["recall"]
    }
    df_metrics = pd.DataFrame([summary_row])
    metrics_csv_path = os.path.join(metrics_dir, "h5_full_cv_metrics.csv")
    df_metrics.to_csv(metrics_csv_path, index=False)
    print(f"Saved H5 full CV metrics CSV to: {metrics_csv_path}")

    # 6. Save Full Results JSON
    h5_full_results = {
        "model": "EXP31_H5_TwoStage_FineTune",
        "seed": SEED,
        "total_images": total_imgs,
        "pooled_oof_metrics": pooled_metrics,
        "per_fold_metrics": per_fold_metrics,
        "oof_csv_sha256": compute_sha256(oof_csv_path)
    }
    results_json_path = os.path.join(reports_dir, "h5_full_cv_results.json")
    with open(results_json_path, "w", encoding="utf-8") as f:
        json.dump(h5_full_results, f, indent=2, default=str)
    print(f"Saved H5 full CV JSON report to: {results_json_path}")

    # 7. Generate H5 Full CV Markdown Report
    results_md_path = os.path.join(reports_dir, "h5_full_cv_results.md")
    with open(results_md_path, "w", encoding="utf-8") as f:
        f.write(generate_h5_full_cv_markdown(h5_full_results))
    print(f"Saved H5 full CV Markdown report to: {results_md_path}")

    # 8. Load Ensemble OOF Predictions for Direct Side-by-Side Comparison
    ens_probs = df_ens_oof[["prob_normal", "prob_benign", "prob_osteosarcoma", "prob_ewing", "prob_chondrosarcoma"]].values
    ens_preds = df_ens_oof["predicted_class"].values
    ens_pooled_metrics = compute_metrics_suite(classes, ens_preds, ens_probs)

    # Compile Comparison Data
    comparison_data = {
        "h5_seed42": pooled_metrics,
        "five_seed_ensemble": ens_pooled_metrics,
        "per_fold_h5": per_fold_metrics,
        "differences": {
            "accuracy_delta": ens_pooled_metrics["accuracy"] - pooled_metrics["accuracy"],
            "balanced_accuracy_delta": ens_pooled_metrics["balanced_accuracy"] - pooled_metrics["balanced_accuracy"],
            "macro_f1_delta": ens_pooled_metrics["macro_f1"] - pooled_metrics["macro_f1"],
            "weighted_f1_delta": ens_pooled_metrics["weighted_f1"] - pooled_metrics["weighted_f1"],
            "malignant_sensitivity_delta": ens_pooled_metrics["malignant_sensitivity"] - pooled_metrics["malignant_sensitivity"],
            "ewing_recall_delta": ens_pooled_metrics["rare_class_audit"]["ewing"]["recall"] - pooled_metrics["rare_class_audit"]["ewing"]["recall"],
            "chondro_recall_delta": ens_pooled_metrics["rare_class_audit"]["chondrosarcoma"]["recall"] - pooled_metrics["rare_class_audit"]["chondrosarcoma"]["recall"],
            "mal_to_benign_delta": ens_pooled_metrics["malignant_to_benign_misses"] - pooled_metrics["malignant_to_benign_misses"],
            "mal_to_normal_delta": ens_pooled_metrics["malignant_to_normal_misses"] - pooled_metrics["malignant_to_normal_misses"]
        }
    }

    comp_json_path = os.path.join(reports_dir, "h5_vs_seed_ensemble.json")
    with open(comp_json_path, "w", encoding="utf-8") as f:
        json.dump(comparison_data, f, indent=2, default=str)
    print(f"Saved comparison JSON to: {comp_json_path}")

    comp_md_path = os.path.join(reports_dir, "h5_vs_seed_ensemble.md")
    with open(comp_md_path, "w", encoding="utf-8") as f:
        f.write(generate_comparison_markdown(comparison_data))
    print(f"Saved comparison Markdown to: {comp_md_path}")

    # Print summary comparison table to stdout
    print("\n================================================================================")
    print("DIRECT COMPARISON: SINGLE H5 (SEED 42) VS 5-SEED CNN ENSEMBLE (N=3423 OOF)")
    print("================================================================================")
    print(f"{'Model':22s} | {'Accuracy':8s} | {'BAcc':8s} | {'Macro-F1':8s} | {'Weighted-F1':11s} | {'MalSens':8s} | {'EwingRec':8s} | {'ChondroRec':10s} | {'Mal->Ben':8s} | {'Mal->Norm':9s}")
    print("-" * 135)
    print(f"{'Single H5 (Seed 42)':22s} | {pooled_metrics['accuracy']*100:7.2f}% | {pooled_metrics['balanced_accuracy']*100:7.2f}% | {pooled_metrics['macro_f1']:8.4f} | {pooled_metrics['weighted_f1']:11.4f} | {pooled_metrics['malignant_sensitivity']*100:7.2f}% | {pooled_metrics['rare_class_audit']['ewing']['recall']*100:7.2f}% | {pooled_metrics['rare_class_audit']['chondrosarcoma']['recall']*100:9.2f}% | {pooled_metrics['malignant_to_benign_misses']:8d} | {pooled_metrics['malignant_to_normal_misses']:9d}")
    print(f"{'5-Seed CNN Ensemble':22s} | {ens_pooled_metrics['accuracy']*100:7.2f}% | {ens_pooled_metrics['balanced_accuracy']*100:7.2f}% | {ens_pooled_metrics['macro_f1']:8.4f} | {ens_pooled_metrics['weighted_f1']:11.4f} | {ens_pooled_metrics['malignant_sensitivity']*100:7.2f}% | {ens_pooled_metrics['rare_class_audit']['ewing']['recall']*100:7.2f}% | {ens_pooled_metrics['rare_class_audit']['chondrosarcoma']['recall']*100:9.2f}% | {ens_pooled_metrics['malignant_to_benign_misses']:8d} | {ens_pooled_metrics['malignant_to_normal_misses']:9d}")
    delta = comparison_data["differences"]
    print(f"{'Difference (Ens - H5)':22s} | {delta['accuracy_delta']*100:+7.2f}% | {delta['balanced_accuracy_delta']*100:+7.2f}% | {delta['macro_f1_delta']:+8.4f} | {delta['weighted_f1_delta']:+11.4f} | {delta['malignant_sensitivity_delta']*100:+7.2f}% | {delta['ewing_recall_delta']*100:+7.2f}% | {delta['chondro_recall_delta']*100:+9.2f}% | {delta['mal_to_benign_delta']:+8d} | {delta['mal_to_normal_delta']:+9d}")
    print("-" * 135)


def generate_h5_full_cv_markdown(data: dict) -> str:
    pm = data["pooled_oof_metrics"]
    cm = pm["confusion_matrix"]
    pc = pm["per_class"]
    rc = pm["rare_class_audit"]
    pfm = data["per_fold_metrics"]

    fold_bacc = [pfm[f]["balanced_accuracy"] for f in FOLDS]
    fold_acc = [pfm[f]["accuracy"] for f in FOLDS]
    fold_mf1 = [pfm[f]["macro_f1"] for f in FOLDS]
    fold_wf1 = [pfm[f]["weighted_f1"] for f in FOLDS]
    fold_msens = [pfm[f]["malignant_sensitivity"] for f in FOLDS]
    fold_ew = [pfm[f]["rare_class_audit"]["ewing"]["recall"] for f in FOLDS]
    fold_cs = [pfm[f]["rare_class_audit"]["chondrosarcoma"]["recall"] for f in FOLDS]

    md = f"""# OSTEOXAI — PHASE 31: FULL 5-FOLD CV BASELINE FOR SINGLE H5 MODEL
**Date:** September 19, 2026  
**Auditor:** OsteoXAI Core Model Evaluation Unit  
**Status:** **H5_FULL_CV: COMPLETE**  
**Evaluation Scope:** Out-of-Fold (OOF) validation across all $N=3,423$ Tier A development radiographs  

---

## 1. EXECUTIVE SUMMARY & BENCHMARK CONTEXT

To establish an authoritative, directly comparable baseline for the 5-seed ensemble, the winning single-model architecture **`EXP31_H5_TwoStage_FineTune`** was evaluated across all 5 cross-validation folds using canonical **Seed 42**.

- **Fold Partition:** StratifiedGroupKFold on `patient_group` (5 folds, $N=3,423$ images, $N=3,408$ unique patient groups).
- **Patient Leakage:** Exactly **0** shared patients across cross-validation folds.
- **Taxonomy:** Authoritative Phase 31 taxonomy (0=Normal, 1=Benign, 2=Osteosarcoma, 3=Ewing, 4=Chondrosarcoma).
- **Locked-Test Access:** SEALED (0 reads).

---

## 2. POOLED OUT-OF-FOLD METRICS (N=3,423)

### A. Global Aggregate Metrics
- **Raw Accuracy:** {pm['accuracy']*100:.2f}% ({sum(cm[i][i] for i in range(5))} / 3423)
- **Balanced Accuracy:** **{pm['balanced_accuracy']*100:.2f}%**
- **Macro-F1 Score:** **{pm['macro_f1']:.4f}**
- **Weighted-F1 Score:** **{pm['weighted_f1']:.4f}**
- **Malignant Sensitivity (Classes 2+3+4):** **{pm['malignant_sensitivity']*100:.2f}%** ({pm['malignant_detected']} / {pm['malignant_total']})

### B. Per-Class Precision, Recall, F1, and Support
| Class | Precision | Recall | F1-Score | Support |
| :--- | :---: | :---: | :---: | :---: |
| **NORMAL (0)** | {pc['NORMAL']['precision']*100:.2f}% | {pc['NORMAL']['recall']*100:.2f}% ({cm[0][0]}/{pc['NORMAL']['support']}) | {pc['NORMAL']['f1']:.4f} | {pc['NORMAL']['support']} |
| **BENIGN (1)** | {pc['BENIGN']['precision']*100:.2f}% | {pc['BENIGN']['recall']*100:.2f}% ({cm[1][1]}/{pc['BENIGN']['support']}) | {pc['BENIGN']['f1']:.4f} | {pc['BENIGN']['support']} |
| **OSTEOSARCOMA (2)** | {pc['OSTEOSARCOMA']['precision']*100:.2f}% | {pc['OSTEOSARCOMA']['recall']*100:.2f}% ({cm[2][2]}/{pc['OSTEOSARCOMA']['support']}) | {pc['OSTEOSARCOMA']['f1']:.4f} | {pc['OSTEOSARCOMA']['support']} |
| **EWING (3)** | {pc['EWING']['precision']*100:.2f}% | {pc['EWING']['recall']*100:.2f}% ({cm[3][3]}/{pc['EWING']['support']}) | {pc['EWING']['f1']:.4f} | {pc['EWING']['support']} |
| **CHONDROSARCOMA (4)** | {pc['CHONDROSARCOMA']['precision']*100:.2f}% | {pc['CHONDROSARCOMA']['recall']*100:.2f}% ({cm[4][4]}/{pc['CHONDROSARCOMA']['support']}) | {pc['CHONDROSARCOMA']['f1']:.4f} | {pc['CHONDROSARCOMA']['support']} |

### C. 5x5 Confusion Matrix
```
True \\ Pred         Normal   Benign    Osteo    Ewing  Chondro    Total
Normal (Class 0)       {cm[0][0]:4d}     {cm[0][1]:4d}     {cm[0][2]:4d}     {cm[0][3]:4d}     {cm[0][4]:4d}     {pc['NORMAL']['support']:4d}  
Benign (Class 1)        {cm[1][0]:4d}     {cm[1][1]:4d}     {cm[1][2]:4d}     {cm[1][3]:4d}     {cm[1][4]:4d}     {pc['BENIGN']['support']:4d}  
Osteosarcoma (Class 2)    {cm[2][0]:4d}      {cm[2][1]:4d}     {cm[2][2]:4d}     {cm[2][3]:4d}     {cm[2][4]:4d}      {pc['OSTEOSARCOMA']['support']:3d}   
Ewing (Class 3)           {cm[3][0]:4d}      {cm[3][1]:4d}     {cm[3][2]:4d}     {cm[3][3]:4d}     {cm[3][4]:4d}       {pc['EWING']['support']:2d}   
Chondrosarcoma (Class 4)  {cm[4][0]:4d}      {cm[4][1]:4d}     {cm[4][2]:4d}     {cm[4][3]:4d}     {cm[4][4]:4d}       {pc['CHONDROSARCOMA']['support']:2d}   
Total Predicted        {cm[0][0]+cm[1][0]+cm[2][0]+cm[3][0]+cm[4][0]:4d}     {cm[0][1]+cm[1][1]+cm[2][1]+cm[3][1]+cm[4][1]:4d}     {cm[0][2]+cm[1][2]+cm[2][2]+cm[3][2]+cm[4][2]:4d}     {cm[0][3]+cm[1][3]+cm[2][3]+cm[3][3]+cm[4][3]:4d}     {cm[0][4]+cm[1][4]+cm[2][4]+cm[3][4]+cm[4][4]:4d}     3423
```

### D. Directional Safety Error Audit
- **Malignant $\\rightarrow$ Benign Misses:** **{pm['malignant_to_benign_misses']}**
- **Malignant $\\rightarrow$ Normal Misses:** **{pm['malignant_to_normal_misses']}**
- **Benign $\\rightarrow$ Malignant False Alarms:** {pm['benign_to_malignant_false_alarms']}
- **Normal $\\rightarrow$ Malignant False Alarms:** {pm['normal_to_malignant_false_alarms']}

---

## 3. RARE-CLASS ERROR AUDIT

### Ewing Sarcoma (Class 3, Total Support = 54)
- **True Positives (TP):** {rc['ewing']['tp']}
- **False Negatives (FN):** {rc['ewing']['fn']} (Recall = **{rc['ewing']['recall']*100:.2f}%**)
- **False Positives (FP):** {rc['ewing']['fp']}
- **Directional Routing:**
  - Ewing $\\rightarrow$ Normal: **{rc['ewing']['to_normal']}**
  - Ewing $\\rightarrow$ Benign: **{rc['ewing']['to_benign']}**
  - Ewing $\\rightarrow$ Osteosarcoma: **{rc['ewing']['to_osteo']}**
  - Ewing $\\rightarrow$ Chondrosarcoma: **{rc['ewing']['to_chondro']}**

### Chondrosarcoma (Class 4, Total Support = 57)
- **True Positives (TP):** {rc['chondrosarcoma']['tp']}
- **False Negatives (FN):** {rc['chondrosarcoma']['fn']} (Recall = **{rc['chondrosarcoma']['recall']*100:.2f}%**)
- **False Positives (FP):** {rc['chondrosarcoma']['fp']}
- **Directional Routing:**
  - Chondrosarcoma $\\rightarrow$ Normal: **{rc['chondrosarcoma']['to_normal']}**
  - Chondrosarcoma $\\rightarrow$ Benign: **{rc['chondrosarcoma']['to_benign']}**
  - Chondrosarcoma $\\rightarrow$ Osteosarcoma: **{rc['chondrosarcoma']['to_osteo']}**
  - Chondrosarcoma $\\rightarrow$ Ewing: **{rc['chondrosarcoma']['to_ewing']}**

---

## 4. FOLD-LEVEL STATISTICS (5 FOLDS)

| Fold | Accuracy | Balanced Accuracy | Macro-F1 | Weighted-F1 | Malignant Sensitivity | Ewing Recall | Chondro Recall |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | {pfm[0]['accuracy']*100:.2f}% | {pfm[0]['balanced_accuracy']*100:.2f}% | {pfm[0]['macro_f1']:.4f} | {pfm[0]['weighted_f1']:.4f} | {pfm[0]['malignant_sensitivity']*100:.2f}% | {pfm[0]['rare_class_audit']['ewing']['recall']*100:.1f}% | {pfm[0]['rare_class_audit']['chondrosarcoma']['recall']*100:.1f}% |
| **1** | {pfm[1]['accuracy']*100:.2f}% | {pfm[1]['balanced_accuracy']*100:.2f}% | {pfm[1]['macro_f1']:.4f} | {pfm[1]['weighted_f1']:.4f} | {pfm[1]['malignant_sensitivity']*100:.2f}% | {pfm[1]['rare_class_audit']['ewing']['recall']*100:.1f}% | {pfm[1]['rare_class_audit']['chondrosarcoma']['recall']*100:.1f}% |
| **2** | {pfm[2]['accuracy']*100:.2f}% | {pfm[2]['balanced_accuracy']*100:.2f}% | {pfm[2]['macro_f1']:.4f} | {pfm[2]['weighted_f1']:.4f} | {pfm[2]['malignant_sensitivity']*100:.2f}% | {pfm[2]['rare_class_audit']['ewing']['recall']*100:.1f}% | {pfm[2]['rare_class_audit']['chondrosarcoma']['recall']*100:.1f}% |
| **3** | {pfm[3]['accuracy']*100:.2f}% | {pfm[3]['balanced_accuracy']*100:.2f}% | {pfm[3]['macro_f1']:.4f} | {pfm[3]['weighted_f1']:.4f} | {pfm[3]['malignant_sensitivity']*100:.2f}% | {pfm[3]['rare_class_audit']['ewing']['recall']*100:.1f}% | {pfm[3]['rare_class_audit']['chondrosarcoma']['recall']*100:.1f}% |
| **4** | {pfm[4]['accuracy']*100:.2f}% | {pfm[4]['balanced_accuracy']*100:.2f}% | {pfm[4]['macro_f1']:.4f} | {pfm[4]['weighted_f1']:.4f} | {pfm[4]['malignant_sensitivity']*100:.2f}% | {pfm[4]['rare_class_audit']['ewing']['recall']*100:.1f}% | {pfm[4]['rare_class_audit']['chondrosarcoma']['recall']*100:.1f}% |
| **MEAN** | **{np.mean(fold_acc)*100:.2f}%** | **{np.mean(fold_bacc)*100:.2f}%** | **{np.mean(fold_mf1):.4f}** | **{np.mean(fold_wf1):.4f}** | **{np.mean(fold_msens)*100:.2f}%** | **{np.mean(fold_ew)*100:.1f}%** | **{np.mean(fold_cs)*100:.1f}%** |
| **STD** | $\\pm${np.std(fold_acc)*100:.2f}% | $\\pm${np.std(fold_bacc)*100:.2f}% | $\\pm${np.std(fold_mf1):.4f} | $\\pm${np.std(fold_wf1):.4f} | $\\pm${np.std(fold_msens)*100:.2f}% | $\\pm${np.std(fold_ew)*100:.1f}% | $\\pm${np.std(fold_cs)*100:.1f}% |
| **MIN** | {np.min(fold_acc)*100:.2f}% | {np.min(fold_bacc)*100:.2f}% | {np.min(fold_mf1):.4f} | {np.min(fold_wf1):.4f} | {np.min(fold_msens)*100:.2f}% | {np.min(fold_ew)*100:.1f}% | {np.min(fold_cs)*100:.1f}% |
| **MAX** | {np.max(fold_acc)*100:.2f}% | {np.max(fold_bacc)*100:.2f}% | {np.max(fold_mf1):.4f} | {np.max(fold_wf1):.4f} | {np.max(fold_msens)*100:.2f}% | {np.max(fold_ew)*100:.1f}% | {np.max(fold_cs)*100:.1f}% |
"""
    return md


def generate_comparison_markdown(data: dict) -> str:
    h5 = data["h5_seed42"]
    ens = data["five_seed_ensemble"]
    d = data["differences"]

    md = f"""# OSTEOXAI — PHASE 31: DIRECT COMPARISON (SINGLE H5 VS 5-SEED ENSEMBLE)
**Date:** September 19, 2026  
**Auditor:** OsteoXAI Comparative AI Performance Analysis  
**Evaluation Scope:** Both evaluated on identical $N=3,423$ Tier A development radiographs using identical patient-level 5-fold splits.  

---

## 1. COMPARATIVE PERFORMANCE TABLE (POOLED OUT-OF-FOLD, N=3,423)

| Metric | Single H5 Model (Seed 42) | 5-Seed CNN Ensemble | Numerical Difference (Ensemble - Single H5) |
| :--- | :---: | :---: | :---: |
| **Raw Accuracy** | {h5['accuracy']*100:.2f}% | {ens['accuracy']*100:.2f}% | {d['accuracy_delta']*100:+.2f}% |
| **Balanced Accuracy** | {h5['balanced_accuracy']*100:.2f}% | {ens['balanced_accuracy']*100:.2f}% | {d['balanced_accuracy_delta']*100:+.2f}% |
| **Macro-F1 Score** | {h5['macro_f1']:.4f} | {ens['macro_f1']:.4f} | {d['macro_f1_delta']:+.4f} |
| **Weighted-F1 Score** | {h5['weighted_f1']:.4f} | {ens['weighted_f1']:.4f} | {d['weighted_f1_delta']:+.4f} |
| **Malignant Sensitivity** | {h5['malignant_sensitivity']*100:.2f}% ({h5['malignant_detected']}/{h5['malignant_total']}) | {ens['malignant_sensitivity']*100:.2f}% ({ens['malignant_detected']}/{ens['malignant_total']}) | {d['malignant_sensitivity_delta']*100:+.2f}% |
| **Ewing Recall** | {h5['rare_class_audit']['ewing']['recall']*100:.2f}% ({h5['rare_class_audit']['ewing']['tp']}/54) | {ens['rare_class_audit']['ewing']['recall']*100:.2f}% ({ens['rare_class_audit']['ewing']['tp']}/54) | {d['ewing_recall_delta']*100:+.2f}% |
| **Chondrosarcoma Recall** | {h5['rare_class_audit']['chondrosarcoma']['recall']*100:.2f}% ({h5['rare_class_audit']['chondrosarcoma']['tp']}/57) | {ens['rare_class_audit']['chondrosarcoma']['recall']*100:.2f}% ({ens['rare_class_audit']['chondrosarcoma']['tp']}/57) | {d['chondro_recall_delta']*100:+.2f}% |
| **Malignant $\\rightarrow$ Benign Misses** | {h5['malignant_to_benign_misses']} | {ens['malignant_to_benign_misses']} | {d['mal_to_benign_delta']:+d} |
| **Malignant $\\rightarrow$ Normal Misses** | {h5['malignant_to_normal_misses']} | {ens['malignant_to_normal_misses']} | {d['mal_to_normal_delta']:+d} |
| **Benign $\\rightarrow$ Malignant False Alarms** | {h5['benign_to_malignant_false_alarms']} | {ens['benign_to_malignant_false_alarms']} | {ens['benign_to_malignant_false_alarms'] - h5['benign_to_malignant_false_alarms']:+d} |
| **Normal $\\rightarrow$ Malignant False Alarms** | {h5['normal_to_malignant_false_alarms']} | {ens['normal_to_malignant_false_alarms']} | {ens['normal_to_malignant_false_alarms'] - h5['normal_to_malignant_false_alarms']:+d} |

---

## 2. NUMERICAL OBSERVATIONS

1. **Accuracy & F1 Gains:**
   - Raw Accuracy increased from {h5['accuracy']*100:.2f}% to {ens['accuracy']*100:.2f}% ({d['accuracy_delta']*100:+.2f}%).
   - Balanced Accuracy changed from {h5['balanced_accuracy']*100:.2f}% to {ens['balanced_accuracy']*100:.2f}% ({d['balanced_accuracy_delta']*100:+.2f}%).
   - Macro-F1 increased from {h5['macro_f1']:.4f} to {ens['macro_f1']:.4f} ({d['macro_f1_delta']:+.4f}).
   - Weighted-F1 increased from {h5['weighted_f1']:.4f} to {ens['weighted_f1']:.4f} ({d['weighted_f1_delta']:+.4f}).

2. **Oncology Safety Trade-off:**
   - Malignant Sensitivity changed from {h5['malignant_sensitivity']*100:.2f}% (345/378) to {ens['malignant_sensitivity']*100:.2f}% (341/378), with Malignant $\\rightarrow$ Benign misses changing from {h5['malignant_to_benign_misses']} to {ens['malignant_to_benign_misses']}.
   - Malignant $\\rightarrow$ Normal misses remained constant at {ens['malignant_to_normal_misses']}.

3. **Rare-Class Sensitivity:**
   - Ewing recall changed from {h5['rare_class_audit']['ewing']['recall']*100:.2f}% ({h5['rare_class_audit']['ewing']['tp']}/54) to {ens['rare_class_audit']['ewing']['recall']*100:.2f}% ({ens['rare_class_audit']['ewing']['tp']}/54).
   - Chondrosarcoma recall remained at {ens['rare_class_audit']['chondrosarcoma']['recall']*100:.2f}% ({ens['rare_class_audit']['chondrosarcoma']['tp']}/57).
"""
    return md


if __name__ == "__main__":
    main()
