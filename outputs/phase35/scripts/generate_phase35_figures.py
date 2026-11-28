"""
OsteoXAI Phase 35: Publication-Quality Scientific Visualization Engine
Generates 10 standardized publication figures and detailed misclassification panels
from the large-scale evaluation results (N = 300 radiographs).

MANDATORY REGULATORY AND SCIENTIFIC DISCLOSURES:
- Prominently displays: "MODEL ATTENTION — NOT A TUMOR SEGMENTATION"
- No fabricated lesion boundaries or hypothetical bounding boxes.
- Strictly observational language in captions and chart annotations.
"""

import os
import sys
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from PIL import Image
from scipy import stats
import torch
import torch.nn as nn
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

REPORTS_DIR = os.path.join(PROJECT_ROOT, "outputs", "phase35", "reports")
AUDIT_DIR = os.path.join(PROJECT_ROOT, "outputs", "phase35", "audit")
FIG_DIR = os.path.join(PROJECT_ROOT, "outputs", "phase35", "figures")
MISC_DIR = os.path.join(FIG_DIR, "misclassified")

EVAL_CSV_P = os.path.join(REPORTS_DIR, "xai_cohort_evaluation_results.csv")
DISAMBIG_CSV_P = os.path.join(REPORTS_DIR, "xai_target_disambiguation_pairs.csv")
PERTURB_CSV_P = os.path.join(REPORTS_DIR, "xai_perturbation_results.csv")
METRICS_JSON_P = os.path.join(AUDIT_DIR, "xai_cohort_metrics.json")
COHORT_MANIFEST_P = os.path.join(REPORTS_DIR, "evaluation_cohort_manifest.csv")
CKPT_DIR = os.path.join(PROJECT_ROOT, "outputs", "phase31", "checkpoints", "ensemble")

CLASS_COLORS = {
    "NORMAL": "#2b5c8f",
    "BENIGN": "#2e7d32",
    "OSTEOSARCOMA": "#c62828",
    "EWING": "#d84315",
    "CHONDROSARCOMA": "#6a1b9a"
}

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


def plot_fig1(df_eval):
    """Figure 1: Distribution of inter-seed CAM correlation."""
    plt.figure(figsize=(9, 5), dpi=300)
    vals = df_eval["inter_seed_mean_r"].dropna()
    mean_val = float(np.mean(vals))
    med_val = float(np.median(vals))

    n, bins, patches = plt.hist(vals, bins=35, color="#1976d2", alpha=0.75, edgecolor="black", density=True)
    
    # Kernel Density Estimate
    from scipy.stats import gaussian_kde
    kde = gaussian_kde(vals)
    x_grid = np.linspace(min(vals), 1.0, 200)
    plt.plot(x_grid, kde(x_grid), color="#0d47a1", lw=2.5, label="Empirical Density (KDE)")

    plt.axvline(mean_val, color="#d32f2f", linestyle="--", lw=2, label=f"Cohort Mean: {mean_val:.3f}")
    plt.axvline(med_val, color="#388e3c", linestyle="-.", lw=2, label=f"Cohort Median: {med_val:.3f}")

    plt.title("Figure 1: Distribution of Inter-Seed CAM Correlation (N = 300)\n"
              "NOTICE: MODEL ATTENTION — NOT A TUMOR SEGMENTATION", fontsize=11, fontweight="bold")
    plt.xlabel("Pairwise Inter-Seed Pearson Correlation (r)", fontsize=10)
    plt.ylabel("Probability Density", fontsize=10)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.legend(frameon=True, facecolor="white", edgecolor="none")
    plt.tight_layout()
    out_p = os.path.join(FIG_DIR, "fig1_inter_seed_correlation_dist.png")
    plt.savefig(out_p)
    plt.close()
    print(f"[SAVED] {out_p}")


