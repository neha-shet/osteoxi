"""
OsteoXAI Phase 39: Comprehensive LIME, SHAP & Grad-CAM Scientific Evaluation Engine
Evaluates explainability fidelity, faithfulness, and stability across a balanced
cohort of N = 50 development radiographs spanning all 5 diagnostic classes.

Scientific Benchmarks:
1. Prediction Consistency (delta P_pos, delta P_neg)
2. Deletion Test (Occlusion curves at 10%, 20%, 30%, 40%, 50%, Deletion AUC)
3. Insertion Test (Sufficiency curves at 10%, 20%, 30%, 40%, 50%, Insertion AUC)
4. Target-Class Sensitivity (Attribution cross-correlation across classes)
5. Model Randomization Sanity Test (Adebayo et al. rank correlation)
6. Input Perturbation Stability (Gaussian noise stability)

MANDATORY REGULATORY AND MEDICAL SAFETY NOTICE:
- Research and Investigational prototype only. NOT FOR CLINICAL USE.
- Zero access to locked test set or sealed external holdout.
"""

import os
import sys
import json
import time
import hashlib
from typing import Dict, Any, List, Tuple
import numpy as np
import pandas as pd
from PIL import Image
from scipy.stats import spearmanr, pearsonr
from scipy.ndimage import gaussian_filter
import torch

# Paths
MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(MODULE_DIR, "..", "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Safety check: Zero access to locked test
PROHIBITED = ["test_split_LOCKED.csv", "features_test_locked.npz", "TEST_LOCKED"]
for arg in sys.argv:
    for p in PROHIBITED:
        if p.lower() in arg.lower():
            raise RuntimeError(f"FATAL: Prohibited path detected: {p}")

from backend.investigational_5class.xai_model_wrapper import (
    Investigational5ClassModelWrapper,
    CLASS5_LABELS,
    IDX_TO_CLASS5
)
from backend.investigational_5class.xai_lime import Investigational5ClassLIME
from backend.investigational_5class.xai_shap import Investigational5ClassSHAP
from backend.investigational_5class.xai_gradcam import CorrectedGradCAM

COHORT_MANIFEST_P = os.path.join(PROJECT_ROOT, "outputs", "phase35", "reports", "evaluation_cohort_manifest.csv")
OUT_DIR = os.path.join(PROJECT_ROOT, "outputs", "phase39")
REPORTS_DIR = os.path.join(OUT_DIR, "reports")
FIGURES_DIR = os.path.join(OUT_DIR, "figures")
os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(FIGURES_DIR, exist_ok=True)


def compute_auc(curve: List[float], x_max: float = 0.5) -> float:
    """Computes normalized area under curve using trapezoidal rule."""
    n = len(curve)
    xs = np.linspace(0.0, x_max, n)
    area = np.trapezoid(curve, xs)
    return float(area / x_max)


def run_deletion_test(
    model_wrapper: Investigational5ClassModelWrapper,
    img_arr: np.ndarray,
    attribution_map: np.ndarray,
    target_class: int,
    baseline_img: np.ndarray,
    steps: List[float] = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]
) -> Tuple[List[float], float]:
    """
    Progressively deletes (masks to baseline) top positive attribution pixels.
    Returns: (probabilities_curve, deletion_auc)
    """
    flat_attr = attribution_map.flatten()
    sorted_order = np.argsort(flat_attr)[::-1]  # descending order of saliency
    total_pixels = len(flat_attr)

    curve = []
    for fraction in steps:
        if fraction == 0.0:
            p = float(model_wrapper.predict_proba(img_arr)[0, target_class])
        else:
            num_mask = int(fraction * total_pixels)
            mask_idx = sorted_order[:num_mask]
            
            # Create masked image
            masked = img_arr.copy().reshape(-1, 3)
            base_flat = baseline_img.reshape(-1, 3)
            masked[mask_idx] = base_flat[mask_idx]
            masked_img = masked.reshape(224, 224, 3)
            
            p = float(model_wrapper.predict_proba(masked_img)[0, target_class])
        curve.append(p)

    auc = compute_auc(curve, x_max=steps[-1])
    return curve, auc


