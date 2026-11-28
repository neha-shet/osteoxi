"""
OsteoXAI Phase 33: Progressive Model Randomization Audit
Implements the Adebayo et al. (NeurIPS 2018) Sanity Checks for Saliency Maps.

Tests progressive cascading randomization:
- Condition A: Original trained model
- Condition B: Randomize linear head only
- Condition C: Randomize features[8] (top conv block) + head
- Condition D: Randomize features[6..8] (late blocks) + head
- Condition E: Fully randomized backbone (features[0..8]) + head

Compares:
1. StandardGradCAM
2. CorrectedGradCAMPlusPlus
3. Legacy GradCAMPlusPlus (from backend.gradcam_pp)

Outputs:
- outputs/phase33/audit/randomization_audit.json
- outputs/phase33/reports/randomization_results.csv
- outputs/phase33/visualizations/randomization/*.png
"""

import os
import sys
import copy
import json
import time
import numpy as np
import pandas as pd
from PIL import Image
import matplotlib.pyplot as plt
import torch
import torch.nn as nn
import torchvision.models as models
import gc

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


def randomize_module(module: nn.Module, seed: int = 1234):
    torch.manual_seed(seed)
    for p in module.parameters():
        if p.dim() > 1:
            nn.init.xavier_uniform_(p)
        else:
            nn.init.zeros_(p)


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
        
    return {
        "pearson_r": pearson_r,
        "mse": mse,
        "cosine_sim": cosine_sim
    }


