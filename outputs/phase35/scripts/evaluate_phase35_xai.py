"""
OsteoXAI Phase 35: Independent Large-Scale XAI Evaluation Engine
Evaluates the corrected 5-class Grad-CAM implementation (backend/investigational_5class/xai_gradcam.py)
across an independent, stratified development/OOF cohort of N = 300 radiographs.

Key Evaluation Pillars:
1. Multi-Seed Explanations (Seeds 42, 1337, 2026, 2027, 2028)
2. CAM Validity & Sanity Metrics (finite check, zero-variance rate, entropy, energy concentration)
3. Inter-Seed Explanation Agreement (Pearson r, Cosine Sim, MSE, Top-20% IoU with flat-map NaN handling)
4. Ensemble Consistency (Seed 42 vs 5-seed spatial mean and std)
5. Class-Target Disambiguation at Scale (all 10 pairwise comparisons for all 5 classes)
6. Perturbation Robustness (Noise, Contrast, Brightness, Translation, Horizontal Flip)
7. Prediction Confidence vs Explanation Stability
8. Error-Stratified Analysis (Correct High/Low Conf vs Incorrect High/Low Conf)
9. Ewing-Specific Forensic Audit
10. Patient-Group Level Bootstrap 95% Confidence Intervals

Hard Firewall Constraints:
- Zero access to locked test set (outputs/splits/test_split_LOCKED.csv).
- Zero access to sealed external holdout (data/external/verified_rare_cases/).
- Production backend and 3-class checkpoints remain strictly immutable.
- No model retraining, fine-tuning, or hyperparameter selection.
"""

import os
import sys
import json
import time
import hashlib
import argparse
import numpy as np
import pandas as pd
from PIL import Image, ImageEnhance
from scipy import stats
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models

# Firewall Check
PROHIBITED = ["test_split_LOCKED.csv", "features_test_locked.npz", "TEST_LOCKED", "verified_rare_cases"]
for arg in sys.argv:
    for p in PROHIBITED:
        if p.lower() in arg.lower():
            raise RuntimeError(f"FATAL: Prohibited locked test path '{p}' detected!")

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
sys.path.insert(0, os.path.join(PROJECT_ROOT, "outputs", "phase31", "scripts"))
sys.path.insert(0, PROJECT_ROOT)

from class_taxonomy import CLASS5_LABELS, NUM_CLASSES, IDX_TO_CLASS5
from dataset_5class import get_default_transform
from ablation_harness import BoneTumorHead5Class
from backend.investigational_5class.xai_gradcam import CorrectedGradCAM, EnsembleGradCAM

COHORT_MANIFEST_P = os.path.join(PROJECT_ROOT, "outputs", "phase35", "reports", "evaluation_cohort_manifest.csv")
CKPT_DIR = os.path.join(PROJECT_ROOT, "outputs", "phase31", "checkpoints", "ensemble")

OUT_EVAL_CSV = os.path.join(PROJECT_ROOT, "outputs", "phase35", "reports", "xai_cohort_evaluation_results.csv")
OUT_DISAMBIG_CSV = os.path.join(PROJECT_ROOT, "outputs", "phase35", "reports", "xai_target_disambiguation_pairs.csv")
OUT_PERTURB_CSV = os.path.join(PROJECT_ROOT, "outputs", "phase35", "reports", "xai_perturbation_results.csv")
OUT_METRICS_JSON = os.path.join(PROJECT_ROOT, "outputs", "phase35", "audit", "xai_cohort_metrics.json")

SEEDS = [42, 1337, 2026, 2027, 2028]


class EfficientNet5ClassModel(nn.Module):
    def __init__(self, base_features: nn.Module, base_avgpool: nn.Module, head_state_dict: dict):
        super().__init__()
        self.features = base_features
        self.avgpool = base_avgpool
        self.head = BoneTumorHead5Class(in_features=1280, num_classes=5, dropout_p=0.0)
        self.head.load_state_dict(head_state_dict)

    def forward(self, x):
        feat = self.features(x)
        pooled = torch.flatten(self.avgpool(feat), 1)
        return self.head(pooled)


