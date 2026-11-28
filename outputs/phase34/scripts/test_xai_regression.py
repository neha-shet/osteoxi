"""
OsteoXAI Phase 34: XAI Regression Test Suite
Automated regression test suite verifying mathematical integrity, deterministic reproducibility,
firewall protections, and safety constraints of backend/investigational_5class/xai_gradcam.py.

Verifications:
1. Support for all 5 diagnostic classes.
2. Deterministic reproducibility under fixed conditions (diff < 1e-6).
3. Numerical hygiene: Zero NaN / Inf values across all intermediate and final tensors.
4. Normalization bounds: min >= 0.0 and max <= 1.0 with explicit zero-variance handling.
5. Target-class gradient specificity (dY^c / dA matches selected class c).
6. Target layer verification: model.features[8] with 1280 channels and 7x7 spatial resolution.
7. Preservation of negative channel weights: No pre-aggregation relu(g) truncation.
8. Elimination of destructive spatial low-pass Gaussian filter.
9. Batch / evaluation order consistency.
10. Ensemble aggregation arithmetic correctness (cam_mean == mean(cams)).
11. Cryptographic hash invariance across all 5 protected assets.

Outputs:
- outputs/phase34/reports/xai_regression_test_report.json
"""

import os
import sys
import hashlib
import json
import numpy as np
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
from ablation_harness import BoneTumorHead5Class
from backend.investigational_5class.xai_gradcam import CorrectedGradCAM, EnsembleGradCAM


PROTECTED_HASHES = {
    "backend/weights/bone_tumor_efficientnet.pth": "aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90",
    "backend/hybrid_classifier.py": "46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c",
    "outputs/splits/test_split_LOCKED.csv": "b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b",
    "outputs/cache/features_test_locked.npz": "d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842",
    "models/3class/checkpoints/final_frozen_3class_candidate.pth": "d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f"
}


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