def run_insertion_test(
    model_wrapper: Investigational5ClassModelWrapper,
    img_arr: np.ndarray,
    attribution_map: np.ndarray,
    target_class: int,
    baseline_img: np.ndarray,
    steps: List[float] = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]
) -> Tuple[List[float], float]:
    """
    Progressively unmasks top positive attribution pixels onto baseline image.
    Returns: (probabilities_curve, insertion_auc)
    """
    flat_attr = attribution_map.flatten()
    sorted_order = np.argsort(flat_attr)[::-1]  # descending order of saliency
    total_pixels = len(flat_attr)

    curve = []
    for fraction in steps:
        if fraction == 0.0:
            p = float(model_wrapper.predict_proba(baseline_img)[0, target_class])
        else:
            num_insert = int(fraction * total_pixels)
            insert_idx = sorted_order[:num_insert]
            
            # Start from baseline and insert original pixels
            inserted = baseline_img.copy().reshape(-1, 3)
            orig_flat = img_arr.reshape(-1, 3)
            inserted[insert_idx] = orig_flat[insert_idx]
            inserted_img = inserted.reshape(224, 224, 3)
            
            p = float(model_wrapper.predict_proba(inserted_img)[0, target_class])
        curve.append(p)

    auc = compute_auc(curve, x_max=steps[-1])
    return curve, auc


