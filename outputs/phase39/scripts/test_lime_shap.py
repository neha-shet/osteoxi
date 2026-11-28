"""
OsteoXAI Phase 39: Comprehensive Automated Test Suite for LIME & SHAP Explainability
Executes 15 rigorous automated tests verifying mathematical validity,
taxonomic alignment, efficiency axioms, and safety firewalls.
"""

import os
import sys
import json
import hashlib
import unittest
import numpy as np
from PIL import Image
from scipy.stats import spearmanr, pearsonr
import torch

MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(MODULE_DIR, "..", "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.xai_model_wrapper import (
    Investigational5ClassModelWrapper,
    CLASS5_LABELS,
    IDX_TO_CLASS5,
    CLASS5_TO_IDX
)
from backend.investigational_5class.xai_lime import Investigational5ClassLIME
from backend.investigational_5class.xai_shap import Investigational5ClassSHAP
from backend.investigational_5class.xai_gradcam import CorrectedGradCAM
from backend.investigational_5class.inference_5class import ModelWrapper as GradModelWrapper


class TestPhase39LimeShap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wrapper_canonical = Investigational5ClassModelWrapper(mode="canonical")
        cls.wrapper_ensemble = Investigational5ClassModelWrapper(mode="ensemble")
        
        # Load a real development radiograph for testing
        test_img_path = os.path.join(PROJECT_ROOT, "dataset", "normal_bone", "IMG002274.png")
        if os.path.exists(test_img_path):
            pil_img = Image.open(test_img_path).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
            cls.test_img = np.array(pil_img, dtype=np.float32) / 255.0
        else:
            # Fallback structured gradient pattern
            xx, yy = np.meshgrid(np.linspace(0, 1, 224), np.linspace(0, 1, 224))
            pattern = np.stack([xx, yy, 0.5 * (xx + yy)], axis=-1).astype(np.float32)
            cls.test_img = pattern

    def test_01_model_wrapper_output_shape_and_range(self):
        """Test 1: Model wrapper predict_proba outputs [N, 5], in [0, 1], summing to 1.0."""
        probs = self.wrapper_canonical.predict_proba(self.test_img)
        self.assertEqual(probs.shape, (1, 5))
        self.assertTrue(np.all(probs >= 0.0) and np.all(probs <= 1.0))
        self.assertAlmostEqual(float(probs.sum()), 1.0, places=5)

    def test_02_model_wrapper_class_ordering(self):
        """Test 2: Model wrapper taxonomy labels match exact 5-class clinical order."""
        expected = ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]
        self.assertEqual(CLASS5_LABELS, expected)
        self.assertEqual(IDX_TO_CLASS5[0], "NORMAL")
        self.assertEqual(IDX_TO_CLASS5[4], "CHONDROSARCOMA")

    def test_03_model_wrapper_modes(self):
        """Test 3: Both canonical (Seed 42) and ensemble (25 checkpoints) execute successfully."""
        p_canon = self.wrapper_canonical.predict_proba(self.test_img)
        p_ens = self.wrapper_ensemble.predict_proba(self.test_img)
        self.assertEqual(p_canon.shape, (1, 5))
        self.assertEqual(p_ens.shape, (1, 5))
        self.assertAlmostEqual(float(p_ens.sum()), 1.0, places=5)

    def test_04_model_wrapper_randomization(self):
        """Test 4: Randomizing model head yields distinct outputs for Adebayo sanity test."""
        rand_wrapper = self.wrapper_canonical.create_randomized_copy(seed=123)
        p_orig = self.wrapper_canonical.predict_proba(self.test_img)
        p_rand = rand_wrapper.predict_proba(self.test_img)
        self.assertEqual(p_rand.shape, (1, 5))
        self.assertGreater(float(np.max(np.abs(p_orig - p_rand))), 0.01)

    def test_05_lime_segmentation(self):
        """Test 5: SLIC superpixel segmentation generates valid non-empty partitions."""
        lime = Investigational5ClassLIME(self.wrapper_canonical, num_segments=30)
        segments, n_segs = lime.segment_image(self.test_img)
        self.assertEqual(segments.shape, (224, 224))
        self.assertGreaterEqual(n_segs, 10)
        self.assertLessEqual(n_segs, 50)

    def test_06_lime_explanation_shape_and_type(self):
        """Test 6: LIME explanation produces normalized 2D map in [0, 1] of shape (224, 224)."""
        lime = Investigational5ClassLIME(self.wrapper_canonical, num_segments=25)
        res = lime.explain_instance(self.test_img, target_class_idx=0, num_samples=30)
        self.assertIn("normalized_map", res)
        self.assertEqual(res["normalized_map"].shape, (224, 224))
        self.assertGreaterEqual(float(res["normalized_map"].min()), 0.0)
        self.assertLessEqual(float(res["normalized_map"].max()), 1.0)

    def test_07_lime_surrogate_fidelity(self):
        """Test 7: LIME local surrogate fits valid regression model."""
        lime = Investigational5ClassLIME(self.wrapper_canonical, num_segments=25)
        res = lime.explain_instance(self.test_img, target_class_idx=0, num_samples=30)
        self.assertIn("surrogate_r2_fidelity", res)
        self.assertIsInstance(res["surrogate_r2_fidelity"], float)

    def test_08_lime_top_positive_negative_segments(self):
        """Test 8: LIME identifies and ranks top positive and negative superpixels."""
        lime = Investigational5ClassLIME(self.wrapper_canonical, num_segments=25)
        res = lime.explain_instance(self.test_img, target_class_idx=0, num_samples=30)
        self.assertIn("top_positive_segments", res)
        self.assertIn("top_negative_segments", res)
        self.assertIsInstance(res["top_positive_segments"], list)

    def test_09_shap_segmentation(self):
        """Test 9: SHAP superpixel partitioning operates reliably."""
        shap = Investigational5ClassSHAP(self.wrapper_canonical, num_segments=25)
        segments, n_segs = shap.segment_image(self.test_img)
        self.assertEqual(segments.shape, (224, 224))
        self.assertGreaterEqual(n_segs, 10)

    def test_10_shap_efficiency_axiom(self):
        """Test 10: SHAP verifies efficiency axiom: sum(phi_i) == f(x) - f(baseline)."""
        shap = Investigational5ClassSHAP(self.wrapper_canonical, num_segments=20)
        res = shap.explain_instance(self.test_img, target_class_idx=0, num_samples=30)
        self.assertTrue(res["efficiency_verified"])
        self.assertLess(res["efficiency_error"], 1e-4)

    def test_11_shap_all_classes_computed(self):
        """Test 11: SHAP computes Shapley value distributions for all 5 classes simultaneously."""
        shap = Investigational5ClassSHAP(self.wrapper_canonical, num_segments=20)
        res = shap.explain_instance(self.test_img, target_class_idx=0, num_samples=30)
        self.assertIn("shapley_values_all_classes", res)
        for label in CLASS5_LABELS:
            self.assertIn(label, res["shapley_values_all_classes"])
            self.assertEqual(len(res["shapley_values_all_classes"][label]), res["num_superpixels"])

    def test_12_shap_normalization_bounds(self):
        """Test 12: SHAP normalized map is bounded in [0.0, 1.0]."""
        shap = Investigational5ClassSHAP(self.wrapper_canonical, num_segments=20)
        res = shap.explain_instance(self.test_img, target_class_idx=0, num_samples=30)
        self.assertEqual(res["normalized_map"].shape, (224, 224))
        self.assertGreaterEqual(float(res["normalized_map"].min()), 0.0)
        self.assertLessEqual(float(res["normalized_map"].max()), 1.0)

    def test_13_class_sensitivity(self):
        """Test 13: Attributions targeting distinct classes are discriminative (correlation < 1.0)."""
        lime = Investigational5ClassLIME(self.wrapper_canonical, num_segments=20)
        res_c0 = lime.explain_instance(self.test_img, target_class_idx=0, num_samples=40)["normalized_map"]
        res_c2 = lime.explain_instance(self.test_img, target_class_idx=2, num_samples=40)["normalized_map"]
        
        # Check standard deviation is non-zero
        self.assertGreater(float(np.std(res_c0)), 1e-5)
        self.assertGreater(float(np.std(res_c2)), 1e-5)
        corr = pearsonr(res_c0.flatten(), res_c2.flatten())[0]
        self.assertFalse(np.isnan(corr))
        self.assertLess(corr, 0.99)

    def test_14_adebayo_randomization_sanity(self):
        """Test 14: Adebayo sanity test passes: randomizing head decorrelates explanation (r < 0.70)."""
        rand_wrapper = self.wrapper_canonical.create_randomized_copy(seed=777)
        lime_trained = Investigational5ClassLIME(self.wrapper_canonical, num_segments=20)
        lime_rand = Investigational5ClassLIME(rand_wrapper, num_segments=20)
        
        map_t = lime_trained.explain_instance(self.test_img, target_class_idx=0, num_samples=40)["normalized_map"]
        map_r = lime_rand.explain_instance(self.test_img, target_class_idx=0, num_samples=40)["normalized_map"]
        
        self.assertGreater(float(np.std(map_t)), 1e-5)
        self.assertGreater(float(np.std(map_r)), 1e-5)
        r = spearmanr(map_t.flatten(), map_r.flatten())[0]
        self.assertFalse(np.isnan(r))
        self.assertLess(r, 0.70)

    def test_15_firewall_and_asset_immutability(self):
        """Test 15: Production 3-class files and locked test set are not modified."""
        hashes_path = os.path.join(PROJECT_ROOT, "outputs", "phase31", "integrity", "protected_hashes_before.json")
        if not os.path.exists(hashes_path):
            hashes_path = os.path.join(PROJECT_ROOT, "outputs", "phase31", "audit", "PRE_PHASE31_PROTECTED_HASHES.json")
        
        self.assertTrue(os.path.exists(hashes_path), "Protected hashes manifest must exist")
        with open(hashes_path, "r", encoding="utf-8") as f:
            expected_hashes = json.load(f)

        for rel_path, expected_sha in expected_hashes.items():
            full_path = os.path.join(PROJECT_ROOT, rel_path)
            self.assertTrue(os.path.exists(full_path), f"Missing baseline asset: {rel_path}")
            h = hashlib.sha256()
            with open(full_path, "rb") as f:
                while chunk := f.read(65536):
                    h.update(chunk)
            actual_sha = h.hexdigest()
            self.assertEqual(actual_sha, expected_sha, f"Hash mismatch on {rel_path}!")


if __name__ == "__main__":
    unittest.main()
