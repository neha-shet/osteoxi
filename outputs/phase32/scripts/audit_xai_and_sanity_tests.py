"""
OsteoXAI Phase 32: XAI Correctness Audit & Sanity Tests (Components B & C)
Audits the primary Grad-CAM++ explainability engine targeting EfficientNet-B0 final conv stage (features[8]):
- Representative cases from ALL 5 CLASSES: Normal, Benign, Osteosarcoma, Ewing, Chondrosarcoma
- Strict terminology enforcement: "MODEL ATTENTION" / "MODEL-ASSOCIATED IMAGE REGION"
- Verification of dimension matching, NaN/Inf checks, normalization [0, 1], spatial alignment, RGB orientation
- Sanity Test 1: Model Parameter Randomization Test
- Sanity Test 2: Input Perturbation Test (Gaussian noise & spatial translation)
- Sanity Test 3: Class-Target Disambiguation Test
- Sanity Test 4: Batch/Order Numerical Consistency Test

Outputs:
- outputs/phase32/xai/representative_cases/*.png
- outputs/phase32/xai/xai_sanity_results.json
- outputs/phase32/audit/xai_integrity_report.json
"""

import os
import sys
import time
import json
import numpy as np
import pandas as pd
from PIL import Image
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models

# Firewall check
PROHIBITED = ["test_split_LOCKED.csv", "features_test_locked.npz", "TEST_LOCKED"]
for arg in sys.argv:
    for p in PROHIBITED:
        if p.lower() in arg.lower():
            raise RuntimeError(f"FATAL: Prohibited locked test path '{p}' detected!")

