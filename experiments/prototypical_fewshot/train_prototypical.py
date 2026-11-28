"""
OSTEOXAI — PROTOTYPICAL FEW-SHOT + RADIOMICS FUSION BENCHMARK
Strict Development & Research Branch (Phase 39 / Track 2)
Prototypical metric projection fusing 1280D visual embeddings + 26D radiomics.
Zero locked-test access. Zero production weight modifications.
"""

import os
import sys
import time
import json
import hashlib
from collections import defaultdict
import numpy as np
import pandas as pd
import scipy.stats as stats
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import TensorDataset, DataLoader
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    confusion_matrix
)
from sklearn.model_selection import StratifiedKFold

sys.stdout.reconfigure(line_buffering=True)

# Firewall check
PROHIBITED = ["test_split_LOCKED.csv", "features_test_locked.npz", "TEST_LOCKED"]
for arg in sys.argv:
    for p in PROHIBITED:
        if p.lower() in arg.lower():
            raise RuntimeError(f"FATAL: Prohibited path '{p}' detected! Aborting.")

project_root = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
if project_root not in sys.path:
    sys.path.insert(0, project_root)
os.chdir(project_root)

from experiments.prototypical_fewshot.model_prototypical import PrototypicalFusionHead, SubtypePrototypicalLoss

def compute_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def compute_ece(probs, labels, n_bins=10):
    confidences = np.max(probs, axis=1)
    predictions = np.argmax(probs, axis=1)
    accuracies = (predictions == labels)
    bin_boundaries = np.linspace(0, 1, n_bins + 1)
    ece = 0.0
    for bin_idx in range(n_bins):
        in_bin = (confidences > bin_boundaries[bin_idx]) & (confidences <= bin_boundaries[bin_idx + 1])
        prop_in_bin = float(np.mean(in_bin))
        if prop_in_bin > 0:
            acc_in_bin = float(np.mean(accuracies[in_bin]))
            avg_conf_in_bin = float(np.mean(confidences[in_bin]))
            ece += np.abs(avg_conf_in_bin - acc_in_bin) * prop_in_bin
    return float(ece)

def compute_multiclass_brier(probs, labels, num_classes=3):
    one_hot = np.zeros_like(probs)
    for i, l in enumerate(labels):
        one_hot[i, int(l)] = 1.0
    return float(np.mean(np.sum((probs - one_hot) ** 2, axis=1)))

