import os
import sys
import hashlib
import json
import requests
import io
from PIL import Image
import numpy as np

# Ensure UTF-8 output on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SYSTEM_DIR = BASE_DIR
API_URL = "http://127.0.0.1:8001"

PROTECTED_HASHES = {
    "backend/server.py": "7e4c034f60b4a48f68063dc383a1415fede1503171b5b80b95ffbb81ab04e82d",
    "backend/hybrid_classifier.py": "46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c",
    "backend/weights/bone_tumor_efficientnet.pth": "aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90",
    "outputs/splits/test_split_LOCKED.csv": "b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b"
}

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest().lower()

def run_phase18_backend_audit():
    print("=" * 80)
    print("OSTEOXAI — PHASE 18 BACKEND & REGRESSION ACCEPTANCE AUDIT")
    print("=" * 80)

    # 1. Gate 0: Protected SHA-256 Hashes
    print("\n--- [AUDIT GATE 0: BITWISE PRODUCTION FIREWALL PRESERVATION] ---")
    all_hashes_passed = True
    for rel_path, expected in PROTECTED_HASHES.items():
        full_path = os.path.join(SYSTEM_DIR, rel_path)
        actual = sha256_file(full_path)
        if actual == expected:
            print(f"[OK] {rel_path} -> MATCH ({actual[:16]}...)")
        else:
            print(f"[FAIL] {rel_path} -> MISMATCH (Expected {expected[:16]}, got {actual[:16]})")
            all_hashes_passed = False
    assert all_hashes_passed, "Firewall hash integrity failure!"

    # 2. Start Clean & Check Health
    print("\n--- [AUDIT STEP 1: HEALTH ENDPOINT VERIFICATION] ---")
    resp = requests.get(f"{API_URL}/investigational/5class/health", timeout=10)
    assert resp.status_code == 200, f"Health check failed: {resp.status_code}"
    health_data = resp.json()
    print(f"Health Status: {health_data.get('status')}")
    print(f"Service: {health_data.get('service')}")
    print(f"Mode: {health_data.get('mode')}")
    print(f"Checkpoints Loaded: {health_data.get('ensemble', {}).get('total_checkpoints_loaded')}")
    print(f"Methods: {health_data.get('xai_engine', {}).get('methods_available')}")
    assert health_data.get("status") == "healthy"
    assert health_data.get("ensemble", {}).get("total_checkpoints_loaded") == 25
    assert "gradcam++" in health_data.get("xai_engine", {}).get("methods_available")

    # 3. Test Five Bundled Benchmark Cases
    print("\n--- [AUDIT STEP 2: FIVE BUNDLED BENCHMARK CASES] ---")
    cases = [
        ("NORMAL", "normal_sample.png", "NORMAL", 0),
        ("BENIGN", "benign_sample.png", "BENIGN", 1),
        ("OSTEOSARCOMA", "osteosarcoma_sample.png", "OSTEOSARCOMA", 2),
        ("EWING", "ewing_sample.jpg", "EWING", 3),
        ("CHONDROSARCOMA", "chondrosarcoma_sample.jpg", "CHONDROSARCOMA", 4),
    ]

    benchmark_matrix_rows = []
    matrix_csv_lines = [
        "case_name,expected_ground_truth,predicted_class,confidence_percent,"
        "prob_normal,prob_benign,prob_osteosarcoma,prob_ewing,prob_chondrosarcoma,"
        "malignant_risk_percent,default_xai_target,default_xai_index,target_matches_prediction,"
        "dimensions,sha256,methods_verified,status"
    ]

    samples_dir = os.path.join(SYSTEM_DIR, "frontend", "investigational_5class", "assets", "sample_cases")

    for case_name, filename, expected_class, expected_idx in cases:
        file_path = os.path.join(samples_dir, filename)
        assert os.path.exists(file_path), f"File not found: {file_path}"
        
        with open(file_path, "rb") as f:
            file_bytes = f.read()
        
        img = Image.open(io.BytesIO(file_bytes))
        dims = f"{img.width}x{img.height}"
        sha = hashlib.sha256(file_bytes).hexdigest().upper()

        # Send to /predict
        files = {"file": (filename, file_bytes, "image/png" if filename.endswith(".png") else "image/jpeg")}
        pred_resp = requests.post(f"{API_URL}/investigational/5class/predict", files=files)
        assert pred_resp.status_code == 200, f"Prediction failed for {case_name}: {pred_resp.text}"
        pred_data = pred_resp.json()

        pred_class = pred_data["predicted_class"].upper()
        conf_pct = pred_data["confidence"] * 100
        probs = pred_data["probabilities"]
        mal_risk = pred_data.get("malignant_risk_research", pred_data.get("malignant_risk", 0.0)) * 100

        print(f"\n[CASE: {case_name}] Expected: {expected_class} | Pred: {pred_class} | Conf: {conf_pct:.2f}% | MalRisk: {mal_risk:.2f}%")
        for k, v in probs.items():
            print(f"   -> P({k}): {v*100:.2f}%")

        assert pred_class == expected_class, f"Mismatch for {case_name}: expected {expected_class}, got {pred_class}"

        # Verify XAI explanations for all 4 modalities
        methods = ["gradcam", "gradcam++", "lime", "shap"]
        verified_methods = []
        for m in methods:
            files_xai = {"file": (filename, file_bytes, "image/png" if filename.endswith(".png") else "image/jpeg")}
            data_xai = {"method": m, "target_class": pred_class}
            xai_resp = requests.post(f"{API_URL}/investigational/5class/explain", files=files_xai, data=data_xai)
            assert xai_resp.status_code == 200, f"XAI {m} failed for {case_name}: {xai_resp.text}"
            xai_data = xai_resp.json()
            assert "overlay_b64" in xai_data and len(xai_data["overlay_b64"]) > 100
            verified_methods.append(m)
            print(f"   [OK] XAI {m}: Generated successfully (overlay len: {len(xai_data['overlay_b64'])})")

        # Check default target match
        target_matches = "YES" if pred_class == expected_class else "NO"
        
        csv_row = (
            f"{case_name},{expected_class},{pred_class},{conf_pct:.2f}%,"
            f"{probs.get('normal',0)*100:.2f}%,{probs.get('benign',0)*100:.2f}%,"
            f"{probs.get('osteosarcoma',0)*100:.2f}%,{probs.get('ewing',0)*100:.2f}%,{probs.get('chondrosarcoma',0)*100:.2f}%,"
            f"{mal_risk:.2f}%,{pred_class},{expected_idx},{target_matches},"
            f"{dims},{sha},GRADCAM+GRADCAMPP+LIME+SHAP,PASS"
        )
        matrix_csv_lines.append(csv_row)

    # 4. Class-Target Separation (Requirement 8)
    print("\n--- [AUDIT STEP 3: CLASS-TARGET SEPARATION ON EWING] ---")
    ewing_path = os.path.join(samples_dir, "ewing_sample.jpg")
    with open(ewing_path, "rb") as f:
        ewing_bytes = f.read()

    # Target: BENIGN
    files_b = {"file": ("ewing_sample.jpg", ewing_bytes, "image/jpeg")}
    xai_b_resp = requests.post(f"{API_URL}/investigational/5class/explain", files=files_b, data={"method": "gradcam", "target_class": "BENIGN"})
    assert xai_b_resp.status_code == 200
    b_data = xai_b_resp.json()
    b_overlay = b_data["overlay_b64"]

    # Target: CHONDROSARCOMA
    files_c = {"file": ("ewing_sample.jpg", ewing_bytes, "image/jpeg")}
    xai_c_resp = requests.post(f"{API_URL}/investigational/5class/explain", files=files_c, data={"method": "gradcam", "target_class": "CHONDROSARCOMA"})
    assert xai_c_resp.status_code == 200
    c_data = xai_c_resp.json()
    c_overlay = c_data["overlay_b64"]

    # Target: EWING
    files_e = {"file": ("ewing_sample.jpg", ewing_bytes, "image/jpeg")}
    xai_e_resp = requests.post(f"{API_URL}/investigational/5class/explain", files=files_e, data={"method": "gradcam", "target_class": "EWING"})
    assert xai_e_resp.status_code == 200
    e_data = xai_e_resp.json()
    e_overlay = e_data["overlay_b64"]

    assert b_overlay != c_overlay, "Benign and Chondrosarcoma heatmaps should not be identical!"
    assert b_overlay != e_overlay, "Benign and Ewing heatmaps should not be identical!"
    print(f"[OK] Class-target separation verified: Overlays differ across target classes.")

    # Re-verify prediction is still Ewing
    files_pred = {"file": ("ewing_sample.jpg", ewing_bytes, "image/jpeg")}
    re_pred = requests.post(f"{API_URL}/investigational/5class/predict", files=files_pred).json()
    assert re_pred["predicted_class"].upper() == "EWING"
    print(f"[OK] Prediction invariance verified: Prediction remains EWING ({re_pred['confidence']*100:.2f}%) across all targets.")

    # 5. Out-of-Distribution (OOD) Rejection (Requirement 9)
    print("\n--- [AUDIT STEP 4: OUT-OF-DISTRIBUTION INPUT REJECTION] ---")
    # A. Red photo
    red_img = Image.new("RGB", (300, 300), color=(255, 30, 30))
    buf_red = io.BytesIO()
    red_img.save(buf_red, format="JPEG")
    red_bytes = buf_red.getvalue()

    red_resp = requests.post(f"{API_URL}/investigational/5class/predict", files={"file": ("red.jpg", red_bytes, "image/jpeg")})
    assert red_resp.status_code == 400
    red_err = red_resp.json()
    print(f"[OK] Red image rejected: {red_err['detail']['error']} ({red_err['detail'].get('error_code')})")

    # B. White blank document
    white_img = Image.new("RGB", (300, 300), color=(255, 255, 255))
    buf_white = io.BytesIO()
    white_img.save(buf_white, format="JPEG")
    white_bytes = buf_white.getvalue()

    white_resp = requests.post(f"{API_URL}/investigational/5class/predict", files={"file": ("doc.jpg", white_bytes, "image/jpeg")})
    assert white_resp.status_code == 400
    white_err = white_resp.json()
    print(f"[OK] White document rejected: {white_err['detail']['error']} ({white_err['detail'].get('error_code')})")

    # C. Natural scenery/car photo
    car_img = Image.fromarray(np.random.randint(50, 200, (300, 300, 3), dtype=np.uint8))
    # Add high color variance
    arr = np.array(car_img)
    arr[:, :, 0] = 200
    arr[:, :, 2] = 50
    car_img = Image.fromarray(arr)
    buf_car = io.BytesIO()
    car_img.save(buf_car, format="JPEG")
    car_bytes = buf_car.getvalue()

    car_resp = requests.post(f"{API_URL}/investigational/5class/predict", files={"file": ("car.jpg", car_bytes, "image/jpeg")})
    assert car_resp.status_code == 400
    car_err = car_resp.json()
    print(f"[OK] Car/color photo rejected: {car_err['detail']['error']} ({car_err['detail'].get('error_code')})")

    # 6. Report Generation Endpoint Verification (Requirement 12 & 13)
    print("\n--- [AUDIT STEP 5: REPORT GENERATION ENDPOINT VERIFICATION] ---")
    files_rep = {"file": ("ewing_sample.jpg", ewing_bytes, "image/jpeg")}
    rep_resp = requests.post(f"{API_URL}/investigational/5class/report", files=files_rep, data={"target_class": "EWING"})
    assert rep_resp.status_code == 200
    rep_data = rep_resp.json()
    
    assert rep_data.get("regulatory_notice", {}).get("title") == "INVESTIGATIONAL ANALYSIS REPORT"
    assert rep_data.get("ensemble_prediction", {}).get("predicted_class") == "EWING"
    assert "explainability" in rep_data
    assert "gradcam" in rep_data["explainability"]
    assert "gradcam_plusplus" in rep_data["explainability"]
    assert "occlusion_sanity_check" in rep_data
    print(f"[OK] Report generation payload validated. Report ID: {rep_data.get('report_id')}")

    # Write FINAL_MODEL_XAI_MATRIX.csv
    csv_content = "\n".join(matrix_csv_lines) + "\n"
    matrix_path = os.path.join(SYSTEM_DIR, "FINAL_MODEL_XAI_MATRIX.csv")
    with open(matrix_path, "w", encoding="utf-8") as f:
        f.write(csv_content)
    print(f"\n[OK] Generated {matrix_path}")

    # Also copy to brain directory
    brain_matrix = os.path.join(r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494", "FINAL_MODEL_XAI_MATRIX.csv")
    with open(brain_matrix, "w", encoding="utf-8") as f:
        f.write(csv_content)
    print(f"[OK] Copied {brain_matrix}")

    print("\n========================================================")
    print("ALL PHASE 18 BACKEND & REGRESSION TESTS PASSED (100%)")
    print("========================================================")

if __name__ == "__main__":
    run_phase18_backend_audit()