def main():
    print("================================================================================")
    print("PHASE 39: SCIENTIFIC EVALUATION OF LIME, SHAP & GRAD-CAM EXPLAINABILITY")
    print("================================================================================\n")

    assert os.path.exists(COHORT_MANIFEST_P), f"Cohort manifest not found: {COHORT_MANIFEST_P}"
    df_cohort = pd.read_csv(COHORT_MANIFEST_P)
    print(f"Loaded cohort manifest with {len(df_cohort)} total cases.")

    # Select 50 balanced development cases (10 per class)
    seed = 42
    cases_per_class = 10
    selected_cases = []
    for c in range(5):
        c_df = df_cohort[df_cohort["class_5"] == c]
        sampled = c_df.sample(n=cases_per_class, random_state=seed + c).copy()
        selected_cases.append(sampled)
    eval_df = pd.concat(selected_cases, ignore_index=True)
    print(f"Selected balanced evaluation cohort of N = {len(eval_df)} cases (10 per class).\n")

    # Initialize models
    print("Initializing Model Wrapper (canonical + ensemble)...")
    wrapper_canonical = Investigational5ClassModelWrapper(mode="canonical")
    wrapper_ensemble = Investigational5ClassModelWrapper(mode="ensemble")
    wrapper_randomized = wrapper_canonical.create_randomized_copy(seed=123)

    # Initialize Explainers
    print("Initializing Explainers (LIME, SHAP, Corrected Grad-CAM)...")
    lime_engine = Investigational5ClassLIME(wrapper_canonical, num_segments=36, random_seed=42)
    shap_engine = Investigational5ClassSHAP(wrapper_canonical, num_segments=30, random_seed=42)
    
    # Model for Grad-CAM
    from backend.investigational_5class.inference_5class import ModelWrapper as GradModelWrapper
    grad_model = GradModelWrapper(wrapper_canonical.features, wrapper_canonical.avgpool, wrapper_canonical.canonical_head)
    gradcam_engine = CorrectedGradCAM(grad_model, target_layer=wrapper_canonical.target_layer)

    # Randomized Grad-CAM model
    grad_rand_model = GradModelWrapper(wrapper_randomized.features, wrapper_randomized.avgpool, wrapper_randomized.canonical_head)
    gradcam_rand_engine = CorrectedGradCAM(grad_rand_model, target_layer=wrapper_randomized.target_layer)
    lime_rand_engine = Investigational5ClassLIME(wrapper_randomized, num_segments=36, random_seed=42)
    shap_rand_engine = Investigational5ClassSHAP(wrapper_randomized, num_segments=30, random_seed=42)

    # Evaluation storage
    records = []
    del_curves_all = {"gradcam": [], "lime": [], "shap": []}
    ins_curves_all = {"gradcam": [], "lime": [], "shap": []}

    print("Beginning evaluation on N = 50 cohort...")
    t0_all = time.time()

    for idx, row in eval_df.iterrows():
        rel_path = row["image_path"]
        img_path = os.path.join(PROJECT_ROOT, rel_path)
        true_class = int(row["class_5"])
        class_name = row["class_name"]

        if not os.path.exists(img_path):
            print(f"Warning: Image not found: {img_path}, skipping...")
            continue

        pil_img = Image.open(img_path).convert("RGB")
        pil_224 = pil_img.resize((224, 224), Image.Resampling.BILINEAR)
        img_arr = np.array(pil_224, dtype=np.float32) / 255.0

        # Baseline image (blurred)
        baseline_img = gaussian_filter(img_arr, sigma=(6.0, 6.0, 0.0))

        # Model Prediction
        probs = wrapper_canonical.predict_proba(img_arr)[0]
        pred_class = int(np.argmax(probs))
        pred_prob = float(probs[pred_class])
        target_eval_class = pred_class  # Target the predicted class

        # 1. Grad-CAM Explanation
        tensor_in = wrapper_canonical.preprocess_input(img_arr)
        cam_res = gradcam_engine.generate(tensor_in, target_class=target_eval_class, orig_size=(224, 224))
        cam_map = cam_res["heatmap"]

        # 2. LIME Explanation
        lime_res = lime_engine.explain_instance(
            img_arr, target_class_idx=target_eval_class, num_samples=80, batch_size=32
        )
        lime_map = lime_res["normalized_map"]
        lime_r2 = lime_res["surrogate_r2_fidelity"]

        # 3. SHAP Explanation
        shap_res = shap_engine.explain_instance(
            img_arr, target_class_idx=target_eval_class, num_samples=80, batch_size=32
        )
        shap_map = shap_res["normalized_map"]
        shap_eff_err = shap_res["efficiency_error"]

        # --- Benchmark 1: Deletion Test ---
        cam_del_curve, cam_del_auc = run_deletion_test(wrapper_canonical, img_arr, cam_map, target_eval_class, baseline_img)
        lime_del_curve, lime_del_auc = run_deletion_test(wrapper_canonical, img_arr, lime_map, target_eval_class, baseline_img)
        shap_del_curve, shap_del_auc = run_deletion_test(wrapper_canonical, img_arr, shap_map, target_eval_class, baseline_img)

        del_curves_all["gradcam"].append(cam_del_curve)
        del_curves_all["lime"].append(lime_del_curve)
        del_curves_all["shap"].append(shap_del_curve)

        # --- Benchmark 2: Insertion Test ---
        cam_ins_curve, cam_ins_auc = run_insertion_test(wrapper_canonical, img_arr, cam_map, target_eval_class, baseline_img)
        lime_ins_curve, lime_ins_auc = run_insertion_test(wrapper_canonical, img_arr, lime_map, target_eval_class, baseline_img)
        shap_ins_curve, shap_ins_auc = run_insertion_test(wrapper_canonical, img_arr, shap_map, target_eval_class, baseline_img)

        ins_curves_all["gradcam"].append(cam_ins_curve)
        ins_curves_all["lime"].append(lime_ins_curve)
        ins_curves_all["shap"].append(shap_ins_curve)

        # --- Benchmark 3: Prediction Consistency ---
        # Occlude top 20% positive features vs bottom 20%
        def eval_pos_neg_impact(attr_map):
            flat = attr_map.flatten()
            n_20 = int(0.20 * len(flat))
            
            # Occlude top 20%
            top_idx = np.argsort(flat)[::-1][:n_20]
            m_pos = img_arr.copy().reshape(-1, 3)
            m_pos[top_idx] = baseline_img.reshape(-1, 3)[top_idx]
            p_occ_pos = float(wrapper_canonical.predict_proba(m_pos.reshape(224, 224, 3))[0, target_eval_class])
            
            # Occlude bottom 20%
            bot_idx = np.argsort(flat)[:n_20]
            m_neg = img_arr.copy().reshape(-1, 3)
            m_neg[bot_idx] = baseline_img.reshape(-1, 3)[bot_idx]
            p_occ_neg = float(wrapper_canonical.predict_proba(m_neg.reshape(224, 224, 3))[0, target_eval_class])
            
            delta_pos = p_occ_pos - pred_prob
            delta_neg = p_occ_neg - pred_prob
            return delta_pos, delta_neg

        cam_d_pos, cam_d_neg = eval_pos_neg_impact(cam_map)
        lime_d_pos, lime_d_neg = eval_pos_neg_impact(lime_map)
        shap_d_pos, shap_d_neg = eval_pos_neg_impact(shap_map)

        # --- Benchmark 4: Target-Class Sensitivity ---
        # Compare target attribution with alternative class attribution
        alt_class = (target_eval_class + 1) % 5
        cam_alt = gradcam_engine.generate(tensor_in, target_class=alt_class, orig_size=(224, 224))["heatmap"]
        lime_alt = lime_engine.explain_instance(img_arr, target_class_idx=alt_class, num_samples=60, batch_size=32)["normalized_map"]
        shap_alt = shap_engine.explain_instance(img_arr, target_class_idx=alt_class, num_samples=60, batch_size=32)["normalized_map"]

        cam_class_corr = float(pearsonr(cam_map.flatten(), cam_alt.flatten())[0])
        lime_class_corr = float(pearsonr(lime_map.flatten(), lime_alt.flatten())[0])
        shap_class_corr = float(pearsonr(shap_map.flatten(), shap_alt.flatten())[0])

        # --- Benchmark 5: Model Randomization Sanity Test ---
        cam_rand = gradcam_rand_engine.generate(tensor_in, target_class=target_eval_class, orig_size=(224, 224))["heatmap"]
        lime_rand = lime_rand_engine.explain_instance(img_arr, target_class_idx=target_eval_class, num_samples=60, batch_size=32)["normalized_map"]
        shap_rand = shap_rand_engine.explain_instance(img_arr, target_class_idx=target_eval_class, num_samples=60, batch_size=32)["normalized_map"]

        cam_rand_spearman = float(spearmanr(cam_map.flatten(), cam_rand.flatten())[0])
        lime_rand_spearman = float(spearmanr(lime_map.flatten(), lime_rand.flatten())[0])
        shap_rand_spearman = float(spearmanr(shap_map.flatten(), shap_rand.flatten())[0])

        # --- Benchmark 6: Input Perturbation Stability ---
        noisy_arr = np.clip(img_arr + np.random.normal(0, 0.02, img_arr.shape).astype(np.float32), 0.0, 1.0)
        tensor_noisy = wrapper_canonical.preprocess_input(noisy_arr)
        
        cam_noisy = gradcam_engine.generate(tensor_noisy, target_class=target_eval_class, orig_size=(224, 224))["heatmap"]
        lime_noisy = lime_engine.explain_instance(noisy_arr, target_class_idx=target_eval_class, num_samples=60, batch_size=32)["normalized_map"]
        shap_noisy = shap_engine.explain_instance(noisy_arr, target_class_idx=target_eval_class, num_samples=60, batch_size=32)["normalized_map"]

        cam_stab_spearman = float(spearmanr(cam_map.flatten(), cam_noisy.flatten())[0])
        lime_stab_spearman = float(spearmanr(lime_map.flatten(), lime_noisy.flatten())[0])
        shap_stab_spearman = float(spearmanr(shap_map.flatten(), shap_noisy.flatten())[0])

        rec = {
            "case_idx": int(idx),
            "filename": row["filename"],
            "true_class_idx": true_class,
            "true_class_name": class_name,
            "predicted_class_idx": pred_class,
            "predicted_class_name": CLASS5_LABELS[pred_class],
            "predicted_probability": pred_prob,
            # Grad-CAM metrics
            "gradcam_deletion_auc": cam_del_auc,
            "gradcam_insertion_auc": cam_ins_auc,
            "gradcam_delta_pos": cam_d_pos,
            "gradcam_delta_neg": cam_d_neg,
            "gradcam_class_corr": cam_class_corr,
            "gradcam_rand_spearman": cam_rand_spearman,
            "gradcam_stab_spearman": cam_stab_spearman,
            # LIME metrics
            "lime_deletion_auc": lime_del_auc,
            "lime_insertion_auc": lime_ins_auc,
            "lime_delta_pos": lime_d_pos,
            "lime_delta_neg": lime_d_neg,
            "lime_class_corr": lime_class_corr,
            "lime_rand_spearman": lime_rand_spearman,
            "lime_stab_spearman": lime_stab_spearman,
            "lime_r2_fidelity": lime_r2,
            # SHAP metrics
            "shap_deletion_auc": shap_del_auc,
            "shap_insertion_auc": shap_ins_auc,
            "shap_delta_pos": shap_d_pos,
            "shap_delta_neg": shap_d_neg,
            "shap_class_corr": shap_class_corr,
            "shap_rand_spearman": shap_rand_spearman,
            "shap_stab_spearman": shap_stab_spearman,
            "shap_efficiency_error": shap_eff_err
        }
        records.append(rec)
        if (idx + 1) % 10 == 0 or idx == len(eval_df) - 1:
            print(f"Processed {idx + 1}/{len(eval_df)} cases... ({time.time() - t0_all:.1f}s elapsed)")

    df_results = pd.DataFrame(records)
    csv_out_p = os.path.join(REPORTS_DIR, "phase39_comparative_benchmark.csv")
    df_results.to_csv(csv_out_p, index=False)
    print(f"\nSaved raw per-case benchmarks to: {csv_out_p}")

    # Summary Statistics
    summary = {
        "num_cases_evaluated": len(df_results),
        "cohort_distribution": eval_df["class_5"].value_counts().to_dict(),
        "total_runtime_seconds": round(time.time() - t0_all, 2),
        "gradcam": {
            "mean_deletion_auc": float(df_results["gradcam_deletion_auc"].mean()),
            "std_deletion_auc": float(df_results["gradcam_deletion_auc"].std()),
            "mean_insertion_auc": float(df_results["gradcam_insertion_auc"].mean()),
            "std_insertion_auc": float(df_results["gradcam_insertion_auc"].std()),
            "mean_delta_pos": float(df_results["gradcam_delta_pos"].mean()),
            "mean_delta_neg": float(df_results["gradcam_delta_neg"].mean()),
            "mean_class_correlation": float(df_results["gradcam_class_corr"].mean()),
            "mean_randomization_spearman": float(df_results["gradcam_rand_spearman"].mean()),
            "mean_stability_spearman": float(df_results["gradcam_stab_spearman"].mean())
        },
        "lime": {
            "mean_deletion_auc": float(df_results["lime_deletion_auc"].mean()),
            "std_deletion_auc": float(df_results["lime_deletion_auc"].std()),
            "mean_insertion_auc": float(df_results["lime_insertion_auc"].mean()),
            "std_insertion_auc": float(df_results["lime_insertion_auc"].std()),
            "mean_delta_pos": float(df_results["lime_delta_pos"].mean()),
            "mean_delta_neg": float(df_results["lime_delta_neg"].mean()),
            "mean_class_correlation": float(df_results["lime_class_corr"].mean()),
            "mean_randomization_spearman": float(df_results["lime_rand_spearman"].mean()),
            "mean_stability_spearman": float(df_results["lime_stab_spearman"].mean()),
            "mean_r2_fidelity": float(df_results["lime_r2_fidelity"].mean())
        },
        "shap": {
            "mean_deletion_auc": float(df_results["shap_deletion_auc"].mean()),
            "std_deletion_auc": float(df_results["shap_deletion_auc"].std()),
            "mean_insertion_auc": float(df_results["shap_insertion_auc"].mean()),
            "std_insertion_auc": float(df_results["shap_insertion_auc"].std()),
            "mean_delta_pos": float(df_results["shap_delta_pos"].mean()),
            "mean_delta_neg": float(df_results["shap_delta_neg"].mean()),
            "mean_class_correlation": float(df_results["shap_class_corr"].mean()),
            "mean_randomization_spearman": float(df_results["shap_rand_spearman"].mean()),
            "mean_stability_spearman": float(df_results["shap_stab_spearman"].mean()),
            "max_efficiency_error": float(df_results["shap_efficiency_error"].max())
        },
        "mean_deletion_curves": {
            "fractions": [0.0, 0.1, 0.2, 0.3, 0.4, 0.5],
            "gradcam": np.mean(del_curves_all["gradcam"], axis=0).tolist(),
            "lime": np.mean(del_curves_all["lime"], axis=0).tolist(),
            "shap": np.mean(del_curves_all["shap"], axis=0).tolist()
        },
        "mean_insertion_curves": {
            "fractions": [0.0, 0.1, 0.2, 0.3, 0.4, 0.5],
            "gradcam": np.mean(ins_curves_all["gradcam"], axis=0).tolist(),
            "lime": np.mean(ins_curves_all["lime"], axis=0).tolist(),
            "shap": np.mean(ins_curves_all["shap"], axis=0).tolist()
        }
    }

    json_out_p = os.path.join(REPORTS_DIR, "phase39_evaluation_metrics.json")
    with open(json_out_p, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"Saved aggregated metrics JSON to: {json_out_p}\n")

    print("================================================================================")
    print("PHASE 39 COMPARATIVE BENCHMARK SUMMARY (N = 50 cases)")
    print("================================================================================")
    print(f"{'Metric':<30} | {'Grad-CAM':<14} | {'LIME':<14} | {'SHAP':<14}")
    print("-" * 78)
    print(f"{'Deletion AUC (lower=better)':<30} | {summary['gradcam']['mean_deletion_auc']:<14.4f} | {summary['lime']['mean_deletion_auc']:<14.4f} | {summary['shap']['mean_deletion_auc']:<14.4f}")
    print(f"{'Insertion AUC (higher=better)':<30} | {summary['gradcam']['mean_insertion_auc']:<14.4f} | {summary['lime']['mean_insertion_auc']:<14.4f} | {summary['shap']['mean_insertion_auc']:<14.4f}")
    print(f"{'Delta P (Occlude Pos, drop)':<30} | {summary['gradcam']['mean_delta_pos']:<14.4f} | {summary['lime']['mean_delta_pos']:<14.4f} | {summary['shap']['mean_delta_pos']:<14.4f}")
    print(f"{'Delta P (Occlude Neg, steady)':<30} | {summary['gradcam']['mean_delta_neg']:<14.4f} | {summary['lime']['mean_delta_neg']:<14.4f} | {summary['shap']['mean_delta_neg']:<14.4f}")
    print(f"{'Class Correlation (<0.5=pass)':<30} | {summary['gradcam']['mean_class_correlation']:<14.4f} | {summary['lime']['mean_class_correlation']:<14.4f} | {summary['shap']['mean_class_correlation']:<14.4f}")
    print(f"{'Randomization Spearman (<0.5)':<30} | {summary['gradcam']['mean_randomization_spearman']:<14.4f} | {summary['lime']['mean_randomization_spearman']:<14.4f} | {summary['shap']['mean_randomization_spearman']:<14.4f}")
    print(f"{'Noise Stability Spearman (>0.6)':<30} | {summary['gradcam']['mean_stability_spearman']:<14.4f} | {summary['lime']['mean_stability_spearman']:<14.4f} | {summary['shap']['mean_stability_spearman']:<14.4f}")
    print(f"{'Max Efficiency Error (SHAP)':<30} | {'N/A':<14} | {'N/A':<14} | {summary['shap']['max_efficiency_error']:<14.2e}")
    print("================================================================================\n")


if __name__ == "__main__":
    main()
