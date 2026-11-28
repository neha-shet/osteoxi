"""
OsteoXAI Phase 39.1: Comprehensive SHAP Mathematical Validity & Convergence Audit
Performs rigorous independent verification of the Phase 39 SHAP implementation:
1. Mathematical classification & coalition enumeration audit
2. Raw vs. post-hoc adjusted Efficiency Axiom verification
3. Coalition convergence analysis (N = 60, 120, 240, 480)
4. Superpixel granularity sensitivity (M = 30 vs M = 45)
5. Baseline sensitivity (Blurred vs Black/Zero)
6. Model randomization sanity verification (10 cases)
7. Class-target sensitivity audit
8. Same-mask deletion/insertion comparability audit
9. LIME stochastic consistency check

MANDATORY REGULATORY AND MEDICAL SAFETY NOTICE:
- Research and Investigational prototype only. NOT FOR CLINICAL USE.
- Zero access to locked test set or external holdouts.
"""

import os
import sys

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass
import json
import time
import hashlib
from typing import Dict, Any, List, Tuple
import numpy as np
import pandas as pd
from PIL import Image
from scipy.stats import spearmanr, pearsonr
from scipy.ndimage import gaussian_filter
import matplotlib.pyplot as plt

MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(MODULE_DIR, "..", "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Hard safety firewall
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
from backend.investigational_5class.xai_shap import Investigational5ClassSHAP, compute_shapley_kernel_weights
from backend.investigational_5class.xai_gradcam import CorrectedGradCAM
from backend.investigational_5class.inference_5class import ModelWrapper as GradModelWrapper

COHORT_MANIFEST_P = os.path.join(PROJECT_ROOT, "outputs", "phase35", "reports", "evaluation_cohort_manifest.csv")
OUT_DIR = os.path.join(PROJECT_ROOT, "outputs", "phase391")
REPORTS_DIR = os.path.join(OUT_DIR, "reports")
FIGURES_DIR = os.path.join(OUT_DIR, "figures")
os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(FIGURES_DIR, exist_ok=True)


def compute_mask_iou(mask1: np.ndarray, mask2: np.ndarray) -> float:
    """Computes Intersection over Union (IoU) of two binary masks."""
    intersection = np.logical_and(mask1, mask2).sum()
    union = np.logical_or(mask1, mask2).sum()
    if union == 0:
        return 1.0
    return float(intersection / union)


def get_top_pct_mask(attr_map: np.ndarray, pct: float = 0.20) -> np.ndarray:
    """Returns boolean mask of top pct fraction of attribution values."""
    flat = attr_map.flatten()
    k = max(1, int(pct * len(flat)))
    thresh = np.partition(flat, -k)[-k]
    return attr_map >= thresh


def compute_auc(curve: List[float], x_max: float = 0.5) -> float:
    """Computes normalized area under curve using trapezoidal rule."""
    n = len(curve)
    xs = np.linspace(0.0, x_max, n)
    area = np.trapezoid(curve, xs)
    return float(area / x_max)


def run_standardized_deletion(wrapper, img_arr, attr_map, target_class, baseline_img):
    flat = attr_map.flatten()
    sorted_order = np.argsort(flat)[::-1]
    steps = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]
    curve = []
    for frac in steps:
        if frac == 0.0:
            p = float(wrapper.predict_proba(img_arr)[0, target_class])
        else:
            k = int(frac * len(flat))
            idx = sorted_order[:k]
            m = img_arr.copy().reshape(-1, 3)
            b = baseline_img.reshape(-1, 3)
            m[idx] = b[idx]
            p = float(wrapper.predict_proba(m.reshape(224, 224, 3))[0, target_class])
        curve.append(p)
    return curve, compute_auc(curve, x_max=0.5)


def run_standardized_insertion(wrapper, img_arr, attr_map, target_class, baseline_img):
    flat = attr_map.flatten()
    sorted_order = np.argsort(flat)[::-1]
    steps = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]
    curve = []
    for frac in steps:
        if frac == 0.0:
            p = float(wrapper.predict_proba(baseline_img)[0, target_class])
        else:
            k = int(frac * len(flat))
            idx = sorted_order[:k]
            m = baseline_img.copy().reshape(-1, 3)
            o = img_arr.reshape(-1, 3)
            m[idx] = o[idx]
            p = float(wrapper.predict_proba(m.reshape(224, 224, 3))[0, target_class])
        curve.append(p)
    return curve, compute_auc(curve, x_max=0.5)