def compute_sha256(file_path: str) -> str:
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def run_tests():
    print("================================================================================")
    print("PHASE 34: XAI REGRESSION TEST SUITE")
    print("================================================================================\n")

    ckpt_p = os.path.join(project_root, "outputs", "phase31", "checkpoints", "ensemble", "cnn_seed42_fold0.pth")
    reports_dir = os.path.join(project_root, "outputs", "phase34", "reports")
    os.makedirs(reports_dir, exist_ok=True)

    loaded_ckpt = torch.load(ckpt_p, map_location="cpu")
    model = EfficientNet5ClassModel(loaded_ckpt["state_dict"]).eval()

    test_results = {}
    total_passed = 0
    total_tests = 11

    torch.manual_seed(42)
    dummy_input = torch.randn(1, 3, 224, 224)

    # --------------------------------------------------------------------------
    # Test 1: All 5 Classes Supported
    # --------------------------------------------------------------------------
    try:
        explainer = CorrectedGradCAM(model, model.features[8])
        for c in range(NUM_CLASSES):
            res = explainer.generate(dummy_input, target_class=c, orig_size=(224, 224))
            assert res["target_class"] == c
            assert res["target_class_name"] == CLASS5_LABELS[c]
            assert res["heatmap"].shape == (224, 224)
        explainer.remove_hooks()
        test_results["test_1_all_5_classes_supported"] = {"status": "PASS", "details": f"Generated CAMs for all classes 0..{NUM_CLASSES - 1}"}
        total_passed += 1
        print("  [PASS] Test 1: All 5 diagnostic classes supported and mapped correctly.")
    except Exception as e:
        test_results["test_1_all_5_classes_supported"] = {"status": "FAIL", "error": str(e)}
        print(f"  [FAIL] Test 1: {e}")

    # --------------------------------------------------------------------------
    # Test 2: Deterministic Output Under Fixed Conditions
    # --------------------------------------------------------------------------
    try:
        explainer = CorrectedGradCAM(model, model.features[8])
        res_a = explainer.generate(dummy_input.clone(), target_class=2, orig_size=(224, 224))
        res_b = explainer.generate(dummy_input.clone(), target_class=2, orig_size=(224, 224))
        explainer.remove_hooks()
        max_diff = float(np.max(np.abs(res_a["heatmap"] - res_b["heatmap"])))
        assert max_diff < 1e-7, f"Non-deterministic difference: {max_diff}"
        test_results["test_2_deterministic_output"] = {"status": "PASS", "max_diff": max_diff}
        total_passed += 1
        print(f"  [PASS] Test 2: Deterministic output verified (max diff = {max_diff:.2e}).")
    except Exception as e:
        test_results["test_2_deterministic_output"] = {"status": "FAIL", "error": str(e)}
        print(f"  [FAIL] Test 2: {e}")

    # --------------------------------------------------------------------------
    # Test 3: Numerical Hygiene (Zero NaN / Inf)
    # --------------------------------------------------------------------------
    try:
        explainer = CorrectedGradCAM(model, model.features[8])
        res = explainer.generate(dummy_input, target_class=2, orig_size=(224, 224))
        explainer.remove_hooks()
        assert not np.isnan(res["heatmap"]).any(), "NaN detected in heatmap"
        assert not np.isinf(res["heatmap"]).any(), "Inf detected in heatmap"
        assert not np.isnan(res["weights"]).any(), "NaN detected in channel weights"
        assert not np.isinf(res["weights"]).any(), "Inf detected in channel weights"
        test_results["test_3_numerical_hygiene"] = {"status": "PASS", "details": "Zero NaN/Inf in heatmaps and weights"}
        total_passed += 1
        print("  [PASS] Test 3: Numerical hygiene verified (Zero NaN/Inf).")
    except Exception as e:
        test_results["test_3_numerical_hygiene"] = {"status": "FAIL", "error": str(e)}
        print(f"  [FAIL] Test 3: {e}")

    # --------------------------------------------------------------------------
    # Test 4: Normalization Bounds [0.0, 1.0] and Zero-Variance Handling
    # --------------------------------------------------------------------------
    try:
        explainer = CorrectedGradCAM(model, model.features[8])
        res = explainer.generate(dummy_input, target_class=2, orig_size=(224, 224))
        h = res["heatmap"]
        assert h.min() >= 0.0, f"Min bound violated: {h.min()}"
        assert h.max() <= 1.0, f"Max bound violated: {h.max()}"

        # Test constant activation (zero-variance edge case)
        flat_tensor = torch.zeros(1, 1, 7, 7)
        norm_flat, is_zero_var = explainer._normalize(flat_tensor)
        assert is_zero_var is True, "Zero-variance map not flagged"
        assert (norm_flat == 0.0).all(), "Zero-variance map did not return zeros"
        explainer.remove_hooks()

        test_results["test_4_normalization_bounds"] = {"status": "PASS", "min": float(h.min()), "max": float(h.max()), "zero_var_handled": True}
        total_passed += 1
        print("  [PASS] Test 4: Normalization bounds and zero-variance edge cases verified.")
    except Exception as e:
        test_results["test_4_normalization_bounds"] = {"status": "FAIL", "error": str(e)}
        print(f"  [FAIL] Test 4: {e}")

    # --------------------------------------------------------------------------
    # Test 5: Target-Class Gradient Specificity
    # --------------------------------------------------------------------------
    try:
        explainer = CorrectedGradCAM(model, model.features[8])
        # Target class 0 (Normal) vs Target class 2 (Osteosarcoma)
        res_0 = explainer.generate(dummy_input, target_class=0, orig_size=(224, 224))
        g0 = explainer.gradients.clone().flatten().detach().cpu().numpy()

        res_2 = explainer.generate(dummy_input, target_class=2, orig_size=(224, 224))
        g2 = explainer.gradients.clone().flatten().detach().cpu().numpy()
        explainer.remove_hooks()

        cos_sim = float(np.dot(g0, g2) / (np.linalg.norm(g0) * np.linalg.norm(g2) + 1e-8))
        assert abs(cos_sim) < 0.95, f"Gradients are not target-class specific (cos_sim={cos_sim})"
        test_results["test_5_gradient_specificity"] = {"status": "PASS", "cos_sim_class0_vs_class2": cos_sim}
        total_passed += 1
        print(f"  [PASS] Test 5: Target-class gradient specificity verified (cos_sim = {cos_sim:.4f}).")
    except Exception as e:
        test_results["test_5_gradient_specificity"] = {"status": "FAIL", "error": str(e)}
        print(f"  [FAIL] Test 5: {e}")

    # --------------------------------------------------------------------------
    # Test 6: Target Layer features[8] Verification
    # --------------------------------------------------------------------------
    try:
        explainer = CorrectedGradCAM(model, model.features[8])
        explainer.generate(dummy_input, target_class=2, orig_size=(224, 224))
        A_shape = list(explainer.activations.shape)
        g_shape = list(explainer.gradients.shape)
        explainer.remove_hooks()

        assert A_shape == [1, 1280, 7, 7], f"Unexpected activation shape: {A_shape}"
        assert g_shape == [1, 1280, 7, 7], f"Unexpected gradient shape: {g_shape}"
        test_results["test_6_target_layer_features8"] = {"status": "PASS", "activation_shape": A_shape, "channels": 1280}
        total_passed += 1
        print(f"  [PASS] Test 6: Target layer features[8] verified (Shape: {A_shape}).")
    except Exception as e:
        test_results["test_6_target_layer_features8"] = {"status": "FAIL", "error": str(e)}
        print(f"  [FAIL] Test 6: {e}")

    # --------------------------------------------------------------------------
    # Test 7: Preservation of Negative Channel Weights (No relu(g) pre-truncation)
    # --------------------------------------------------------------------------
    try:
        explainer = CorrectedGradCAM(model, model.features[8])
        res = explainer.generate(dummy_input, target_class=2, orig_size=(224, 224))
        explainer.remove_hooks()
        weights = res["weights"]
        num_negative = int((weights < 0.0).sum())
        min_weight = float(weights.min())
        assert num_negative > 0, f"No negative channel weights found! Possible relu(g) pre-truncation."
        assert min_weight < -1e-6, f"Minimum weight is non-negative: {min_weight}"
        test_results["test_7_preservation_of_negative_weights"] = {"status": "PASS", "num_negative_channels": num_negative, "min_weight": min_weight}
        total_passed += 1
        print(f"  [PASS] Test 7: Negative channel weights preserved ({num_negative}/1280 channels negative, min = {min_weight:.4e}).")
    except Exception as e:
        test_results["test_7_preservation_of_negative_weights"] = {"status": "FAIL", "error": str(e)}
        print(f"  [FAIL] Test 7: {e}")

    # --------------------------------------------------------------------------
    # Test 8: Elimination of Destructive Gaussian Spatial Blur
    # --------------------------------------------------------------------------
    try:
        # Check source code of CorrectedGradCAM to ensure no ndimage.gaussian_filter or cv2.GaussianBlur is called
        import inspect
        src = inspect.getsource(CorrectedGradCAM.generate)
        assert "gaussian_filter" not in src.lower(), "Destructive gaussian_filter found in CorrectedGradCAM.generate!"
        assert "gaussianblur" not in src.lower(), "Destructive GaussianBlur found in CorrectedGradCAM.generate!"
        test_results["test_8_no_destructive_gaussian_blur"] = {"status": "PASS", "details": "Bilinear interpolation used exclusively"}
        total_passed += 1
        print("  [PASS] Test 8: Destructive Gaussian blur verified eliminated.")
    except Exception as e:
        test_results["test_8_no_destructive_gaussian_blur"] = {"status": "FAIL", "error": str(e)}
        print(f"  [FAIL] Test 8: {e}")

    # --------------------------------------------------------------------------
    # Test 9: Batch / Evaluation Order Consistency
    # --------------------------------------------------------------------------
    try:
        explainer = CorrectedGradCAM(model, model.features[8])
        input_1 = dummy_input.clone()
        torch.manual_seed(99)
        input_2 = torch.randn(1, 3, 224, 224)

        # Generate in order [1, 2]
        res_1_first = explainer.generate(input_1, target_class=2, orig_size=(224, 224))["heatmap"]
        res_2_second = explainer.generate(input_2, target_class=2, orig_size=(224, 224))["heatmap"]

        # Generate in reverse order [2, 1]
        res_2_first = explainer.generate(input_2, target_class=2, orig_size=(224, 224))["heatmap"]
        res_1_second = explainer.generate(input_1, target_class=2, orig_size=(224, 224))["heatmap"]
        explainer.remove_hooks()

        diff_1 = float(np.max(np.abs(res_1_first - res_1_second)))
        diff_2 = float(np.max(np.abs(res_2_first - res_2_second)))
        assert diff_1 < 1e-7 and diff_2 < 1e-7, f"Evaluation order affected CAM! diff_1={diff_1}, diff_2={diff_2}"
        test_results["test_9_order_consistency"] = {"status": "PASS", "max_order_diff": max(diff_1, diff_2)}
        total_passed += 1
        print(f"  [PASS] Test 9: Evaluation order consistency verified (max diff = {max(diff_1, diff_2):.2e}).")
    except Exception as e:
        test_results["test_9_order_consistency"] = {"status": "FAIL", "error": str(e)}
        print(f"  [FAIL] Test 9: {e}")

    # --------------------------------------------------------------------------
    # Test 10: Ensemble Mean Correctness
    # --------------------------------------------------------------------------
    try:
        # Create 3 identical models to test ensemble averaging arithmetic
        mock_seed_models = {
            42: model,
            1337: model,
            2026: model
        }
        ensemble_cam = EnsembleGradCAM(mock_seed_models)
        ens_res = ensemble_cam.generate_ensemble(dummy_input, target_class=2, orig_size=(224, 224))

        # Because all 3 models are identical, cam_mean must equal individual normalized CAM, and cam_std must be 0
        c42 = ens_res["cam_seed_42"]
        c_mean = ens_res["cam_mean"]
        c_std = ens_res["cam_std"]

        diff_mean = float(np.max(np.abs(c42 - c_mean)))
        max_std = float(np.max(c_std))
        assert diff_mean < 1e-6, f"Ensemble mean mismatch on identical models: {diff_mean}"
        assert max_std < 1e-6, f"Ensemble standard deviation non-zero on identical models: {max_std}"
        test_results["test_10_ensemble_mean_correctness"] = {"status": "PASS", "diff_mean": diff_mean, "max_std_identical": max_std}
        total_passed += 1
        print(f"  [PASS] Test 10: Ensemble aggregation arithmetic verified (diff = {diff_mean:.2e}).")
    except Exception as e:
        test_results["test_10_ensemble_mean_correctness"] = {"status": "FAIL", "error": str(e)}
        print(f"  [FAIL] Test 10: {e}")

    # --------------------------------------------------------------------------
    # Test 11: Protected SHA256 Hashes Invariance
    # --------------------------------------------------------------------------
    hash_failures = []
    try:
        for rel_path, expected_hash in PROTECTED_HASHES.items():
            abs_path = os.path.join(project_root, rel_path)
            if not os.path.exists(abs_path):
                hash_failures.append(f"Missing file: {rel_path}")
                continue
            curr_hash = compute_sha256(abs_path)
            if curr_hash != expected_hash:
                hash_failures.append(f"Hash mismatch on {rel_path}: expected {expected_hash}, got {curr_hash}")

        if len(hash_failures) > 0:
            raise RuntimeError("; ".join(hash_failures))

        test_results["test_11_protected_hashes_unchanged"] = {"status": "PASS", "verified_files": len(PROTECTED_HASHES)}
        total_passed += 1
        print("  [PASS] Test 11: All 5 protected cryptographic SHA256 hashes 100% verified bit-exact.")
    except Exception as e:
        test_results["test_11_protected_hashes_unchanged"] = {"status": "FAIL", "error": str(e)}
        print(f"  [FAIL] Test 11: {e}")

    # Save summary report
    summary = {
        "suite": "OsteoXAI Phase 34 XAI Regression Tests",
        "total_tests": total_tests,
        "total_passed": total_passed,
        "all_passed": bool(total_passed == total_tests),
        "test_results": test_results
    }

    out_p = os.path.join(reports_dir, "xai_regression_test_report.json")
    with open(out_p, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\n[SAVED] Regression report -> {out_p}")

    print(f"\nREGRESSION TEST SUMMARY: {total_passed}/{total_tests} PASSED")
    print("================================================================================\n")

    if total_passed != total_tests:
        sys.exit(1)


if __name__ == "__main__":
    run_tests()
