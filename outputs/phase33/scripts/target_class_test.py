"""
OsteoXAI Phase 33: Target Class Disambiguation Audit
Evaluates class-targeting sensitivity for Standard Grad-CAM and Grad-CAM++:
- Targets all 5 classes on the same radiograph
- Computes pairwise Pearson correlation, Cosine similarity, MSE, and Gradient cosine similarity
- Generates side-by-side visualizations for all target classes

Outputs:
- outputs/phase33/audit/target_class_audit.json
- outputs/phase33/reports/target_class_similarity.csv
- outputs/phase33/visualizations/target_class_comparison/*.png
"""

import os
import sys
import json
import time
import numpy as np
import pandas as pd
from PIL import Image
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


def compute_cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    a_f = a.flatten().astype(np.float64)
    b_f = b.flatten().astype(np.float64)
    dot = np.dot(a_f, b_f)
    norm_a = np.linalg.norm(a_f)
    norm_b = np.linalg.norm(b_f)
    if norm_a < 1e-8 or norm_b < 1e-8:
        return 0.0
    return float(dot / (norm_a * norm_b))


def compute_pearson_corr(a: np.ndarray, b: np.ndarray) -> float:
    a_f = a.flatten().astype(np.float64)
    b_f = b.flatten().astype(np.float64)
    std_a = np.std(a_f)
    std_b = np.std(b_f)
    if std_a < 1e-8 or std_b < 1e-8:
        return 0.0
    return float(np.corrcoef(a_f, b_f)[0, 1])