def compute_cam_metrics(cam: np.ndarray) -> dict:
    """Computes CAM validity and spatial distribution metrics."""
    flat = cam.flatten().astype(np.float64)
    n_pixels = len(flat)
    c_min = float(np.min(flat))
    c_max = float(np.max(flat))
    c_mean = float(np.mean(flat))
    c_std = float(np.std(flat))
    is_zero_var = bool(c_std < 1e-7 or (c_max - c_min) < 1e-7)
    is_finite = bool(np.all(np.isfinite(flat)))

    # Spatial Entropy (normalized to [0, 1])
    cam_sum = float(np.sum(flat))
    if cam_sum > 1e-7:
        p = flat / cam_sum
        p_pos = p[p > 1e-12]
        entropy_raw = -float(np.sum(p_pos * np.log(p_pos)))
        max_entropy = float(np.log(n_pixels))
        spatial_entropy = float(entropy_raw / max_entropy)
    else:
        spatial_entropy = np.nan

    # Energy Concentration: fraction of L2 energy in top 20% brightest pixels
    if not is_zero_var and cam_sum > 1e-7:
        energy_total = float(np.sum(flat ** 2))
        top20_count = max(1, int(0.20 * n_pixels))
        top20_energy = float(np.sum(np.sort(flat ** 2)[-top20_count:]))
        energy_concentration = float(top20_energy / (energy_total + 1e-12))
        
        # Activation mass in top 10% and top 20%
        top10_count = max(1, int(0.10 * n_pixels))
        sorted_flat = np.sort(flat)
        top10_mass = float(np.sum(sorted_flat[-top10_count:]) / (cam_sum + 1e-12))
        top20_mass = float(np.sum(sorted_flat[-top20_count:]) / (cam_sum + 1e-12))
    else:
        energy_concentration = np.nan
        top10_mass = np.nan
        top20_mass = np.nan

    # Center of Mass (normalized [0, 1] relative to spatial dimensions)
    h, w = cam.shape
    if cam_sum > 1e-7:
        y_coords, x_coords = np.mgrid[0:h, 0:w]
        cy = float(np.sum(y_coords * cam) / (cam_sum * h))
        cx = float(np.sum(x_coords * cam) / (cam_sum * w))
    else:
        cy = 0.5
        cx = 0.5

    return {
        "cam_min": c_min,
        "cam_max": c_max,
        "cam_mean": c_mean,
        "cam_std": c_std,
        "is_zero_variance": is_zero_var,
        "is_finite": is_finite,
        "spatial_entropy": spatial_entropy,
        "energy_concentration": energy_concentration,
        "top10_activation_mass": top10_mass,
        "top20_activation_mass": top20_mass,
        "center_of_mass_y": cy,
        "center_of_mass_x": cx
    }


def compare_cams(cam1: np.ndarray, cam2: np.ndarray) -> dict:
    """
    Compares two CAMs.
    CRITICAL: Strictly handles flat/constant maps. If either is flat, IoU is NaN, NOT 1.0.
    """
    f1 = cam1.flatten().astype(np.float64)
    f2 = cam2.flatten().astype(np.float64)
    mse = float(np.mean((f1 - f2) ** 2))

    s1 = float(np.std(f1))
    s2 = float(np.std(f2))

    if s1 < 1e-7 or s2 < 1e-7:
        pearson_r = 0.0
        cosine_sim = 0.0
        iou_top20 = np.nan  # Explicitly guard against flat-map artifact
    else:
        pearson_r = float(np.corrcoef(f1, f2)[0, 1])
        norm1 = np.linalg.norm(f1)
        norm2 = np.linalg.norm(f2)
        if norm1 > 1e-7 and norm2 > 1e-7:
            cosine_sim = float(np.dot(f1, f2) / (norm1 * norm2))
        else:
            cosine_sim = 0.0

        # Top-20% spatial IoU
        th1 = np.percentile(f1, 80)
        th2 = np.percentile(f2, 80)
        m1 = f1 >= th1
        m2 = f2 >= th2
        inter = np.logical_and(m1, m2).sum()
        union = np.logical_or(m1, m2).sum()
        iou_top20 = float(inter / (union + 1e-12))

    return {
        "pearson_r": pearson_r,
        "cosine_sim": cosine_sim,
        "mse": mse,
        "iou_top20": iou_top20
    }