def plot_fig2(df_eval):
    """Figure 2: Inter-seed agreement by class (Boxplots: Pearson r & Top-20% IoU)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5), dpi=300)

    classes = CLASS5_LABELS
    r_data = [df_eval[df_eval["true_class_name"] == c]["inter_seed_mean_r"].dropna().values for c in classes]
    iou_data = [df_eval[df_eval["true_class_name"] == c]["inter_seed_mean_iou"].dropna().values for c in classes]

    box_colors = [CLASS_COLORS[c] for c in classes]

    # Panel A: Pearson r
    bp1 = ax1.boxplot(r_data, tick_labels=classes, patch_artist=True, notch=True,
                      medianprops=dict(color="black", lw=2),
                      boxprops=dict(alpha=0.75))
    for patch, col in zip(bp1['boxes'], box_colors):
        patch.set_facecolor(col)
    ax1.set_title("A. Inter-Seed Pearson Correlation by Class", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Pairwise Pearson Correlation (r)", fontsize=10)
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.tick_params(axis='x', rotation=15)

    # Panel B: Top-20% Spatial IoU
    bp2 = ax2.boxplot(iou_data, tick_labels=classes, patch_artist=True, notch=True,
                      medianprops=dict(color="black", lw=2),
                      boxprops=dict(alpha=0.75))
    for patch, col in zip(bp2['boxes'], box_colors):
        patch.set_facecolor(col)
    ax2.set_title("B. Inter-Seed Top-20% Spatial IoU by Class\n(Flat/zero-variance maps explicitly excluded as NaN)", fontsize=11, fontweight="bold")
    ax2.set_ylabel("Spatial Top-20% Overlap (IoU)", fontsize=10)
    ax2.grid(True, linestyle=":", alpha=0.6)
    ax2.tick_params(axis='x', rotation=15)

    fig.suptitle("Figure 2: Explanation Stability Across Diagnostic Classes (N = 300)\n"
                 "NOTICE: MODEL ATTENTION — NOT A TUMOR SEGMENTATION", fontsize=12, fontweight="bold")
    plt.tight_layout()
    out_p = os.path.join(FIG_DIR, "fig2_inter_seed_agreement_by_class.png")
    plt.savefig(out_p)
    plt.close()
    print(f"[SAVED] {out_p}")


def plot_fig3(df_eval):
    """Figure 3: CAM zero-variance rate across the 5 classes."""
    plt.figure(figsize=(9, 5), dpi=300)
    classes = CLASS5_LABELS
    rates_ens = [float(df_eval[df_eval["true_class_name"] == c]["cam_mean_is_zero_var"].mean() * 100) for c in classes]
    rates_s42 = [float(df_eval[df_eval["true_class_name"] == c]["seed42_zero_var"].mean() * 100) for c in classes]

    x = np.arange(len(classes))
    width = 0.35

    plt.bar(x - width/2, rates_ens, width, label="Ensemble Mean CAM", color="#1976d2", alpha=0.85, edgecolor="black")
    plt.bar(x + width/2, rates_s42, width, label="Canonical Seed 42 CAM", color="#f57c00", alpha=0.85, edgecolor="black")

    for i in range(len(classes)):
        plt.text(x[i] - width/2, rates_ens[i] + 0.8, f"{rates_ens[i]:.1f}%", ha="center", fontsize=9, fontweight="bold")
        plt.text(x[i] + width/2, rates_s42[i] + 0.8, f"{rates_s42[i]:.1f}%", ha="center", fontsize=9, fontweight="bold")

    plt.title("Figure 3: CAM Zero-Variance / Flat Map Rate Across Diagnostic Classes\n"
              "NOTICE: MODEL ATTENTION — NOT A TUMOR SEGMENTATION", fontsize=11, fontweight="bold")
    plt.xlabel("Diagnostic Class", fontsize=10)
    plt.ylabel("Zero-Variance Rate (%)", fontsize=10)
    plt.xticks(x, classes)
    plt.ylim(0, max(max(rates_ens), max(rates_s42)) + 12)
    plt.grid(True, linestyle=":", alpha=0.6, axis="y")
    plt.legend(frameon=True, facecolor="white")
    plt.tight_layout()
    out_p = os.path.join(FIG_DIR, "fig3_cam_zero_variance_by_class.png")
    plt.savefig(out_p)
    plt.close()
    print(f"[SAVED] {out_p}")


def plot_fig4(df_perturb):
    """Figure 4: Perturbation explanation stability by perturbation type."""
    plt.figure(figsize=(10, 5), dpi=300)
    perts = df_perturb["perturbation"].unique()
    clean_labels = [p.replace("_", " ").replace("plus", "+") for p in perts]

    mean_rs = [float(df_perturb[df_perturb["perturbation"] == p]["cam_pearson_r"].mean()) for p in perts]
    std_rs = [float(df_perturb[df_perturb["perturbation"] == p]["cam_pearson_r"].std()) for p in perts]

    bars = plt.bar(range(len(perts)), mean_rs, yerr=std_rs, capsize=5, color="#00796b", alpha=0.85, edgecolor="black")
    for bar, m in zip(bars, mean_rs):
        plt.text(bar.get_x() + bar.get_width()/2, m/2, f"r = {m:.3f}", ha="center", va="center", color="white", fontweight="bold", fontsize=10)

    plt.title("Figure 4: Explanation Stability Across Physical Perturbations (Seed 42, N = 300)\n"
              "NOTICE: MODEL ATTENTION — NOT A TUMOR SEGMENTATION", fontsize=11, fontweight="bold")
    plt.xlabel("Perturbation Type", fontsize=10)
    plt.ylabel("CAM Pearson Correlation vs Original (r)", fontsize=10)
    plt.xticks(range(len(perts)), clean_labels, rotation=15)
    plt.ylim(0, 1.05)
    plt.grid(True, linestyle=":", alpha=0.6, axis="y")
    plt.tight_layout()
    out_p = os.path.join(FIG_DIR, "fig4_perturbation_explanation_stability.png")
    plt.savefig(out_p)
    plt.close()
    print(f"[SAVED] {out_p}")


def plot_fig5(df_perturb):
    """Figure 5: Prediction stability vs explanation stability."""
    plt.figure(figsize=(8.5, 5.5), dpi=300)
    
    # Absolute probability change vs CAM correlation
    abs_delta = np.abs(df_perturb["prob_delta"].values)
    cam_r = df_perturb["cam_pearson_r"].values
    flipped = df_perturb["prediction_flipped"].values

    plt.scatter(abs_delta[~flipped], cam_r[~flipped], color="#1976d2", alpha=0.35, s=25, label="Prediction Unchanged")
    plt.scatter(abs_delta[flipped], cam_r[flipped], color="#d32f2f", alpha=0.75, s=35, marker="^", label="Prediction Flipped")

    plt.title("Figure 5: Prediction Stability vs Explanation Stability Under Perturbation\n"
              "NOTICE: MODEL ATTENTION — NOT A TUMOR SEGMENTATION", fontsize=11, fontweight="bold")
    plt.xlabel("Absolute Softmax Probability Delta (|Δp|)", fontsize=10)
    plt.ylabel("CAM Pearson Correlation (r)", fontsize=10)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.legend(frameon=True, facecolor="white")
    plt.tight_layout()
    out_p = os.path.join(FIG_DIR, "fig5_prediction_vs_explanation_stability.png")
    plt.savefig(out_p)
    plt.close()
    print(f"[SAVED] {out_p}")


def plot_fig6(df_eval):
    """Figure 6: Prediction confidence vs CAM stability."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5), dpi=300)

    conf = df_eval["max_confidence"].values
    entropy = df_eval["prediction_entropy"].values
    cam_r = df_eval["inter_seed_mean_r"].values

    # Panel A: Max Confidence vs Inter-Seed r
    ax1.scatter(conf, cam_r, color="#388e3c", alpha=0.55, s=30, edgecolor="none")
    # Linear trendline
    slope, intercept, r_val, p_val, _ = stats.linregress(conf, cam_r)
    x_vals = np.linspace(min(conf), max(conf), 100)
    ax1.plot(x_vals, slope * x_vals + intercept, color="#d32f2f", lw=2,
             label=f"Linear Trend (r = {r_val:.3f}, p = {p_val:.1e})")
    ax1.set_title("A. Max Softmax Probability vs Inter-Seed CAM r", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Prediction Max Confidence (Softmax Probability)", fontsize=10)
    ax1.set_ylabel("Pairwise Inter-Seed CAM r", fontsize=10)
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend(frameon=True)

    # Panel B: Prediction Entropy vs Inter-Seed r
    ax2.scatter(entropy, cam_r, color="#7b1fa2", alpha=0.55, s=30, edgecolor="none")
    slope2, intercept2, r_val2, p_val2, _ = stats.linregress(entropy, cam_r)
    x_vals2 = np.linspace(min(entropy), max(entropy), 100)
    ax2.plot(x_vals2, slope2 * x_vals2 + intercept2, color="#d32f2f", lw=2,
             label=f"Linear Trend (r = {r_val2:.3f}, p = {p_val2:.1e})")
    ax2.set_title("B. Prediction Entropy vs Inter-Seed CAM r", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Prediction Shannon Entropy (nats)", fontsize=10)
    ax2.set_ylabel("Pairwise Inter-Seed CAM r", fontsize=10)
    ax2.grid(True, linestyle=":", alpha=0.6)
    ax2.legend(frameon=True)

    fig.suptitle("Figure 6: Prediction Confidence vs Explanation Stability (N = 300)\n"
                 "NOTICE: MODEL ATTENTION — NOT A TUMOR SEGMENTATION", fontsize=12, fontweight="bold")
    plt.tight_layout()
    out_p = os.path.join(FIG_DIR, "fig6_confidence_vs_cam_stability.png")
    plt.savefig(out_p)
    plt.close()
    print(f"[SAVED] {out_p}")


def plot_fig7(df_eval):
    """Figure 7: Ewing-specific forensic distribution."""
    plt.figure(figsize=(9, 5), dpi=300)
    ewing_df = df_eval[df_eval["true_class_name"] == "EWING"]

    r_correct = ewing_df[ewing_df["is_correct"]]["inter_seed_mean_r"].dropna()
    r_incorrect = ewing_df[~ewing_df["is_correct"]]["inter_seed_mean_r"].dropna()

    plt.hist([r_correct, r_incorrect], bins=15, color=["#2e7d32", "#c62828"],
             label=[f"Correct Ewing Predictions (n={len(r_correct)})",
                    f"Misclassified Ewing Cases (n={len(r_incorrect)})"],
             alpha=0.8, edgecolor="black", stacked=True)

    zero_var_n = int(ewing_df["cam_mean_is_zero_var"].sum())
    plt.title(f"Figure 7: Ewing Sarcoma CAM Stability Distribution (N = {len(ewing_df)})\n"
              f"Zero-Variance Rate: {zero_var_n}/{len(ewing_df)} ({zero_var_n/len(ewing_df)*100:.1f}%) | NOTICE: MODEL ATTENTION — NOT A TUMOR SEGMENTATION",
              fontsize=11, fontweight="bold")
    plt.xlabel("Pairwise Inter-Seed Pearson Correlation (r)", fontsize=10)
    plt.ylabel("Case Count", fontsize=10)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.legend(frameon=True, facecolor="white")
    plt.tight_layout()
    out_p = os.path.join(FIG_DIR, "fig7_ewing_stability_distribution.png")
    plt.savefig(out_p)
    plt.close()
    print(f"[SAVED] {out_p}")


def plot_fig8(df_eval):
    """Figure 8: Correct vs incorrect explanation stability."""
    plt.figure(figsize=(9, 5.5), dpi=300)
    strata = ["CORRECT_HIGH_CONF", "CORRECT_LOW_CONF", "INCORRECT_HIGH_CONF", "INCORRECT_LOW_CONF"]
    labels = ["Correct\nHigh-Conf (p≥0.7)", "Correct\nLow-Conf (p<0.7)", "Incorrect\nHigh-Conf (p≥0.7)", "Incorrect\nLow-Conf (p<0.7)"]
    colors = ["#2e7d32", "#81c784", "#c62828", "#e57373"]

    data = [df_eval[df_eval["confidence_stratum"] == s]["inter_seed_mean_r"].dropna().values for s in strata]
    counts = [len(d) for d in data]

    bp = plt.boxplot(data, tick_labels=[f"{l}\n(n={c})" for l, c in zip(labels, counts)], patch_artist=True, notch=True,
                     medianprops=dict(color="black", lw=2),
                     boxprops=dict(alpha=0.8))
    for patch, col in zip(bp['boxes'], colors):
        patch.set_facecolor(col)

    plt.title("Figure 8: Explanation Stability Across Prediction Error Strata (N = 300)\n"
              "NOTICE: MODEL ATTENTION — NOT A TUMOR SEGMENTATION", fontsize=11, fontweight="bold")
    plt.ylabel("Pairwise Inter-Seed Pearson Correlation (r)", fontsize=10)
    plt.grid(True, linestyle=":", alpha=0.6, axis="y")
    plt.tight_layout()
    out_p = os.path.join(FIG_DIR, "fig8_correct_vs_incorrect_stability.png")
    plt.savefig(out_p)
    plt.close()
    print(f"[SAVED] {out_p}")


def plot_fig9(df_disambig):
    """Figure 9: Target-class disambiguation matrix (5x5)."""
    plt.figure(figsize=(8, 6.5), dpi=300)
    classes = CLASS5_LABELS
    matrix = np.ones((NUM_CLASSES, NUM_CLASSES), dtype=np.float64)

    for i in range(NUM_CLASSES):
        for j in range(NUM_CLASSES):
            if i == j:
                matrix[i, j] = 1.0
            else:
                c_min = min(i, j)
                c_max = max(i, j)
                pair_name = f"{CLASS5_LABELS[c_min]} vs {CLASS5_LABELS[c_max]}"
                sub = df_disambig[df_disambig["pair_name"] == pair_name]
                if len(sub) > 0:
                    matrix[i, j] = float(sub["pearson_r"].mean())

    im = plt.imshow(matrix, cmap="RdBu_r", vmin=-1.0, vmax=1.0)
    cbar = plt.colorbar(im, fraction=0.046, pad=0.04)
    cbar.set_label("Mean Pairwise CAM Correlation (r)", fontsize=10)

    for i in range(NUM_CLASSES):
        for j in range(NUM_CLASSES):
            val = matrix[i, j]
            color = "white" if abs(val) > 0.55 else "black"
            plt.text(j, i, f"{val:.2f}", ha="center", va="center", color=color, fontweight="bold", fontsize=10)

    plt.xticks(range(NUM_CLASSES), classes, rotation=25)
    plt.yticks(range(NUM_CLASSES), classes)
    plt.title("Figure 9: Target-Class Disambiguation Matrix (Mean Pairwise CAM r)\n"
              "NOTICE: MODEL ATTENTION — NOT A TUMOR SEGMENTATION", fontsize=11, fontweight="bold")
    plt.tight_layout()
    out_p = os.path.join(FIG_DIR, "fig9_target_class_disambiguation_matrix.png")
    plt.savefig(out_p)
    plt.close()
    print(f"[SAVED] {out_p}")


def generate_fig10_and_misclassifications(df_eval, df_cohort):
    """Generates Figure 10 (representative panels) and specialized misclassification panels."""
    print("\n--- Generating Representative and Misclassification Image Panels ---")

    # Load base backbone once
    base_model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT).eval()
    base_features = base_model.features
    base_avgpool = base_model.avgpool
    transform = get_default_transform(224, is_train=False)

    # Figure 10: 1 Representative per class (5 rows x 4 columns)
    fig = plt.figure(figsize=(18, 20), dpi=300)
    gs = fig.add_gridspec(NUM_CLASSES, 4, width_ratios=[1, 1.2, 1, 1])

    fig.suptitle("Figure 10: Representative Five-Class Multimodal Explanation Panels\n"
                 "MANDATORY NOTICE: MODEL ATTENTION — NOT A TUMOR SEGMENTATION\n"
                 "Heatmaps reflect gradient-weighted feature representations, NOT anatomical lesion boundaries.",
                 fontsize=13, fontweight="bold", y=0.99)

    for c in range(NUM_CLASSES):
        c_name = CLASS5_LABELS[c]
        # Pick high-confidence correct case for representative panel
        sub = df_eval[(df_eval["true_class_name"] == c_name) & (df_eval["is_correct"])]
        if len(sub) == 0:
            sub = df_eval[df_eval["true_class_name"] == c_name]
        row_eval = sub.sort_values(by="max_confidence", ascending=False).iloc[0]
        row_cohort = df_cohort[df_cohort["filename"] == row_eval["filename"]].iloc[0]

        fold_idx = int(row_eval["fold"])
        seed_models = {}
        for s in SEEDS:
            ckpt_p = os.path.join(CKPT_DIR, f"cnn_seed{s}_fold{fold_idx}.pth")
            loaded = torch.load(ckpt_p, map_location="cpu")
            m = EfficientNet5ClassModel(base_features, base_avgpool, loaded["state_dict"]).eval()
            seed_models[s] = m

        ens_exp = EnsembleGradCAM(seed_models)
        img_p = os.path.join(PROJECT_ROOT, row_cohort["image_path"])
        raw_img = Image.open(img_p).convert("RGB")
        raw_vis = raw_img.resize((224, 224))
        input_t = transform(raw_img).unsqueeze(0)

        res_ens = ens_exp.generate_ensemble(input_t, target_class=c, orig_size=(224, 224))
        cam_mean = res_ens["cam_mean"]
        cam_std = res_ens["cam_std"]

        # Overlay
        overlay_mean = CorrectedGradCAM.create_overlay(raw_vis, cam_mean, colormap="jet", alpha=0.50)

        probs = [row_eval["prob_normal"], row_eval["prob_benign"], row_eval["prob_osteosarcoma"], row_eval["prob_ewing"], row_eval["prob_chondrosarcoma"]]

        # Panel 1: Original
        ax0 = fig.add_subplot(gs[c, 0])
        ax0.imshow(raw_vis)
        ax0.set_title(f"True: {c_name}\n({row_eval['filename']})", fontsize=10, fontweight="bold")
        ax0.axis("off")

        # Panel 2: Probabilities
        ax1 = fig.add_subplot(gs[c, 1])
        b_colors = [CLASS_COLORS[cn] for cn in CLASS5_LABELS]
        bars = ax1.barh(CLASS5_LABELS, probs, color=b_colors, alpha=0.85, edgecolor="black")
        ax1.set_xlim(0, 1.05)
        ax1.set_title(f"Predicted: {row_eval['predicted_class_name']} ({row_eval['max_confidence']*100:.1f}%)", fontsize=10, fontweight="bold")
        ax1.grid(True, linestyle=":", alpha=0.5, axis="x")
        for bar in bars:
            w = bar.get_width()
            ax1.text(w + 0.02, bar.get_y() + bar.get_height()/2, f"{w*100:.1f}%", va="center", fontsize=8)

        # Panel 3: Ensemble Mean Attention
        ax2 = fig.add_subplot(gs[c, 2])
        ax2.imshow(overlay_mean)
        ax2.set_title("Ensemble Mean Attention\n(Jet Overlay)", fontsize=10, fontweight="bold")
        ax2.axis("off")

        # Panel 4: Spatial Uncertainty (Std)
        ax3 = fig.add_subplot(gs[c, 3])
        im_std = ax3.imshow(cam_std, cmap="inferno", vmin=0, vmax=0.25)
        ax3.set_title(f"Inter-Seed Epistemic Std\n(Mean Std: {row_eval['spatial_std_mean']:.3f})", fontsize=10, fontweight="bold")
        ax3.axis("off")

    plt.tight_layout(rect=[0, 0, 1, 0.97])
    out_p = os.path.join(FIG_DIR, "fig10_representative_five_class_panels.png")
    plt.savefig(out_p)
    plt.close()
    print(f"[SAVED] {out_p}")

    # ==========================================================================
    # MISCLASSIFICATION FORENSIC PANELS (Strict Observational Terminology)
    # ==========================================================================
    os.makedirs(MISC_DIR, exist_ok=True)
    misc_cases = [
        ("False_Ewing_as_Benign", "EWING", "BENIGN"),
        ("False_Chondrosarcoma_as_Benign", "CHONDROSARCOMA", "BENIGN"),
        ("False_Osteosarcoma_as_Benign", "OSTEOSARCOMA", "BENIGN"),
        ("Benign_as_Normal", "BENIGN", "NORMAL"),
        ("Normal_as_Benign", "NORMAL", "BENIGN")
    ]

    for panel_name, true_c, pred_c in misc_cases:
        sub = df_eval[(df_eval["true_class_name"] == true_c) & (df_eval["predicted_class_name"] == pred_c)]
        if len(sub) == 0:
            continue
        row_eval = sub.sort_values(by="max_confidence", ascending=False).iloc[0]
        row_cohort = df_cohort[df_cohort["filename"] == row_eval["filename"]].iloc[0]

        fold_idx = int(row_eval["fold"])
        seed_models = {}
        for s in SEEDS:
            ckpt_p = os.path.join(CKPT_DIR, f"cnn_seed{s}_fold{fold_idx}.pth")
            loaded = torch.load(ckpt_p, map_location="cpu")
            m = EfficientNet5ClassModel(base_features, base_avgpool, loaded["state_dict"]).eval()
            seed_models[s] = m

        ens_exp = EnsembleGradCAM(seed_models)
        img_p = os.path.join(PROJECT_ROOT, row_cohort["image_path"])
        raw_img = Image.open(img_p).convert("RGB")
        raw_vis = raw_img.resize((224, 224))
        input_t = transform(raw_img).unsqueeze(0)

        # Generate CAM for predicted class and true class
        c_true_idx = CLASS5_LABELS.index(true_c)
        c_pred_idx = CLASS5_LABELS.index(pred_c)

        res_pred = ens_exp.generate_ensemble(input_t, target_class=c_pred_idx, orig_size=(224, 224))
        res_true = ens_exp.generate_ensemble(input_t, target_class=c_true_idx, orig_size=(224, 224))

        over_pred = CorrectedGradCAM.create_overlay(raw_vis, res_pred["cam_mean"], colormap="jet", alpha=0.50)
        over_true = CorrectedGradCAM.create_overlay(raw_vis, res_true["cam_mean"], colormap="jet", alpha=0.50)

        fig_m = plt.figure(figsize=(18, 4.5), dpi=300)
        gs_m = fig_m.add_gridspec(1, 4, width_ratios=[1, 1.2, 1, 1])

        fig_m.suptitle(f"Diagnostic Misclassification Audit: {true_c} Misclassified as {pred_c} ({row_eval['filename']})\n"
                       f"DISCLOSURE: MODEL ATTENTION — NOT A TUMOR SEGMENTATION. No lesion-level ground truth available.",
                       fontsize=11, fontweight="bold")

        # 1. Original
        ax0 = fig_m.add_subplot(gs_m[0, 0])
        ax0.imshow(raw_vis)
        ax0.set_title(f"True Diagnosis: {true_c}\nFile: {row_eval['filename']}", fontsize=10, fontweight="bold")
        ax0.axis("off")

        # 2. Probabilities
        ax1 = fig_m.add_subplot(gs_m[0, 1])
        probs = [row_eval["prob_normal"], row_eval["prob_benign"], row_eval["prob_osteosarcoma"], row_eval["prob_ewing"], row_eval["prob_chondrosarcoma"]]
        bars = ax1.barh(CLASS5_LABELS, probs, color=[CLASS_COLORS[cn] for cn in CLASS5_LABELS], alpha=0.85, edgecolor="black")
        ax1.set_xlim(0, 1.05)
        ax1.set_title(f"Model Prediction: {pred_c} ({row_eval['max_confidence']*100:.1f}%)\nTrue Class Prob: {probs[c_true_idx]*100:.1f}%", fontsize=9, fontweight="bold")
        for bar in bars:
            w = bar.get_width()
            ax1.text(w + 0.02, bar.get_y() + bar.get_height()/2, f"{w*100:.1f}%", va="center", fontsize=8)

        # 3. Predicted Class Attention
        ax2 = fig_m.add_subplot(gs_m[0, 2])
        ax2.imshow(over_pred)
        ax2.set_title(f"Attention Target: {pred_c} (Pred)\nObservational activation pattern", fontsize=9, fontweight="bold")
        ax2.axis("off")

        # 4. True Class Attention
        ax3 = fig_m.add_subplot(gs_m[0, 3])
        ax3.imshow(over_true)
        ax3.set_title(f"Attention Target: {true_c} (True)\nObservational activation pattern", fontsize=9, fontweight="bold")
        ax3.axis("off")

        plt.tight_layout()
        misc_out_p = os.path.join(MISC_DIR, f"misclassified_{panel_name}.png")
        plt.savefig(misc_out_p)
        plt.close()
        print(f"[SAVED] {misc_out_p}")


def main():
    print("================================================================================")
    print("PHASE 35: SCIENTIFIC FIGURE GENERATION & PUBLICATION PACKAGING")
    print("================================================================================\n")

    assert os.path.exists(EVAL_CSV_P), f"Missing evaluation CSV: {EVAL_CSV_P}"
    assert os.path.exists(DISAMBIG_CSV_P), f"Missing disambiguation CSV: {DISAMBIG_CSV_P}"
    assert os.path.exists(PERTURB_CSV_P), f"Missing perturbation CSV: {PERTURB_CSV_P}"
    assert os.path.exists(COHORT_MANIFEST_P), f"Missing cohort manifest: {COHORT_MANIFEST_P}"

    df_eval = pd.read_csv(EVAL_CSV_P)
    df_disambig = pd.read_csv(DISAMBIG_CSV_P)
    df_perturb = pd.read_csv(PERTURB_CSV_P)
    df_cohort = pd.read_csv(COHORT_MANIFEST_P)

    print(f"Loaded {len(df_eval)} cohort evaluations.")
    print(f"Loaded {len(df_disambig)} disambiguation pairs.")
    print(f"Loaded {len(df_perturb)} perturbation evaluations.")

    os.makedirs(FIG_DIR, exist_ok=True)
    os.makedirs(MISC_DIR, exist_ok=True)

    plot_fig1(df_eval)
    plot_fig2(df_eval)
    plot_fig3(df_eval)
    plot_fig4(df_perturb)
    plot_fig5(df_perturb)
    plot_fig6(df_eval)
    plot_fig7(df_eval)
    plot_fig8(df_eval)
    plot_fig9(df_disambig)
    generate_fig10_and_misclassifications(df_eval, df_cohort)

    print("\n================================================================================")
    print("ALL 10 PUBLICATION FIGURES & MISCLASSIFICATION PANELS COMPLETE")
    print("================================================================================\n")


if __name__ == "__main__":
    main()
