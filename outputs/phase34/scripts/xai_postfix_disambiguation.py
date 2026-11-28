"""
OsteoXAI Phase 34: Post-Fix Class-Target Disambiguation Audit
Evaluates whether varying the target diagnostic class produces distinct, class-specific explanation maps.

Compares:
1. Phase 34 Corrected Grad-CAM (backend/investigational_5class/xai_gradcam.py)
2. Phase 33 Standard Grad-CAM (Selvaraju baseline)
3. Phase 33 Legacy Grad-CAM++ (backend/gradcam_pp.py)

Outputs:
- outputs/phase34/audit/postfix_target_class_audit.json
- outputs/phase34/reports/postfix_target_class_similarity.csv
- outputs/phase34/visualizations/representative/target_disambiguation_comparison.png
"""

import os
import sys
import json
import time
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
from backend.investigational_5class.xai_gradcam import CorrectedGradCAM
from reference_gradcam import StandardGradCAM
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


def compute_metrics(a: np.ndarray, b: np.ndarray):
    af = a.flatten().astype(np.float64)
    bf = b.flatten().astype(np.float64)
    mse = float(np.mean((af - bf) ** 2))

    std_a = np.std(af)
    std_b = np.std(bf)
    if std_a < 1e-8 or std_b < 1e-8:
        pearson_r = 0.0
    else:
        pearson_r = float(np.corrcoef(af, bf)[0, 1])

    norm_a = np.linalg.norm(af)
    norm_b = np.linalg.norm(bf)
    if norm_a < 1e-8 or norm_b < 1e-8:
        cosine_sim = 0.0
    else:
        cosine_sim = float(np.dot(af, bf) / (norm_a * norm_b))

    return {
        "pearson_r": pearson_r,
        "mse": mse,
        "cosine_sim": cosine_sim
    }


