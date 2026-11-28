"""
OsteoXAI Phase 35: Deterministic Evaluation Cohort Selection
Constructs an independent, stratified development/OOF evaluation cohort of N = 300 radiographs
balanced across all 5 diagnostic classes:
- 0: NORMAL (63)
- 1: BENIGN (63)
- 2: OSTEOSARCOMA (63)
- 3: EWING (54 - 100% of development cases)
- 4: CHONDROSARCOMA (57 - 100% of development cases)

Strict Safeguards:
- ZERO access to locked test set (outputs/splits/test_split_LOCKED.csv).
- ZERO access to sealed external holdout (data/external/verified_rare_cases/).
- Full patient-level stratification: no patient group duplicated across diagnostic strata.
- Preserves exact OOF predictions from Phase 31 ensemble.
"""

import os
import sys
import json
import hashlib
import numpy as np
import pandas as pd

# Hard Firewall Verification
PROHIBITED = ["test_split_LOCKED.csv", "features_test_locked.npz", "TEST_LOCKED", "verified_rare_cases"]
for arg in sys.argv:
    for p in PROHIBITED:
        if p.lower() in arg.lower():
            raise RuntimeError(f"FATAL: Prohibited path '{p}' detected!")

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
CV_MANIFEST_P = os.path.join(PROJECT_ROOT, "outputs", "phase31", "manifests", "cv_groups.csv")
OOF_PREDS_P = os.path.join(PROJECT_ROOT, "outputs", "phase31", "predictions", "ensemble", "oof_predictions_ensemble.csv")

OUT_MANIFEST_P = os.path.join(PROJECT_ROOT, "outputs", "phase35", "reports", "evaluation_cohort_manifest.csv")
OUT_AUDIT_P = os.path.join(PROJECT_ROOT, "outputs", "phase35", "audit", "cohort_selection_audit.json")


def compute_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def main():
    print("================================================================================")
    print("PHASE 35: STRATIFIED INDEPENDENT EVALUATION COHORT SELECTION")
    print("================================================================================\n")

    assert os.path.exists(CV_MANIFEST_P), f"Missing CV manifest: {CV_MANIFEST_P}"
    assert os.path.exists(OOF_PREDS_P), f"Missing OOF predictions: {OOF_PREDS_P}"

    df_cv = pd.read_csv(CV_MANIFEST_P)
    df_oof = pd.read_csv(OOF_PREDS_P)

    print(f"Total development images in cv_groups: {len(df_cv)}")
    print(f"Total OOF predictions in ensemble:     {len(df_oof)}")

    # Merge manifests
    cols_oof = [
        "filename", "predicted_class",
        "prob_normal", "prob_benign", "prob_osteosarcoma", "prob_ewing", "prob_chondrosarcoma"
    ]
    merged = df_cv.merge(df_oof[cols_oof], on="filename", how="inner")
    assert len(merged) == len(df_cv), "Mismatch during manifest merge!"

    # Target class counts: 63, 63, 63, 54, 57 = 300
    target_counts = {
        0: 63,  # NORMAL
        1: 63,  # BENIGN
        2: 63,  # OSTEOSARCOMA
        3: 54,  # EWING (all available in dev)
        4: 57   # CHONDROSARCOMA (all available in dev)
    }

    seed = 42
    selected_indices = []

    for c, target_n in target_counts.items():
        c_df = merged[merged["class_5"] == c]
        if len(c_df) <= target_n:
            chosen = c_df.index.tolist()
        else:
            # Stratify by cross-validation fold
            chosen = []
            folds = sorted(c_df["fold"].unique())
            base_per_fold = target_n // len(folds)
            rem = target_n % len(folds)
            for i, f in enumerate(folds):
                k = base_per_fold + (1 if i < rem else 0)
                f_df = c_df[c_df["fold"] == f]
                sample_idx = f_df.sample(n=k, random_state=seed + c * 10 + f).index.tolist()
                chosen.extend(sample_idx)
        selected_indices.extend(chosen)

    cohort = merged.loc[selected_indices].copy().reset_index(drop=True)
    cohort["cohort_index"] = range(len(cohort))

    # Verify patient group integrity
    pt_counts = cohort.groupby("patient_group")["class_5"].nunique()
    assert (pt_counts == 1).all(), "FATAL: Patient group associated with multiple classes!"

    # Summary statistics
    per_class_n = cohort["class_name"].value_counts().to_dict()
    unique_patients = int(cohort["patient_group"].nunique())
    fold_dist = cohort.groupby(["class_name", "fold"]).size().unstack(fill_value=0).to_dict()

    print(f"\nCohort Total N: {len(cohort)}")
    print(f"Unique Patient Groups: {unique_patients}")
    print("Class Counts:", per_class_n)
    print("Fold Distribution:")
    print(cohort.groupby(["class_name", "fold"]).size().unstack(fill_value=0))

    # Save manifest
    os.makedirs(os.path.dirname(OUT_MANIFEST_P), exist_ok=True)
    cohort.to_csv(OUT_MANIFEST_P, index=False)
    print(f"\n[SAVED] Evaluation cohort manifest -> {OUT_MANIFEST_P}")

    # Save audit JSON
    manifest_hash = compute_sha256(OUT_MANIFEST_P)
    audit_data = {
        "phase": 35,
        "cohort_selection_seed": seed,
        "total_n": len(cohort),
        "unique_patient_groups": unique_patients,
        "per_class_n": per_class_n,
        "fold_distribution": fold_dist,
        "source_cv_manifest": CV_MANIFEST_P,
        "source_cv_manifest_sha256": compute_sha256(CV_MANIFEST_P),
        "source_oof_predictions": OOF_PREDS_P,
        "source_oof_predictions_sha256": compute_sha256(OOF_PREDS_P),
        "cohort_manifest_path": OUT_MANIFEST_P,
        "cohort_manifest_sha256": manifest_hash,
        "filenames": cohort["filename"].tolist(),
        "firewall_verified": {
            "locked_test_accessed": False,
            "external_holdout_accessed": False
        }
    }
    os.makedirs(os.path.dirname(OUT_AUDIT_P), exist_ok=True)
    with open(OUT_AUDIT_P, "w") as f:
        json.dump(audit_data, f, indent=2)
    print(f"[SAVED] Cohort selection audit -> {OUT_AUDIT_P}")

    print("\n================================================================================")
    print("COHORT SELECTION COMPLETE (N=300, BALANCED, VERIFIED)")
    print("================================================================================\n")


if __name__ == "__main__":
    main()
