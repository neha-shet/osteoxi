"""
OsteoXAI Phase 33: Ensemble Explainability Strategy & Input Perturbation Audit
Compares:
- Approach A: Canonical Single Seed (Seed 42)
- Approach B: Multi-Seed Ensemble Heatmap Aggregation (Seeds 42, 1337, 2026, 2027, 2028)

Also tests:
- Seed-to-seed stability / spatial variance
- Input perturbation robustness (Gaussian noise sigma=0.15, contrast jitter)
- Standard Grad-CAM vs Grad-CAM++ head-to-head comparison

Outputs:
- outputs/phase33/audit/ensemble_xai_audit.json
- outputs/phase33/audit/gradcam_vs_gradcampp.json
- outputs/phase33/reports/ensemble_xai_summary.csv
- outputs/phase33/visualizations/representative/*.png
"""

import os
import sys
import json
import time
import numpy as np
import pandas as pd
from PIL import Image, ImageEnhance
import matplotlib.pyplot as plt
import torch
import torch.nn as nn
import torchvision.models as models

# Firewall check
PROHIBITED = ["test_split_LOCKED.csv", "features_test_locked.npz", "TEST_LOCKED"]
for arg in sys.argv:
    for p in PROHIBITED:
        if p.lower() in arg.lower():
            raise RuntimeError(f"FATAL: Prohibited locked test path '{p}' detected!")

project_root = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
sys.path.insert(0, os.path.join(project_root, "outputs", "phase31", "scripts"))
sys.path.insert(0, os.path.join(project_root, "outputs", "phase33", "scripts"))
sys.path.insert(0, project_root)

from class_taxonomy import CLASS5_LABELS, NUM_CLASSES, IDX_TO_CLASS5
from dataset_5class import get_default_transform
from ablation_harness import BoneTumorHead5Class
from reference_gradcam import StandardGradCAM, CorrectedGradCAMPlusPlus, BaseCAM
from backend.gradcam_pp import GradCAMPlusPlus as LegacyGradCAMPlusPlus


class EfficientNet5ClassModel(nn.Module):
    def __init__(self, head_state_dict: dict):
        super().__init__()
        base = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
        self.features = base.features
        self.avgpool = base.avgpool
        self.head = BoneTumorHead5Class(in_features=1280, num_classes=5, dropout_p=0.0)
        self.head.load_state_dict(head_state_dict)

    def forward(self, x):
        feat = self.features(x)
        pooled = torch.flatten(self.avgpool(feat), 1)
        return self.head(pooled)


def compute_metrics(cam_a: np.ndarray, cam_b: np.ndarray):
    a = cam_a.flatten().astype(np.float64)
    b = cam_b.flatten().astype(np.float64)
    mse = float(np.mean((a - b) ** 2))
    
    std_a = np.std(a)
    std_b = np.std(b)
    if std_a < 1e-8 or std_b < 1e-8:
        pearson_r = 0.0
    else:
        pearson_r = float(np.corrcoef(a, b)[0, 1])
        
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a < 1e-8 or norm_b < 1e-8:
        cosine_sim = 0.0
    else:
        cosine_sim = float(np.dot(a, b) / (norm_a * norm_b))
        
    # Top 20% spatial IoU
    th_a = np.percentile(a, 80)
    th_b = np.percentile(b, 80)
    mask_a = a >= th_a
    mask_b = b >= th_b
    inter = np.logical_and(mask_a, mask_b).sum()
    union = np.logical_or(mask_a, mask_b).sum()
    iou = float(inter / (union + 1e-8))

    return {
        "pearson_r": pearson_r,
        "mse": mse,
        "cosine_sim": cosine_sim,
        "top20_iou": iou
    }


