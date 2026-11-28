"""
Unit and Integration Test Suite for OsteoXAI
"""

import numpy as np
from backend.radiomics_engine import RadiomicsEngine
from backend.deep_backbone import DeepBackbone
from backend.hybrid_classifier import HybridClassifier
from backend.xai_engine import XAIEngine
from backend.clinical_cases import ClinicalCaseLibrary
from backend.report_generator import ReportGenerator

def test_all():
    print("Testing OsteoXAI Engine Components...")

    # 1. Clinical Cases
    lib = ClinicalCaseLibrary()
    assert len(lib.cases) >= 6, "Expected at least 6 clinical benchmark cases"
    case = lib.cases[0]
    img = lib.render_case_image(case)
    assert img.shape == (384, 384), f"Unexpected shape {img.shape}"
    assert 0.0 <= img.min() and img.max() <= 1.0, "Image pixel range out of bounds"
    print("[OK] ClinicalCaseLibrary rendered synthetic bone scan successfully.")

    # 2. Radiomics
    rad_eng = RadiomicsEngine()
    feats = rad_eng.extract_features(img)
    assert len(feats) - 2 == len(rad_eng.feature_names), f"Extracted {len(feats) - 2} features vs expected {len(rad_eng.feature_names)}"
    vec = rad_eng.vector_from_features(feats)
    assert vec.shape == (len(rad_eng.feature_names),)
    print(f"[OK] RadiomicsEngine extracted {len(feats)} features (GLCM, Morphology, Clinical).")

    # 3. Deep Backbone
    deep_bb = DeepBackbone()
    fwd = deep_bb.forward(img)
    assert fwd["embedding"].shape == (128,)
    print("[OK] DeepBackbone forward pass completed (128D embedding).")

    # 4. Hybrid Classifier
    clf = HybridClassifier()
    pred = clf.predict(fwd["embedding"], vec, fwd_meta=fwd, rad_dict=feats)
    assert "predicted_class" in pred
    assert pred["predicted_class"] == "Osteosarcoma", f"Expected Osteosarcoma for Case 1, got {pred['predicted_class']}"
    assert 0.0 <= pred["confidence"] <= 1.0
    print(f"[OK] HybridClassifier predicted: {pred['predicted_class']} ({pred['confidence']*100:.1f}%), Staging: {pred['msts_stage']}")

    # 5. XAI Engine (SHAP, LIME, Grad-CAM, Saliency)
    xai = XAIEngine(rad_eng, deep_bb, clf)
    xai_res = xai.compute_full_xai(img, feats, pred)
    assert "heatmaps" in xai_res
    assert "shap" in xai_res
    assert "lime" in xai_res
    assert "clinical_concepts" in xai_res
    assert len(xai_res["shap"]["top_drivers_positive"]) > 0
    print("[OK] XAIEngine generated SHAP attributions, LIME superpixels, Grad-CAM, and Saliency.")

    # 6. Counterfactual simulation
    cf_res = xai.simulate_what_if(feats, fwd["embedding"], {"cortical_disruption_index": 0.1, "margin_spiculation_index": 1.05})
    assert "prediction" in cf_res
    print(f"[OK] Counterfactual simulation: adjusted diagnosis -> {cf_res['prediction']['predicted_class']}")

    # 7. Report Generator
    rep_gen = ReportGenerator()
    html = rep_gen.generate_html_report(case, pred, xai_res, feats)
    assert "<html" in html and "OsteoXAI" in html
    print(f"[OK] ReportGenerator created {len(html)} bytes of clinical HTML report.")

    print("\nALL BACKEND TESTS PASSED SUCCESSFULLY! >> READY")

if __name__ == "__main__":
    test_all()