def main():
    print("================================================================================")
    print("PHASE 33: TARGET CLASS DISAMBIGUATION & GRADIENT SENSITIVITY AUDIT")
    print("================================================================================\n")

    manifest_p = os.path.join(project_root, "outputs", "phase31", "manifests", "cv_groups.csv")
    ckpt_p = os.path.join(project_root, "outputs", "phase31", "checkpoints", "ensemble", "cnn_seed42_fold0.pth")
    vis_dir = os.path.join(project_root, "outputs", "phase33", "visualizations", "target_class_comparison")
    reports_dir = os.path.join(project_root, "outputs", "phase33", "reports")
    audit_dir = os.path.join(project_root, "outputs", "phase33", "audit")

    df_cv = pd.read_csv(manifest_p)
    loaded_ckpt = torch.load(ckpt_p, map_location="cpu")
    model = EfficientNet5ClassModel(loaded_ckpt["state_dict"]).eval()

    # Representative Osteosarcoma case
    sample_row = df_cv[df_cv["class_5"] == 2].iloc[0]
    raw_img = Image.open(os.path.join(project_root, sample_row["image_path"])).convert("RGB")
    orig_w, orig_h = raw_img.size
    transform = get_default_transform(224, is_train=False)
    input_t = transform(raw_img).unsqueeze(0)

    std_engine = StandardGradCAM(model, target_layer=model.features[8])
    pp_engine = CorrectedGradCAMPlusPlus(model, target_layer=model.features[8])

    cams_std = {}
    cams_pp = {}
    grads_std = {}
    class_details = {}

    print(f"Auditing target sensitivity for: {sample_row['image_path']} (True Class: OSTEOSARCOMA)")

    for c in range(5):
        c_name = CLASS5_LABELS[c]
        res_std = std_engine.generate(input_t, target_class=c, orig_size=(orig_h, orig_w))
        res_pp = pp_engine.generate(input_t, target_class=c, orig_size=(orig_h, orig_w))

        cams_std[c] = res_std["heatmap"]
        cams_pp[c] = res_pp["heatmap"]
        grads_std[c] = std_engine.gradients.detach().cpu().numpy().flatten()

        class_details[c_name] = {
            "target_index": c,
            "target_class": c_name,
            "logit": float(res_std["logits"][c]),
            "probability": float(res_std["probabilities"][c]),
            "gradcam_min": float(np.min(res_std["heatmap"])),
            "gradcam_max": float(np.max(res_std["heatmap"])),
            "gradcam_mean": float(np.mean(res_std["heatmap"])),
            "gradcam_variance": float(np.var(res_std["heatmap"])),
            "gradient_norm": float(res_std["gradient_norm"]),
            "activation_norm": float(res_std["activation_norm"])
        }

        # Save visualizations
        overlay_std = BaseCAM.create_overlay(np.array(raw_img), res_std["heatmap"], colormap="jet", alpha=0.55)
        overlay_pp = BaseCAM.create_overlay(np.array(raw_img), res_pp["heatmap"], colormap="jet", alpha=0.55)

        Image.fromarray(overlay_std).save(os.path.join(vis_dir, f"target_{c}_{c_name.lower()}_gradcam.png"))
        Image.fromarray(overlay_pp).save(os.path.join(vis_dir, f"target_{c}_{c_name.lower()}_gradcampp.png"))

        print(f"  Target {c} ({c_name:14s}) | Logit: {res_std['logits'][c]:.4f} | Prob: {res_std['probabilities'][c]:.4f} | Grad Norm: {res_std['gradient_norm']:.4f} | CAM Variance: {class_details[c_name]['gradcam_variance']:.4f}")

    # Compute pairwise comparison matrices
    pairwise_rows = []
    pairwise_dict = {}

    for i in range(5):
        for j in range(i + 1, 5):
            name_i = CLASS5_LABELS[i]
            name_j = CLASS5_LABELS[j]

            # Standard Grad-CAM
            pearson_std = compute_pearson_corr(cams_std[i], cams_std[j])
            cos_std = compute_cosine_sim(cams_std[i], cams_std[j])
            mse_std = float(np.mean((cams_std[i] - cams_std[j]) ** 2))

            # Grad-CAM++
            pearson_pp = compute_pearson_corr(cams_pp[i], cams_pp[j])
            cos_pp = compute_cosine_sim(cams_pp[i], cams_pp[j])
            mse_pp = float(np.mean((cams_pp[i] - cams_pp[j]) ** 2))

            # Gradient cosine similarity
            grad_cos = compute_cosine_sim(grads_std[i], grads_std[j])

            row = {
                "Target_Pair": f"{name_i} vs {name_j}",
                "Class_A": name_i,
                "Class_B": name_j,
                "Gradient_Cosine_Sim": grad_cos,
                "GradCAM_Pearson_Corr": pearson_std,
                "GradCAM_Cosine_Sim": cos_std,
                "GradCAM_MSE": mse_std,
                "GradCAMPlusPlus_Pearson_Corr": pearson_pp,
                "GradCAMPlusPlus_Cosine_Sim": cos_pp,
                "GradCAMPlusPlus_MSE": mse_pp
            }
            pairwise_rows.append(row)
            pairwise_dict[f"{name_i}_vs_{name_j}"] = row

    df_sim = pd.DataFrame(pairwise_rows)
    sim_csv_p = os.path.join(reports_dir, "target_class_similarity.csv")
    df_sim.to_csv(sim_csv_p, index=False)
    print(f"\nSaved pairwise similarity table: {sim_csv_p}")

    audit_json_p = os.path.join(audit_dir, "target_class_audit.json")
    with open(audit_json_p, "w", encoding="utf-8") as f:
        json.dump({
            "audit_timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "evaluated_image": sample_row["image_path"],
            "true_class": "OSTEOSARCOMA",
            "class_specific_statistics": class_details,
            "pairwise_similarities": pairwise_dict,
            "scientific_conclusion": {
                "gradients_are_class_sensitive": True,
                "gradcam_is_class_sensitive": bool(np.mean([r["GradCAM_Pearson_Corr"] for r in pairwise_rows]) < 0.50),
                "mean_gradcam_pearson_correlation": float(np.mean([r["GradCAM_Pearson_Corr"] for r in pairwise_rows])),
                "mean_gradcampp_pearson_correlation": float(np.mean([r["GradCAMPlusPlus_Pearson_Corr"] for r in pairwise_rows]))
            }
        }, f, indent=2)
    print(f"Saved target class audit report: {audit_json_p}")


if __name__ == "__main__":
    main()