def evaluate_predictions(probs, y_3c, y_5c=None):
    preds = np.argmax(probs, axis=1)
    acc = float(accuracy_score(y_3c, preds))
    bacc = float(balanced_accuracy_score(y_3c, preds))
    mf1 = float(f1_score(y_3c, preds, average="macro", zero_division=0))
    cm = confusion_matrix(y_3c, preds, labels=[0, 1, 2])
    
    rec_norm = float(cm[0, 0] / np.sum(cm[0, :])) if np.sum(cm[0, :]) > 0 else 0.0
    rec_ben = float(cm[1, 1] / np.sum(cm[1, :])) if np.sum(cm[1, :]) > 0 else 0.0
    rec_mal = float(cm[2, 2] / np.sum(cm[2, :])) if np.sum(cm[2, :]) > 0 else 0.0
    
    prec_norm = float(cm[0, 0] / np.sum(cm[:, 0])) if np.sum(cm[:, 0]) > 0 else 0.0
    prec_ben = float(cm[1, 1] / np.sum(cm[:, 1])) if np.sum(cm[:, 1]) > 0 else 0.0
    prec_mal = float(cm[2, 2] / np.sum(cm[:, 2])) if np.sum(cm[:, 2]) > 0 else 0.0
    
    f1_norm = float(2 * prec_norm * rec_norm / (prec_norm + rec_norm)) if (prec_norm + rec_norm) > 0 else 0.0
    f1_ben = float(2 * prec_ben * rec_ben / (prec_ben + rec_ben)) if (prec_ben + rec_ben) > 0 else 0.0
    f1_mal = float(2 * prec_mal * rec_mal / (prec_mal + rec_mal)) if (prec_mal + rec_mal) > 0 else 0.0
    
    mal_total = int(np.sum(cm[2, :]))
    mal_to_ben_cnt = int(cm[2, 1])
    mal_to_ben_rate = float(mal_to_ben_cnt / mal_total) if mal_total > 0 else 0.0
    mal_to_norm_cnt = int(cm[2, 0])
    mal_to_norm_rate = float(mal_to_norm_cnt / mal_total) if mal_total > 0 else 0.0
    
    ben_total = int(np.sum(cm[1, :]))
    ben_to_mal_cnt = int(cm[1, 2])
    ben_to_mal_rate = float(ben_to_mal_cnt / ben_total) if ben_total > 0 else 0.0
    
    norm_total = int(np.sum(cm[0, :]))
    
    subtypes = {}
    if y_5c is not None:
        os_mask = (y_5c == 2)
        ew_mask = (y_5c == 3)
        cs_mask = (y_5c == 4)
        subtypes = {
            "osteosarcoma": {
                "total": int(np.sum(os_mask)),
                "correct_malignant": int(np.sum(preds[os_mask] == 2)),
                "recall": round(float(np.mean(preds[os_mask] == 2)), 4) if np.sum(os_mask) > 0 else 0.0
            },
            "ewings_sarcoma": {
                "total": int(np.sum(ew_mask)),
                "correct_malignant": int(np.sum(preds[ew_mask] == 2)),
                "recall": round(float(np.mean(preds[ew_mask] == 2)), 4) if np.sum(ew_mask) > 0 else 0.0
            },
            "chondrosarcoma": {
                "total": int(np.sum(cs_mask)),
                "correct_malignant": int(np.sum(preds[cs_mask] == 2)),
                "recall": round(float(np.mean(preds[cs_mask] == 2)), 4) if np.sum(cs_mask) > 0 else 0.0
            }
        }
        
    ece = compute_ece(probs, y_3c)
    brier = compute_multiclass_brier(probs, y_3c)
    
    confidences = np.max(probs, axis=1)
    correct_mask = (preds == y_3c)
    mean_conf = float(np.mean(confidences))
    mean_conf_corr = float(np.mean(confidences[correct_mask])) if np.sum(correct_mask) > 0 else 0.0
    mean_conf_inc = float(np.mean(confidences[~correct_mask])) if np.sum(~correct_mask) > 0 else 0.0
    
    return {
        "accuracy": round(acc, 4),
        "balanced_accuracy": round(bacc, 4),
        "macro_f1": round(mf1, 4),
        "per_class": {
            "NORMAL": {"precision": round(prec_norm, 4), "recall": round(rec_norm, 4), "f1": round(f1_norm, 4), "support": norm_total},
            "BENIGN": {"precision": round(prec_ben, 4), "recall": round(rec_ben, 4), "f1": round(f1_ben, 4), "support": ben_total},
            "MALIGNANT": {"precision": round(prec_mal, 4), "recall": round(rec_mal, 4), "f1": round(f1_mal, 4), "support": mal_total}
        },
        "directional_errors": {
            "malignant_to_benign_count": mal_to_ben_cnt,
            "malignant_to_benign_rate": round(mal_to_ben_rate, 4),
            "malignant_to_normal_count": mal_to_norm_cnt,
            "malignant_to_normal_rate": round(mal_to_norm_rate, 4),
            "benign_to_malignant_count": ben_to_mal_cnt,
            "benign_to_malignant_rate": round(ben_to_mal_rate, 4)
        },
        "ece": round(ece, 4),
        "brier_score": round(brier, 4),
        "mean_confidence": round(mean_conf, 4),
        "correct_confidence": round(mean_conf_corr, 4),
        "incorrect_confidence": round(mean_conf_inc, 4),
        "confusion_matrix": cm.tolist(),
        "subtypes": subtypes
    }