def bootstrap_patient_ci(df: pd.DataFrame, metric_col: str, n_boot: int = 1000, seed: int = 42) -> tuple[float, float]:
    """Computes 95% bootstrap CI by resampling patient groups with replacement."""
    pts = df["patient_group"].unique()
    n_pts = len(pts)
    if n_pts < 2:
        val = float(df[metric_col].dropna().mean())
        return val, val

    rng = np.random.RandomState(seed)
    boot_means = []

    # Map patient group to dataframe rows
    pt_to_rows = {pt: sub[metric_col].dropna().values for pt, sub in df.groupby("patient_group")}

    for _ in range(n_boot):
        sample_pts = rng.choice(pts, size=n_pts, replace=True)
        sampled_vals = np.concatenate([pt_to_rows[p] for p in sample_pts if len(pt_to_rows[p]) > 0])
        if len(sampled_vals) > 0:
            boot_means.append(float(np.mean(sampled_vals)))

    if len(boot_means) == 0:
        return np.nan, np.nan

    low = float(np.percentile(boot_means, 2.5))
    high = float(np.percentile(boot_means, 97.5))
    return low, high


def main():
    parser = argparse.ArgumentParser(description="Phase 35 Independent XAI Evaluation")
    parser.add_argument("--test_run", action="store_true", help="Run quick 5-case test suite")
    args = parser.parse_args()

    print("================================================================================")
    print("PHASE 35: INDEPENDENT LARGE-SCALE XAI EVALUATION ENGINE")
    print(f"Mode: {'QUICK TEST (5 Cases)' if args.test_run else 'FULL COHORT EVALUATION (N=300)'}")
    print("================================================================================\n")

    assert os.path.exists(COHORT_MANIFEST_P), f"Missing cohort manifest: {COHORT_MANIFEST_P}"
    df_cohort = pd.read_csv(COHORT_MANIFEST_P)

    if args.test_run:
        # Sample 1 case per class
        df_cohort = df_cohort.groupby("class_5", as_index=False).first()
        print(f"Running test on {len(df_cohort)} cases (1 per class).")

    total_cases = len(df_cohort)
    print(f"Loaded evaluation cohort: {total_cases} radiographs across {df_cohort['patient_group'].nunique()} patient groups.")

    transform = get_default_transform(224, is_train=False)

    # 1. Instantiate base EfficientNet-B0 backbone once
    print("Initializing base EfficientNet-B0 backbone...")
    base_model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT).eval()
    base_features = base_model.features
    base_avgpool = base_model.avgpool

    # Pre-load head checkpoints grouped by fold to minimize disk I/O
    unique_folds = sorted(df_cohort["fold"].unique())
    print(f"Unique folds in cohort: {unique_folds}")

    cohort_eval_records = []
    disambig_records = []
    perturb_records = []

    start_time = time.time()

    for fold_idx in unique_folds:
        fold_cases = df_cohort[df_cohort["fold"] == fold_idx]
        print(f"\n--- Processing Fold {fold_idx} ({len(fold_cases)} radiographs) ---")

        # Load 5 seed models for this fold
        seed_models = {}
        for s in SEEDS:
            ckpt_p = os.path.join(CKPT_DIR, f"cnn_seed{s}_fold{fold_idx}.pth")
            assert os.path.exists(ckpt_p), f"Missing checkpoint: {ckpt_p}"
            loaded = torch.load(ckpt_p, map_location="cpu")
            m = EfficientNet5ClassModel(base_features, base_avgpool, loaded["state_dict"]).eval()
            seed_models[s] = m

        canonical_model = seed_models[42]
        canonical_explainer = CorrectedGradCAM(canonical_model, canonical_model.features[8])
        ensemble_explainer = EnsembleGradCAM(seed_models)

        for case_i, (_, row) in enumerate(fold_cases.iterrows(), start=1):
            cohort_idx = row["cohort_index"]
            fname = row["filename"]
            img_p = os.path.join(PROJECT_ROOT, row["image_path"])
            c_true = int(row["class_5"])
            c_true_name = row["class_name"]
            c_pred = int(row["predicted_class"])
            c_pred_name = CLASS5_LABELS[c_pred]
            pt_group = row["patient_group"]
            is_correct = bool(c_true == c_pred)

            p_norm = float(row["prob_normal"])
            p_ben = float(row["prob_benign"])
            p_ost = float(row["prob_osteosarcoma"])
            p_ew = float(row["prob_ewing"])
            p_ch = float(row["prob_chondrosarcoma"])
            probs_vec = np.array([p_norm, p_ben, p_ost, p_ew, p_ch], dtype=np.float64)
            max_prob = float(np.max(probs_vec))
            entropy_pred = float(-np.sum(probs_vec * np.log(probs_vec + 1e-12)))

            # Stratum classification
            if is_correct:
                conf_stratum = "CORRECT_HIGH_CONF" if max_prob >= 0.70 else "CORRECT_LOW_CONF"
            else:
                conf_stratum = "INCORRECT_HIGH_CONF" if max_prob >= 0.70 else "INCORRECT_LOW_CONF"

            # Load image
            raw_img = Image.open(img_p).convert("RGB")
            input_tensor = transform(raw_img).unsqueeze(0)

            # ==================================================================
            # A. MULTI-SEED ENSEMBLE EXPLANATIONS (Target = Predicted Class)
            # ==================================================================
            res_ens = ensemble_explainer.generate_ensemble(input_tensor, target_class=c_pred, orig_size=(224, 224))
            cam_mean = res_ens["cam_mean"]
            cam_std = res_ens["cam_std"]
            seed_cams = {s: res_ens[f"cam_seed_{s}"] for s in SEEDS}

            # Individual Seed Diagnostics
            seed_diagnostics = {}
            for s in SEEDS:
                diag = compute_cam_metrics(seed_cams[s])
                seed_diagnostics[s] = diag

            # Ensemble Mean & Std Diagnostics
            mean_cam_diag = compute_cam_metrics(cam_mean)
            spatial_std_mean = float(np.mean(cam_std))
            spatial_std_max = float(np.max(cam_std))

            # Inter-seed pairwise comparisons (10 pairs)
            pair_rs = []
            pair_cosines = []
            pair_mses = []
            pair_ious = []

            for i in range(len(SEEDS)):
                for j in range(i + 1, len(SEEDS)):
                    s_i, s_j = SEEDS[i], SEEDS[j]
                    comp = compare_cams(seed_cams[s_i], seed_cams[s_j])
                    pair_rs.append(comp["pearson_r"])
                    pair_cosines.append(comp["cosine_sim"])
                    pair_mses.append(comp["mse"])
                    if not np.isnan(comp["iou_top20"]):
                        pair_ious.append(comp["iou_top20"])

            inter_seed_mean_r = float(np.mean(pair_rs))
            inter_seed_median_r = float(np.median(pair_rs))
            inter_seed_min_r = float(np.min(pair_rs))
            inter_seed_mean_cos = float(np.mean(pair_cosines))
            inter_seed_mean_mse = float(np.mean(pair_mses))
            inter_seed_mean_iou = float(np.mean(pair_ious)) if len(pair_ious) > 0 else np.nan

            # Seed 42 vs Ensemble Mean
            canon_vs_ens = compare_cams(seed_cams[42], cam_mean)

            # Record sample result
            rec = {
                "cohort_index": cohort_idx,
                "filename": fname,
                "patient_group": pt_group,
                "fold": fold_idx,
                "true_class": c_true,
                "true_class_name": c_true_name,
                "predicted_class": c_pred,
                "predicted_class_name": c_pred_name,
                "is_correct": is_correct,
                "confidence_stratum": conf_stratum,
                "prob_normal": p_norm,
                "prob_benign": p_ben,
                "prob_osteosarcoma": p_ost,
                "prob_ewing": p_ew,
                "prob_chondrosarcoma": p_ch,
                "max_confidence": max_prob,
                "prediction_entropy": entropy_pred,
                # Ensemble CAM metrics
                "cam_mean_is_zero_var": mean_cam_diag["is_zero_variance"],
                "cam_mean_entropy": mean_cam_diag["spatial_entropy"],
                "cam_mean_energy_concentration": mean_cam_diag["energy_concentration"],
                "cam_mean_top10_mass": mean_cam_diag["top10_activation_mass"],
                "cam_mean_top20_mass": mean_cam_diag["top20_activation_mass"],
                "cam_mean_com_y": mean_cam_diag["center_of_mass_y"],
                "cam_mean_com_x": mean_cam_diag["center_of_mass_x"],
                "spatial_std_mean": spatial_std_mean,
                "spatial_std_max": spatial_std_max,
                # Inter-Seed Agreement
                "inter_seed_mean_r": inter_seed_mean_r,
                "inter_seed_median_r": inter_seed_median_r,
                "inter_seed_min_r": inter_seed_min_r,
                "inter_seed_mean_cosine": inter_seed_mean_cos,
                "inter_seed_mean_mse": inter_seed_mean_mse,
                "inter_seed_mean_iou": inter_seed_mean_iou,
                # Seed 42 vs Ensemble Mean
                "seed42_vs_ens_r": canon_vs_ens["pearson_r"],
                "seed42_vs_ens_cosine": canon_vs_ens["cosine_sim"],
                "seed42_vs_ens_mse": canon_vs_ens["mse"],
                "seed42_vs_ens_iou": canon_vs_ens["iou_top20"],
                # Seed 42 specific
                "seed42_zero_var": seed_diagnostics[42]["is_zero_variance"]
            }

            for s in SEEDS:
                rec[f"seed_{s}_zero_var"] = seed_diagnostics[s]["is_zero_variance"]
                rec[f"seed_{s}_mean"] = seed_diagnostics[s]["cam_mean"]
                rec[f"seed_{s}_std"] = seed_diagnostics[s]["cam_std"]

            cohort_eval_records.append(rec)

            # ==================================================================
            # B. CLASS-TARGET DISAMBIGUATION AT SCALE (Canonical Seed 42)
            # ==================================================================
            # Generate CAMs for all 5 classes on the same image (reuse seed 42 CAM when target_c == c_pred)
            class_cams = {}
            for target_c in range(NUM_CLASSES):
                if target_c == c_pred:
                    class_cams[target_c] = seed_cams[42]
                else:
                    res_c = canonical_explainer.generate(input_tensor, target_class=target_c, orig_size=(224, 224))
                    class_cams[target_c] = res_c["heatmap"]

            for c_a in range(NUM_CLASSES):
                for c_b in range(c_a + 1, NUM_CLASSES):
                    pair_comp = compare_cams(class_cams[c_a], class_cams[c_b])
                    disambig_records.append({
                        "cohort_index": cohort_idx,
                        "filename": fname,
                        "patient_group": pt_group,
                        "true_class_name": c_true_name,
                        "pair_name": f"{CLASS5_LABELS[c_a]} vs {CLASS5_LABELS[c_b]}",
                        "class_a": c_a,
                        "class_a_name": CLASS5_LABELS[c_a],
                        "class_b": c_b,
                        "class_b_name": CLASS5_LABELS[c_b],
                        "pearson_r": pair_comp["pearson_r"],
                        "cosine_sim": pair_comp["cosine_sim"],
                        "mse": pair_comp["mse"]
                    })

            # ==================================================================
            # C. PERTURBATION ROBUSTNESS (Canonical Seed 42, Target = Predicted)
            # ==================================================================
            base_res = canonical_explainer.generate(input_tensor, target_class=c_pred, orig_size=(224, 224))
            cam_orig = base_res["heatmap"]
            prob_orig = float(base_res["probabilities"][c_pred])
            pred_orig = int(np.argmax(base_res["probabilities"]))

            perturbations = {}

            # 1. Gaussian Noise (sigma = 0.15)
            np.random.seed(42 + cohort_idx)
            noise = torch.randn_like(input_tensor) * 0.15
            t_noise = torch.clamp(input_tensor + noise, -3.0, 3.0)
            perturbations["Gaussian_Noise_0.15"] = t_noise

            # 2. Contrast (+20%)
            img_contrast = ImageEnhance.Contrast(raw_img).enhance(1.20)
            t_contrast = transform(img_contrast).unsqueeze(0)
            perturbations["Contrast_plus20%"] = t_contrast

            # 3. Brightness (+20%)
            img_bright = ImageEnhance.Brightness(raw_img).enhance(1.20)
            t_bright = transform(img_bright).unsqueeze(0)
            perturbations["Brightness_plus20%"] = t_bright

            # 4. Small Translation (4-pixel roll)
            t_trans = torch.roll(input_tensor, shifts=(4, 4), dims=(2, 3))
            perturbations["Translation_4px"] = t_trans

            # 5. Horizontal Flip (Bilateral symmetry)
            t_flip = torch.flip(input_tensor, dims=[3])
            perturbations["Horizontal_Flip_Symmetry"] = t_flip

            for pert_name, t_pert in perturbations.items():
                res_pert = canonical_explainer.generate(t_pert, target_class=c_pred, orig_size=(224, 224))
                cam_pert = res_pert["heatmap"]
                prob_pert = float(res_pert["probabilities"][c_pred])
                pred_pert = int(np.argmax(res_pert["probabilities"]))

                # For horizontal flip, un-flip the CAM for direct spatial comparison
                if pert_name == "Horizontal_Flip_Symmetry":
                    cam_pert = np.fliplr(cam_pert)

                pert_comp = compare_cams(cam_orig, cam_pert)
                perturb_records.append({
                    "cohort_index": cohort_idx,
                    "filename": fname,
                    "patient_group": pt_group,
                    "true_class_name": c_true_name,
                    "predicted_class_name": c_pred_name,
                    "perturbation": pert_name,
                    "prob_orig": prob_orig,
                    "prob_pert": prob_pert,
                    "prob_delta": float(prob_pert - prob_orig),
                    "pred_orig": pred_orig,
                    "pred_pert": pred_pert,
                    "prediction_flipped": bool(pred_orig != pred_pert),
                    "cam_pearson_r": pert_comp["pearson_r"],
                    "cam_cosine_sim": pert_comp["cosine_sim"],
                    "cam_mse": pert_comp["mse"],
                    "cam_iou_top20": pert_comp["iou_top20"]
                })

            if case_i % 10 == 0 or case_i == len(fold_cases):
                elapsed = time.time() - start_time
                total_done = len(cohort_eval_records)
                rate = total_done / max(1.0, elapsed)
                eta = (total_cases - total_done) / max(1e-5, rate)
                print(f"  Fold {fold_idx}: {case_i:2d}/{len(fold_cases):2d} | Overall: {total_done:3d}/{total_cases:3d} ({total_done/total_cases*100:5.1f}%) | Elapsed: {elapsed/60:4.1f}m | ETA: {eta/60:4.1f}m", flush=True)

    # ==============================================================================
    # D. SAVE RAW CSV OUTPUTS
    # ==============================================================================
    os.makedirs(os.path.dirname(OUT_EVAL_CSV), exist_ok=True)
    df_eval = pd.DataFrame(cohort_eval_records)
    df_eval.to_csv(OUT_EVAL_CSV, index=False)
    print(f"\n[SAVED] Cohort evaluation results -> {OUT_EVAL_CSV} ({len(df_eval)} rows)")

    df_disambig = pd.DataFrame(disambig_records)
    df_disambig.to_csv(OUT_DISAMBIG_CSV, index=False)
    print(f"[SAVED] Disambiguation results -> {OUT_DISAMBIG_CSV} ({len(df_disambig)} rows)")

    df_perturb = pd.DataFrame(perturb_records)
    df_perturb.to_csv(OUT_PERTURB_CSV, index=False)
    print(f"[SAVED] Perturbation results -> {OUT_PERTURB_CSV} ({len(df_perturb)} rows)")

    # ==============================================================================
    # E. STATISTICAL AGGREGATION & BOOTSTRAP CONFIDENCE INTERVALS
    # ==============================================================================
    print("\n--- Computing Cohort & Per-Class Summary Statistics ---")

    audit_summary = {
        "phase": 35,
        "cohort_size": len(df_eval),
        "unique_patient_groups": int(df_eval["patient_group"].nunique()),
        "overall": {},
        "by_class": {},
        "by_error_stratum": {},
        "by_perturbation": {},
        "target_disambiguation": {},
        "ewing_forensic_profile": {}
    }

    # Overall Metrics
    def calc_stats_with_ci(df, col):
        vals = df[col].dropna()
        if len(vals) == 0:
            return {"mean": np.nan, "std": np.nan, "median": np.nan, "p25": np.nan, "p75": np.nan, "ci95_low": np.nan, "ci95_high": np.nan}
        ci_l, ci_h = bootstrap_patient_ci(df, col)
        return {
            "mean": float(np.mean(vals)),
            "std": float(np.std(vals)),
            "median": float(np.median(vals)),
            "p25": float(np.percentile(vals, 25)),
            "p75": float(np.percentile(vals, 75)),
            "ci95_low": ci_l,
            "ci95_high": ci_h
        }

    audit_summary["overall"]["inter_seed_mean_r"] = calc_stats_with_ci(df_eval, "inter_seed_mean_r")
    audit_summary["overall"]["inter_seed_median_r"] = calc_stats_with_ci(df_eval, "inter_seed_median_r")
    audit_summary["overall"]["inter_seed_mean_iou"] = calc_stats_with_ci(df_eval, "inter_seed_mean_iou")
    audit_summary["overall"]["seed42_vs_ens_r"] = calc_stats_with_ci(df_eval, "seed42_vs_ens_r")
    audit_summary["overall"]["spatial_std_mean"] = calc_stats_with_ci(df_eval, "spatial_std_mean")
    audit_summary["overall"]["cam_zero_variance_rate"] = float(df_eval["cam_mean_is_zero_var"].mean())

    # Per-Class Metrics
    for c_name in CLASS5_LABELS:
        sub = df_eval[df_eval["true_class_name"] == c_name]
        audit_summary["by_class"][c_name] = {
            "n_samples": len(sub),
            "n_patients": int(sub["patient_group"].nunique()),
            "zero_variance_rate": float(sub["cam_mean_is_zero_var"].mean()),
            "seed42_zero_variance_rate": float(sub["seed42_zero_var"].mean()),
            "inter_seed_mean_r": calc_stats_with_ci(sub, "inter_seed_mean_r"),
            "inter_seed_mean_iou": calc_stats_with_ci(sub, "inter_seed_mean_iou"),
            "seed42_vs_ens_r": calc_stats_with_ci(sub, "seed42_vs_ens_r"),
            "spatial_std_mean": calc_stats_with_ci(sub, "spatial_std_mean"),
            "spatial_entropy": calc_stats_with_ci(sub, "cam_mean_entropy"),
            "energy_concentration": calc_stats_with_ci(sub, "cam_mean_energy_concentration")
        }

    # Error Strata Metrics
    for stratum in ["CORRECT_HIGH_CONF", "CORRECT_LOW_CONF", "INCORRECT_HIGH_CONF", "INCORRECT_LOW_CONF"]:
        sub = df_eval[df_eval["confidence_stratum"] == stratum]
        audit_summary["by_error_stratum"][stratum] = {
            "n_samples": len(sub),
            "zero_variance_rate": float(sub["cam_mean_is_zero_var"].mean()) if len(sub) > 0 else 0.0,
            "inter_seed_mean_r": calc_stats_with_ci(sub, "inter_seed_mean_r") if len(sub) > 0 else {},
            "mean_confidence": float(sub["max_confidence"].mean()) if len(sub) > 0 else 0.0,
            "mean_entropy": float(sub["prediction_entropy"].mean()) if len(sub) > 0 else 0.0
        }

    # Perturbation Summary
    for pert in df_perturb["perturbation"].unique():
        sub_p = df_perturb[df_perturb["perturbation"] == pert]
        audit_summary["by_perturbation"][pert] = {
            "prediction_flip_rate": float(sub_p["prediction_flipped"].mean()),
            "mean_prob_delta": float(sub_p["prob_delta"].mean()),
            "cam_pearson_r": calc_stats_with_ci(sub_p, "cam_pearson_r"),
            "cam_cosine_sim": calc_stats_with_ci(sub_p, "cam_cosine_sim"),
            "cam_mse": calc_stats_with_ci(sub_p, "cam_mse")
        }

    # Target Disambiguation Summary
    for pair in df_disambig["pair_name"].unique():
        sub_pair = df_disambig[df_disambig["pair_name"] == pair]
        audit_summary["target_disambiguation"][pair] = {
            "mean_r": float(sub_pair["pearson_r"].mean()),
            "std_r": float(sub_pair["pearson_r"].std()),
            "median_r": float(sub_pair["pearson_r"].median()),
            "p10_r": float(np.percentile(sub_pair["pearson_r"], 10)),
            "p90_r": float(np.percentile(sub_pair["pearson_r"], 90)),
            "pct_negative": float(np.mean(sub_pair["pearson_r"] < 0.0) * 100.0),
            "pct_positive": float(np.mean(sub_pair["pearson_r"] > 0.0) * 100.0)
        }

    # Dedicated Ewing Forensic Profile
    ewing_sub = df_eval[df_eval["true_class_name"] == "EWING"]
    audit_summary["ewing_forensic_profile"] = {
        "n_cases": len(ewing_sub),
        "n_patients": int(ewing_sub["patient_group"].nunique()),
        "cam_mean_zero_var_rate": float(ewing_sub["cam_mean_is_zero_var"].mean()),
        "seed42_zero_var_rate": float(ewing_sub["seed42_zero_var"].mean()),
        "all_seeds_zero_var_rate": float(np.mean([ewing_sub[f"seed_{s}_zero_var"].mean() for s in SEEDS])),
        "inter_seed_mean_r": float(ewing_sub["inter_seed_mean_r"].mean()),
        "inter_seed_median_r": float(ewing_sub["inter_seed_mean_r"].median()),
        "inter_seed_min_r": float(ewing_sub["inter_seed_mean_r"].min()),
        "inter_seed_max_r": float(ewing_sub["inter_seed_mean_r"].max()),
        "inter_seed_mean_iou_non_flat": float(ewing_sub["inter_seed_mean_iou"].dropna().mean()) if len(ewing_sub["inter_seed_mean_iou"].dropna()) > 0 else np.nan,
        "correct_cases": int(ewing_sub["is_correct"].sum()),
        "accuracy": float(ewing_sub["is_correct"].mean()),
        "inter_seed_r_correct": float(ewing_sub[ewing_sub["is_correct"]]["inter_seed_mean_r"].mean()) if ewing_sub["is_correct"].sum() > 0 else np.nan,
        "inter_seed_r_incorrect": float(ewing_sub[~ewing_sub["is_correct"]]["inter_seed_mean_r"].mean()) if (~ewing_sub["is_correct"]).sum() > 0 else np.nan
    }

    # Save JSON audit
    os.makedirs(os.path.dirname(OUT_METRICS_JSON), exist_ok=True)
    with open(OUT_METRICS_JSON, "w") as f:
        json.dump(audit_summary, f, indent=2)
    print(f"\n[SAVED] Comprehensive XAI audit JSON -> {OUT_METRICS_JSON}")

    total_time = time.time() - start_time
    print(f"\n================================================================================")
    print(f"EVALUATION COMPLETE IN {total_time:.1f}s ({total_time/60:.2f} min)")
    print("================================================================================\n")


if __name__ == "__main__":
    main()
