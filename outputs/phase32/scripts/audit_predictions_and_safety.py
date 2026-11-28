"""
OsteoXAI Phase 32: Prediction Safety, Probability Integrity, Error Taxonomy & Rare-Class Audit
Covers Components D, E, F, and H of Phase 32.

Audits:
- Probability integrity across development images (five probabilities in [0, 1], sum=1.0, mean equality)
- Confidence distribution, Shannon entropy distribution, max softmax probability
- 4-quadrant breakdown: High-Conf Correct, High-Conf Incorrect, Low-Conf Correct, Low-Conf Incorrect
- Error taxonomy: 10 structured clinical error pathways
- Rare-class deep audit: Ewing (N=54) and Chondrosarcoma (N=57) with fold-level variability

Outputs:
- outputs/phase32/audit/prediction_integrity_report.json
- outputs/phase32/reports/confidence_error_analysis.csv
- outputs/phase32/reports/error_taxonomy.csv
- outputs/phase32/reports/rare_class_audit.csv
"""

import os
import sys
import json
import time
import numpy as np
import pandas as pd
from scipy.stats import entropy

# Firewall check
PROHIBITED = ["test_split_LOCKED.csv", "features_test_locked.npz", "TEST_LOCKED"]
for arg in sys.argv:
    for p in PROHIBITED:
        if p.lower() in arg.lower():
            raise RuntimeError(f"FATAL: Prohibited locked test path '{p}' detected!")

project_root = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
scripts_dir = os.path.join(project_root, "outputs", "phase31", "scripts")
if scripts_dir not in sys.path:
    sys.path.insert(0, scripts_dir)

from class_taxonomy import CLASS5_LABELS, NUM_CLASSES, IDX_TO_CLASS5

SEEDS = [42, 1337, 2026, 2027, 2028]
FOLDS = [0, 1, 2, 3, 4]


