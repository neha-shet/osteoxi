"""
scratch/audit_phase29_hardened.py
Phase 29 Automated Hardening, XAI, Safety, and API Contract Audit Suite
"""

import os
import io
import sys
import json
import asyncio
import hashlib
import numpy as np
from PIL import Image
import torch
import torch.nn.functional as F

# Add project root to sys.path
sys.path.insert(0, ".")

from backend.radiomics_engine import RadiomicsEngine
from backend.deep_backbone import DeepBackbone
from backend.model_3class import Model3Class
from backend.hybrid_3class import Hybrid3Classifier
from backend.xai_engine import XAIEngine
from backend.report_generator import ReportGenerator
from backend.input_validator import InputValidator
from backend.clinical_cases import ClinicalCaseLibrary
from backend.server import (
    health_check,
    get_clinical_cases,
    analyze_scan,
    simulate_counterfactual,
    generate_report,
    CounterfactualRequest
)
from fastapi import HTTPException, UploadFile

async def run_audits_async():
    print("=" * 80)
    print("PHASE 29: AUTOMATED 3-CLASS HARDENING, XAI & SAFETY AUDIT SUITE")
    print("=" * 80)

    # -------------------------------------------------------------
    # AUDIT 1: Absolute Immutability & Model Loading Audit
    # -------------------------------------------------------------
    print("\n[AUDIT 1/6] Verifying Immutability and Model Loading Checkpoints...")
    expected_hashes = {
        "backend/weights/bone_tumor_efficientnet.pth": "aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90",
        "backend/hybrid_classifier.py": "46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c",
        "outputs/splits/test_split_LOCKED.csv": "b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b",
        "outputs/cache/features_test_locked.npz": "d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842",
        "models/3class/checkpoints/final_frozen_3class_candidate.pth": "d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f"
    }
    for fpath, exp in expected_hashes.items():
        assert os.path.exists(fpath), f"Missing protected file: {fpath}"
        act = hashlib.sha256(open(fpath, "rb").read()).hexdigest()
        assert act == exp, f"Hash mismatch on {fpath}: expected {exp}, got {act}"
        print(f"  [PASS] {fpath}: {act[:16]}... (BITWISE INVARIANT)")

    m3 = Model3Class()
    assert m3.CLASSES == ["NORMAL", "BENIGN", "MALIGNANT"], f"Invalid classes: {m3.CLASSES}"
    print("  [PASS] Model3Class target classes strictly: ['NORMAL', 'BENIGN', 'MALIGNANT']")

    # -------------------------------------------------------------
    # AUDIT 2: Probability & Mathematical Consistency
    # -------------------------------------------------------------
    print("\n[AUDIT 2/6] Probability & Mathematical Consistency...")
    case_lib = ClinicalCaseLibrary()
    for idx, case in enumerate(case_lib.cases[:4]):
        img_np = case_lib.render_case_image(case)
        pred = m3.predict(img_np)
        probs = pred["probabilities"]
        prob_sum = sum(probs.values())
        assert abs(prob_sum - 1.0) < 0.005, f"Case {idx} probabilities do not sum to 1: {prob_sum}"
        
        # Argmax check
        max_cls = max(probs, key=probs.get)
        assert pred["predicted_class"] == max_cls, f"Argmax mismatch: {pred['predicted_class']} vs {max_cls}"
        
        # Confidence check
        assert abs(pred["confidence"] - probs[max_cls]) < 0.001, f"Confidence mismatch: {pred['confidence']} vs {probs[max_cls]}"
        
        # Malignancy boolean check
        assert pred["is_malignant"] == (pred["predicted_class"] == "MALIGNANT"), "is_malignant flag inconsistent"
        print(f"  [PASS] Case {case['id']}: Pred={pred['predicted_class']}, Conf={pred['confidence']*100:.1f}%, ProbSum={prob_sum:.4f}")

    # -------------------------------------------------------------
    # AUDIT 3: Malignant & Benign/Normal Safety Pipeline Integrity
    # -------------------------------------------------------------
    print("\n[AUDIT 3/6] Malignant & Benign/Normal Safety Pipeline Integrity...")
    # Evaluate across server analyze_scan to ensure no layer overrides or corrupts class predictions
    for case in case_lib.cases:
        resp = await analyze_scan(case_id=case["id"], file=None)
        diag = resp["diagnosis"]
        pred_cls = diag["predicted_class"]
        
        # Verify 3-class target domain
        assert pred_cls in ["NORMAL", "BENIGN", "MALIGNANT"], f"Invalid API predicted_class: {pred_cls}"
        
        # Verify no post-processing transforms malignant to benign
        if diag["probabilities"]["MALIGNANT"] > 0.60:
            assert pred_cls == "MALIGNANT", f"Safety violation: Malignant probability {diag['probabilities']['MALIGNANT']} but classified as {pred_cls}"
        
        # Verify archived metadata exists without overriding primary diagnosis
        assert "subtypes_5class_archived" in diag
        assert diag["subtypes_5class_archived"]["status"] == "Archived 5-Class Subtype Reference (Not Primary Prediction)"
        print(f"  [PASS] Case {case['id']} ({case['category']}) -> Primary 3-Class: {pred_cls} (Confidence: {diag['confidence']*100:.1f}%)")

    # -------------------------------------------------------------
    # AUDIT 4: XAI Class Target Alignment & Heatmap Integrity
    # -------------------------------------------------------------
    print("\n[AUDIT 4/6] XAI Engine 3-Class Alignment & Notice Audit...")
    rad_eng = RadiomicsEngine()
    bb = DeepBackbone()
    xai = XAIEngine(rad_eng, bb, model_3class=m3)
    
    # Test all 3 classes
    dummy_img = np.ones((384, 384), dtype=np.float32) * 0.4
    dummy_rad = rad_eng.extract_features(dummy_img)
    
    for c_idx, c_name in enumerate(["NORMAL", "BENIGN", "MALIGNANT"]):
        mock_pred = {
            "predicted_class": c_name,
            "predicted_index": c_idx,
            "confidence": 0.95,
            "probabilities": {c_name: 0.95},
            "is_malignant": (c_name == "MALIGNANT")
        }
        xai_out = xai.compute_full_xai(dummy_img, dummy_rad, mock_pred)
        
        # Heatmap presence and dimensions
        assert "heatmaps" in xai_out
        assert "grad_cam_b64" in xai_out["heatmaps"]
        assert "grad_cam_pp_b64" in xai_out["heatmaps"]
        assert "saliency_b64" in xai_out["heatmaps"]
        assert "lime_overlay_b64" in xai_out["heatmaps"]
        
        # Notice wording
        assert "MODEL ATTENTION" in xai_out["model_attention_notice"]
        assert "Not a confirmed tumor boundary" in xai_out["model_attention_notice"]
        assert "Tumor boundary confirmed" not in xai_out["model_attention_notice"]
        
        # SHAP consistency
        shap = xai_out["shap"]
        assert shap["target_class"] == c_name, f"SHAP target class mismatch: {shap['target_class']} vs {c_name}"
        assert len(shap["waterfall"]) > 0
        
        # Counterfactual consistency
        cf = xai_out["counterfactual"]
        if c_name == "MALIGNANT":
            assert cf["applicable"] is True
            assert len(cf["recommended_perturbations"]) > 0
            assert "BENIGN" in cf["target_state"]
        else:
            assert cf["applicable"] is False
            assert "Non-malignant" in cf["message"]

        print(f"  [PASS] Class {c_idx} ({c_name}): XAI Grad-CAM, SHAP, LIME, Counterfactual perfectly consistent.")

    # -------------------------------------------------------------
    # AUDIT 5: Input Validation & Adversarial Security Gate
    # -------------------------------------------------------------
    print("\n[AUDIT 5/6] Multi-Signal Input Validation & Security Gate...")
    val = InputValidator()
    
    # 1. Blank Black Image
    blank_black = Image.fromarray(np.zeros((300, 300), dtype=np.uint8))
    is_v, code, msg, _ = val.evaluate(blank_black)
    assert not is_v and code == val.CODE_POOR_EXPOSURE, f"Expected exposure rejection, got {code}"
    
    # 2. Blank White Image
    blank_white = Image.fromarray(np.full((300, 300), 255, dtype=np.uint8))
    is_v, code, msg, _ = val.evaluate(blank_white)
    assert not is_v and code == val.CODE_POOR_EXPOSURE, f"Expected exposure rejection, got {code}"
    
    # 3. Natural Color Photograph
    color_img = Image.new("RGB", (300, 300), color=(240, 60, 60))
    is_v, code, msg, _ = val.evaluate(color_img)
    assert not is_v and code == val.CODE_CHROMATIC_NON_MEDICAL, f"Expected chromatic rejection, got {code}"
    
    # 4. Low resolution / Tiny Image
    tiny_img = Image.new("L", (32, 32), color=128)
    is_v, code, msg, _ = val.evaluate(tiny_img)
    assert not is_v and code == val.CODE_CORRUPT_OR_EMPTY, f"Expected resolution rejection, got {code}"
    
    # 5. Non-image corrupted payload via API
    corrupt_bytes = b"This is plain text, not an image."
    corrupt_file = UploadFile(filename="corrupt.txt", file=io.BytesIO(corrupt_bytes))
    try:
        await analyze_scan(case_id=None, file=corrupt_file)
        assert False, "Expected HTTPException 400 for corrupt file!"
    except HTTPException as e:
        assert e.status_code == 400, f"Expected 400, got {e.status_code}"
        assert "Invalid, corrupted, or unsupported image payload" in e.detail
    
    # 6. Valid X-ray
    valid_pil = Image.fromarray((case_lib.render_case_image(case_lib.cases[0]) * 255).astype(np.uint8))
    is_v, code, msg, _ = val.evaluate(valid_pil)
    assert is_v, f"Valid case rejected: {code} - {msg}"
    print("  [PASS] Blank, chromatic, low-res, corrupt, and valid images correctly handled with HTTP 400 and zero crashes.")

    # -------------------------------------------------------------
    # AUDIT 6: Full API Contract & Endpoint Regression
    # -------------------------------------------------------------
    print("\n[AUDIT 6/6] API Contract & Consistency Audit...")
    
    # /health
    r_health = await health_check()
    assert r_health["status"] == "healthy"
    print("  [PASS] GET /health -> 200 Healthy")
    
    # /api/cases
    r_cases = await get_clinical_cases()
    assert len(r_cases["cases"]) >= 6
    print("  [PASS] GET /api/cases -> 200 Valid Cases")
    
    # /api/analyze
    r_an = await analyze_scan(case_id="CASE-OS-01", file=None)
    diag = r_an["diagnosis"]
    assert diag["predicted_class"] in ["NORMAL", "BENIGN", "MALIGNANT"]
    assert "NORMAL" in diag["probabilities"]
    assert "BENIGN" in diag["probabilities"]
    assert "MALIGNANT" in diag["probabilities"]
    print("  [PASS] POST /api/analyze -> 200 3-Class Diagnosis Validated")
    
    # /api/counterfactual
    req = CounterfactualRequest(adjusted_features={"cortical_disruption_index": 0.1, "margin_spiculation_index": 1.0})
    r_cf = await simulate_counterfactual(req)
    cf_pred = r_cf["prediction"]
    assert cf_pred["predicted_class"] in ["NORMAL", "BENIGN", "MALIGNANT"]
    print(f"  [PASS] POST /api/counterfactual -> 200 Adjusted to {cf_pred['predicted_class']}")
    
    # /api/report
    r_rep = await generate_report()
    html_content = r_rep.body.decode("utf-8")
    assert "<!DOCTYPE html>" in html_content
    assert "Clinical validity, regulatory clearance, and suitability for autonomous clinical diagnosis are NOT ESTABLISHED." in html_content
    assert "MODEL ATTENTION" in html_content
    assert "Tumor boundary confirmed" not in html_content
    print("  [PASS] GET /api/report -> 200 Full HTML Report with mandatory disclaimers")

    print("\n" + "=" * 80)
    print("ALL 6 PHASE 29 AUDITS PASSED WITH ZERO ERRORS!")
    print("=" * 80)

def main():
    asyncio.run(run_audits_async())

if __name__ == "__main__":
    main()
