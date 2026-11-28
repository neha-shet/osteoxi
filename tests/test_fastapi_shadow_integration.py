"""
OsteoXAI — Stage 2: Local FastAPI Integration Test Suite
Target: Investigational 5-Class Vision Inference API (backend/investigational_5class/api.py)

Safeguards & Regulatory Governance:
- Research prototype verification only. NOT FOR CLINICAL DIAGNOSTIC USE.
- Zero modification to production files, weights, or baseline backups.
- Strictly synthetic radiograph inputs; zero access to locked test set.
- Proof of baseline active detector authority and shadow observer isolation.
"""

import os
import sys
import io
import time
import socket
import hashlib
import threading
import importlib.machinery
import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage
import requests
import uvicorn

# Set project paths
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.api import app
from backend.input_validator import InputValidator

TEST_HOST = "127.0.0.1"
TEST_PORT = 8009
BASE_URL = f"http://{TEST_HOST}:{TEST_PORT}"


def is_port_available(host: str, port: int) -> bool:
    """Checks whether the local TCP port is free for binding."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex((host, port)) != 0


def make_procedural_projection_array(seed: int = 42) -> np.ndarray:
    """
    Generates a realistic procedural projection bone radiograph array (384x384):
    1. Low peripheral quantum mottle air background (<25/255).
    2. Soft tissue envelope contour spanning vertically across the field.
    3. Longitudinal cortical bone diaphyseal shaft with realistic cortical margins.
    4. Fine trabecular texture and continuous spatial gradients.
    """
    rng = np.random.default_rng(seed)
    # Dark ambient air with quantum mottle readout noise
    arr = rng.normal(12.0, 4.0, (384, 384)).clip(0.0, 25.0).astype(np.float32)
    
    # Soft tissue envelope contour spanning vertically
    y_coords, x_coords = np.ogrid[:384, :384]
    tissue_center = 192.0 + 15.0 * np.sin(y_coords / 60.0)
    tissue_width = 110.0 + 10.0 * np.cos(y_coords / 80.0)
    tissue_mask = np.abs(x_coords - tissue_center) < tissue_width
    arr[tissue_mask] += rng.normal(55.0, 6.0, np.sum(tissue_mask)).clip(35.0, 75.0)
    
    # Cortical bone shaft diaphysis spanning top-to-bottom
    bone_center = tissue_center + 5.0 * np.sin(y_coords / 50.0)
    bone_width = 45.0 + 5.0 * np.sin(y_coords / 70.0)
    bone_mask = np.abs(x_coords - bone_center) < bone_width
    arr[bone_mask] += rng.normal(95.0, 12.0, np.sum(bone_mask)).clip(60.0, 130.0)
    
    # Dense lateral and medial cortical margins
    cortex_mask = bone_mask & (np.abs(x_coords - bone_center) > (bone_width - 8.0))
    arr[cortex_mask] += 40.0
    
    # Radiographic trabecular texture & anatomical gradient smoothing
    arr = ndimage.gaussian_filter(arr, sigma=1.2)
    arr += rng.normal(0.0, 3.0, (384, 384))
    return np.clip(arr, 0.0, 255.0)


def generate_synthetic_standard_bytes() -> bytes:
    """Synthetic standard projection bone radiograph passing all 8 validation stages."""
    arr = make_procedural_projection_array(seed=42).astype(np.uint8)
    pil_img = Image.fromarray(arr, mode="L").convert("RGB")
    buf = io.BytesIO()
    pil_img.save(buf, format="PNG")
    return buf.getvalue()


def generate_synthetic_inverted_bytes() -> bytes:
    """Synthetic photonegative inverted radiograph (bright air background, dark osseous cortex)."""
    std_bytes = generate_synthetic_standard_bytes()
    pil_img = Image.open(io.BytesIO(std_bytes))
    inv_img = ImageOps.invert(pil_img)
    buf = io.BytesIO()
    inv_img.save(buf, format="PNG")
    return buf.getvalue()


def generate_synthetic_disagreement_bytes() -> bytes:
    """
    Synthetic tightly collimated radiograph engineered to isolate shadow-mode divergence:
    - High border luminance & spatial gradient triggering candidate shadow detector (border_mean > 0.55, corner_high_2 > 0.62, gradient > 0.04)
    - Global paper_white_fraction == 0.0 (<= 0.30), so baseline active detector correctly evaluates standard polarity
    - Asymmetric collimation (bottom corners darkened by collimator cutoff < 0.25) prevents Stage 5 ambient light rejection
    - Longitudinal bone structure prevents Stage 7 cross-sectional rejection and passes Stage 8 deep feature gate
    """
    base_arr = make_procedural_projection_array(seed=42)
    # Invert projection density and scale into intermediate transmission range
    inv_field = (255.0 - base_arr) * 0.75 + 10.0
    # Apply asymmetric collimation / lead cutoff to bottom corners only
    inv_field[-46:, :46] *= 0.25   # corner 0 < 0.25
    inv_field[-46:, -46:] *= 0.40  # corner 1 < 0.40
    arr = np.clip(inv_field, 0.0, 255.0).astype(np.uint8)
    pil_img = Image.fromarray(arr, mode="L").convert("RGB")
    buf = io.BytesIO()
    pil_img.save(buf, format="PNG")
    return buf.getvalue()


def generate_synthetic_document_bytes() -> bytes:
    """Non-radiographic paper-white document (paper_white_fraction > 0.85)."""
    arr = np.full((384, 384, 3), 250, dtype=np.uint8)
    # Add dark text-like lines
    arr[50:54, 40:340] = 10
    arr[70:74, 40:340] = 10
    arr[90:94, 40:200] = 10
    pil_img = Image.fromarray(arr, mode="RGB")
    buf = io.BytesIO()
    pil_img.save(buf, format="PNG")
    return buf.getvalue()


class LocalFastAPITestHarness:
    def __init__(self):
        self.server = None
        self.server_thread = None
        self.results = {}

    def start(self, timeout_sec: int = 90) -> bool:
        if not is_port_available(TEST_HOST, TEST_PORT):
            print(f"ERROR: Port {TEST_PORT} is already in use on {TEST_HOST}!")
            return False

        config = uvicorn.Config(
            app=app,
            host=TEST_HOST,
            port=TEST_PORT,
            log_level="error",
            access_log=False
        )
        self.server = uvicorn.Server(config)
        self.server_thread = threading.Thread(target=self.server.run, daemon=True)
        self.server_thread.start()

        # Poll health endpoint until responsive
        start_t = time.time()
        while time.time() - start_t < timeout_sec:
            try:
                r = requests.get(f"{BASE_URL}/investigational/5class/health", timeout=1.5)
                if r.status_code == 200:
                    return True
            except Exception:
                time.sleep(0.8)
        return False

    def stop(self):
        if self.server:
            self.server.should_exit = True
            if self.server_thread:
                self.server_thread.join(timeout=4)


def run_tests():
    print("=" * 80)
    print("OSTEOXAI STAGE 2: LOCAL FASTAPI INTEGRATION TEST SUITE")
    print("=" * 80)

    harness = LocalFastAPITestHarness()
    results = {}
    start_time = time.time()

    # Track pre-test directory files
    pre_test_files = set()
    for root, _, files in os.walk(PROJECT_ROOT):
        for f in files:
            pre_test_files.add(os.path.join(root, f))

    try:
        print(f"Starting isolated Uvicorn server on {BASE_URL}...")
        server_ready = harness.start(timeout_sec=90)
        if not server_ready:
            print("FATAL: Could not bind or start local test server within timeout.")
            results["server_startup"] = ("FAIL", "Server startup timed out")
            return results

        print("Server is active and responsive. Executing integration tests...\n")

        # -------------------------------------------------------------
        # Module 1: Health & Model-Info Endpoints
        # -------------------------------------------------------------
        t0 = time.time()
        try:
            r_health = requests.get(f"{BASE_URL}/investigational/5class/health", timeout=5)
            assert r_health.status_code == 200, f"Health check failed with HTTP {r_health.status_code}"
            h_json = r_health.json()
            assert h_json["status"] == "healthy"
            assert h_json["ensemble"]["total_checkpoints_loaded"] == 25

            r_info = requests.get(f"{BASE_URL}/investigational/5class/model-info", timeout=5)
            assert r_info.status_code == 200, f"Model info failed with HTTP {r_info.status_code}"
            i_json = r_info.json()
            assert i_json["total_checkpoints"] == 25
            assert i_json["taxonomy"] == ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]

            results["test_health_and_model_info"] = ("PASS", f"{time.time() - t0:.2f}s")
            print("PASS: Module 1 (test_health_and_model_info)")
        except Exception as e:
            results["test_health_and_model_info"] = ("FAIL", str(e))
            print(f"FAIL: Module 1 ({e})")

        # -------------------------------------------------------------
        # Module 2: Standard Polarity Radiograph Predict
        # -------------------------------------------------------------
        t0 = time.time()
        try:
            std_bytes = generate_synthetic_standard_bytes()
            files = {"file": ("standard_scan.png", std_bytes, "image/png")}
            r_pred = requests.post(f"{BASE_URL}/investigational/5class/predict", files=files, timeout=30)
            assert r_pred.status_code == 200, f"Expected 200 OK, got {r_pred.status_code}: {r_pred.text}"
            p_json = r_pred.json()
            assert "predicted_class" in p_json
            assert "probabilities" in p_json
            probs = p_json["probabilities"]
            assert set(probs.keys()) == {"normal", "benign", "osteosarcoma", "ewing", "chondrosarcoma"}
            prob_sum = sum(probs.values())
            assert abs(prob_sum - 1.0) < 1e-4, f"Probabilities do not sum to 1.0 ({prob_sum})"

            results["test_standard_polarity_predict"] = ("PASS", f"{time.time() - t0:.2f}s")
            print("PASS: Module 2 (test_standard_polarity_predict)")
        except Exception as e:
            results["test_standard_polarity_predict"] = ("FAIL", str(e))
            print(f"FAIL: Module 2 ({e})")

        # -------------------------------------------------------------
        # Module 3: Inverted Polarity Radiograph Predict
        # -------------------------------------------------------------
        t0 = time.time()
        try:
            inv_bytes = generate_synthetic_inverted_bytes()
            files = {"file": ("inverted_scan.png", inv_bytes, "image/png")}
            r_inv = requests.post(f"{BASE_URL}/investigational/5class/predict", files=files, timeout=30)
            assert r_inv.status_code == 200, f"Expected 200 OK, got {r_inv.status_code}: {r_inv.text}"
            p_inv = r_inv.json()
            assert "predicted_class" in p_inv
            assert sum(p_inv["probabilities"].values()) - 1.0 < 1e-4

            results["test_inverted_polarity_predict"] = ("PASS", f"{time.time() - t0:.2f}s")
            print("PASS: Module 3 (test_inverted_polarity_predict)")
        except Exception as e:
            results["test_inverted_polarity_predict"] = ("FAIL", str(e))
            print(f"FAIL: Module 3 ({e})")

        # -------------------------------------------------------------
        # Module 4: Shadow Disagreement Case & Active Authority Proof
        # -------------------------------------------------------------
        t0 = time.time()
        try:
            dis_bytes = generate_synthetic_disagreement_bytes()
            # 1. Test via HTTP endpoint
            files = {"file": ("tight_collimation.png", dis_bytes, "image/png")}
            r_dis = requests.post(f"{BASE_URL}/investigational/5class/predict", files=files, timeout=30)
            assert r_dis.status_code == 200, f"Expected 200 OK, got {r_dis.status_code}: {r_dis.text}"

            # 2. Strict active authority proof:
            # Compare current InputValidator with unpatched baseline from input_validator.py.bak
            img_dis = Image.open(io.BytesIO(dis_bytes))
            
            # Patched validator (with shadow mode observer)
            val_patched = InputValidator()
            valid_p, code_p, msg_p, tel_p = val_patched.evaluate(img_dis)

            # Unpatched validator loaded from input_validator.py.bak
            bak_path = os.path.join(PROJECT_ROOT, "backend", "input_validator.py.bak")
            loader = importlib.machinery.SourceFileLoader("validator_bak_mod", bak_path)
            bak_mod = loader.load_module()
            val_bak = bak_mod.InputValidator()
            valid_b, code_b, msg_b, tel_b = val_bak.evaluate(img_dis)

            # Assert active decisions are bit-for-bit identical
            assert valid_p == valid_b, "Active validity differed between patched and .bak!"
            assert code_p == code_b, "Active error code differed between patched and .bak!"
            assert tel_p.get("is_inverted_radiograph") == tel_b.get("is_inverted_radiograph"), \
                "Active inversion decision differed between patched and .bak!"

            # Assert shadow observer correctly logged the disagreement
            shadow = tel_p.get("shadow_polarity_validation", {})
            assert "disagreement_flag" in shadow, "Missing disagreement_flag in shadow telemetry"
            if shadow.get("shadow_predicted_inverted") is True:
                assert shadow["disagreement_flag"] is True, "Disagreement flag was not asserted on detector split!"
                assert tel_p.get("is_inverted_radiograph", False) is False, \
                    "Active authority breached: candidate detector inappropriately forced inversion!"

            results["test_shadow_disagreement_and_active_authority"] = ("PASS", f"{time.time() - t0:.2f}s")
            print("PASS: Module 4 (test_shadow_disagreement_and_active_authority)")
        except Exception as e:
            results["test_shadow_disagreement_and_active_authority"] = ("FAIL", str(e))
            print(f"FAIL: Module 4 ({e})")

        # -------------------------------------------------------------
        # Module 5: Explain Endpoint Alignment (Grad-CAM)
        # -------------------------------------------------------------
        t0 = time.time()
        try:
            std_bytes = generate_synthetic_standard_bytes()
            files = {"file": ("scan_for_explain.png", std_bytes, "image/png")}
            data = {"method": "gradcam", "target_class": "OSTEOSARCOMA", "mode": "seed42"}
            r_exp = requests.post(f"{BASE_URL}/investigational/5class/explain", files=files, data=data, timeout=30)
            assert r_exp.status_code == 200, f"Expected 200 OK, got {r_exp.status_code}: {r_exp.text}"
            exp_json = r_exp.json()
            assert exp_json.get("method") == "gradcam"
            assert any(k in exp_json for k in ["map", "heatmap_b64", "overlay_b64", "heatmap_raw", "overlay_base64"]), \
                f"Missing saliency map or overlay in explain response: {list(exp_json.keys())}"
            assert exp_json.get("target_class_label") == "OSTEOSARCOMA" or exp_json.get("target_class") == "OSTEOSARCOMA", \
                f"Target class mismatch in explain response: {exp_json}"

            results["test_explain_endpoint_alignment"] = ("PASS", f"{time.time() - t0:.2f}s")
            print("PASS: Module 5 (test_explain_endpoint_alignment)")
        except Exception as e:
            results["test_explain_endpoint_alignment"] = ("FAIL", str(e))
            print(f"FAIL: Module 5 ({e})")

        # -------------------------------------------------------------
        # Module 6: OOD / Document Rejection & Telemetry PHI Check
        # -------------------------------------------------------------
        t0 = time.time()
        try:
            # 1. Corrupt payload rejection
            files_corrupt = {"file": ("bad_file.png", b"NOT_AN_IMAGE_PAYLOAD", "image/png")}
            r_bad = requests.post(f"{BASE_URL}/investigational/5class/predict", files=files_corrupt, timeout=10)
            assert r_bad.status_code == 400, f"Expected 400 Bad Request, got {r_bad.status_code}"

            # 2. Paper document rejection
            doc_bytes = generate_synthetic_document_bytes()
            files_doc = {"file": ("white_paper_doc.png", doc_bytes, "image/png")}
            r_doc = requests.post(f"{BASE_URL}/investigational/5class/predict", files=files_doc, timeout=10)
            assert r_doc.status_code == 400, f"Expected 400 Bad Request for document, got {r_doc.status_code}"
            doc_err = r_doc.json()["detail"]
            assert doc_err.get("error") == "OUT_OF_DISTRIBUTION_INPUT_REJECTED", \
                f"Expected OUT_OF_DISTRIBUTION_INPUT_REJECTED, got {doc_err}"
            assert doc_err.get("error_code") in ["DOCUMENT_OR_DIAGRAM", "NATURAL_PHOTO_LIGHTING"], \
                f"Unexpected OOD error code: {doc_err.get('error_code')}"
            
            # 3. Telemetry PHI and privacy inspection
            telemetry = doc_err.get("telemetry", {})
            shadow = telemetry.get("shadow_polarity_validation", {})
            
            # Assert zero image bytes or PHI
            assert "shadow_predicted_inverted" in shadow
            for k, v in shadow.items():
                assert not isinstance(v, (bytes, bytearray)), f"Binary bytes leaked in key {k}"
                if isinstance(v, str):
                    assert not v.startswith("data:image"), f"Base64 image leaked in key {k}"
                    assert "white_paper_doc" not in v, f"Filename leaked in telemetry: {v}"

            results["test_ood_rejection_and_telemetry_privacy"] = ("PASS", f"{time.time() - t0:.2f}s")
            print("PASS: Module 6 (test_ood_rejection_and_telemetry_privacy)")
        except Exception as e:
            results["test_ood_rejection_and_telemetry_privacy"] = ("FAIL", str(e))
            print(f"FAIL: Module 6 ({e})")

        # -------------------------------------------------------------
        # Module 7: Ephemeral Zero Disk Persistence Audit
        # -------------------------------------------------------------
        t0 = time.time()
        try:
            post_test_files = set()
            for root, _, files in os.walk(PROJECT_ROOT):
                for f in files:
                    post_test_files.add(os.path.join(root, f))
            
            # Compare file sets (excluding harmless __pycache__ created by Python runtime)
            new_files = [
                f for f in (post_test_files - pre_test_files)
                if "__pycache__" not in f and not f.endswith(".pyc")
            ]
            assert len(new_files) == 0, f"Leaked persistent files detected on disk: {new_files}"

            results["test_zero_disk_persistence"] = ("PASS", f"{time.time() - t0:.2f}s")
            print("PASS: Module 7 (test_zero_disk_persistence)")
        except Exception as e:
            results["test_zero_disk_persistence"] = ("FAIL", str(e))
            print(f"FAIL: Module 7 ({e})")

        # -------------------------------------------------------------
        # Module 8: Cryptographic Seal on Locked Test Set
        # -------------------------------------------------------------
        t0 = time.time()
        try:
            locked_csv = os.path.join(PROJECT_ROOT, "outputs", "splits", "test_split_LOCKED.csv")
            digest = hashlib.sha256(open(locked_csv, "rb").read()).hexdigest()
            expected = "b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b"
            assert digest == expected, f"LOCKED TEST SPLIT COMPROMISED! Got {digest}, expected {expected}"
            results["test_locked_split_cryptographic_seal"] = ("PASS", f"{time.time() - t0:.2f}s")
            print(f"PASS: Module 8 (test_locked_split_cryptographic_seal, SHA: {digest[:16]}...)")
        except Exception as e:
            results["test_locked_split_cryptographic_seal"] = ("FAIL", str(e))
            print(f"FAIL: Module 8 ({e})")

    finally:
        print("\nCleaning up local test server...")
        harness.stop()
        print("Server shutdown cleanly.")

    elapsed_total = time.time() - start_time
    print("=" * 80)
    print(f"INTEGRATION TEST RESULTS SUMMARY (Total Time: {elapsed_total:.2f}s)")
    print("=" * 80)
    passed = sum(1 for status, _ in results.values() if status == "PASS")
    failed = sum(1 for status, _ in results.values() if status == "FAIL")
    skipped = sum(1 for status, _ in results.values() if status == "NOT RUN")
    
    for test_name, (status, detail) in results.items():
        print(f"[{status}] {test_name}: {detail}")
    print("-" * 80)
    print(f"TOTAL: {len(results)} | PASSED: {passed} | FAILED: {failed} | NOT RUN: {skipped}")
    print("=" * 80)
    
    return results


if __name__ == "__main__":
    test_results = run_tests()
    all_passed = all(status == "PASS" for status, _ in test_results.values())
    sys.exit(0 if all_passed else 1)
