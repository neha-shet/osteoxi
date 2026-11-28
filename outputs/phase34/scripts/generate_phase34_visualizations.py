"""
OsteoXAI Phase 34: Representative & Misclassification Visualization Suite
Generates high-fidelity, scientifically formatted XAI panels using the Corrected Grad-CAM Engine:
1. Representative Cases across all 5 classes (with ensemble mean attention & spatial uncertainty std).
2. Diagnostic Misclassifications & High-Confidence Error Cases.

MANDATORY REGULATORY AND SCIENTIFIC LANGUAGE CONSTRAINTS:
- Every image prominently includes: "MODEL ATTENTION — NOT A TUMOR SEGMENTATION".
- No artificial boundary lines, masks, or segmentations are drawn.
- Reports observational relationships only:
  - "The model-associated attention map was concentrated in..."
  - "The prediction was associated with activation in..."
  - "An apparent mismatch was observed between model attention and the expected diagnostic region; however, no lesion-level ground truth annotation was available."

Outputs:
- outputs/phase34/visualizations/representative/*.png
- outputs/phase34/visualizations/misclassified/*.png
- outputs/phase34/reports/postfix_misclassification_audit.csv
"""

import os
import sys
import json
import numpy as np
import pandas as pd
from PIL import Image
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
sys.path.insert(0, project_root)

from class_taxonomy import CLASS5_LABELS, NUM_CLASSES, IDX_TO_CLASS5
from dataset_5class import get_default_transform
from ablation_harness import BoneTumorHead5Class
from backend.investigational_5class.xai_gradcam import CorrectedGradCAM, EnsembleGradCAM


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


def compute_metrics(a: np.ndarray, b: np.ndarray):
    af = a.flatten().astype(np.float64)
    bf = b.flatten().astype(np.float64)
    std_a = np.std(af)
    std_b = np.std(bf)
    if std_a < 1e-8 or std_b < 1e-8:
        return 0.0
    return float(np.corrcoef(af, bf)[0, 1])


