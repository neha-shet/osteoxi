"""
OsteoXAI Phase 33: Diagnostic Misclassification Explainability Analysis
Investigates failure modes by comparing model attention between True Class and Erroneously Predicted Class.

Generates visualizations for:
- Ewing misclassified as Benign / Osteosarcoma
- Chondrosarcoma misclassified as Benign
- Osteosarcoma misclassified as Benign
- Benign misclassified as Normal

Strict medical disclaimer on all figures:
"MODEL ATTENTION / MODEL-ASSOCIATED IMAGE REGION. Does not represent histological tumor boundaries."

Outputs:
- outputs/phase33/visualizations/misclassified/*.png
- outputs/phase33/reports/misclassification_xai_audit.csv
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
sys.path.insert(0, os.path.join(project_root, "outputs", "phase33", "scripts"))
sys.path.insert(0, project_root)

from class_taxonomy import CLASS5_LABELS, NUM_CLASSES, IDX_TO_CLASS5
from dataset_5class import get_default_transform
from ablation_harness import BoneTumorHead5Class
from reference_gradcam import StandardGradCAM, CorrectedGradCAMPlusPlus, BaseCAM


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
    std_a = np.std(a)
    std_b = np.std(b)
    if std_a < 1e-8 or std_b < 1e-8:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def main():
    print("================================================================================")
    print("PHASE 33: MISCLASSIFICATION EXPLAINABILITY AUDIT")
    print("================================================================================\n")

    oof_p = os.path.join(project_root, "outputs", "phase31", "predictions", "ensemble", "oof_predictions_ensemble.csv")
    manifest_p = os.path.join(project_root, "outputs", "phase31", "manifests", "cv_groups.csv")
    ckpt_p = os.path.join(project_root, "outputs", "phase31", "checkpoints", "ensemble", "cnn_seed42_fold0.pth")
    vis_dir = os.path.join(project_root, "outputs", "phase33", "visualizations", "misclassified")
    reports_dir = os.path.join(project_root, "outputs", "phase33", "reports")

    os.makedirs(vis_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)

    df_oof = pd.read_csv(oof_p)
    df_cv = pd.read_csv(manifest_p)
    transform = get_default_transform(224, is_train=False)

    loaded_ckpt = torch.load(ckpt_p, map_location="cpu")
    model = EfficientNet5ClassModel(loaded_ckpt["state_dict"]).eval()

    # Identify notable misclassification pairs
    # 1. Ewing (3) -> Benign (1)
    # 2. Chondrosarcoma (4) -> Benign (1)
    # 3. Osteosarcoma (2) -> Benign (1)
    # 4. Benign (1) -> Normal (0)
    # 5. Normal (0) -> Benign (1)
    target_pairs = [
        (3, 1, "Ewing_as_Benign"),
        (4, 1, "Chondrosarcoma_as_Benign"),
        (2, 1, "Osteosarcoma_as_Benign"),
        (1, 0, "Benign_as_Normal"),
        (0, 1, "Normal_as_Benign")
    ]

    misclass_records = []

    for true_c, pred_c, label in target_pairs:
        subset = df_oof[(df_oof["true_class"] == true_c) & (df_oof["predicted_class"] == pred_c)]
        if len(subset) == 0:
            print(f"No samples found for {label}")
            continue

        # Take first misclassified sample
        sample_row = subset.iloc[0]
        filename = sample_row["filename"]
        cv_match = df_cv[df_cv["filename"] == filename]
        if len(cv_match) == 0:
            continue
        rel_img_path = cv_match.iloc[0]["image_path"]
        raw_img_p = os.path.join(project_root, rel_img_path)

        raw_img = Image.open(raw_img_p).convert("RGB")
        raw_img_vis = raw_img.resize((224, 224))
        input_t = transform(raw_img).unsqueeze(0)

        # 1. Standard Grad-CAM for True Class
        eng_true = StandardGradCAM(model, model.features[8])
        res_true = eng_true.generate(input_t, target_class=true_c, orig_size=(224, 224))
        eng_true.remove_hooks()
        cam_true = res_true["heatmap"]

        # 2. Standard Grad-CAM for Erroneously Predicted Class
        eng_pred = StandardGradCAM(model, model.features[8])
        res_pred = eng_pred.generate(input_t, target_class=pred_c, orig_size=(224, 224))
        eng_pred.remove_hooks()
        cam_pred = res_pred["heatmap"]

        # 3. Corrected Grad-CAM++ for Predicted Class
        eng_pp_pred = CorrectedGradCAMPlusPlus(model, model.features[8])
        res_pp_pred = eng_pp_pred.generate(input_t, target_class=pred_c, orig_size=(224, 224))
        eng_pp_pred.remove_hooks()
        cam_pp_pred = res_pp_pred["heatmap"]

        # Disambiguation correlation between true and pred class CAMs
        r_true_pred = compute_metrics(cam_true, cam_pred)

        col_true = f"prob_{CLASS5_LABELS[true_c].lower()}"
        col_pred = f"prob_{CLASS5_LABELS[pred_c].lower()}"
        prob_true = sample_row[col_true]
        prob_pred = sample_row[col_pred]

        print(f"Misclassified Case: {label} (File: {filename})")
        print(f"  True: {CLASS5_LABELS[true_c]} (p={prob_true:.3f}) | Pred: {CLASS5_LABELS[pred_c]} (p={prob_pred:.3f})")
        print(f"  True vs Pred CAM Pearson r: {r_true_pred:+.4f}")

        misclass_records.append({
            "error_type": label,
            "filename": filename,
            "true_class": CLASS5_LABELS[true_c],
            "pred_class": CLASS5_LABELS[pred_c],
            "prob_true": float(prob_true),
            "prob_pred": float(prob_pred),
            "cam_pearson_r_true_vs_pred": r_true_pred
        })

        # Multi-panel visualization
        fig, axes = plt.subplots(1, 4, figsize=(20, 5))
        fig.suptitle(f"Misclassification Forensic Analysis: True {CLASS5_LABELS[true_c]} misclassified as {CLASS5_LABELS[pred_c]} (File: {filename})\n"
                     f"Notice: MODEL ATTENTION / MODEL-ASSOCIATED IMAGE REGION only. Does not represent tumor boundaries.",
                     fontsize=11, fontweight="bold")

        axes[0].imshow(raw_img_vis)
        axes[0].set_title(f"Original Radiograph\nTrue: {CLASS5_LABELS[true_c]} | Pred: {CLASS5_LABELS[pred_c]}", fontsize=10)
        axes[0].axis("off")

        overlay_true = BaseCAM.create_overlay(np.array(raw_img_vis), cam_true, colormap="jet", alpha=0.5)
        axes[1].imshow(overlay_true)
        axes[1].set_title(f"Attention on TRUE Class:\n{CLASS5_LABELS[true_c]} (p={prob_true:.3f})", fontsize=10)
        axes[1].axis("off")

        overlay_pred = BaseCAM.create_overlay(np.array(raw_img_vis), cam_pred, colormap="jet", alpha=0.5)
        axes[2].imshow(overlay_pred)
        axes[2].set_title(f"Attention on PREDICTED Class:\n{CLASS5_LABELS[pred_c]} (p={prob_pred:.3f})", fontsize=10)
        axes[2].axis("off")

        overlay_pp = BaseCAM.create_overlay(np.array(raw_img_vis), cam_pp_pred, colormap="jet", alpha=0.5)
        axes[3].imshow(overlay_pp)
        axes[3].set_title(f"Corrected Grad-CAM++:\nTarget {CLASS5_LABELS[pred_c]} (r={r_true_pred:+.2f} vs True)", fontsize=10)
        axes[3].axis("off")

        plt.tight_layout()
        out_fig_p = os.path.join(vis_dir, f"misclassified_{label}.png")
        plt.savefig(out_fig_p, dpi=180, bbox_inches="tight")
        plt.close()
        print(f"  [SAVED] Visualization -> {out_fig_p}")

    df_res = pd.DataFrame(misclass_records)
    csv_path = os.path.join(reports_dir, "misclassification_xai_audit.csv")
    df_res.to_csv(csv_path, index=False)
    print(f"\n[SAVED] Misclassification audit CSV -> {csv_path}")

    print("\n================================================================================")
    print("MISCLASSIFICATION XAI AUDIT COMPLETE")
    print("================================================================================")


if __name__ == "__main__":
    main()