def main():
    print("================================================================================")
    print("PHASE 33: PROGRESSIVE MODEL RANDOMIZATION AUDIT (SANITY CHECKS)")
    print("================================================================================\n")

    manifest_p = os.path.join(project_root, "outputs", "phase31", "manifests", "cv_groups.csv")
    ckpt_p = os.path.join(project_root, "outputs", "phase31", "checkpoints", "ensemble", "cnn_seed42_fold0.pth")
    vis_dir = os.path.join(project_root, "outputs", "phase33", "visualizations", "randomization")
    reports_dir = os.path.join(project_root, "outputs", "phase33", "reports")
    audit_dir = os.path.join(project_root, "outputs", "phase33", "audit")

    os.makedirs(vis_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)
    os.makedirs(audit_dir, exist_ok=True)

    df_cv = pd.read_csv(manifest_p)
    loaded_ckpt = torch.load(ckpt_p, map_location="cpu")
    transform = get_default_transform(224, is_train=False)

    # Select 5 representative samples (one per class)
    sample_records = []
    for c in range(NUM_CLASSES):
        row = df_cv[df_cv["class_5"] == c].iloc[0]
        sample_records.append({
            "class_idx": c,
            "class_name": CLASS5_LABELS[c],
            "image_path": row["image_path"],
            "patient_group": row["patient_group"],
            "filename": row["filename"]
        })

    # Define the 5 conditions
    condition_names = [
        "Cond_A_Original",
        "Cond_B_RandomHead",
        "Cond_C_RandomBlock8_Head",
        "Cond_D_RandomBlocks6_8_Head",
        "Cond_E_FullyRandomized"
    ]

    all_results = []
    sample_summaries = []

    for s_idx, sample in enumerate(sample_records):
        c_target = sample["class_idx"]
        c_name = sample["class_name"]
        raw_img_p = os.path.join(project_root, sample["image_path"])
        raw_img = Image.open(raw_img_p).convert("RGB")
        raw_img_vis = raw_img.resize((224, 224))
        input_t = transform(raw_img).unsqueeze(0)

        print(f"\nEvaluating Sample {s_idx + 1}/5: Class {c_target} ({c_name}) | Image: {sample['filename']}")

        # Evaluate methods on all conditions sequentially
        methods = ["StandardGradCAM", "CorrectedGradCAMPlusPlus", "LegacyGradCAMPlusPlus"]
        cam_maps = {m: {} for m in methods}
        cam_stats = {m: {} for m in methods}

        for cond in condition_names:
            if cond == "Cond_A_Original":
                cur_model = EfficientNet5ClassModel(loaded_ckpt["state_dict"]).eval()
            elif cond == "Cond_B_RandomHead":
                cur_model = EfficientNet5ClassModel(loaded_ckpt["state_dict"]).eval()
                randomize_module(cur_model.head, seed=42)
            elif cond == "Cond_C_RandomBlock8_Head":
                cur_model = EfficientNet5ClassModel(loaded_ckpt["state_dict"]).eval()
                randomize_module(cur_model.head, seed=42)
                randomize_module(cur_model.features[8], seed=43)
            elif cond == "Cond_D_RandomBlocks6_8_Head":
                cur_model = EfficientNet5ClassModel(loaded_ckpt["state_dict"]).eval()
                randomize_module(cur_model.head, seed=42)
                randomize_module(cur_model.features[8], seed=43)
                randomize_module(cur_model.features[7], seed=44)
                randomize_module(cur_model.features[6], seed=45)
            elif cond == "Cond_E_FullyRandomized":
                cur_model = EfficientNet5ClassModel(loaded_ckpt["state_dict"]).eval()
                randomize_module(cur_model.head, seed=42)
                for i_feat in range(len(cur_model.features)):
                    randomize_module(cur_model.features[i_feat], seed=100 + i_feat)

            # 1. Standard Grad-CAM
            eng_std = StandardGradCAM(cur_model, cur_model.features[8])
            res_std = eng_std.generate(input_t, target_class=c_target, orig_size=(224, 224))
            eng_std.remove_hooks()
            cam_maps["StandardGradCAM"][cond] = res_std["heatmap"]
            cam_stats["StandardGradCAM"][cond] = {
                "grad_norm": res_std["gradient_norm"],
                "act_norm": res_std["activation_norm"],
                "score": float(res_std["logits"][c_target]),
                "prob": float(res_std["probabilities"][c_target])
            }

            # 2. Corrected Grad-CAM++
            eng_pp = CorrectedGradCAMPlusPlus(cur_model, cur_model.features[8])
            res_pp = eng_pp.generate(input_t, target_class=c_target, orig_size=(224, 224))
            eng_pp.remove_hooks()
            cam_maps["CorrectedGradCAMPlusPlus"][cond] = res_pp["heatmap"]
            cam_stats["CorrectedGradCAMPlusPlus"][cond] = {
                "grad_norm": res_pp["gradient_norm"],
                "act_norm": res_pp["activation_norm"],
                "score": float(res_pp["logits"][c_target]),
                "prob": float(res_pp["probabilities"][c_target])
            }

            # 3. Legacy Grad-CAM++
            eng_leg = LegacyGradCAMPlusPlus(cur_model, target_layer=cur_model.features[8])
            res_leg = eng_leg.generate(input_t, target_class=c_target, orig_size=(224, 224))
            cam_maps["LegacyGradCAMPlusPlus"][cond] = res_leg["grad_cam_pp"]
            cam_stats["LegacyGradCAMPlusPlus"][cond] = {
                "grad_norm": float(torch.norm(eng_leg.gradients).item()) if eng_leg.gradients is not None else 0.0,
                "act_norm": float(torch.norm(eng_leg.activations).item()) if eng_leg.activations is not None else 0.0,
                "score": float(res_leg["logits"][c_target]),
                "prob": float(res_leg["probabilities"][c_target])
            }

            del cur_model
            gc.collect()

        # Compare Cond B..E vs Cond A
        sample_entry = {
            "sample_idx": s_idx,
            "filename": sample["filename"],
            "class_idx": c_target,
            "class_name": c_name,
            "conditions": {}
        }

        for method in methods:
            base_cam = cam_maps[method]["Cond_A_Original"]
            for cond in condition_names:
                curr_cam = cam_maps[method][cond]
                metrics = compute_metrics(base_cam, curr_cam)
                metrics.update(cam_stats[method][cond])
                
                rec = {
                    "sample_idx": s_idx,
                    "filename": sample["filename"],
                    "class_name": c_name,
                    "method": method,
                    "condition": cond,
                    "pearson_r": metrics["pearson_r"],
                    "mse": metrics["mse"],
                    "cosine_sim": metrics["cosine_sim"],
                    "grad_norm": metrics["grad_norm"],
                    "act_norm": metrics["act_norm"],
                    "prob": metrics["prob"]
                }
                all_results.append(rec)
                
                if cond not in sample_entry["conditions"]:
                    sample_entry["conditions"][cond] = {}
                sample_entry["conditions"][cond][method] = metrics

                print(f"  [{method:24s}] {cond:28s} | Pearson r: {metrics['pearson_r']:+7.4f} | MSE: {metrics['mse']:.4f} | Prob: {metrics['prob']:.4f}")

        sample_summaries.append(sample_entry)

        # Generate Visualization Grid for Sample 0 and Sample 2 (Osteosarcoma)
        if s_idx in [0, 2]:
            fig, axes = plt.subplots(3, 5, figsize=(20, 12))
            fig.suptitle(f"Progressive Model Randomization Sanity Check\nClass: {c_name} (File: {sample['filename']})", fontsize=14, fontweight="bold")

            cond_labels = [
                "Cond A: Original",
                "Cond B: Head",
                "Cond C: Blk8+Head",
                "Cond D: Blk6-8+Head",
                "Cond E: Full Random"
            ]

            for row_idx, method in enumerate(methods):
                for col_idx, cond in enumerate(condition_names):
                    ax = axes[row_idx, col_idx]
                    cam = cam_maps[method][cond]
                    overlay = BaseCAM.create_overlay(np.array(raw_img_vis), cam, colormap="jet", alpha=0.5)
                    ax.imshow(overlay)
                    r_val = sample_entry["conditions"][cond][method]["pearson_r"]
                    if col_idx == 0:
                        ax.set_title(f"{cond_labels[col_idx]}\n(Reference)", fontsize=10)
                        ax.set_ylabel(f"{method}", fontsize=11, fontweight="bold")
                    else:
                        ax.set_title(f"{cond_labels[col_idx]}\nr = {r_val:+.3f}", fontsize=10)
                    ax.axis("off")

            plt.tight_layout()
            vis_p = os.path.join(vis_dir, f"randomization_grid_sample_{s_idx}_{c_name.lower()}.png")
            plt.savefig(vis_p, dpi=180, bbox_inches="tight")
            plt.close()
            print(f"  [SAVED] Visualization grid -> {vis_p}")

    # Aggregated Summary DataFrame
    df_results = pd.DataFrame(all_results)
    csv_p = os.path.join(reports_dir, "randomization_results.csv")
    df_results.to_csv(csv_p, index=False)
    print(f"\n[SAVED] Full randomization results CSV -> {csv_p}")

    # Compute mean Pearson r across 5 samples per method per condition
    mean_summary = df_results.groupby(["method", "condition"])[["pearson_r", "mse", "cosine_sim"]].mean().reset_index()
    print("\n--- MEAN RESULTS ACROSS 5 REPRESENTATIVE CASES ---")
    print(mean_summary.to_string(index=False))

    audit_data = {
        "description": "Progressive Model Randomization Sanity Check Audit (Adebayo et al. 2018)",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "conditions": condition_names,
        "methods_evaluated": methods,
        "mean_summary": mean_summary.to_dict(orient="records"),
        "per_sample_details": sample_summaries
    }

    json_p = os.path.join(audit_dir, "randomization_audit.json")
    with open(json_p, "w") as f:
        json.dump(audit_data, f, indent=2)
    print(f"[SAVED] Audit JSON -> {json_p}")

    print("\n================================================================================")
    print("RANDOMIZATION AUDIT COMPLETE")
    print("================================================================================")


if __name__ == "__main__":
    main()