def main():
    print("================================================================================")
    print("PHASE 32: PREDICTION INTEGRITY, SAFETY, ERROR TAXONOMY & RARE-CLASS AUDIT")
    print("================================================================================\n")

    ens_oof_p = os.path.join(project_root, "outputs", "phase31", "predictions", "ensemble", "oof_predictions_ensemble.csv")
    pred_dir = os.path.join(project_root, "outputs", "phase31", "predictions", "ensemble")
    reports_dir = os.path.join(project_root, "outputs", "phase32", "reports")
    audit_dir = os.path.join(project_root, "outputs", "phase32", "audit")

    df_ens = pd.read_csv(ens_oof_p)
    total_samples = len(df_ens)
    assert total_samples == 3423, f"Expected 3,423 development samples, got {total_samples}"

    prob_cols = [f"prob_{c.lower()}" for c in CLASS5_LABELS]
    p_ens = df_ens[prob_cols].values.astype(np.float64)
    y_true = df_ens["true_class"].values
    y_pred = df_ens["predicted_class"].values
    folds = df_ens["fold"].values

    # ==============================================================================
    # 1. COMPONENT H: PROBABILITY INTEGRITY AUDIT
    # ==============================================================================
    print("--- 1. Component H: Probability Integrity Audit ---")

    # Load fold-level predictions for all 5 seeds to verify arithmetic mean equality
    seed_probs = {s: np.zeros((total_samples, 5), dtype=np.float64) for s in SEEDS}
    for seed in SEEDS:
        for fold in FOLDS:
            f_csv = os.path.join(pred_dir, f"seed{seed}_fold{fold}.csv")
            df_f = pd.read_csv(f_csv)
            val_indices = np.where(folds == fold)[0]
            assert len(df_f) == len(val_indices), f"Size mismatch for seed {seed} fold {fold}"
            seed_probs[seed][val_indices] = df_f[prob_cols].values

    # Compute expected ensemble probability via arithmetic mean
    expected_ens_probs = np.mean([seed_probs[s] for s in SEEDS], axis=0)

    # Integrity verification checks across ALL 3,423 development images
    failures_dimension = 0
    failures_range = 0
    failures_sum = 0
    failures_argmax_match = 0
    failures_mean_equality = 0

    max_sum_diff = 0.0
    max_mean_diff = 0.0

    for i in range(total_samples):
        # 1. Five probabilities exist
        if p_ens[i].shape != (5,):
            failures_dimension += 1

        # 2. In [0, 1] range
        if np.any(p_ens[i] < 0.0) or np.any(p_ens[i] > 1.0):
            failures_range += 1

        # 3. Sums to 1.0
        s = np.sum(p_ens[i])
        diff_s = abs(s - 1.0)
        max_sum_diff = max(max_sum_diff, diff_s)
        if diff_s > 1e-4:
            failures_sum += 1

        # 4. Class index matches predicted class
        if np.argmax(p_ens[i]) != y_pred[i]:
            failures_argmax_match += 1

        # 5. Arithmetic mean equality across seeds
        diff_mean = np.max(np.abs(p_ens[i] - expected_ens_probs[i]))
        max_mean_diff = max(max_mean_diff, diff_mean)
        if diff_mean > 1e-4:
            failures_mean_equality += 1

    total_prob_failures = (failures_dimension + failures_range + failures_sum +
                           failures_argmax_match + failures_mean_equality)

    print(f"  Samples audited: {total_samples} (Requirement was >= 100)")
    print(f"  Failures (Dimensions != 5): {failures_dimension}")
    print(f"  Failures (Out of [0, 1]):   {failures_range}")
    print(f"  Failures (Sum != 1.0):      {failures_sum} (Max diff: {max_sum_diff:.2e})")
    print(f"  Failures (Argmax mismatch): {failures_argmax_match}")
    print(f"  Failures (Mean equality):   {failures_mean_equality} (Max diff: {max_mean_diff:.2e})")
    print(f"  TOTAL PROBABILITY INTEGRITY FAILURES: {total_prob_failures}")
    assert total_prob_failures == 0, "Probability integrity audit failed!"
    print("  [PASS] Probability Integrity: 100% Verified (0 Failures).\n")

    # ==============================================================================
    # 2. COMPONENT D: PREDICTION SAFETY AUDIT
    # ==============================================================================
    print("--- 2. Component D: Prediction Safety Audit ---")

    max_conf = np.max(p_ens, axis=1)
    # Shannon entropy base 2
    # Add eps to avoid log(0)
    eps = 1e-12
    shannon_entropy = -np.sum(p_ens * np.log2(np.clip(p_ens, eps, 1.0)), axis=1)

    # Malignant confidence aggregate: osteosarcoma(2) + ewing(3) + chondrosarcoma(4)
    mal_conf = p_ens[:, 2] + p_ens[:, 3] + p_ens[:, 4]
    ewing_conf = p_ens[:, 3]
    chondro_conf = p_ens[:, 4]

    # Global Confidence Stats
    conf_stats = {
        "mean": float(np.mean(max_conf)),
        "std": float(np.std(max_conf)),
        "median": float(np.median(max_conf)),
        "iqr": float(np.percentile(max_conf, 75) - np.percentile(max_conf, 25)),
        "min": float(np.min(max_conf)),
        "max": float(np.max(max_conf))
    }

    # Global Entropy Stats
    entropy_stats = {
        "mean": float(np.mean(shannon_entropy)),
        "std": float(np.std(shannon_entropy)),
        "median": float(np.median(shannon_entropy)),
        "iqr": float(np.percentile(shannon_entropy, 75) - np.percentile(shannon_entropy, 25)),
        "min": float(np.min(shannon_entropy)),
        "max": float(np.max(shannon_entropy))
    }

    print(f"  Max Confidence: {conf_stats['mean']*100:.2f}% +/- {conf_stats['std']*100:.2f}% (Median: {conf_stats['median']*100:.2f}%)")
    print(f"  Shannon Entropy: {entropy_stats['mean']:.3f} +/- {entropy_stats['std']:.3f} bits (Max possible: {np.log2(5):.3f} bits)")

    # 4-Quadrant Analysis for Each Class
    # Threshold for "high-confidence": 0.70
    HIGH_CONF_THRESH = 0.70
    is_correct = (y_true == y_pred)
    is_high_conf = (max_conf >= HIGH_CONF_THRESH)

    quadrant_rows = []
    class_conf_details = {}

    for c_idx, c_name in enumerate(CLASS5_LABELS):
        mask_c = (y_true == c_idx)
        n_c = int(np.sum(mask_c))
        c_conf = max_conf[mask_c]

        # Quadrants
        hi_corr = int(np.sum(mask_c & is_correct & is_high_conf))
        hi_inc = int(np.sum(mask_c & (~is_correct) & is_high_conf))
        lo_corr = int(np.sum(mask_c & is_correct & (~is_high_conf)))
        lo_inc = int(np.sum(mask_c & (~is_correct) & (~is_high_conf)))

        quadrant_rows.append({
            "Class_Index": c_idx,
            "Class_Name": c_name,
            "Total_Samples": n_c,
            "Mean_Confidence": float(np.mean(c_conf)),
            "Median_Confidence": float(np.median(c_conf)),
            "High_Conf_Correct": hi_corr,
            "High_Conf_Correct_Pct": float(hi_corr / n_c * 100) if n_c > 0 else 0.0,
            "High_Conf_Incorrect": hi_inc,
            "High_Conf_Incorrect_Pct": float(hi_inc / n_c * 100) if n_c > 0 else 0.0,
            "Low_Conf_Correct": lo_corr,
            "Low_Conf_Correct_Pct": float(lo_corr / n_c * 100) if n_c > 0 else 0.0,
            "Low_Conf_Incorrect": lo_inc,
            "Low_Conf_Incorrect_Pct": float(lo_inc / n_c * 100) if n_c > 0 else 0.0
        })

        class_conf_details[c_name] = {
            "support": n_c,
            "mean_confidence": float(np.mean(c_conf)),
            "median_confidence": float(np.median(c_conf)),
            "high_conf_correct": hi_corr,
            "high_conf_incorrect": hi_inc,
            "low_conf_correct": lo_corr,
            "low_conf_incorrect": lo_inc
        }

    df_quadrants = pd.DataFrame(quadrant_rows)
    quadrants_csv_p = os.path.join(reports_dir, "confidence_error_analysis.csv")
    df_quadrants.to_csv(quadrants_csv_p, index=False)
    print(f"  Saved confidence error analysis: {quadrants_csv_p}\n")

    # ==============================================================================
    # 3. COMPONENT E: ERROR TAXONOMY
    # ==============================================================================
    print("--- 3. Component E: Error Taxonomy Audit ---")

    total_errors = int(np.sum(~is_correct))
    print(f"  Total classification errors in development OOF: {total_errors} / {total_samples} ({total_errors/total_samples*100:.2f}%)")

    # 10 clinical error pathways
    # 0 = NORMAL, 1 = BENIGN, 2 = OSTEOSARCOMA, 3 = EWING, 4 = CHONDROSARCOMA
    e1_norm_to_ben = int(np.sum((y_true == 0) & (y_pred == 1)))
    e2_norm_to_mal = int(np.sum((y_true == 0) & np.isin(y_pred, [2, 3, 4])))
    e3_ben_to_norm = int(np.sum((y_true == 1) & (y_pred == 0)))
    e4_ben_to_mal = int(np.sum((y_true == 1) & np.isin(y_pred, [2, 3, 4])))
    e5_osteo_to_ben = int(np.sum((y_true == 2) & (y_pred == 1)))
    e6_ewing_to_ben = int(np.sum((y_true == 3) & (y_pred == 1)))
    e7_ewing_to_chondro = int(np.sum((y_true == 3) & (y_pred == 4)))
    e8_chondro_to_ben = int(np.sum((y_true == 4) & (y_pred == 1)))
    e9_chondro_to_ewing = int(np.sum((y_true == 4) & (y_pred == 3)))

    # Other malignant subtype confusions
    # e.g. Osteosarcoma -> Normal/Ewing/Chondro, Ewing -> Normal/Osteosarcoma, Chondro -> Normal/Osteosarcoma
    e10_other_mal = int(
        np.sum((y_true == 2) & np.isin(y_pred, [0, 3, 4])) +
        np.sum((y_true == 3) & np.isin(y_pred, [0, 2])) +
        np.sum((y_true == 4) & np.isin(y_pred, [0, 2]))
    )

    support_dict = {
        "NORMAL": int(np.sum(y_true == 0)),
        "BENIGN": int(np.sum(y_true == 1)),
        "OSTEOSARCOMA": int(np.sum(y_true == 2)),
        "EWING": int(np.sum(y_true == 3)),
        "CHONDROSARCOMA": int(np.sum(y_true == 4)),
        "MALIGNANT_TOTAL": int(np.sum(np.isin(y_true, [2, 3, 4])))
    }

    error_taxonomy_rows = [
        {"Error_Pathway": "1. NORMAL -> BENIGN", "Count": e1_norm_to_ben, "Source_Class": "NORMAL", "Source_Class_Support": support_dict["NORMAL"], "Pct_of_Source_Class": e1_norm_to_ben / support_dict["NORMAL"] * 100, "Pct_of_All_Errors": e1_norm_to_ben / total_errors * 100},
        {"Error_Pathway": "2. NORMAL -> Malignant Subtype", "Count": e2_norm_to_mal, "Source_Class": "NORMAL", "Source_Class_Support": support_dict["NORMAL"], "Pct_of_Source_Class": e2_norm_to_mal / support_dict["NORMAL"] * 100, "Pct_of_All_Errors": e2_norm_to_mal / total_errors * 100},
        {"Error_Pathway": "3. BENIGN -> NORMAL", "Count": e3_ben_to_norm, "Source_Class": "BENIGN", "Source_Class_Support": support_dict["BENIGN"], "Pct_of_Source_Class": e3_ben_to_norm / support_dict["BENIGN"] * 100, "Pct_of_All_Errors": e3_ben_to_norm / total_errors * 100},
        {"Error_Pathway": "4. BENIGN -> Malignant Subtype", "Count": e4_ben_to_mal, "Source_Class": "BENIGN", "Source_Class_Support": support_dict["BENIGN"], "Pct_of_Source_Class": e4_ben_to_mal / support_dict["BENIGN"] * 100, "Pct_of_All_Errors": e4_ben_to_mal / total_errors * 100},
        {"Error_Pathway": "5. OSTEOSARCOMA -> BENIGN", "Count": e5_osteo_to_ben, "Source_Class": "OSTEOSARCOMA", "Source_Class_Support": support_dict["OSTEOSARCOMA"], "Pct_of_Source_Class": e5_osteo_to_ben / support_dict["OSTEOSARCOMA"] * 100, "Pct_of_All_Errors": e5_osteo_to_ben / total_errors * 100},
        {"Error_Pathway": "6. EWING -> BENIGN", "Count": e6_ewing_to_ben, "Source_Class": "EWING", "Source_Class_Support": support_dict["EWING"], "Pct_of_Source_Class": e6_ewing_to_ben / support_dict["EWING"] * 100, "Pct_of_All_Errors": e6_ewing_to_ben / total_errors * 100},
        {"Error_Pathway": "7. EWING -> CHONDROSARCOMA", "Count": e7_ewing_to_chondro, "Source_Class": "EWING", "Source_Class_Support": support_dict["EWING"], "Pct_of_Source_Class": e7_ewing_to_chondro / support_dict["EWING"] * 100, "Pct_of_All_Errors": e7_ewing_to_chondro / total_errors * 100},
        {"Error_Pathway": "8. CHONDROSARCOMA -> BENIGN", "Count": e8_chondro_to_ben, "Source_Class": "CHONDROSARCOMA", "Source_Class_Support": support_dict["CHONDROSARCOMA"], "Pct_of_Source_Class": e8_chondro_to_ben / support_dict["CHONDROSARCOMA"] * 100, "Pct_of_All_Errors": e8_chondro_to_ben / total_errors * 100},
        {"Error_Pathway": "9. CHONDROSARCOMA -> EWING", "Count": e9_chondro_to_ewing, "Source_Class": "CHONDROSARCOMA", "Source_Class_Support": support_dict["CHONDROSARCOMA"], "Pct_of_Source_Class": e9_chondro_to_ewing / support_dict["CHONDROSARCOMA"] * 100, "Pct_of_All_Errors": e9_chondro_to_ewing / total_errors * 100},
        {"Error_Pathway": "10. Other Malignant Subtype Confusions", "Count": e10_other_mal, "Source_Class": "ALL_MALIGNANT", "Source_Class_Support": support_dict["MALIGNANT_TOTAL"], "Pct_of_Source_Class": e10_other_mal / support_dict["MALIGNANT_TOTAL"] * 100, "Pct_of_All_Errors": e10_other_mal / total_errors * 100}
    ]

    df_err = pd.DataFrame(error_taxonomy_rows)
    err_csv_p = os.path.join(reports_dir, "error_taxonomy.csv")
    df_err.to_csv(err_csv_p, index=False)
    print(f"  Saved error taxonomy: {err_csv_p}\n")

    # ==============================================================================
    # 4. COMPONENT F: RARE-CLASS AUDIT (EWING & CHONDROSARCOMA)
    # ==============================================================================
    print("--- 4. Component F: Rare-Class Audit ---")

    # Load per-fold metrics from Phase 31 seed ensemble
    fold_metrics_p = os.path.join(project_root, "outputs", "phase31", "reports", "seed_ensemble_results.json")
    with open(fold_metrics_p, "r", encoding="utf-8") as f:
        seed_res = json.load(f)

    ens_fold_m = seed_res["ensemble_fold_metrics"]
    ewing_fold_recalls = [ens_fold_m[str(f)]["rare_class_audit"]["ewing"]["recall"] for f in FOLDS]
    chondro_fold_recalls = [ens_fold_m[str(f)]["rare_class_audit"]["chondrosarcoma"]["recall"] for f in FOLDS]

    from sklearn.metrics import confusion_matrix
    cm_pooled = confusion_matrix(y_true, y_pred, labels=[0, 1, 2, 3, 4]).tolist()

    # Ewing pooled metrics
    ewing_tp = cm_pooled[3][3]
    ewing_fn = support_dict["EWING"] - ewing_tp
    ewing_fp = sum(cm_pooled[r][3] for r in range(5) if r != 3)
    ewing_prec = ewing_tp / (ewing_tp + ewing_fp) if (ewing_tp + ewing_fp) > 0 else 0.0
    ewing_rec = ewing_tp / support_dict["EWING"]
    ewing_f1 = 2 * ewing_prec * ewing_rec / (ewing_prec + ewing_rec) if (ewing_prec + ewing_rec) > 0 else 0.0

    # Chondrosarcoma pooled metrics
    chondro_tp = cm_pooled[4][4]
    chondro_fn = support_dict["CHONDROSARCOMA"] - chondro_tp
    chondro_fp = sum(cm_pooled[r][4] for r in range(5) if r != 4)
    chondro_prec = chondro_tp / (chondro_tp + chondro_fp) if (chondro_tp + chondro_fp) > 0 else 0.0
    chondro_rec = chondro_tp / support_dict["CHONDROSARCOMA"]
    chondro_f1 = 2 * chondro_prec * chondro_rec / (chondro_prec + chondro_rec) if (chondro_prec + chondro_rec) > 0 else 0.0

    rare_class_rows = [
        {
            "Class": "EWING",
            "Support": support_dict["EWING"],
            "True_Positives": ewing_tp,
            "False_Negatives": ewing_fn,
            "False_Positives": ewing_fp,
            "Precision": ewing_prec,
            "Recall": ewing_rec,
            "F1_Score": ewing_f1,
            "Confusion_to_Normal": cm_pooled[3][0],
            "Confusion_to_Benign": cm_pooled[3][1],
            "Confusion_to_Osteosarcoma": cm_pooled[3][2],
            "Confusion_to_Chondrosarcoma": cm_pooled[3][4],
            "Fold_Recall_Mean": float(np.mean(ewing_fold_recalls)),
            "Fold_Recall_Std": float(np.std(ewing_fold_recalls)),
            "Fold_Recall_Min": float(np.min(ewing_fold_recalls)),
            "Fold_Recall_Max": float(np.max(ewing_fold_recalls))
        },
        {
            "Class": "CHONDROSARCOMA",
            "Support": support_dict["CHONDROSARCOMA"],
            "True_Positives": chondro_tp,
            "False_Negatives": chondro_fn,
            "False_Positives": chondro_fp,
            "Precision": chondro_prec,
            "Recall": chondro_rec,
            "F1_Score": chondro_f1,
            "Confusion_to_Normal": cm_pooled[4][0],
            "Confusion_to_Benign": cm_pooled[4][1],
            "Confusion_to_Osteosarcoma": cm_pooled[4][2],
            "Confusion_to_Ewing": cm_pooled[4][3],
            "Fold_Recall_Mean": float(np.mean(chondro_fold_recalls)),
            "Fold_Recall_Std": float(np.std(chondro_fold_recalls)),
            "Fold_Recall_Min": float(np.min(chondro_fold_recalls)),
            "Fold_Recall_Max": float(np.max(chondro_fold_recalls))
        }
    ]

    df_rare = pd.DataFrame(rare_class_rows)
    rare_csv_p = os.path.join(reports_dir, "rare_class_audit.csv")
    df_rare.to_csv(rare_csv_p, index=False)
    print(f"  Saved rare-class audit: {rare_csv_p}\n")

    # ==============================================================================
    # 5. COMPILE PREDICTION INTEGRITY REPORT JSON
    # ==============================================================================
    pred_report = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "task": "Phase 32 Component D, E, F, H: Prediction Safety & Integrity",
        "dataset": "Development OOF (N=3,423 across 3,408 patient groups)",
        "probability_integrity": {
            "total_samples_audited": total_samples,
            "passed_samples": total_samples - total_prob_failures,
            "failed_samples": total_prob_failures,
            "status": "100% PASS",
            "max_sum_diff": max_sum_diff,
            "max_mean_diff": max_mean_diff
        },
        "prediction_confidence": {
            "max_confidence_stats": conf_stats,
            "shannon_entropy_stats": entropy_stats,
            "class_confidence_details": class_conf_details
        },
        "error_taxonomy_summary": {
            "total_errors": total_errors,
            "error_rate": float(total_errors / total_samples),
            "top_error_pathways": error_taxonomy_rows
        },
        "rare_class_audit_summary": rare_class_rows
    }

    pred_report_p = os.path.join(audit_dir, "prediction_integrity_report.json")
    with open(pred_report_p, "w", encoding="utf-8") as f:
        json.dump(pred_report, f, indent=2)
    print(f"Saved prediction integrity report: {pred_report_p}")


if __name__ == "__main__":
    main()
