"""
OsteoXAI Phase 31: 5-Seed CNN Soft-Voting Ensemble Engine
Evaluates out-of-fold predictions across 5 independent seeds:
  Seeds: [42, 1337, 2026, 2027, 2028]
Architecture: Replicated H5 Configuration (Two-Stage Fine-Tuning)
Aggregation Formula:
  P_ensemble(c) = (1/5) * sum_{s} P_{seed_s}(c)
Strictly uses soft-voting probability averaging (NO hard majority vote).
Evaluates on patient-level stratified development folds. Zero locked-test access.
"""

import os
import sys
import json
import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
from sklearn.metrics import precision_recall_fscore_support, balanced_accuracy_score, confusion_matrix

CLASS_NAMES = ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]
SEEDS = [42, 1337, 2026, 2027, 2028]

def run_seed_ensemble_evaluation(fold: int = 0):
    print("================================================================================")
    print(f"OSTEOXAI PHASE 31: 5-SEED CNN SOFT-VOTING ENSEMBLE (FOLD {fold})")
    print("================================================================================\n")

    npz_path = "outputs/phase31/cache/tier_a_deep_features.npz"
    if not os.path.exists(npz_path):
        raise FileNotFoundError(f"Missing cache: {npz_path}")

    npz_data = np.load(npz_path, allow_pickle=True)
    folds = npz_data["folds"]
    classes = npz_data["classes"]
    pooled = npz_data["pooled_1280"]

    val_idx = np.where(folds == fold)[0]
    y_true = classes[val_idx]
    x_val = torch.from_numpy(pooled[val_idx])
    n_val = len(val_idx)

    print(f"Validation cohort: {n_val} images on Fold {fold}")

    # Collect predictions from each seed
    seed_probs = []
    individual_metrics = {}

    for s in SEEDS:
        ckpt_path = f"outputs/phase31/checkpoints/cnn_seed{s}.pth"
        if not os.path.exists(ckpt_path):
            ckpt_path = f"outputs/phase31/checkpoints/cnn_seed_{s}.pth"
        if not os.path.exists(ckpt_path):
            raise FileNotFoundError(f"Checkpoint for seed {s} not found at {ckpt_path}")

        ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        sd = ckpt["state_dict"] if "state_dict" in ckpt else ckpt
        w = sd["fc.weight"]
        b = sd["fc.bias"]

        with torch.no_grad():
            logits = F.linear(x_val, w, b)
            probs = F.softmax(logits, dim=-1).numpy()
            preds = np.argmax(probs, axis=1)

        bacc_s = float(balanced_accuracy_score(y_true, preds))
        acc_s = float(np.mean(y_true == preds))
        p_s, r_s, f1_s, sup_s = precision_recall_fscore_support(y_true, preds, labels=[0, 1, 2, 3, 4], zero_division=0)
        macro_f1_s = float(np.mean(f1_s))

        is_mal = np.isin(y_true, [2, 3, 4])
        mal_sens_s = float(np.sum(is_mal & np.isin(preds, [2, 3, 4])) / np.sum(is_mal))
        mal_to_benign_s = int(np.sum(is_mal & (preds == 1)))

        individual_metrics[s] = {
            "accuracy": acc_s,
            "balanced_accuracy": bacc_s,
            "macro_f1": macro_f1_s,
            "malignant_sensitivity": mal_sens_s,
            "malignant_to_benign_misses": mal_to_benign_s,
            "ewing_recall": float(r_s[3]),
            "chondro_recall": float(r_s[4])
        }
        seed_probs.append(probs)
        print(f"  Seed {s:4d} -> BAcc: {bacc_s*100:.2f}% | Macro-F1: {macro_f1_s:.4f} | MalSens: {mal_sens_s*100:.2f}% | EwRecall: {r_s[3]*100:.1f}% | CsRecall: {r_s[4]*100:.1f}% | Mal->Ben: {mal_to_benign_s}")

    # Compute soft-voting ensemble average
    p_ens = np.mean(seed_probs, axis=0) # shape (n_val, 5)
    preds_ens = np.argmax(p_ens, axis=1)

    # Recompute ensemble metrics
    acc_ens = float(np.mean(y_true == preds_ens))
    bacc_ens = float(balanced_accuracy_score(y_true, preds_ens))
    p_ens_cls, r_ens_cls, f1_ens_cls, sup = precision_recall_fscore_support(y_true, preds_ens, labels=[0, 1, 2, 3, 4], zero_division=0)
    macro_f1_ens = float(np.mean(f1_ens_cls))
    weighted_f1_ens = float(np.sum(f1_ens_cls * sup) / np.sum(sup))

    cm_ens = confusion_matrix(y_true, preds_ens, labels=[0, 1, 2, 3, 4]).tolist()

    # Malignant secondary safety metrics
    is_mal_true = np.isin(y_true, [2, 3, 4])
    is_mal_pred = np.isin(preds_ens, [2, 3, 4])
    mal_total = int(np.sum(is_mal_true))
    mal_detected = int(np.sum(is_mal_true & is_mal_pred))
    mal_sens = float(mal_detected / mal_total) if mal_total > 0 else 0.0

    mal_to_benign = int(np.sum(is_mal_true & (preds_ens == 1)))
    mal_to_normal = int(np.sum(is_mal_true & (preds_ens == 0)))
    benign_to_mal = int(np.sum((y_true == 1) & is_mal_pred))
    normal_to_mal = int(np.sum((y_true == 0) & is_mal_pred))

    print("\n--- 5-SEED SOFT-VOTING ENSEMBLE RESULTS ---")
    print(f"  Accuracy: {acc_ens*100:.2f}%")
    print(f"  Balanced Accuracy: {bacc_ens*100:.2f}%")
    print(f"  Macro-F1: {macro_f1_ens:.4f}")
    print(f"  Weighted-F1: {weighted_f1_ens:.4f}")
    print(f"  Malignant Sensitivity: {mal_sens*100:.2f}% ({mal_detected}/{mal_total})")
    print(f"  Malignant -> Benign misses: {mal_to_benign}")
    print(f"  Malignant -> Normal misses: {mal_to_normal}")
    print(f"  Benign -> Malignant false alarms: {benign_to_mal}")
    print(f"  Normal -> Malignant false alarms: {normal_to_mal}")

    print("\n  Per-Class Performance:")
    per_class_ens = {}
    for i, name in enumerate(CLASS_NAMES):
        per_class_ens[name] = {
            "precision": float(p_ens_cls[i]),
            "recall": float(r_ens_cls[i]),
            "f1": float(f1_ens_cls[i]),
            "support": int(sup[i])
        }
        print(f"    {name:14s} | P: {p_ens_cls[i]*100:5.2f}% | R: {r_ens_cls[i]*100:5.2f}% | F1: {f1_ens_cls[i]:.4f} | Sup: {sup[i]}")

    print("\n  5x5 Confusion Matrix:")
    print("      True \\ Pred    Norm  Bngn  Oste  Ewng  Chnd  Total")
    for i, name in enumerate(CLASS_NAMES):
        print(f"      {name:14s} {cm_ens[i][0]:4d}  {cm_ens[i][1]:4d}  {cm_ens[i][2]:4d}  {cm_ens[i][3]:4d}  {cm_ens[i][4]:4d}  {sup[i]:5d}")

    # Rare class audit
    print("\n  Rare-Class Granular Audit:")
    print(f"    Ewing (Class 3): TP={cm_ens[3][3]}, FN={sup[3]-cm_ens[3][3]}, Recall={r_ens_cls[3]*100:.2f}%")
    print(f"      Ewing -> Normal: {cm_ens[3][0]}, Benign: {cm_ens[3][1]}, Osteo: {cm_ens[3][2]}, Chondro: {cm_ens[3][4]}")
    print(f"    Chondrosarcoma (Class 4): TP={cm_ens[4][4]}, FN={sup[4]-cm_ens[4][4]}, Recall={r_ens_cls[4]*100:.2f}%")
    print(f"      Chondro -> Normal: {cm_ens[4][0]}, Benign: {cm_ens[4][1]}, Osteo: {cm_ens[4][2]}, Ewing: {cm_ens[4][3]}")

    # Save ensemble predictions to disk
    df_ens_preds = pd.DataFrame({
        "image_path": npz_data["image_paths"][val_idx],
        "filename": npz_data["filenames"][val_idx],
        "patient_group": npz_data["patient_groups"][val_idx],
        "y_true": y_true,
        "y_pred_ensemble": preds_ens,
        "prob_0_normal": p_ens[:, 0],
        "prob_1_benign": p_ens[:, 1],
        "prob_2_osteo": p_ens[:, 2],
        "prob_3_ewing": p_ens[:, 3],
        "prob_4_chondro": p_ens[:, 4]
    })
    pred_path = "outputs/phase31/predictions/five_seed_ensemble_fold0_val_predictions.csv"
    df_ens_preds.to_csv(pred_path, index=False)
    print(f"\nSaved ensemble predictions to: {pred_path}")

    return {
        "individual_seeds": individual_metrics,
        "ensemble": {
            "accuracy": acc_ens,
            "balanced_accuracy": bacc_ens,
            "macro_f1": macro_f1_ens,
            "weighted_f1": weighted_f1_ens,
            "malignant_sensitivity": mal_sens,
            "malignant_to_benign_misses": mal_to_benign,
            "malignant_to_normal_misses": mal_to_normal,
            "benign_to_malignant_false_alarms": benign_to_mal,
            "normal_to_malignant_false_alarms": normal_to_mal,
            "per_class": per_class_ens,
            "confusion_matrix": cm_ens
        }
    }

if __name__ == "__main__":
    run_seed_ensemble_evaluation()