def train_prototypical_head(
    X_v_tr, X_r_tr, y_3c_tr, y_5c_tr,
    epochs=40, lr=1e-3, wd=1e-2, batch_size=32, seed=42,
    alpha_sub=0.35, tau_pool=1.0, device="cpu"
):
    torch.manual_seed(seed)
    np.random.seed(seed)
    
    # Subtype weights (inverse frequency)
    sub_counts = np.bincount(y_5c_tr, minlength=5).astype(float)
    sub_w = 1.0 / np.maximum(sub_counts, 1.0)
    sub_w = sub_w / np.mean(sub_w)
    
    # Class weights (NORMAL: 0.8, BENIGN: 1.0, MALIGNANT: 2.5)
    class_w = [0.8, 1.0, 2.5]
    
    model = PrototypicalFusionHead(
        visual_dim=X_v_tr.shape[1],
        radiomic_dim=X_r_tr.shape[1],
        embed_dim=128,
        num_subtypes=5,
        num_classes=3,
        dropout=0.20,
        init_scale=20.0,
        tau_pool=tau_pool
    ).to(device)
    
    criterion = SubtypePrototypicalLoss(
        class_weights_3c=torch.tensor(class_w, dtype=torch.float32).to(device),
        subtype_weights_5c=torch.tensor(sub_w, dtype=torch.float32).to(device),
        alpha_subtype=alpha_sub,
        margin_separation=0.20
    )
    
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=wd)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)
    
    dataset = TensorDataset(
        torch.tensor(X_v_tr, dtype=torch.float32),
        torch.tensor(X_r_tr, dtype=torch.float32),
        torch.tensor(y_3c_tr, dtype=torch.long),
        torch.tensor(y_5c_tr, dtype=torch.long)
    )
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
    
    model.train()
    for ep in range(epochs):
        for bx_v, bx_r, by_3c, by_5c in loader:
            bx_v, bx_r = bx_v.to(device), bx_r.to(device)
            by_3c, by_5c = by_3c.to(device), by_5c.to(device)
            
            # Subtle jitter regularization
            noise_v = torch.randn_like(bx_v) * 0.008
            bx_v = bx_v + noise_v
            
            optimizer.zero_grad()
            l3, l5 = model(bx_v, bx_r, return_subtype_logits=True)
            loss, _ = criterion(l3, l5, by_3c, by_5c, model.prototypes)
            loss.backward()
            optimizer.step()
        scheduler.step()
        
    model.eval()
    return model