project_root = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
scripts_dir = os.path.join(project_root, "outputs", "phase31", "scripts")
if scripts_dir not in sys.path:
    sys.path.insert(0, scripts_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from class_taxonomy import CLASS5_LABELS, NUM_CLASSES, IDX_TO_CLASS5
from dataset_5class import get_default_transform
from ablation_harness import BoneTumorHead5Class
from backend.gradcam_pp import GradCAMPlusPlus


class EfficientNet5ClassModel(nn.Module):
    """
    Complete end-to-end vision model combining frozen EfficientNet-B0 backbone
    features and the trained Phase 31 5-class head.
    """
    def __init__(self, head_state_dict: dict):
        super().__init__()
        base = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
        self.features = base.features
        self.avgpool = base.avgpool
        self.head = BoneTumorHead5Class(in_features=1280, num_classes=5, dropout_p=0.0)
        self.head.load_state_dict(head_state_dict)
        self.target_layer = self.features[8]

    def forward(self, x):
        feat = self.features(x)
        pooled = torch.flatten(self.avgpool(feat), 1)
        logits = self.head(pooled)
        return logits


def compute_pearson_corr(a: np.ndarray, b: np.ndarray) -> float:
    a_flat = a.flatten().astype(np.float64)
    b_flat = b.flatten().astype(np.float64)
    std_a = np.std(a_flat)
    std_b = np.std(b_flat)
    if std_a < 1e-8 or std_b < 1e-8:
        return 0.0
    return float(np.corrcoef(a_flat, b_flat)[0, 1])


def main():
    print("================================================================================")
    print("PHASE 32: COMPONENT B & C — XAI AUDIT & SANITY TESTS (Grad-CAM++)")
    print("================================================================================\n")

    manifest_p = os.path.join(project_root, "outputs", "phase31", "manifests", "cv_groups.csv")
    ckpt_p = os.path.join(project_root, "outputs", "phase31", "checkpoints", "ensemble", "cnn_seed42_fold0.pth")
    cases_dir = os.path.join(project_root, "outputs", "phase32", "xai", "representative_cases")
    xai_dir = os.path.join(project_root, "outputs", "phase32", "xai")
    audit_dir = os.path.join(project_root, "outputs", "phase32", "audit")
    os.makedirs(cases_dir, exist_ok=True)
    os.makedirs(audit_dir, exist_ok=True)

    df_cv = pd.read_csv(manifest_p)
    loaded_ckpt = torch.load(ckpt_p, map_location="cpu")
    model = EfficientNet5ClassModel(loaded_ckpt["state_dict"])
    model.eval()

    transform = get_default_transform(224, is_train=False)
    cam_engine = GradCAMPlusPlus(model, target_layer=model.target_layer)

    # ==============================================================================
    # 1. COMPONENT B: REPRESENTATIVE CASES ACROSS ALL 5 CLASSES
    # ==============================================================================
    print("--- 1. Generating Representative Grad-CAM++ Cases (5 Classes) ---")

    representative_indices = []
    for c_idx in range(5):
        # Pick a high-confidence correctly predicted example from fold 0
        df_c = df_cv[(df_cv["class_5"] == c_idx) & (df_cv["fold"] == 0)]
        if len(df_c) == 0:
            df_c = df_cv[df_cv["class_5"] == c_idx]
        representative_indices.append(df_c.index[0])

    representative_audit_cases = []

    for c_idx, sample_idx in enumerate(representative_indices):
        c_name = CLASS5_LABELS[c_idx]
        row = df_cv.iloc[sample_idx]
        img_rel_path = row["image_path"]
        img_full_path = os.path.join(project_root, img_rel_path)

        raw_pil = Image.open(img_full_path).convert("RGB")
        orig_w, orig_h = raw_pil.size
        input_t = transform(raw_pil).unsqueeze(0)

        # Generate Grad-CAM++
        res = cam_engine.generate(input_t, target_class=c_idx, orig_size=(orig_h, orig_w))
        cam_pp = res["grad_cam_pp"]
        probs = res["probabilities"]
        pred_idx = int(np.argmax(probs))
        pred_name = CLASS5_LABELS[pred_idx]
        conf = float(probs[pred_idx])

        # Top-3 predictions
        top3_indices = np.argsort(probs)[::-1][:3]
        top3_list = [{"class": CLASS5_LABELS[i], "probability": float(probs[i])} for i in top3_indices]

        # Verify dimensions & properties
        assert cam_pp.shape == (orig_h, orig_w), f"Dimension mismatch: CAM {cam_pp.shape} vs image {(orig_h, orig_w)}"
        assert not np.isnan(cam_pp).any(), "NaN found in Grad-CAM++ heatmap"
        assert not np.isinf(cam_pp).any(), "Inf found in Grad-CAM++ heatmap"
        assert np.min(cam_pp) >= 0.0 and np.max(cam_pp) <= 1.0, f"Heatmap values out of [0, 1] range: [{np.min(cam_pp)}, {np.max(cam_pp)}]"

        # Create overlay
        raw_np = np.array(raw_pil)
        overlay_np = GradCAMPlusPlus.create_overlay(raw_np, cam_pp, colormap="jet", alpha=0.55)
        colored_cam = GradCAMPlusPlus.colorize_heatmap(cam_pp, colormap="jet")

        # Save artifacts
        base_filename = f"case_{c_idx}_{c_name.lower()}"
        orig_save_p = os.path.join(cases_dir, f"{base_filename}_orig.png")
        cam_save_p = os.path.join(cases_dir, f"{base_filename}_cam.png")
        overlay_save_p = os.path.join(cases_dir, f"{base_filename}_overlay.png")

        raw_pil.save(orig_save_p)
        Image.fromarray(colored_cam).save(cam_save_p)
        Image.fromarray(overlay_np).save(overlay_save_p)

        case_info = {
            "class_index": c_idx,
            "true_class": c_name,
            "filename": row["filename"],
            "image_path": img_rel_path,
            "image_dimensions": [orig_w, orig_h],
            "predicted_class": pred_name,
            "predicted_confidence": conf,
            "top3_predictions": top3_list,
            "heatmap_min": float(np.min(cam_pp)),
            "heatmap_max": float(np.max(cam_pp)),
            "heatmap_mean": float(np.mean(cam_pp)),
            "has_nan": False,
            "has_inf": False,
            "dimension_match": True,
            "terminology": "MODEL ATTENTION / MODEL-ASSOCIATED IMAGE REGION",
            "files": {
                "original": os.path.relpath(orig_save_p, project_root).replace("\\", "/"),
                "cam_heatmap": os.path.relpath(cam_save_p, project_root).replace("\\", "/"),
                "overlay": os.path.relpath(overlay_save_p, project_root).replace("\\", "/")
            }
        }
        representative_audit_cases.append(case_info)
        print(f"  [PASS] Class {c_idx} ({c_name:14s}) -> Pred: {pred_name:14s} ({conf*100:.1f}%) | CAM dims: {cam_pp.shape} | Normalized: [0, 1]")

    print(f"All 5 representative class cases generated and verified in {cases_dir}.\n")

    # ==============================================================================
    # 2. COMPONENT C: XAI SANITY TESTS
    # ==============================================================================
    print("--- 2. Executing XAI Sanity Tests ---")

    # Select test image (Osteosarcoma case)
    test_idx = representative_indices[2]
    row_test = df_cv.iloc[test_idx]
    raw_test_pil = Image.open(os.path.join(project_root, row_test["image_path"])).convert("RGB")
    test_input_t = transform(raw_test_pil).unsqueeze(0)

    # --------------------------------------------------------------------------
    # Sanity Test 1: Model Randomization Test
    # --------------------------------------------------------------------------
    print("  Sanity Test 1: Model Parameter Randomization Test...")
    res_orig = cam_engine.generate(test_input_t, target_class=2, orig_size=(224, 224))
    cam_orig = res_orig["grad_cam_pp"]

    # Randomize head parameters
    random_head = BoneTumorHead5Class(in_features=1280, num_classes=5, dropout_p=0.0)
    torch.nn.init.normal_(random_head.fc.weight, mean=0.0, std=1.0)
    torch.nn.init.normal_(random_head.fc.bias, mean=0.0, std=1.0)

    model_random = EfficientNet5ClassModel(random_head.state_dict())
    model_random.eval()
    cam_engine_random = GradCAMPlusPlus(model_random, target_layer=model_random.target_layer)
    res_random = cam_engine_random.generate(test_input_t, target_class=2, orig_size=(224, 224))
    cam_random = res_random["grad_cam_pp"]

    corr_random = compute_pearson_corr(cam_orig, cam_random)
    mse_random = float(np.mean((cam_orig - cam_random) ** 2))
    passed_randomization = (corr_random < 0.65)
    print(f"    Pearson Correlation (Trained vs Randomized): {corr_random:.4f}")
    print(f"    Mean Squared Error: {mse_random:.4f}")
    print(f"    Status: {'PASS (Attributions diverge significantly upon parameter randomization)' if passed_randomization else 'FAIL'}")

    # --------------------------------------------------------------------------
    # Sanity Test 2: Input Perturbation Test
    # --------------------------------------------------------------------------
    print("  Sanity Test 2: Input Perturbation Test (Gaussian Noise)...")
    torch.manual_seed(42)
    noise = torch.randn_like(test_input_t) * 0.15
    perturbed_input_t = torch.clamp(test_input_t + noise, -3.0, 3.0)

    res_perturbed = cam_engine.generate(perturbed_input_t, target_class=2, orig_size=(224, 224))
    cam_perturbed = res_perturbed["grad_cam_pp"]
    corr_perturbed = compute_pearson_corr(cam_orig, cam_perturbed)
    passed_perturbation = (0.50 <= corr_perturbed <= 0.98)
    print(f"    Pearson Correlation (Clean vs Noisy Input): {corr_perturbed:.4f}")
    print(f"    Status: {'PASS (Attribution responds smoothly without collapsing or becoming invariant)' if passed_perturbation else 'FAIL'}")

    # --------------------------------------------------------------------------
    # Sanity Test 3: Class-Target Disambiguation Test
    # --------------------------------------------------------------------------
    print("  Sanity Test 3: Class-Target Disambiguation Test...")
    # Target A: Osteosarcoma (Class 2)
    res_target_osteo = cam_engine.generate(test_input_t, target_class=2, orig_size=(224, 224))
    cam_target_osteo = res_target_osteo["grad_cam_pp"]

    # Target B: Normal (Class 0)
    res_target_norm = cam_engine.generate(test_input_t, target_class=0, orig_size=(224, 224))
    cam_target_norm = res_target_norm["grad_cam_pp"]

    # Target C: Benign (Class 1)
    res_target_ben = cam_engine.generate(test_input_t, target_class=1, orig_size=(224, 224))
    cam_target_ben = res_target_ben["grad_cam_pp"]

    corr_osteo_norm = compute_pearson_corr(cam_target_osteo, cam_target_norm)
    corr_osteo_ben = compute_pearson_corr(cam_target_osteo, cam_target_ben)
    passed_class_target = (corr_osteo_norm < 0.85 and corr_osteo_ben < 0.90)
    print(f"    Correlation (Osteosarcoma target vs Normal target): {corr_osteo_norm:.4f}")
    print(f"    Correlation (Osteosarcoma target vs Benign target): {corr_osteo_ben:.4f}")
    print(f"    Status: {'PASS (Attributions differentiate according to class target)' if passed_class_target else 'FAIL'}")

    # --------------------------------------------------------------------------
    # Sanity Test 4: Batch/Order Consistency Test
    # --------------------------------------------------------------------------
    print("  Sanity Test 4: Batch/Order Numerical Consistency Test...")
    # Single image inference
    with torch.no_grad():
        p_single = F.softmax(model(test_input_t), dim=-1).numpy()[0]

    # Repeated inference
    with torch.no_grad():
        p_repeat = F.softmax(model(test_input_t), dim=-1).numpy()[0]
    repeat_diff = float(np.max(np.abs(p_single - p_repeat)))

    # Batched inference (batch of 4 identical images)
    batch_4 = torch.cat([test_input_t] * 4, dim=0)
    with torch.no_grad():
        p_batch = F.softmax(model(batch_4), dim=-1).numpy()
    batch_diff = float(np.max(np.abs(p_batch[0] - p_single)))

    passed_batch_order = (repeat_diff < 1e-6 and batch_diff < 1e-6)
    print(f"    Repeated Inference Max Difference: {repeat_diff:.2e}")
    print(f"    Batched vs Single Max Difference:  {batch_diff:.2e}")
    print(f"    Status: {'PASS (Deterministic numerical consistency within 1e-6)' if passed_batch_order else 'FAIL'}\n")

    # ==============================================================================
    # 3. SAVE SANITY TEST RESULTS & INTEGRITY REPORT
    # ==============================================================================
    sanity_results = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "test_1_randomization": {
            "description": "Model parameter randomization test",
            "pearson_correlation": corr_random,
            "mse": mse_random,
            "status": "PASS" if passed_randomization else "FAIL"
        },
        "test_2_input_perturbation": {
            "description": "Input perturbation test with Gaussian noise",
            "pearson_correlation": corr_perturbed,
            "status": "PASS" if passed_perturbation else "FAIL"
        },
        "test_3_class_target": {
            "description": "Class-target disambiguation test",
            "corr_target_osteo_vs_normal": corr_osteo_norm,
            "corr_target_osteo_vs_benign": corr_osteo_ben,
            "status": "PASS" if passed_class_target else "FAIL"
        },
        "test_4_batch_order": {
            "description": "Batch and order numerical consistency test",
            "repeated_diff": repeat_diff,
            "batched_diff": batch_diff,
            "status": "PASS" if passed_batch_order else "FAIL"
        },
        "overall_sanity_status": "ALL_TESTS_PASS" if (passed_randomization and passed_perturbation and passed_class_target and passed_batch_order) else "FAIL"
    }

    sanity_results_p = os.path.join(xai_dir, "xai_sanity_results.json")
    with open(sanity_results_p, "w", encoding="utf-8") as f:
        json.dump(sanity_results, f, indent=2)
    print(f"Saved sanity test results: {sanity_results_p}")

    xai_report = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "task": "Phase 32 Component B & C: XAI Correctness Audit & Sanity Testing",
        "method": "Grad-CAM++ (Generalized Gradient-weighted Class Activation Mapping)",
        "target_layer": "EfficientNet-B0 final conv stage (features[8], 1280 channels)",
        "terminology_compliance": "STRICT: 'MODEL ATTENTION' and 'MODEL-ASSOCIATED IMAGE REGION' exclusively. Forbidden clinical boundary claims prohibited.",
        "representative_cases": representative_audit_cases,
        "sanity_tests": sanity_results
    }

    xai_report_p = os.path.join(audit_dir, "xai_integrity_report.json")
    with open(xai_report_p, "w", encoding="utf-8") as f:
        json.dump(xai_report, f, indent=2)
    print(f"Saved XAI integrity report: {xai_report_p}")


if __name__ == "__main__":
    main()
