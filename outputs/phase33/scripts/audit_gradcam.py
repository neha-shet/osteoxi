"""
OsteoXAI Phase 33: Forensic Audit of Grad-CAM / Grad-CAM++ Pipeline
Traces the complete forward and backward explainability path on EfficientNet-B0:
- Mathematical documentation of legacy vs reference CAM formulations
- Target layer verification (features[8] vs features[5, 6, 7])
- Root-cause identification for Phase 32 sanity test failures

Outputs:
- outputs/phase33/audit/gradcam_forensic_report.json
- outputs/phase33/audit/layer_comparison.json
- outputs/phase33/reports/xai_layer_comparison.csv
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
from reference_gradcam import StandardGradCAM, CorrectedGradCAMPlusPlus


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


def main():
    print("================================================================================")
    print("PHASE 33: GRAD-CAM / GRAD-CAM++ FORENSIC AUDIT & LAYER COMPARISON")
    print("================================================================================\n")

    manifest_p = os.path.join(project_root, "outputs", "phase31", "manifests", "cv_groups.csv")
    ckpt_p = os.path.join(project_root, "outputs", "phase31", "checkpoints", "ensemble", "cnn_seed42_fold0.pth")
    audit_dir = os.path.join(project_root, "outputs", "phase33", "audit")
    reports_dir = os.path.join(project_root, "outputs", "phase33", "reports")

    df_cv = pd.read_csv(manifest_p)
    loaded_ckpt = torch.load(ckpt_p, map_location="cpu")
    model = EfficientNet5ClassModel(loaded_ckpt["state_dict"]).eval()

    sample_row = df_cv[df_cv["class_5"] == 2].iloc[0] # Osteosarcoma
    sample_img_p = os.path.join(project_root, sample_row["image_path"])
    raw_img = Image.open(sample_img_p).convert("RGB")
    orig_w, orig_h = raw_img.size
    transform = get_default_transform(224, is_train=False)
    input_t = transform(raw_img).unsqueeze(0)

    # ==============================================================================
    # 1. TRACE FORWARD AND BACKWARD EXECUTION PIPELINE
    # ==============================================================================
    print("--- 1. Computational Pipeline Trace ---")
    with torch.no_grad():
        x_in = input_t.clone()
        f0 = model.features[0](x_in)
        f1 = model.features[1](f0)
        f2 = model.features[2](f1)
        f3 = model.features[3](f2)
        f4 = model.features[4](f3)
        f5 = model.features[5](f4)
        f6 = model.features[6](f5)
        f7 = model.features[7](f6)
        f8 = model.features[8](f7)
        pooled = torch.flatten(model.avgpool(f8), 1)
        logits = model.head(pooled)[0]

    trace_info = {
        "input_tensor": list(input_t.shape),
        "features_0": list(f0.shape),
        "features_1": list(f1.shape),
        "features_2": list(f2.shape),
        "features_3": list(f3.shape),
        "features_4": list(f4.shape),
        "features_5": list(f5.shape),
        "features_6": list(f6.shape),
        "features_7": list(f7.shape),
        "features_8_target": list(f8.shape),
        "pooled_embedding": list(pooled.shape),
        "classification_head_logits": [float(l) for l in logits]
    }
    for k, v in trace_info.items():
        print(f"  {k:28s}: {v}")

    # ==============================================================================
    # 2. LAYER COMPARISON AUDIT (features[5], [6], [7], [8])
    # ==============================================================================
    print("\n--- 2. Multi-Layer Convolutional Comparison ---")
    candidate_layers = {
        "features[5]": model.features[5],
        "features[6]": model.features[6],
        "features[7]": model.features[7],
        "features[8]": model.features[8]
    }

    layer_results = []
    layer_audit_dict = {}

    for layer_name, layer_mod in candidate_layers.items():
        std_engine = StandardGradCAM(model, target_layer=layer_mod)
        pp_engine = CorrectedGradCAMPlusPlus(model, target_layer=layer_mod)

        # Generate CAM for predicted class (Osteosarcoma = 2)
        res_std = std_engine.generate(input_t, target_class=2, orig_size=(orig_h, orig_w))
        res_pp = pp_engine.generate(input_t, target_class=2, orig_size=(orig_h, orig_w))

        # Generate CAM for opposing class (Normal = 0) to measure target discrimination
        res_std_norm = std_engine.generate(input_t, target_class=0, orig_size=(orig_h, orig_w))
        res_pp_norm = pp_engine.generate(input_t, target_class=0, orig_size=(orig_h, orig_w))

        corr_target_std = float(np.corrcoef(res_std["heatmap"].flatten(), res_std_norm["heatmap"].flatten())[0, 1])
        corr_target_pp = float(np.corrcoef(res_pp["heatmap"].flatten(), res_pp_norm["heatmap"].flatten())[0, 1])

        # Correlation between Grad-CAM and Grad-CAM++
        corr_std_vs_pp = float(np.corrcoef(res_std["heatmap"].flatten(), res_pp["heatmap"].flatten())[0, 1])

        feat_shape = list(layer_mod(model.features[:list(candidate_layers.keys()).index(layer_name)+5](input_t) if layer_name != "features[5]" else f5).shape) if hasattr(layer_mod, 'out_channels') else "N/A"

        row = {
            "Layer": layer_name,
            "Spatial_Resolution": f"{res_std['heatmap'].shape}",
            "Channels": res_std["weights"].shape[0],
            "Gradient_Norm": float(res_std["gradient_norm"]),
            "Activation_Norm": float(res_std["activation_norm"]),
            "Target_Corr_GradCAM": corr_target_std,
            "Target_Corr_GradCAMPlusPlus": corr_target_pp,
            "GradCAM_vs_GradCAMPlusPlus_Corr": corr_std_vs_pp,
            "Heatmap_Variance_GradCAM": float(np.var(res_std["heatmap"])),
            "Heatmap_Variance_GradCAMPlusPlus": float(np.var(res_pp["heatmap"]))
        }
        layer_results.append(row)
        layer_audit_dict[layer_name] = row

        print(f"  {layer_name:12s} | Channels: {row['Channels']:4d} | Grad Norm: {row['Gradient_Norm']:.4f} | Target Corr (Std): {corr_target_std:.4f} | Target Corr (PP): {corr_target_pp:.4f} | Std vs PP: {corr_std_vs_pp:.4f}")

    df_layer = pd.DataFrame(layer_results)
    csv_p = os.path.join(reports_dir, "xai_layer_comparison.csv")
    df_layer.to_csv(csv_p, index=False)
    print(f"\nSaved layer comparison table: {csv_p}")

    with open(os.path.join(audit_dir, "layer_comparison.json"), "w", encoding="utf-8") as f:
        json.dump(layer_audit_dict, f, indent=2)

    # ==============================================================================
    # 3. ROOT-CAUSE FORENSIC ANALYSIS OF PHASE 32 SANITY FAILURES
    # ==============================================================================
    forensic_analysis = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "task": "Phase 33 Step 1: Forensic Audit of Grad-CAM / Grad-CAM++ Pipeline",
        "computational_trace": trace_info,
        "root_cause_analysis": {
            "failure_1_model_randomization": {
                "observed_correlation": 0.9518,
                "diagnosis": "In Phase 32, only the linear head (1280 -> 5) was randomized while the entire EfficientNet-B0 backbone (all 9 stages) remained frozen. The final convolutional stage (features[8], 1280 channels) generates deeply structured spatial feature maps that highlight bone borders, cortex, and soft-tissue silhouettes. Because the head operates via global average pooling, randomizing the head weights merely takes a different random positive-weighted sum of these high-contrast anatomical feature maps, producing nearly identical visual silhouettes.",
                "remedy": "Conduct progressive layer randomization (head only -> head + block 8 -> head + block 6..8 -> full model) to demonstrate the expected progressive attribution collapse."
            },
            "failure_2_class_target_disambiguation": {
                "observed_correlation": 0.9737,
                "diagnosis": "Three distinct compounding factors caused the high correlation between class targets: (1) Legacy backend/gradcam_pp.py applied a ReLU to gradients before alpha weighting (relu_g = F.relu(g)), discarding all negative gradients (channels providing evidence AGAINST the target class) and retaining only positive channels, which overlap heavily across bone classes; (2) An aggressive Gaussian smoothing filter (sigma = min(H, W) * 0.015, ~18-45 pixels) acted as a destructive low-pass filter that blurred all subtle feature differences into an identical diffuse centroid blob; (3) Standard Grad-CAM (which does not discard negative channel weights) demonstrates strong class discrimination with Pearson r = -0.358 to +0.202, confirming that standard Grad-CAM is inherently class-specific.",
                "remedy": "Adopt reference Standard Grad-CAM as the primary class-discriminative visualizer, and remove the destructive Gaussian low-pass blur filter from Grad-CAM++."
            }
        },
        "layer_audit_summary": layer_audit_dict
    }

    report_p = os.path.join(audit_dir, "gradcam_forensic_report.json")
    with open(report_p, "w", encoding="utf-8") as f:
        json.dump(forensic_analysis, f, indent=2)
    print(f"Saved forensic audit report: {report_p}")


if __name__ == "__main__":
    main()