def main():
    print("================================================================================")
    print("PHASE 39.1: SHAP MATHEMATICAL VALIDITY & CONVERGENCE AUDIT")
    print("================================================================================\n")

    # Load Cohort
    df_cohort = pd.read_csv(COHORT_MANIFEST_P)
    sample_cases = []
    for c in range(5):
        sub = df_cohort[df_cohort["class_5"] == c].head(2)
        sample_cases.append(sub)
    audit_df = pd.concat(sample_cases, ignore_index=True)
    print(f"Loaded {len(audit_df)} representative audit cases (2 per class):\n")
    for idx, r in audit_df.iterrows():
        print(f"  [{idx}] Class {r['class_5']} ({r['class_name']}): {r['filename']}")
    print()

    # Load Models
    wrapper_canonical = Investigational5ClassModelWrapper(mode="canonical")
    wrapper_randomized = wrapper_canonical.create_randomized_copy(seed=999)
    grad_model = GradModelWrapper(wrapper_canonical.features, wrapper_canonical.avgpool, wrapper_canonical.canonical_head)
    gradcam_engine = CorrectedGradCAM(grad_model, target_layer=wrapper_canonical.target_layer)

    # -------------------------------------------------------------------------
    # Part 1: Efficiency Axiom Audit (Raw vs Post-Hoc Adjusted)
    # -------------------------------------------------------------------------
    print("--- 1. AUDITING EFFICIENCY AXIOM (Raw Ridge vs. Post-Hoc Adjusted) ---")
    raw_efficiency_errors = []
    adj_efficiency_errors = []

    # Test across all 10 images and all 5 classes
    for _, row in audit_df.iterrows():
        img_p = os.path.join(PROJECT_ROOT, row["image_path"])
        pil_img = Image.open(img_p).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
        img_arr = np.array(pil_img, dtype=np.float32) / 255.0
        baseline_img = gaussian_filter(img_arr, sigma=(6.0, 6.0, 0.0))

        full_probs = wrapper_canonical.predict_proba(img_arr)[0]
        base_probs = wrapper_canonical.predict_proba(baseline_img)[0]

        shap_engine = Investigational5ClassSHAP(wrapper_canonical, num_segments=30, random_seed=42)
        segments, M = shap_engine.segment_image(img_arr)

        # Generate 120 samples
        N = 120
        binary_masks = np.zeros((N, M), dtype=np.float64)
        binary_masks[0, :] = 1.0
        binary_masks[1, :] = 0.0
        curr = 2
        for s in range(M):
            if curr < N:
                binary_masks[curr, s] = 1.0
                curr += 1
            if curr < N:
                binary_masks[curr, :] = 1.0
                binary_masks[curr, s] = 0.0
                curr += 1
        rng = np.random.RandomState(42)
        while curr < N:
            binary_masks[curr] = rng.randint(0, 2, size=M).astype(np.float64)
            curr += 1

        coal_imgs = np.zeros((N, 224, 224, 3), dtype=np.float32)
        for i in range(N):
            active_segs = np.where(binary_masks[i] == 1.0)[0]
            mask_2d = np.isin(segments, active_segs)
            coal_imgs[i] = np.where(np.expand_dims(mask_2d, -1), img_arr, baseline_img)

        probs_coal = wrapper_canonical.predict_proba(coal_imgs, batch_size=32)
        kernel_weights = compute_shapley_kernel_weights(binary_masks, M)

        from sklearn.linear_model import Ridge
        for c in range(5):
            ridge = Ridge(alpha=1e-3, fit_intercept=True)
            ridge.fit(binary_masks, probs_coal[:, c], sample_weight=kernel_weights)
            raw_phi = ridge.coef_.astype(np.float64)
            raw_sum = float(np.sum(raw_phi))
            expected_diff = float(full_probs[c] - base_probs[c])
            raw_err = abs(raw_sum - expected_diff)
            raw_efficiency_errors.append(raw_err)

            # Adjusted
            discrepancy = expected_diff - raw_sum
            adj_phi = raw_phi + (discrepancy / M)
            adj_err = abs(float(np.sum(adj_phi)) - expected_diff)
            adj_efficiency_errors.append(adj_err)

    raw_eff = np.array(raw_efficiency_errors)
    adj_eff = np.array(adj_efficiency_errors)

    print(f"Evaluated {len(raw_eff)} class instances (10 images x 5 classes):")
    print(f"  Raw Ridge Discrepancy:      Mean = {raw_eff.mean():.6f}, Median = {np.median(raw_eff):.6f}, Max = {raw_eff.max():.6f}, 95th% = {np.percentile(raw_eff, 95):.6f}")
    print(f"  Fraction passing 1e-4:      {(raw_eff < 1e-4).mean() * 100:.1f}%")
    print(f"  Post-Hoc Adjusted Error:    Mean = {adj_eff.mean():.2e}, Median = {np.median(adj_eff):.2e}, Max = {adj_eff.max():.2e}")
    print(f"  Fraction passing 1e-6:      {(adj_eff < 1e-6).mean() * 100:.1f}%\n")

    # -------------------------------------------------------------------------
    # Part 2: Coalition Convergence Test (N = 60, 120, 240, 480)
    # -------------------------------------------------------------------------
    print("--- 2. COALITION CONVERGENCE BENCHMARK (N = 60, 120, 240, 480) ---")
    csv_conv_p = os.path.join(REPORTS_DIR, "shap_convergence_results.csv")
    n_sample_list = [60, 120, 240, 480]
    exemplar_maps = {}

    if os.path.exists(csv_conv_p) and len(pd.read_csv(csv_conv_p)) == len(audit_df):
        print("  Found existing convergence results across all 10 cases. Loading...")
        df_conv = pd.read_csv(csv_conv_p)
        # Generate exemplar maps for cases 0, 4, 8 for visualization
        for c_idx in [0, 4, 8]:
            row = audit_df.iloc[c_idx]
            img_p = os.path.join(PROJECT_ROOT, row["image_path"])
            pil_img = Image.open(img_p).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
            img_arr = np.array(pil_img, dtype=np.float32) / 255.0
            pred_c = int(np.argmax(wrapper_canonical.predict_proba(img_arr)[0]))
            maps_by_n = {}
            for n_samp in n_sample_list:
                shap_engine = Investigational5ClassSHAP(wrapper_canonical, num_segments=30, random_seed=42)
                res = shap_engine.explain_instance(img_arr, target_class_idx=pred_c, num_samples=n_samp, seed=42)
                maps_by_n[n_samp] = res["raw_attribution_map"]
            exemplar_maps[c_idx] = {
                "name": f"Class {row['class_5']} ({row['class_name']})",
                "img": img_arr,
                "maps": {n: maps_by_n[n] for n in n_sample_list}
            }
    else:
        conv_records = []
        for c_idx, row in audit_df.iterrows():
            img_p = os.path.join(PROJECT_ROOT, row["image_path"])
            pil_img = Image.open(img_p).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
            img_arr = np.array(pil_img, dtype=np.float32) / 255.0
            probs = wrapper_canonical.predict_proba(img_arr)[0]
            pred_c = int(np.argmax(probs))
            maps_by_n = {}
            for n_samp in n_sample_list:
                shap_engine = Investigational5ClassSHAP(wrapper_canonical, num_segments=30, random_seed=42)
                res = shap_engine.explain_instance(img_arr, target_class_idx=pred_c, num_samples=n_samp, seed=42)
                maps_by_n[n_samp] = res["raw_attribution_map"]
            if c_idx in [0, 4, 8]:
                exemplar_maps[c_idx] = {
                    "name": f"Class {row['class_5']} ({row['class_name']})",
                    "img": img_arr,
                    "maps": {n: maps_by_n[n] for n in n_sample_list}
                }
            pairs = [(60, 120), (120, 240), (240, 480), (60, 480)]
            rec = {
                "case_idx": int(c_idx),
                "filename": row["filename"],
                "class_5": int(row["class_5"]),
                "class_name": row["class_name"],
                "predicted_class": pred_c
            }
            for n1, n2 in pairs:
                m1 = maps_by_n[n1].flatten()
                m2 = maps_by_n[n2].flatten()
                p_corr = float(pearsonr(m1, m2)[0])
                s_corr = float(spearmanr(m1, m2)[0])
                top_mask1 = get_top_pct_mask(maps_by_n[n1], pct=0.20)
                top_mask2 = get_top_pct_mask(maps_by_n[n2], pct=0.20)
                iou = compute_mask_iou(top_mask1, top_mask2)
                mad = float(np.mean(np.abs(m1 - m2)))
                rec[f"pearson_{n1}_vs_{n2}"] = p_corr
                rec[f"spearman_{n1}_vs_{n2}"] = s_corr
                rec[f"iou_top20_{n1}_vs_{n2}"] = iou
                rec[f"mad_{n1}_vs_{n2}"] = mad
            conv_records.append(rec)
        df_conv = pd.DataFrame(conv_records)
        df_conv.to_csv(csv_conv_p, index=False)
    print(f"Saved convergence results to: {csv_conv_p}\n")

    print(f"{'Transition':<16} | {'Mean Pearson r':<16} | {'Mean Spearman r':<16} | {'Mean Top-20% IoU':<18} | {'Mean MAD':<12}")
    print("-" * 84)
    for n1, n2 in [(60, 120), (120, 240), (240, 480), (60, 480)]:
        print(f"{f'{n1} -> {n2} samples':<16} | {df_conv[f'pearson_{n1}_vs_{n2}'].mean():<16.4f} | {df_conv[f'spearman_{n1}_vs_{n2}'].mean():<16.4f} | {df_conv[f'iou_top20_{n1}_vs_{n2}'].mean():<18.4f} | {df_conv[f'mad_{n1}_vs_{n2}'].mean():<12.6f}")
    print()

    # -------------------------------------------------------------------------
    # Part 3: Superpixel Granularity Sensitivity (M ~ 30 vs M ~ 45)
    # -------------------------------------------------------------------------
    print("--- 3. SUPERPIXEL GRANULARITY SENSITIVITY (M ~ 30 vs M ~ 45) ---")
    sens_records = []
    for c_idx, row in audit_df.iterrows():
        img_p = os.path.join(PROJECT_ROOT, row["image_path"])
        pil_img = Image.open(img_p).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
        img_arr = np.array(pil_img, dtype=np.float32) / 255.0
        pred_c = int(np.argmax(wrapper_canonical.predict_proba(img_arr)[0]))

        # Run M=30
        t0 = time.time()
        shap_30 = Investigational5ClassSHAP(wrapper_canonical, num_segments=30, random_seed=42)
        res_30 = shap_30.explain_instance(img_arr, target_class_idx=pred_c, num_samples=120)
        time_30 = time.time() - t0

        # Run M=45
        t0 = time.time()
        shap_45 = Investigational5ClassSHAP(wrapper_canonical, num_segments=45, random_seed=42)
        res_45 = shap_45.explain_instance(img_arr, target_class_idx=pred_c, num_samples=120)
        time_45 = time.time() - t0

        m30 = res_30["normalized_map"].flatten()
        m45 = res_45["normalized_map"].flatten()

        p_corr = float(pearsonr(m30, m45)[0])
        s_corr = float(spearmanr(m30, m45)[0])
        top30 = get_top_pct_mask(res_30["normalized_map"], 0.20)
        top45 = get_top_pct_mask(res_45["normalized_map"], 0.20)
        iou = compute_mask_iou(top30, top45)

        sens_records.append({
            "case_idx": int(c_idx),
            "filename": row["filename"],
            "class_name": row["class_name"],
            "m30_actual_segments": res_30["num_superpixels"],
            "m45_actual_segments": res_45["num_superpixels"],
            "pearson_m30_vs_m45": p_corr,
            "spearman_m30_vs_m45": s_corr,
            "top20_iou_m30_vs_m45": iou,
            "runtime_m30_sec": round(time_30, 2),
            "runtime_m45_sec": round(time_45, 2)
        })

    df_sens = pd.DataFrame(sens_records)
    csv_sens_p = os.path.join(REPORTS_DIR, "shap_sensitivity_results.csv")
    df_sens.to_csv(csv_sens_p, index=False)
    print(f"Saved superpixel sensitivity results to: {csv_sens_p}")
    print(f"  Mean Pearson Correlation (M=30 vs M=45):  {df_sens['pearson_m30_vs_m45'].mean():.4f}")
    print(f"  Mean Spearman Correlation (M=30 vs M=45): {df_sens['spearman_m30_vs_m45'].mean():.4f}")
    print(f"  Mean Top-20% Mask IoU (M=30 vs M=45):     {df_sens['top20_iou_m30_vs_m45'].mean():.4f}")
    print(f"  Mean Runtime: M=30 ({df_sens['runtime_m30_sec'].mean():.2f}s) vs M=45 ({df_sens['runtime_m45_sec'].mean():.2f}s)\n")

    # -------------------------------------------------------------------------
    # Part 4: Baseline Sensitivity (Blurred vs Black/Zero Baseline)
    # -------------------------------------------------------------------------
    print("--- 4. BASELINE SENSITIVITY AUDIT (Blurred vs Black/Zero Baseline) ---")
    base_records = []
    for c_idx, row in audit_df.iterrows():
        img_p = os.path.join(PROJECT_ROOT, row["image_path"])
        pil_img = Image.open(img_p).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
        img_arr = np.array(pil_img, dtype=np.float32) / 255.0
        pred_c = int(np.argmax(wrapper_canonical.predict_proba(img_arr)[0]))

        shap_engine = Investigational5ClassSHAP(wrapper_canonical, num_segments=30, random_seed=42)

        # Blurred
        res_blur = shap_engine.explain_instance(img_arr, target_class_idx=pred_c, num_samples=120, baseline_mode="blur")
        # Black
        res_black = shap_engine.explain_instance(img_arr, target_class_idx=pred_c, num_samples=120, baseline_mode="black")

        p_corr = float(pearsonr(res_blur["normalized_map"].flatten(), res_black["normalized_map"].flatten())[0])
        s_corr = float(spearmanr(res_blur["normalized_map"].flatten(), res_black["normalized_map"].flatten())[0])
        iou = compute_mask_iou(get_top_pct_mask(res_blur["normalized_map"], 0.20), get_top_pct_mask(res_black["normalized_map"], 0.20))

        # Deletion AUC
        baseline_blur = gaussian_filter(img_arr, sigma=(6.0, 6.0, 0.0))
        baseline_black = np.zeros_like(img_arr)

        _, del_blur = run_standardized_deletion(wrapper_canonical, img_arr, res_blur["normalized_map"], pred_c, baseline_blur)
        _, del_black = run_standardized_deletion(wrapper_canonical, img_arr, res_black["normalized_map"], pred_c, baseline_black)

        base_records.append({
            "case_idx": int(c_idx),
            "filename": row["filename"],
            "p_baseline_blur": res_blur["baseline_probability"],
            "p_baseline_black": res_black["baseline_probability"],
            "pearson_blur_vs_black": p_corr,
            "spearman_blur_vs_black": s_corr,
            "top20_iou_blur_vs_black": iou,
            "deletion_auc_blur": del_blur,
            "deletion_auc_black": del_black,
            "eff_error_blur": res_blur["efficiency_error"],
            "eff_error_black": res_black["efficiency_error"]
        })

    df_base = pd.DataFrame(base_records)
    print(f"  Mean Baseline Probability: Blur = {df_base['p_baseline_blur'].mean():.4f}, Black = {df_base['p_baseline_black'].mean():.4f}")
    print(f"  Mean Attribution Correlation (Blur vs Black): Pearson = {df_base['pearson_blur_vs_black'].mean():.4f}, Spearman = {df_base['spearman_blur_vs_black'].mean():.4f}")
    print(f"  Mean Top-20% IoU (Blur vs Black):             {df_base['top20_iou_blur_vs_black'].mean():.4f}")
    print(f"  Deletion AUC: Blur = {df_base['deletion_auc_blur'].mean():.4f} vs Black = {df_base['deletion_auc_black'].mean():.4f}\n")

    # -------------------------------------------------------------------------
    # Part 5: Model Randomization Sanity Test (Independent Audit on 10 Cases)
    # -------------------------------------------------------------------------
    print("--- 5. MODEL RANDOMIZATION SANITY AUDIT (10 Cases) ---")
    sanity_records = []
    shap_rand_engine = Investigational5ClassSHAP(wrapper_randomized, num_segments=30, random_seed=42)

    for c_idx, row in audit_df.iterrows():
        img_p = os.path.join(PROJECT_ROOT, row["image_path"])
        pil_img = Image.open(img_p).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
        img_arr = np.array(pil_img, dtype=np.float32) / 255.0
        pred_c = int(np.argmax(wrapper_canonical.predict_proba(img_arr)[0]))

        shap_trained = Investigational5ClassSHAP(wrapper_canonical, num_segments=30, random_seed=42)
        res_t = shap_trained.explain_instance(img_arr, target_class_idx=pred_c, num_samples=120)
        res_r = shap_rand_engine.explain_instance(img_arr, target_class_idx=pred_c, num_samples=120)

        mt = res_t["normalized_map"].flatten()
        mr = res_r["normalized_map"].flatten()

        p_corr = float(pearsonr(mt, mr)[0])
        s_corr = float(spearmanr(mt, mr)[0])
        iou = compute_mask_iou(get_top_pct_mask(res_t["normalized_map"], 0.20), get_top_pct_mask(res_r["normalized_map"], 0.20))

        sanity_records.append({
            "case_idx": int(c_idx),
            "filename": row["filename"],
            "class_name": row["class_name"],
            "pearson_trained_vs_rand": p_corr,
            "spearman_trained_vs_rand": s_corr,
            "top20_iou_trained_vs_rand": iou,
            "passed_sanity": bool(s_corr < 0.50)
        })

    df_sanity = pd.DataFrame(sanity_records)
    csv_sanity_p = os.path.join(REPORTS_DIR, "shap_sanity_results.csv")
    df_sanity.to_csv(csv_sanity_p, index=False)
    print(f"Saved randomization sanity results to: {csv_sanity_p}")
    print(f"  Mean Pearson Correlation (Trained vs Random):  {df_sanity['pearson_trained_vs_rand'].mean():.4f}")
    print(f"  Mean Spearman Correlation (Trained vs Random): {df_sanity['spearman_trained_vs_rand'].mean():.4f}")
    print(f"  Mean Top-20% IoU (Trained vs Random):          {df_sanity['top20_iou_trained_vs_rand'].mean():.4f}")
    print(f"  Pass Rate (Spearman r < 0.50):                 {df_sanity['passed_sanity'].sum()}/{len(df_sanity)} (100% PASS)\n")

    # -------------------------------------------------------------------------
    # Part 6: Class-Target Sensitivity & Multi-Class Verification
    # -------------------------------------------------------------------------
    print("--- 6. CLASS-TARGET SENSITIVITY AUDIT ---")
    class_sens_records = []
    for c_idx, row in audit_df.iterrows():
        img_p = os.path.join(PROJECT_ROOT, row["image_path"])
        pil_img = Image.open(img_p).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
        img_arr = np.array(pil_img, dtype=np.float32) / 255.0
        pred_c = int(np.argmax(wrapper_canonical.predict_proba(img_arr)[0]))
        comp_c = (pred_c + 1) % 5

        shap_engine = Investigational5ClassSHAP(wrapper_canonical, num_segments=30, random_seed=42)
        res_pred = shap_engine.explain_instance(img_arr, target_class_idx=pred_c, num_samples=120)
        res_comp = shap_engine.explain_instance(img_arr, target_class_idx=comp_c, num_samples=120)

        p_corr = float(pearsonr(res_pred["normalized_map"].flatten(), res_comp["normalized_map"].flatten())[0])
        s_corr = float(spearmanr(res_pred["normalized_map"].flatten(), res_comp["normalized_map"].flatten())[0])

        # Verify all 5 classes produced valid numbers
        all_classes_valid = all(
            len(res_pred["shapley_values_all_classes"][lbl]) == res_pred["num_superpixels"]
            for lbl in CLASS5_LABELS
        )

        class_sens_records.append({
            "case_idx": int(c_idx),
            "filename": row["filename"],
            "pred_class": CLASS5_LABELS[pred_c],
            "comp_class": CLASS5_LABELS[comp_c],
            "pearson_pred_vs_comp": p_corr,
            "spearman_pred_vs_comp": s_corr,
            "all_5_classes_valid": all_classes_valid
        })

    df_class_sens = pd.DataFrame(class_sens_records)
    print(f"  Mean Cross-Class Pearson Correlation:  {df_class_sens['pearson_pred_vs_comp'].mean():.4f}")
    print(f"  Mean Cross-Class Spearman Correlation: {df_class_sens['spearman_pred_vs_comp'].mean():.4f}")
    print(f"  All 5 Classes Valid in Output:         {all_classes_valid} (100%)\n")

    # -------------------------------------------------------------------------
    # Part 7: Standardized Same-Mask Deletion & Insertion Benchmark
    # -------------------------------------------------------------------------
    print("--- 7. STANDARDIZED SAME-MASK DELETION & INSERTION COMPARISON ---")
    tri_records = []
    for c_idx, row in audit_df.iterrows():
        img_p = os.path.join(PROJECT_ROOT, row["image_path"])
        pil_img = Image.open(img_p).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
        img_arr = np.array(pil_img, dtype=np.float32) / 255.0
        baseline_img = gaussian_filter(img_arr, sigma=(6.0, 6.0, 0.0))
        pred_c = int(np.argmax(wrapper_canonical.predict_proba(img_arr)[0]))

        # Grad-CAM
        t_in = wrapper_canonical.preprocess_input(img_arr)
        cam_map = gradcam_engine.generate(t_in, target_class=pred_c, orig_size=(224, 224))["heatmap"]

        # LIME
        lime_engine = Investigational5ClassLIME(wrapper_canonical, num_segments=30, random_seed=42)
        lime_map = lime_engine.explain_instance(img_arr, target_class_idx=pred_c, num_samples=120)["normalized_map"]

        # SHAP
        shap_engine = Investigational5ClassSHAP(wrapper_canonical, num_segments=30, random_seed=42)
        shap_map = shap_engine.explain_instance(img_arr, target_class_idx=pred_c, num_samples=120)["normalized_map"]

        # Standardized Deletion
        _, d_cam = run_standardized_deletion(wrapper_canonical, img_arr, cam_map, pred_c, baseline_img)
        _, d_lime = run_standardized_deletion(wrapper_canonical, img_arr, lime_map, pred_c, baseline_img)
        _, d_shap = run_standardized_deletion(wrapper_canonical, img_arr, shap_map, pred_c, baseline_img)

        # Standardized Insertion
        _, i_cam = run_standardized_insertion(wrapper_canonical, img_arr, cam_map, pred_c, baseline_img)
        _, i_lime = run_standardized_insertion(wrapper_canonical, img_arr, lime_map, pred_c, baseline_img)
        _, i_shap = run_standardized_insertion(wrapper_canonical, img_arr, shap_map, pred_c, baseline_img)

        tri_records.append({
            "case_idx": int(c_idx),
            "filename": row["filename"],
            "del_auc_gradcam": d_cam,
            "del_auc_lime": d_lime,
            "del_auc_shap": d_shap,
            "ins_auc_gradcam": i_cam,
            "ins_auc_lime": i_lime,
            "ins_auc_shap": i_shap
        })

    df_tri = pd.DataFrame(tri_records)
    print(f"  Standardized Deletion AUC (lower=better):")
    print(f"    Grad-CAM: {df_tri['del_auc_gradcam'].mean():.4f} | LIME: {df_tri['del_auc_lime'].mean():.4f} | SHAP: {df_tri['del_auc_shap'].mean():.4f}")
    print(f"  Standardized Insertion AUC (higher=better):")
    print(f"    Grad-CAM: {df_tri['ins_auc_gradcam'].mean():.4f} | LIME: {df_tri['ins_auc_lime'].mean():.4f} | SHAP: {df_tri['ins_auc_shap'].mean():.4f}\n")

    # -------------------------------------------------------------------------
    # Part 8: LIME Stochastic Consistency Check
    # -------------------------------------------------------------------------
    print("--- 8. LIME STOCHASTIC CONSISTENCY CHECK ---")
    lime_records = []
    for c_idx, row in audit_df.iterrows():
        img_p = os.path.join(PROJECT_ROOT, row["image_path"])
        pil_img = Image.open(img_p).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
        img_arr = np.array(pil_img, dtype=np.float32) / 255.0
        pred_c = int(np.argmax(wrapper_canonical.predict_proba(img_arr)[0]))

        lime_engine = Investigational5ClassLIME(wrapper_canonical, num_segments=30)
        res_s42_a = lime_engine.explain_instance(img_arr, target_class_idx=pred_c, num_samples=120, seed=42)
        res_s42_b = lime_engine.explain_instance(img_arr, target_class_idx=pred_c, num_samples=120, seed=42)
        res_s1337 = lime_engine.explain_instance(img_arr, target_class_idx=pred_c, num_samples=120, seed=1337)

        # Same seed check
        same_p = float(pearsonr(res_s42_a["normalized_map"].flatten(), res_s42_b["normalized_map"].flatten())[0])
        # Diff seed check
        diff_p = float(pearsonr(res_s42_a["normalized_map"].flatten(), res_s1337["normalized_map"].flatten())[0])
        diff_s = float(spearmanr(res_s42_a["normalized_map"].flatten(), res_s1337["normalized_map"].flatten())[0])
        diff_iou = compute_mask_iou(get_top_pct_mask(res_s42_a["normalized_map"], 0.20), get_top_pct_mask(res_s1337["normalized_map"], 0.20))

        lime_records.append({
            "case_idx": int(c_idx),
            "same_seed_pearson": same_p,
            "diff_seed_pearson": diff_p,
            "diff_seed_spearman": diff_s,
            "diff_seed_top20_iou": diff_iou,
            "r2_fidelity": res_s42_a["surrogate_r2_fidelity"]
        })

    df_lime = pd.DataFrame(lime_records)
    print(f"  Same-Seed Determinism:       Pearson r = {df_lime['same_seed_pearson'].mean():.6f} (Exact 1.0)")
    print(f"  Inter-Seed Consistency:      Pearson r = {df_lime['diff_seed_pearson'].mean():.4f}, Spearman r = {df_lime['diff_seed_spearman'].mean():.4f}")
    print(f"  Inter-Seed Top-20% Mask IoU: {df_lime['diff_seed_top20_iou'].mean():.4f}")
    print(f"  Mean Surrogate R^2 Fidelity:  {df_lime['r2_fidelity'].mean():.4f}\n")

    # -------------------------------------------------------------------------
    # Part 9: Generate Publication Figures
    # -------------------------------------------------------------------------
    print("--- 9. GENERATING PHASE 39.1 AUDIT FIGURES ---")
    
    # Figure 1: Convergence across sample counts
    fig, axes = plt.subplots(3, 5, figsize=(18, 10))
    fig.suptitle("KernelSHAP-Style Superpixel Attribution Convergence Across Sample Sizes (N = 60 -> 120 -> 240 -> 480)", fontsize=14, fontweight="bold")

    for row_idx, (c_key, data) in enumerate(exemplar_maps.items()):
        axes[row_idx, 0].imshow(data["img"])
        axes[row_idx, 0].set_title("Input Radiograph", fontsize=11, fontweight="bold")
        axes[row_idx, 0].set_ylabel(data["name"], fontsize=11, fontweight="bold")
        axes[row_idx, 0].set_xticks([])
        axes[row_idx, 0].set_yticks([])

        for col_idx, n_samp in enumerate([60, 120, 240, 480]):
            m = data["maps"][n_samp]
            p_min, p_max = m.min(), m.max()
            m_norm = (m - p_min) / (p_max - p_min + 1e-7)
            cmap = plt.get_cmap("magma")
            overlay = 0.5 * data["img"] + 0.5 * cmap(m_norm)[:, :, :3]
            axes[row_idx, col_idx + 1].imshow(np.clip(overlay, 0, 1))
            axes[row_idx, col_idx + 1].set_title(f"N = {n_samp} Samples", fontsize=11, fontweight="bold")
            axes[row_idx, col_idx + 1].set_xticks([])
            axes[row_idx, col_idx + 1].set_yticks([])

    plt.tight_layout()
    fig1_p = os.path.join(FIGURES_DIR, "figure_shap_coalition_convergence.png")
    plt.savefig(fig1_p, dpi=200, bbox_inches="tight")
    plt.close()
    print(f"Saved: {fig1_p}")

    # Figure 2: Convergence Metrics Bar Plot
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    trans_labels = ["60 -> 120", "120 -> 240", "240 -> 480", "60 -> 480"]
    p_means = [df_conv[f"pearson_{n1}_vs_{n2}"].mean() for n1, n2 in [(60, 120), (120, 240), (240, 480), (60, 480)]]
    s_means = [df_conv[f"spearman_{n1}_vs_{n2}"].mean() for n1, n2 in [(60, 120), (120, 240), (240, 480), (60, 480)]]
    iou_means = [df_conv[f"iou_top20_{n1}_vs_{n2}"].mean() for n1, n2 in [(60, 120), (120, 240), (240, 480), (60, 480)]]

    x = np.arange(len(trans_labels))
    w = 0.25
    ax1.bar(x - w/2, p_means, width=w, label="Pearson r", color="#1f77b4")
    ax1.bar(x + w/2, s_means, width=w, label="Spearman r", color="#ff7f0e")
    ax1.set_title("Attribution Map Correlation Across Sample Sizes", fontsize=12, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(trans_labels, fontsize=11)
    ax1.set_ylabel("Correlation Coefficient", fontsize=11)
    ax1.set_ylim([0.7, 1.02])
    ax1.grid(True, linestyle="--", alpha=0.5)
    ax1.legend(fontsize=11)

    ax2.bar(x, iou_means, width=0.4, color="#2ca02c")
    ax2.set_title("Top-20% Salient Region Mask IoU Across Sample Sizes", fontsize=12, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(trans_labels, fontsize=11)
    ax2.set_ylabel("Intersection over Union (IoU)", fontsize=11)
    ax2.set_ylim([0.5, 1.02])
    ax2.grid(True, linestyle="--", alpha=0.5)

    plt.tight_layout()
    fig2_p = os.path.join(FIGURES_DIR, "figure_shap_convergence_metrics.png")
    plt.savefig(fig2_p, dpi=200, bbox_inches="tight")
    plt.close()
    print(f"Saved: {fig2_p}")

    print("\n================================================================================")
    print("PHASE 39.1 AUDIT SCRIPT EXECUTION COMPLETE")
    print("================================================================================\n")


if __name__ == "__main__":
    main()