def main():
    print("================================================================================")
    print("PHASE 34: POST-FIX CLASS-TARGET DISAMBIGUATION AUDIT")
    print("================================================================================\n")

    manifest_p = os.path.join(project_root, "outputs", "phase31", "manifests", "cv_groups.csv")
    ckpt_p = os.path.join(project_root, "outputs", "phase31", "checkpoints", "ensemble", "cnn_seed42_fold0.pth")
    vis_dir = os.path.join(project_root, "outputs", "phase34", "visualizations", "representative")
    reports_dir = os.path.join(project_root, "outputs", "phase34", "reports")
    audit_dir = os.path.join(project_root, "outputs", "phase34", "audit")

    os.makedirs(vis_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)
    os.makedirs(audit_dir, exist_ok=True)

    df_cv = pd.read_csv(manifest_p)
    loaded_ckpt = torch.load(ckpt_p, map_location="cpu")
    model = EfficientNet5ClassModel(loaded_ckpt["state_dict"]).eval()
    transform = get_default_transform(224, is_train=False)

    # Representative Osteosarcoma case (Sample 0 with true class 2)
    sample_row = df_cv[df_cv["class_5"] == 2].iloc[0]
    raw_img = Image.open(os.path.join(project_root, sample_row["image_path"])).convert("RGB")
    raw_img_vis = raw_img.resize((224, 224))
    input_t = transform(raw_img).unsqueeze(0)

    # Generate heatmaps for all 5 target classes using all three methods
    methods = ["Phase34_CorrectedGradCAM", "Phase33_StandardGradCAM", "Phase33_LegacyGradCAMPlusPlus"]
    cams = {m: {} for m in methods}
    gradients = {}

    eng_corr = CorrectedGradCAM(model, model.features[8])
    eng_std = StandardGradCAM(model, model.features[8])
    eng_leg = LegacyGradCAMPlusPlus(model, target_layer=model.features[8])

    for c in range(NUM_CLASSES):
        # 1. Phase 34 Corrected Grad-CAM
        res_corr = eng_corr.generate(input_t, target_class=c, orig_size=(224, 224))
        cams["Phase34_CorrectedGradCAM"][c] = res_corr["heatmap"]
        gradients[c] = res_corr["weights"]

        # 2. Phase 33 Standard Grad-CAM
        res_std = eng_std.generate(input_t, target_class=c, orig_size=(224, 224))
        cams["Phase33_StandardGradCAM"][c] = res_std["heatmap"]

        # 3. Phase 33 Legacy Grad-CAM++
        res_leg = eng_leg.generate(input_t, target_class=c, orig_size=(224, 224))
        cams["Phase33_LegacyGradCAMPlusPlus"][c] = res_leg["grad_cam_pp"]

    eng_corr.remove_hooks()
    eng_std.remove_hooks()
    eng_leg.remove_hooks()

    # Calculate all 10 pairwise comparisons
    comparison_rows = []
    pairs = []
    for i in range(NUM_CLASSES):
        for j in range(i + 1, NUM_CLASSES):
            pairs.append((i, j))

    print(f"{'Target Pair':32s} | {'Grad CosSim':11s} | {'Corr GradCAM r':14s} | {'Std GradCAM r':13s} | {'Legacy CAM++ r':14s}")
    print("-" * 92)

    for i, j in pairs:
        pair_label = f"{CLASS5_LABELS[i]} vs {CLASS5_LABELS[j]}"

        # Gradient Cosine Similarity
        gi = gradients[i]
        gj = gradients[j]
        grad_cos = float(np.dot(gi, gj) / (np.linalg.norm(gi) * np.linalg.norm(gj) + 1e-8))

        m_corr = compute_metrics(cams["Phase34_CorrectedGradCAM"][i], cams["Phase34_CorrectedGradCAM"][j])
        m_std = compute_metrics(cams["Phase33_StandardGradCAM"][i], cams["Phase33_StandardGradCAM"][j])
        m_leg = compute_metrics(cams["Phase33_LegacyGradCAMPlusPlus"][i], cams["Phase33_LegacyGradCAMPlusPlus"][j])

        row = {
            "comparison_pair": pair_label,
            "class_a": CLASS5_LABELS[i],
            "class_b": CLASS5_LABELS[j],
            "gradient_cosine_sim": grad_cos,
            "phase34_corrected_pearson_r": m_corr["pearson_r"],
            "phase34_corrected_cosine_sim": m_corr["cosine_sim"],
            "phase34_corrected_mse": m_corr["mse"],
            "phase33_standard_pearson_r": m_std["pearson_r"],
            "phase33_standard_cosine_sim": m_std["cosine_sim"],
            "phase33_standard_mse": m_std["mse"],
            "phase33_legacy_pp_pearson_r": m_leg["pearson_r"],
            "phase33_legacy_pp_cosine_sim": m_leg["cosine_sim"],
            "phase33_legacy_pp_mse": m_leg["mse"]
        }
        comparison_rows.append(row)

        print(f"{pair_label:32s} | {grad_cos:+11.4f} | {m_corr['pearson_r']:+14.4f} | {m_std['pearson_r']:+13.4f} | {m_leg['pearson_r']:+14.4f}")

    df_comp = pd.DataFrame(comparison_rows)
    csv_p = os.path.join(reports_dir, "postfix_target_class_similarity.csv")
    df_comp.to_csv(csv_p, index=False)
    print(f"\n[SAVED] Disambiguation CSV -> {csv_p}")

    # Generate 3x5 comparison grid across all target classes
    fig, axes = plt.subplots(3, 5, figsize=(22, 12))
    fig.suptitle("Phase 34 Target-Class Disambiguation Comparison\n"
                 "Evaluating Model Attention When Targeting Different Diagnostic Classes On The Same Radiograph\n"
                 "Notice: MODEL ATTENTION — NOT A TUMOR SEGMENTATION",
                 fontsize=12, fontweight="bold")

    for row_idx, method in enumerate(methods):
        display_name = "Phase 34 Corrected Grad-CAM" if "Corrected" in method else ("Phase 33 Standard Grad-CAM" if "Standard" in method else "Phase 33 Legacy Grad-CAM++")
        for c in range(NUM_CLASSES):
            ax = axes[row_idx, c]
            cam = cams[method][c]
            overlay = CorrectedGradCAM.create_overlay(np.array(raw_img_vis), cam, colormap="jet", alpha=0.55)
            ax.imshow(overlay)
            if row_idx == 0:
                ax.set_title(f"Target: {CLASS5_LABELS[c]}", fontsize=11, fontweight="bold")
            if c == 0:
                ax.set_ylabel(f"{display_name}", fontsize=11, fontweight="bold")
            ax.axis("off")

    plt.tight_layout()
    vis_p = os.path.join(vis_dir, "target_disambiguation_comparison.png")
    plt.savefig(vis_p, dpi=180, bbox_inches="tight")
    plt.close()
    print(f"[SAVED] Disambiguation visualization grid -> {vis_p}")

    audit_json = {
        "phase": "PHASE_34_TARGET_CLASS_DISAMBIGUATION",
        "description": "Post-Fix Target Class Disambiguation Audit on Same Radiograph",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "sample_image": sample_row["filename"],
        "mean_phase34_corrected_r": float(df_comp["phase34_corrected_pearson_r"].mean()),
        "mean_phase33_standard_r": float(df_comp["phase33_standard_pearson_r"].mean()),
        "mean_phase33_legacy_pp_r": float(df_comp["phase33_legacy_pp_pearson_r"].mean()),
        "pairwise_results": comparison_rows
    }

    json_p = os.path.join(audit_dir, "postfix_target_class_audit.json")
    with open(json_p, "w") as f:
        json.dump(audit_json, f, indent=2)
    print(f"[SAVED] Audit JSON -> {json_p}")

    print("\n================================================================================")
    print("POST-FIX TARGET DISAMBIGUATION COMPLETE")
    print("================================================================================\n")


if __name__ == "__main__":
    main()