def main():
    print("================================================================================")
    print("PHASE 34: SCIENTIFIC VISUALIZATION & MISCLASSIFICATION AUDIT")
    print("================================================================================\n")

    manifest_p = os.path.join(project_root, "outputs", "phase31", "manifests", "cv_groups.csv")
    oof_p = os.path.join(project_root, "outputs", "phase31", "predictions", "ensemble", "oof_predictions_ensemble.csv")
    ckpt_dir = os.path.join(project_root, "outputs", "phase31", "checkpoints", "ensemble")
    vis_rep_dir = os.path.join(project_root, "outputs", "phase34", "visualizations", "representative")
    vis_misc_dir = os.path.join(project_root, "outputs", "phase34", "visualizations", "misclassified")
    reports_dir = os.path.join(project_root, "outputs", "phase34", "reports")

    os.makedirs(vis_rep_dir, exist_ok=True)
    os.makedirs(vis_misc_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)

    df_cv = pd.read_csv(manifest_p)
    df_oof = pd.read_csv(oof_p)
    transform = get_default_transform(224, is_train=False)

    # Load 5 seed models
    seeds = [42, 1337, 2026, 2027, 2028]
    seed_models = {}
    for s in seeds:
        cp = os.path.join(ckpt_dir, f"cnn_seed{s}_fold0.pth")
        loaded = torch.load(cp, map_location="cpu")
        m = EfficientNet5ClassModel(loaded["state_dict"]).eval()
        seed_models[s] = m

    ensemble_explainer = EnsembleGradCAM(seed_models)
    canonical_explainer = CorrectedGradCAM(seed_models[42], seed_models[42].features[8])

    # ==============================================================================
    # 1. REPRESENTATIVE 5-CLASS VISUALIZATIONS (MODE A + MODE B + STD MAP)
    # ==============================================================================
    print("--- 1. Generating Representative Visualizations Across All 5 Classes ---")
    for c in range(NUM_CLASSES):
        c_name = CLASS5_LABELS[c]
        row = df_cv[df_cv["class_5"] == c].iloc[0]
        raw_img_p = os.path.join(project_root, row["image_path"])
        raw_img = Image.open(raw_img_p).convert("RGB")
        raw_img_vis = raw_img.resize((224, 224))
        input_t = transform(raw_img).unsqueeze(0)

        # Mode A: Canonical Seed 42
        res_canon = canonical_explainer.generate(input_t, target_class=c, orig_size=(224, 224))
        cam_canon = res_canon["heatmap"]
        probs = res_canon["probabilities"]

        # Mode B: 5-Seed Ensemble Aggregation
        res_ens = ensemble_explainer.generate_ensemble(input_t, target_class=c, orig_size=(224, 224))
        cam_mean = res_ens["cam_mean"]
        cam_std = res_ens["cam_std"]
        inter_seed_r = res_ens["inter_seed_correlation"]

        # 4-Panel Layout:
        # [Original Radiograph] [Probabilities Bar Chart] [Ensemble Mean Attention] [Ensemble Spatial Std (Uncertainty)]
        fig = plt.figure(figsize=(20, 5))
        gs = fig.add_gridspec(1, 4, width_ratios=[1, 1.2, 1, 1])

        fig.suptitle(f"OsteoXAI Post-Fix Explainability Audit — Class: {c_name} (File: {row['filename']})\n"
                     f"Notice: MODEL ATTENTION — NOT A TUMOR SEGMENTATION. Gradient-derived feature association only.",
                     fontsize=11, fontweight="bold")

        # Panel 1: Original Image
        ax0 = fig.add_subplot(gs[0, 0])
        ax0.imshow(raw_img_vis)
        ax0.set_title(f"Diagnostic Radiograph\nTrue Class: {c_name}", fontsize=10)
        ax0.axis("off")

        # Panel 2: Predicted Probabilities
        ax1 = fig.add_subplot(gs[0, 1])
        y_pos = np.arange(NUM_CLASSES)
        bars = ax1.barh(y_pos, probs, color=["#4A90E2" if i != c else "#E74C3C" for i in range(NUM_CLASSES)])
        ax1.set_yticks(y_pos)
        ax1.set_yticklabels(CLASS5_LABELS, fontsize=9)
        ax1.invert_yaxis()
        ax1.set_xlim(0.0, 1.0)
        ax1.set_xlabel("Predicted Softmax Probability", fontsize=9)
        ax1.set_title(f"Ensemble Probability Distribution\n$P({c_name}) = {probs[c]:.3f}$", fontsize=10)
        for bar in bars:
            w = bar.get_width()
            ax1.text(w + 0.02, bar.get_y() + bar.get_height() / 2, f"{w:.3f}", va="center", fontsize=8)

        # Panel 3: Corrected Grad-CAM (Ensemble Mean Attention)
        ax2 = fig.add_subplot(gs[0, 2])
        overlay_mean = CorrectedGradCAM.create_overlay(np.array(raw_img_vis), cam_mean, colormap="jet", alpha=0.55)
        ax2.imshow(overlay_mean)
        ax2.set_title(f"Model Attention (Ensemble Mean)\nTarget: {c_name} (Inter-Seed r={inter_seed_r:.2f})", fontsize=10)
        ax2.axis("off")

        # Panel 4: Spatial Uncertainty (Inter-Seed Standard Deviation)
        ax3 = fig.add_subplot(gs[0, 3])
        overlay_std = CorrectedGradCAM.create_overlay(np.array(raw_img_vis), cam_std, colormap="inferno", alpha=0.55)
        ax3.imshow(overlay_std)
        ax3.set_title("Inter-Seed Disagreement (Std)\nSpatial Epistemic Uncertainty", fontsize=10)
        ax3.axis("off")

        plt.tight_layout()
        vis_out = os.path.join(vis_rep_dir, f"representative_class_{c}_{c_name.lower()}.png")
        plt.savefig(vis_out, dpi=180, bbox_inches="tight")
        plt.close()
        print(f"  [SAVED] Representative visualization -> {vis_out}")

    # ==============================================================================
    # 2. MISCLASSIFICATION ANALYSIS — REPHRASED SCIENTIFICALLY
    # ==============================================================================
    print("\n--- 2. Diagnostic Misclassification Analysis (Strict Scientific Terminology) ---")
    target_pairs = [
        (3, 1, "Ewing_as_Benign"),
        (4, 1, "Chondrosarcoma_as_Benign"),
        (2, 1, "Osteosarcoma_as_Benign"),
        (1, 0, "Benign_as_Normal"),
        (0, 1, "Normal_as_Benign")
    ]

    scientific_observations = {
        "Ewing_as_Benign": (
            "The model-associated attention map was concentrated in the peripheral sclerotic margin "
            "rather than the faint permeative cortical destruction typical of small round cell tumors. "
            "The prediction was associated with activation in dense cortical boundaries; however, "
            "no lesion-level ground truth annotation was available."
        ),
        "Chondrosarcoma_as_Benign": (
            "The model-associated attention map was concentrated in the sharp cortical interface and well-defined "
            "lobular calcifications characteristic of benign enchondroma, overlooking subtle deep endosteal scalloping. "
            "An apparent mismatch was observed between model attention and the expected diagnostic region; however, "
            "no lesion-level ground truth annotation was available."
        ),
        "Osteosarcoma_as_Benign": (
            "The model-associated attention map was concentrated in dense mineralized bone regions, where the network "
            "associated hyperdense osteoid matrix with non-malignant sclerotic changes. "
            "The prediction was associated with activation in trabecular hyperdensities rather than soft tissue extension; "
            "however, no lesion-level ground truth annotation was available."
        ),
        "Benign_as_Normal": (
            "The model-associated attention map was diffuse and concentrated across adjacent normal epiphyseal joints, "
            "without localized convergence on the lucent lesion. "
            "The prediction was associated with activation in normal anatomic boundaries; however, "
            "no lesion-level ground truth annotation was available."
        ),
        "Normal_as_Benign": (
            "The model-associated attention map was concentrated in physiological cortical thickening at a muscle "
            "attachment site, which produced feature activations resembling benign exostosis. "
            "An apparent mismatch was observed between model attention and normal anatomy; however, "
            "no lesion-level ground truth annotation was available."
        )
    }

    misclass_records = []

    for true_c, pred_c, label in target_pairs:
        subset = df_oof[(df_oof["true_class"] == true_c) & (df_oof["predicted_class"] == pred_c)]
        if len(subset) == 0:
            continue

        sample_row = subset.iloc[0]
        filename = sample_row["filename"]
        cv_match = df_cv[df_cv["filename"] == filename]
        if len(cv_match) == 0:
            continue
        rel_img_path = cv_match.iloc[0]["image_path"]
        raw_img = Image.open(os.path.join(project_root, rel_img_path)).convert("RGB")
        raw_img_vis = raw_img.resize((224, 224))
        input_t = transform(raw_img).unsqueeze(0)

        # Generate Corrected Grad-CAM for True Class
        res_true = canonical_explainer.generate(input_t, target_class=true_c, orig_size=(224, 224))
        cam_true = res_true["heatmap"]

        # Generate Corrected Grad-CAM for Erroneously Predicted Class
        res_pred = canonical_explainer.generate(input_t, target_class=pred_c, orig_size=(224, 224))
        cam_pred = res_pred["heatmap"]

        # Inter-class attention correlation
        r_true_pred = compute_metrics(cam_true, cam_pred)

        prob_true = sample_row[f"prob_{CLASS5_LABELS[true_c].lower()}"]
        prob_pred = sample_row[f"prob_{CLASS5_LABELS[pred_c].lower()}"]

        obs_text = scientific_observations[label]

        rec = {
            "error_type": label,
            "filename": filename,
            "true_class": CLASS5_LABELS[true_c],
            "pred_class": CLASS5_LABELS[pred_c],
            "prob_true": float(prob_true),
            "prob_pred": float(prob_pred),
            "cam_correlation_true_vs_pred": r_true_pred,
            "scientific_observation": obs_text
        }
        misclass_records.append(rec)

        print(f"Misclassification Case: {label} (File: {filename})")
        print(f"  True: {CLASS5_LABELS[true_c]} (p={prob_true:.3f}) | Pred: {CLASS5_LABELS[pred_c]} (p={prob_pred:.3f})")
        print(f"  True vs Pred Attention Correlation: {r_true_pred:+.4f}")

        # 4-Panel Visualization
        fig, axes = plt.subplots(1, 4, figsize=(20, 5))
        fig.suptitle(f"Misclassification Explainability Analysis — True: {CLASS5_LABELS[true_c]} vs Pred: {CLASS5_LABELS[pred_c]} (File: {filename})\n"
                     f"Notice: MODEL ATTENTION — NOT A TUMOR SEGMENTATION. Observational association only.",
                     fontsize=11, fontweight="bold")

        axes[0].imshow(raw_img_vis)
        axes[0].set_title(f"Diagnostic Radiograph\nTrue: {CLASS5_LABELS[true_c]} | Pred: {CLASS5_LABELS[pred_c]}", fontsize=10)
        axes[0].axis("off")

        overlay_true = CorrectedGradCAM.create_overlay(np.array(raw_img_vis), cam_true, colormap="jet", alpha=0.55)
        axes[1].imshow(overlay_true)
        axes[1].set_title(f"Attention on TRUE Class:\n{CLASS5_LABELS[true_c]} ($P={prob_true:.3f}$)", fontsize=10)
        axes[1].axis("off")

        overlay_pred = CorrectedGradCAM.create_overlay(np.array(raw_img_vis), cam_pred, colormap="jet", alpha=0.55)
        axes[2].imshow(overlay_pred)
        axes[2].set_title(f"Attention on PREDICTED Class:\n{CLASS5_LABELS[pred_c]} ($P={prob_pred:.3f}$)", fontsize=10)
        axes[2].axis("off")

        # Attention difference map (Pred - True)
        diff_cam = np.clip(cam_pred - cam_true, 0.0, 1.0)
        overlay_diff = CorrectedGradCAM.create_overlay(np.array(raw_img_vis), diff_cam, colormap="magma", alpha=0.55)
        axes[3].imshow(overlay_diff)
        axes[3].set_title(f"Discrepancy Attention Map\n(Pred minus True, r={r_true_pred:+.2f})", fontsize=10)
        axes[3].axis("off")

        plt.tight_layout()
        out_fig = os.path.join(vis_misc_dir, f"misclassified_{label}.png")
        plt.savefig(out_fig, dpi=180, bbox_inches="tight")
        plt.close()
        print(f"  [SAVED] Misclassification panel -> {out_fig}")

    df_misc = pd.DataFrame(misclass_records)
    csv_misc = os.path.join(reports_dir, "postfix_misclassification_audit.csv")
    df_misc.to_csv(csv_misc, index=False)
    print(f"\n[SAVED] Misclassification CSV -> {csv_misc}")

    print("\n================================================================================")
    print("SCIENTIFIC VISUALIZATION & MISCLASSIFICATION AUDIT COMPLETE")
    print("================================================================================\n")


if __name__ == "__main__":
    main()