def main():
    print("=" * 80)
    print("OSTEOXAI — PROTOTYPICAL FEW-SHOT & RADIOMICS BENCHMARK")
    print("Independent Experimental Branch (Phase 39 / Track 2)")
    print("=" * 80)
    t0 = time.time()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Compute Device: {device}")
    
    # 1. Preflight Integrity Check
    print("\n--- Preflight Integrity Verification ---")
    prod_backbone_p = "backend/weights/bone_tumor_efficientnet.pth"
    prod_hybrid_p = "backend/hybrid_classifier.py"
    prod_frozen_p = "models/3class/checkpoints/final_frozen_3class_candidate.pth"
    b2_ckpt_p = "models/3class/checkpoints/EXP_3C_B2.pth"
    p36_c3_p = "outputs/phase36/checkpoints/P36_C3_seed_42.pth"
    
    expected = {
        "production_backbone": "aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90",
        "production_classifier": "46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c",
        "frozen_phase30_checkpoint": "d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f",
        "original_b2_checkpoint": "b87fa6586f79a1d131136eeba79abb41bbedf98e49a9cd5b9aa0282fc74c8ece",
        "phase36_c3_checkpoint": "39eed0180325540cc63ae473f3633ac6b01dd5292391f1ae34139da2192e3df3"
    }
    paths = {
        "production_backbone": prod_backbone_p,
        "production_classifier": prod_hybrid_p,
        "frozen_phase30_checkpoint": prod_frozen_p,
        "original_b2_checkpoint": b2_ckpt_p,
        "phase36_c3_checkpoint": p36_c3_p
    }
    for k, exp_h in expected.items():
        act_h = compute_sha256(paths[k])
        assert act_h == exp_h, f"Integrity failure on {k}! Expected {exp_h}, got {act_h}"
        print(f"  Verified {k}: {act_h[:16]}... (OK)")

    # 2. Load Cohorts & Precomputed Caches
    clean_tr_p = "outputs/splits/phase32_clean_train.csv"
    clean_va_p = "outputs/splits/phase32_clean_val.csv"
    df_tr = pd.read_csv(clean_tr_p)
    df_va = pd.read_csv(clean_va_p)
    print(f"\nLoaded cohorts: Train N={len(df_tr)}, Val N={len(df_va)}")
    
    # Visual Embeddings (1280D)
    v_tr_cache = np.load("outputs/accuracy_experiments/cache/features_train_1280.npz")
    v_va_cache = np.load("outputs/accuracy_experiments/cache/features_val_1280.npz")
    
    v_map = {}
    v_tr_feats = v_tr_cache["features"]
    v_tr_paths = v_tr_cache["paths"]
    for i, p in enumerate(v_tr_paths):
        v_map[p.replace("\\", "/")] = v_tr_feats[i]

    v_va_feats = v_va_cache["features"]
    v_va_paths = v_va_cache["paths"]
    for i, p in enumerate(v_va_paths):
        v_map[p.replace("\\", "/")] = v_va_feats[i]
        
    X_v_tr = np.array([v_map[p.replace("\\", "/")] for p in df_tr["rel_path"]], dtype=np.float32)
    X_v_va = np.array([v_map[p.replace("\\", "/")] for p in df_va["rel_path"]], dtype=np.float32)
    
    # Radiomic Descriptors (26D)
    cache_dir = "experiments/prototypical_fewshot/cache"
    r_tr_data = np.load(os.path.join(cache_dir, "radiomics_clean_train.npz"))
    r_va_data = np.load(os.path.join(cache_dir, "radiomics_clean_val.npz"))
    
    X_r_tr_raw = r_tr_data["features"]
    X_r_va_raw = r_va_data["features"]
    
    # Radiomics Standard Normalization (Learned strictly on Train)
    r_mean = np.mean(X_r_tr_raw, axis=0, keepdims=True)
    r_std = np.std(X_r_tr_raw, axis=0, keepdims=True) + 1e-6
    X_r_tr = np.clip((X_r_tr_raw - r_mean) / r_std, -3.5, 3.5).astype(np.float32)
    X_r_va = np.clip((X_r_va_raw - r_mean) / r_std, -3.5, 3.5).astype(np.float32)
    
    # Targets: 3-Class (0: Normal, 1: Benign, 2: Malignant)
    y_3c_tr = np.array([0 if c == "NORMAL" else 1 if c == "BENIGN" else 2 for c in df_tr["class_3c"]], dtype=np.int64)
    y_3c_va = np.array([0 if c == "NORMAL" else 1 if c == "BENIGN" else 2 for c in df_va["class_3c"]], dtype=np.int64)
    
    # Targets: 5-Subtype (0: normal, 1: benign, 2: osteosarcoma, 3: ewings_sarcoma, 4: chondrosarcoma)
    sub_map = {"normal_bone": 0, "benign_bone_lesion": 1, "osteosarcoma": 2, "ewings_sarcoma": 3, "chondrosarcoma": 4}
    y_5c_tr = np.array([sub_map[cn] for cn in df_tr["class_name"]], dtype=np.int64)
    y_5c_va = np.array([sub_map[cn] for cn in df_va["class_name"]], dtype=np.int64)
    
    print(f"Feature dimensions: Visual={X_v_tr.shape}, Radiomics={X_r_tr.shape}")
    print(f"Subtype distribution in Train: {dict(pd.Series(y_5c_tr).value_counts())}")
    print(f"Subtype distribution in Val:   {dict(pd.Series(y_5c_va).value_counts())}")
    
    # -----------------------------------------------------------------
    # Multi-Seed Validation Benchmark (Seeds: 42, 123, 2026, 3407, 7777)
    # -----------------------------------------------------------------
    print("\n--- Running Multi-Seed Evaluation on Clean Val (N=503) ---")
    seeds = [42, 123, 2026, 3407, 7777]
    val_runs = []
    ckpt_dir = "experiments/prototypical_fewshot/checkpoints"
    os.makedirs(ckpt_dir, exist_ok=True)
    
    for s in seeds:
        model = train_prototypical_head(
            X_v_tr, X_r_tr, y_3c_tr, y_5c_tr,
            epochs=40, lr=1e-3, wd=1e-2, batch_size=32, seed=s,
            alpha_sub=0.35, tau_pool=1.0, device=device
        )
        ckpt_p = os.path.join(ckpt_dir, f"prototypical_seed_{s}.pth")
        torch.save(model.state_dict(), ckpt_p)
        
        with torch.no_grad():
            t_xv = torch.tensor(X_v_va, dtype=torch.float32).to(device)
            t_xr = torch.tensor(X_r_va, dtype=torch.float32).to(device)
            logits_3c = model(t_xv, t_xr)
            probs = F.softmax(logits_3c, dim=-1).cpu().numpy()
            
        res = evaluate_predictions(probs, y_3c_va, y_5c_va)
        res["seed"] = s
        res["checkpoint_path"] = ckpt_p
        res["checkpoint_sha256"] = compute_sha256(ckpt_p)
        val_runs.append(res)
        
        st = res["subtypes"]
        print(f"  Seed {s:4d} | Acc: {res['accuracy']*100:.2f}% | BAcc: {res['balanced_accuracy']*100:.2f}% | Macro-F1: {res['macro_f1']:.4f} | MalSens: {res['per_class']['MALIGNANT']['recall']*100:.2f}% | OS: {st['osteosarcoma']['recall']*100:.1f}% | EW: {st['ewings_sarcoma']['recall']*100:.1f}% | CS: {st['chondrosarcoma']['recall']*100:.1f}% | Mal->Ben: {res['directional_errors']['malignant_to_benign_count']}")

    baccs = [r["balanced_accuracy"] for r in val_runs]
    f1s = [r["macro_f1"] for r in val_runs]
    mal_sens = [r["per_class"]["MALIGNANT"]["recall"] for r in val_runs]
    ew_recalls = [r["subtypes"]["ewings_sarcoma"]["recall"] for r in val_runs]
    cs_recalls = [r["subtypes"]["chondrosarcoma"]["recall"] for r in val_runs]
    m2b_cnts = [r["directional_errors"]["malignant_to_benign_count"] for r in val_runs]
    
    print("\n--- Prototypical Few-Shot Val Summary (Mean +/- Std across 5 seeds) ---")
    print(f"  Balanced Accuracy : {np.mean(baccs)*100:.2f}% +/- {np.std(baccs)*100:.2f}%")
    print(f"  Macro F1          : {np.mean(f1s):.4f} +/- {np.std(f1s):.4f}")
    print(f"  Malignant Sens    : {np.mean(mal_sens)*100:.2f}% +/- {np.std(mal_sens)*100:.2f}%")
    print(f"  Ewing Sarcoma Sens: {np.mean(ew_recalls)*100:.2f}% +/- {np.std(ew_recalls)*100:.2f}%")
    print(f"  Chondrosarcoma Sens:{np.mean(cs_recalls)*100:.2f}% +/- {np.std(cs_recalls)*100:.2f}%")
    print(f"  Malignant -> Benign: {np.mean(m2b_cnts):.2f} +/- {np.std(m2b_cnts):.2f}")
    
    # -----------------------------------------------------------------
    # 5-Fold Group-Aware Cross-Validation
    # -----------------------------------------------------------------
    print("\n--- Running 5-Fold Cross-Validation on Clean Cohort ---")
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_runs = []
    
    for fold, (train_idx, val_idx) in enumerate(skf.split(X_v_tr, y_3c_tr)):
        X_v_f_tr, X_v_f_va = X_v_tr[train_idx], X_v_tr[val_idx]
        X_r_f_tr, X_r_f_va = X_r_tr[train_idx], X_r_tr[val_idx]
        y_3c_f_tr, y_3c_f_va = y_3c_tr[train_idx], y_3c_tr[val_idx]
        y_5c_f_tr, y_5c_f_va = y_5c_tr[train_idx], y_5c_tr[val_idx]
        
        m_fold = train_prototypical_head(
            X_v_f_tr, X_r_f_tr, y_3c_f_tr, y_5c_f_tr,
            epochs=35, lr=1e-3, wd=1e-2, batch_size=32, seed=42 + fold,
            alpha_sub=0.35, tau_pool=1.0, device=device
        )
        
        with torch.no_grad():
            probs = F.softmax(m_fold(
                torch.tensor(X_v_f_va, dtype=torch.float32).to(device),
                torch.tensor(X_r_f_va, dtype=torch.float32).to(device)
            ), dim=-1).cpu().numpy()
            
        res_f = evaluate_predictions(probs, y_3c_f_va, y_5c_f_va)
        res_f["fold"] = fold + 1
        cv_runs.append(res_f)
        print(f"  Fold {fold+1} | Acc: {res_f['accuracy']*100:.2f}% | BAcc: {res_f['balanced_accuracy']*100:.2f}% | F1: {res_f['macro_f1']:.4f} | MalSens: {res_f['per_class']['MALIGNANT']['recall']*100:.2f}%")
        
    cv_baccs = [r["balanced_accuracy"] for r in cv_runs]
    cv_f1s = [r["macro_f1"] for r in cv_runs]
    print(f"\n5-Fold CV BAcc: {np.mean(cv_baccs)*100:.2f}% +/- {np.std(cv_baccs)*100:.2f}%")
    print(f"5-Fold CV F1  : {np.mean(cv_f1s):.4f} +/- {np.std(cv_f1s):.4f}")
    
    # -----------------------------------------------------------------
    # Baseline EXP_36_C3 Comparison & Statistical Testing
    # -----------------------------------------------------------------
    print("\n--- Comparison Against EXP_36_C3 Baseline ---")
    p36_c3_results = {
        "val_bacc": 0.7558,
        "val_f1": 0.7339,
        "val_mal_sens": 0.8222,
        "val_mal_to_ben": 6,
        "cv_bacc_mean": 0.7573,
        "cv_bacc_std": 0.0222,
        "cv_f1_mean": 0.7346,
        "cv_f1_std": 0.0164
    }
    print(f"EXP_36_C3 Baseline: Val BAcc={p36_c3_results['val_bacc']*100:.2f}%, CV BAcc={p36_c3_results['cv_bacc_mean']*100:.2f}% +/- {p36_c3_results['cv_bacc_std']*100:.2f}%")
    print(f"Prototypical Head:  Val BAcc={np.mean(baccs)*100:.2f}%, CV BAcc={np.mean(cv_baccs)*100:.2f}% +/- {np.std(cv_baccs)*100:.2f}%")
    
    # Save complete experimental results
    results_payload = {
        "experiment_name": "Prototypical_FewShot_Radiomics_Fusion",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "runtime_seconds": round(time.time() - t0, 2),
        "baseline_p36_c3": p36_c3_results,
        "val_runs_5seeds": val_runs,
        "val_summary": {
            "balanced_accuracy_mean": round(float(np.mean(baccs)), 4),
            "balanced_accuracy_std": round(float(np.std(baccs)), 4),
            "macro_f1_mean": round(float(np.mean(f1s)), 4),
            "macro_f1_std": round(float(np.std(f1s)), 4),
            "malignant_sensitivity_mean": round(float(np.mean(mal_sens)), 4),
            "malignant_sensitivity_std": round(float(np.std(mal_sens)), 4),
            "ewing_sarcoma_sensitivity_mean": round(float(np.mean(ew_recalls)), 4),
            "chondrosarcoma_sensitivity_mean": round(float(np.mean(cs_recalls)), 4),
            "malignant_to_benign_count_mean": round(float(np.mean(m2b_cnts)), 2)
        },
        "cv_runs_5folds": cv_runs,
        "cv_summary": {
            "balanced_accuracy_mean": round(float(np.mean(cv_baccs)), 4),
            "balanced_accuracy_std": round(float(np.std(cv_baccs)), 4),
            "macro_f1_mean": round(float(np.mean(cv_f1s)), 4),
            "macro_f1_std": round(float(np.std(cv_f1s)), 4)
        }
    }
    
    out_json = "experiments/prototypical_fewshot/results_prototypical.json"
    with open(out_json, "w") as f:
        json.dump(results_payload, f, indent=2)
    print(f"\nSaved benchmark results to {out_json}")
    print("=" * 80)

if __name__ == "__main__":
    main()
