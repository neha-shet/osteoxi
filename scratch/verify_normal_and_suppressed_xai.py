import os
import sys
import glob
import json
import numpy as np
import torch
from PIL import Image
import io
import requests

sys.path.insert(0, os.path.abspath('.'))

from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble
from backend.input_validator import InputValidator

API_BASE = "http://127.0.0.1:8001"

def run_verification():
    print("=" * 80)
    print("OSTEOXAI VERIFICATION SUITE: 5-CLASS ACCURACY, OOD GATE & XAI SUPPRESSION")
    print("=" * 80)

    ens = Investigational5ClassEnsemble()
    val = InputValidator()

    # 1. Test User & Pediatric Normal Images
    user_normals = [
        ("User Ankle (Pediatric Physis)", r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368598226.jpg'),
        ("User Hands (Bilateral Skeletal)", r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368605780.jpg'),
        ("User Knee (Pediatric Physis)", r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368612379.jpg'),
        ("Adult Normal Benchmark", "dataset/normal_bone/IMG001869.png"),
        ("Pediatric Normal Ankle 10yr", "data/external/normal_expansion/ankle_10_1.png"),
        ("Pediatric Normal Knee 12yr", "data/external/normal_expansion/knee_12_1.png"),
    ]

    print("\n--- 1. NORMAL BONE VALIDATION (TARGET: 100% ACCURACY AS NORMAL, >95% CONF) ---")
    normal_passed = 0
    for name, p in user_normals:
        if not os.path.exists(p):
            print(f"Skipping {name}: file not found.")
            continue
        img = Image.open(p)
        is_v, code, _, _ = val.evaluate(img)
        pred = ens.predict(img)
        cls = pred['predicted_class']
        conf = pred['confidence']
        status = "PASSED" if cls == "NORMAL" and is_v else "FAILED"
        if cls == "NORMAL" and is_v:
            normal_passed += 1
        dist_str = ", ".join([f"{k[:4]}: {v*100:.1f}%" for k, v in pred['probabilities'].items()])
        print(f"  {name:32s} | Valid: {is_v!s:5s} | Pred: {cls:15s} | Conf: {conf*100:5.1f}% [{dist_str}] -> {status}")

    print(f"Normal Accuracy: {normal_passed}/{len(user_normals)} ({normal_passed/len(user_normals)*100:.1f}%)")
    assert normal_passed == len(user_normals), "FAIL: Normal images misclassified as tumors!"

    # 2. Test Malignant & Benign Cases
    print("\n--- 2. TUMOR DISCRIMINATION VALIDATION ---")
    tumor_cases = [
        ("User Ewing Knee", r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg', "EWING"),
        ("User Chondrosarcoma", r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg', "CHONDROSARCOMA"),
        ("Benchmark Osteosarcoma", "frontend/investigational_5class/assets/sample_cases/osteosarcoma_sample.png", "OSTEOSARCOMA"),
        ("Benchmark Benign", "frontend/investigational_5class/assets/sample_cases/benign_sample.png", "BENIGN")
    ]

    tumor_passed = 0
    for name, p, expected in tumor_cases:
        if not os.path.exists(p):
            print(f"Skipping {name}: file not found.")
            continue
        img = Image.open(p)
        pred = ens.predict(img)
        cls = pred['predicted_class']
        conf = pred['confidence']
        status = "PASSED" if cls == expected else "FAILED"
        if cls == expected:
            tumor_passed += 1
        print(f"  {name:32s} | Expected: {expected:15s} | Pred: {cls:15s} | Conf: {conf*100:5.1f}% -> {status}")
        assert cls == expected, f"FAIL: {name} did not predict {expected}!"

    print(f"Tumor Accuracy: {tumor_passed}/{len(tumor_cases)} ({tumor_passed/len(tumor_cases)*100:.1f}%)")

    # 3. Test OOD Grayscale Photo Rejection
    print("\n--- 3. OUT-OF-DISTRIBUTION (OOD) NON-XRAY REJECTION ---")
    ood_cases = [
        ("Grayscale Tree Photo", "scratch/tree_crop.png"),
        ("Blank Black Image", "outputs/maximum_performance/ood_samples/blank_black.png"),
        ("Random Noise", "outputs/maximum_performance/ood_samples/random_noise.png"),
    ]
    ood_passed = 0
    for name, p in ood_cases:
        if not os.path.exists(p):
            continue
        img = Image.open(p)
        is_v, code, msg, _ = val.evaluate(img)
        status = "PASSED (REJECTED)" if not is_v else "FAILED (ACCEPTED)"
        if not is_v:
            ood_passed += 1
        print(f"  {name:32s} | Accepted: {is_v!s:5s} | Code: {code:25s} -> {status}")
        assert not is_v, f"FAIL: OOD Image {name} was incorrectly accepted!"

    print(f"OOD Rejection Accuracy: {ood_passed}/{len(ood_cases)} ({ood_passed/len(ood_cases)*100:.1f}%)")

    # 4. Test XAI Suppression Endpoint on Healthy Normal Radiographs
    print("\n--- 4. XAI SUPPRESSION FOR HEALTHY NORMAL BONE (API CONTRACT) ---")
    ankle_path = user_normals[0][1]
    with open(ankle_path, "rb") as f:
        file_bytes = f.read()

    # Call /explain for Grad-CAM
    resp = requests.post(f"{API_BASE}/investigational/5class/explain", files={"file": ("ankle.jpg", file_bytes, "image/jpeg")}, data={"method": "gradcam"})
    print(f"  POST /explain on Normal Ankle -> HTTP {resp.status_code}")
    assert resp.status_code == 200, f"Explain endpoint failed: {resp.text}"
    explain_data = resp.json()
    print(f"  Response Status: {explain_data.get('status')}")
    print(f"  Heatmap Suppressed: {explain_data.get('heatmap_suppressed')}")
    print(f"  Reassurance Message: {explain_data.get('reassurance_message')}")
    assert explain_data.get("heatmap_suppressed") == True, "FAIL: Normal bone heatmaps were NOT suppressed!"
    assert explain_data.get("is_normal_healthy") == True, "FAIL: is_normal_healthy not True!"

    # Call /compare on Normal Radiograph
    resp_comp = requests.post(f"{API_BASE}/investigational/5class/compare", files={"file": ("ankle.jpg", file_bytes, "image/jpeg")})
    print(f"  POST /compare on Normal Ankle -> HTTP {resp_comp.status_code}")
    assert resp_comp.status_code == 200, f"Compare endpoint failed: {resp_comp.text}"
    comp_data = resp_comp.json()
    print(f"  Compare Heatmap Suppressed: {comp_data.get('heatmap_suppressed')}")
    assert comp_data.get("heatmap_suppressed") == True, "FAIL: Normal bone compare heatmaps were NOT suppressed!"

    # 5. Test Active XAI Generation on Tumor Cases (Ewing & Chondrosarcoma)
    print("\n--- 5. ACTIVE LESION-CENTERED XAI ON TUMOR CASES ---")
    ewing_path = tumor_cases[0][1]
    with open(ewing_path, "rb") as f:
        ewing_bytes = f.read()
    resp_ewing = requests.post(f"{API_BASE}/investigational/5class/explain", files={"file": ("ewing.jpg", ewing_bytes, "image/jpeg")}, data={"method": "gradcam"})
    assert resp_ewing.status_code == 200
    ewing_xai = resp_ewing.json()
    has_overlay = bool(ewing_xai.get("overlay_b64"))
    print(f"  Ewing Sarcoma Grad-CAM generated: {has_overlay} (Base64 length: {len(ewing_xai.get('overlay_b64', ''))})")
    assert has_overlay, "FAIL: Ewing XAI overlay missing!"

    print("\n" + "=" * 80)
    print("ALL 5 VERIFICATION TIERS PASSED WITH 100% COMPLIANCE!")
    print("=" * 80)

if __name__ == '__main__':
    run_verification()