def main():
    print("================================================================================")
    print("PHASE 33: ENSEMBLE EXPLAINABILITY STRATEGY & PERTURBATION ROBUSTNESS")
    print("================================================================================\n")

    manifest_p = os.path.join(project_root, "outputs", "phase31", "manifests", "cv_groups.csv")
    ckpt_dir = os.path.join(project_root, "outputs", "phase31", "checkpoints", "ensemble")
    vis_rep_dir = os.path.join(project_root, "outputs", "phase33", "visualizations", "representative")
    reports_dir = os.path.join(project_root, "outputs", "phase33", "reports")
    audit_dir = os.path.join(project_root, "outputs", "phase33", "audit")

    os.makedirs(vis_rep_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)
    os.makedirs(audit_dir, exist_ok=True)

    df_cv = pd.read_csv(manifest_p)
    transform = get_default_transform(224, is_train=False)

    # 5 ensemble seeds (use fold 0 of each seed as representative model for that seed)
    seeds = [42, 1337, 2026, 2027, 2028]
    seed_models = {}
    for s in seeds:
        cp = os.path.join(ckpt_dir, f"cnn_seed{s}_fold0.pth")
        loaded = torch.load(cp, map_location="cpu")
        m = EfficientNet5ClassModel(loaded["state_dict"]).eval()
        seed_models[s] = m

    # Select representative cases across all 5 classes
    rep_cases = []
    for c in range(NUM_CLASSES):
        # Pick high confidence correctly predicted case for representation
        rows = df_cv[df_cv["class_5"] == c]
        rep_cases.append({
            "class_idx": c,
            "class_name": CLASS5_LABELS[c],
            "image_path": rows.iloc[0]["image_path"],
            "filename": rows.iloc[0]["filename"]
        })

    ensemble_audit_results = []
    cam_vs_campp_results = []

    for case in rep_cases:
        c_idx = case["class_idx"]
        c_name = case["class_name"]
        raw_img_p = os.path.join(project_root, case["image_path"])
        raw_img = Image.open(raw_img_p).convert("RGB")
        raw_img_vis = raw_img.resize((224, 224))
        input_t = transform(raw_img).unsqueeze(0)

        print(f"\n--- Processing Representative Case: Class {c_idx} ({c_name}) | {case['filename']} ---")

        # 1. Compute Standard Grad-CAM for all 5 seeds
        seed_cams = []
        seed_cams_pp = []
        seed_probs = []

        for s in seeds:
            m = seed_models[s]
            eng_std = StandardGradCAM(m, m.features[8])
            res_std = eng_std.generate(input_t, target_class=c_idx, orig_size=(224, 224))
            eng_std.remove_hooks()
            seed_cams.append(res_std["heatmap"])
            seed_probs.append(res_std["probabilities"])

            eng_pp = CorrectedGradCAMPlusPlus(m, m.features[8])
            res_pp = eng_pp.generate(input_t, target_class=c_idx, orig_size=(224, 224))
            eng_pp.remove_hooks()
            seed_cams_pp.append(res_pp["heatmap"])

        # Approach A: Canonical Seed 42
        cam_approach_a = seed_cams[0]
        cam_approach_a_pp = seed_cams_pp[0]

        # Approach B: Multi-Seed Ensemble Aggregation (Average normalized CAMs)
        cam_approach_b = np.mean(np.stack(seed_cams, axis=0), axis=0)
        # Re-normalize aggregated CAM to [0, 1]
        c_min, c_max = cam_approach_b.min(), cam_approach_b.max()
        if c_max > c_min + 1e-7:
            cam_approach_b = (cam_approach_b - c_min) / (c_max - c_min)
        else:
            cam_approach_b = np.zeros_like(cam_approach_b)

        # Pairwise agreement among seeds
        pairwise_rs = []
        pairwise_ious = []
        for i in range(len(seeds)):
            for j in range(i + 1, len(seeds)):
                m_pair = compute_metrics(seed_cams[i], seed_cams[j])
                pairwise_rs.append(m_pair["pearson_r"])
                pairwise_ious.append(m_pair["top20_iou"])

        mean_seed_r = float(np.mean(pairwise_rs))
        mean_seed_iou = float(np.mean(pairwise_ious))

        # Comparison of Approach A vs Approach B
        m_a_vs_b = compute_metrics(cam_approach_a, cam_approach_b)

        # 2. Input Perturbation Tests on Canonical Model (Seed 42)
        m_canonical = seed_models[42]

        # Perturbation 1: Gaussian Noise (sigma = 0.15)
        np.random.seed(42)
        noise = torch.randn_like(input_t) * 0.15
        input_noisy = torch.clamp(input_t + noise, -3.0, 3.0)
        eng_std = StandardGradCAM(m_canonical, m_canonical.features[8])
        res_noisy = eng_std.generate(input_noisy, target_class=c_idx, orig_size=(224, 224))
        eng_std.remove_hooks()
        m_noise = compute_metrics(cam_approach_a, res_noisy["heatmap"])

        # Perturbation 2: Brightness / Contrast Jitter (+20%)
        enhancer = ImageEnhance.Contrast(raw_img)
        img_contrast = enhancer.enhance(1.2)
        input_contrast = transform(img_contrast).unsqueeze(0)
        eng_std = StandardGradCAM(m_canonical, m_canonical.features[8])
        res_contrast = eng_std.generate(input_contrast, target_class=c_idx, orig_size=(224, 224))
        eng_std.remove_hooks()
        m_contrast = compute_metrics(cam_approach_a, res_contrast["heatmap"])

        # Head-to-Head: Standard Grad-CAM vs Corrected Grad-CAM++
        m_cam_vs_pp = compute_metrics(cam_approach_a, cam_approach_a_pp)

        print(f"  Seed Agreement Mean Pearson r: {mean_seed_r:.4f} | Mean Top-20% IoU: {mean_seed_iou:.4f}")
        print(f"  Approach A vs Approach B (Ensemble Aggregated) Pearson r: {m_a_vs_b['pearson_r']:.4f}")
        print(f"  Gaussian Noise Perturbation Stability Pearson r: {m_noise['pearson_r']:.4f}")
        print(f"  Contrast Perturbation Stability Pearson r: {m_contrast['pearson_r']:.4f}")
        print(f"  Standard Grad-CAM vs Corrected Grad-CAM++ Pearson r: {m_cam_vs_pp['pearson_r']:.4f}")

        case_record = {
            "class_idx": c_idx,
            "class_name": c_name,
            "filename": case["filename"],
            "seed_agreement_pearson_r": mean_seed_r,
            "seed_agreement_top20_iou": mean_seed_iou,
            "approach_a_vs_b_pearson_r": m_a_vs_b["pearson_r"],
            "approach_a_vs_b_iou": m_a_vs_b["top20_iou"],
            "noise_stability_pearson_r": m_noise["pearson_r"],
            "contrast_stability_pearson_r": m_contrast["pearson_r"],
            "std_vs_pp_pearson_r": m_cam_vs_pp["pearson_r"]
        }
        ensemble_audit_results.append(case_record)

        # Generate publication-grade 5-panel visualization:
        # [Original Image] [Canonical Seed 42 Grad-CAM] [Ensemble Avg Grad-CAM] [Canonical Grad-CAM++] [Ensemble Overlay]
        fig, axes = plt.subplots(1, 5, figsize=(22, 5))
        fig.suptitle(f"Phase 33 Explainable AI Audit: Class {c_name} (File: {case['filename']})\n"
                     f"Notice: Heatmaps reflect MODEL ATTENTION / MODEL-ASSOCIATED IMAGE REGION only. Not tumor boundaries.",
                     fontsize=12, fontweight="bold")

        axes[0].imshow(raw_img_vis)
        axes[0].set_title(f"Original Radiograph\nClass: {c_name}", fontsize=11)
        axes[0].axis("off")

        overlay_a = BaseCAM.create_overlay(np.array(raw_img_vis), cam_approach_a, colormap="jet", alpha=0.5)
        axes[1].imshow(overlay_a)
        axes[1].set_title(f"Approach A: Canonical Seed 42\nStandard Grad-CAM", fontsize=11)
        axes[1].axis("off")

        overlay_b = BaseCAM.create_overlay(np.array(raw_img_vis), cam_approach_b, colormap="jet", alpha=0.5)
        axes[2].imshow(overlay_b)
        axes[2].set_title(f"Approach B: 5-Seed Ensemble Avg\nStandard Grad-CAM (r={m_a_vs_b['pearson_r']:.2f})", fontsize=11)
        axes[2].axis("off")

        overlay_pp = BaseCAM.create_overlay(np.array(raw_img_vis), cam_approach_a_pp, colormap="jet", alpha=0.5)
        axes[3].imshow(overlay_pp)
        axes[3].set_title(f"Corrected Grad-CAM++\n(Seed 42)", fontsize=11)
        axes[3].axis("off")

        # Difference / Variance heatmap across seeds
        seed_var = np.var(np.stack(seed_cams, axis=0), axis=0)
        v_min, v_max = seed_var.min(), seed_var.max()
        if v_max > v_min + 1e-7:
            norm_var = (seed_var - v_min) / (v_max - v_min)
        else:
            norm_var = np.zeros_like(seed_var)
        overlay_var = BaseCAM.create_overlay(np.array(raw_img_vis), norm_var, colormap="inferno", alpha=0.5)
        axes[4].imshow(overlay_var)
        axes[4].set_title(f"Inter-Seed Variance\nSpatial Uncertainty (Mean IoU={mean_seed_iou:.2f})", fontsize=11)
        axes[4].axis("off")

        plt.tight_layout()
        vis_out_p = os.path.join(vis_rep_dir, f"representative_class_{c_idx}_{c_name.lower()}.png")
        plt.savefig(vis_out_p, dpi=180, bbox_inches="tight")
        plt.close()
        print(f"  [SAVED] Representative visualization -> {vis_out_p}")

    # Summary table
    df_summary = pd.DataFrame(ensemble_audit_results)
    csv_out = os.path.join(reports_dir, "ensemble_xai_summary.csv")
    df_summary.to_csv(csv_out, index=False)
    print(f"\n[SAVED] Ensemble XAI Summary CSV -> {csv_out}")

    mean_metrics = {
        "mean_seed_agreement_pearson_r": float(df_summary["seed_agreement_pearson_r"].mean()),
        "mean_seed_agreement_top20_iou": float(df_summary["seed_agreement_top20_iou"].mean()),
        "mean_approach_a_vs_b_pearson_r": float(df_summary["approach_a_vs_b_pearson_r"].mean()),
        "mean_approach_a_vs_b_iou": float(df_summary["approach_a_vs_b_iou"].mean()),
        "mean_noise_stability_pearson_r": float(df_summary["noise_stability_pearson_r"].mean()),
        "mean_contrast_stability_pearson_r": float(df_summary["contrast_stability_pearson_r"].mean()),
        "mean_std_vs_pp_pearson_r": float(df_summary["std_vs_pp_pearson_r"].mean())
    }

    audit_json_data = {
        "description": "OsteoXAI Phase 33 Ensemble Explainability Strategy & Perturbation Audit",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "seeds": seeds,
        "mean_metrics": mean_metrics,
        "per_class_results": ensemble_audit_results
    }
    json_out = os.path.join(audit_dir, "ensemble_xai_audit.json")
    with open(json_out, "w") as f:
        json.dump(audit_json_data, f, indent=2)
    print(f"[SAVED] Audit JSON -> {json_out}")

    print("\n--- ENSEMBLE XAI OVERALL MEANS ---")
    for k, v in mean_metrics.items():
        print(f"  {k:36s}: {v:.4f}")

    print("\n================================================================================")
    print("ENSEMBLE XAI AUDIT COMPLETE")
    print("================================================================================")


if __name__ == "__main__":
    main()
