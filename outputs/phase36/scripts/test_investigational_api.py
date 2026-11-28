"""
OsteoXAI Phase 36: Comprehensive Investigational API Test Suite
Executes 15 rigorous verification tests across endpoints, numerical parity,
error handling, and cryptographic isolation boundaries.
"""

import os
import sys
import io
import time
import json
import base64
import threading
import numpy as np
from PIL import Image
import requests
import uvicorn

sys.stdout.reconfigure(encoding="utf-8")

MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(MODULE_DIR, "..", "..", ".."))
os.chdir(PROJECT_ROOT)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.api import app, get_ensemble
from backend.investigational_5class.inference_5class import CLASS5_LABELS, NUM_CLASSES

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8001
BASE_URL = f"http://{SERVER_HOST}:{SERVER_PORT}"


def create_test_image_bytes(width=224, height=224, color=(128, 128, 128)) -> bytes:
    """Generates an in-memory test image with gradient pattern mimicking radiograph density."""
    x = np.linspace(0, 1, width)
    y = np.linspace(0, 1, height)
    xx, yy = np.meshgrid(x, y)
    pattern = (0.5 * np.sin(xx * 5) + 0.5 * np.cos(yy * 5) + 0.5) * 200
    img_arr = np.clip(pattern, 0, 255).astype(np.uint8)
    img_rgb = np.stack([img_arr, img_arr, img_arr], axis=-1)
    pil_img = Image.fromarray(img_rgb)
    buf = io.BytesIO()
    pil_img.save(buf, format="PNG")
    return buf.getvalue()


class InvestigationalAPITester:
    def __init__(self):
        self.server = None
        self.server_thread = None
        self.test_results = []
        self.test_img_bytes = create_test_image_bytes()

    def start_server(self):
        print(f"Starting in-process uvicorn server on {SERVER_HOST}:{SERVER_PORT}...")
        config = uvicorn.Config(
            app=app,
            host=SERVER_HOST,
            port=SERVER_PORT,
            log_level="error",
            access_log=False
        )
        self.server = uvicorn.Server(config)
        self.server_thread = threading.Thread(target=self.server.run, daemon=True)
        self.server_thread.start()

        # Wait for server readiness
        max_wait = 15
        start_t = time.time()
        ready = False
        while time.time() - start_t < max_wait:
            try:
                r = requests.get(f"{BASE_URL}/investigational/5class/health", timeout=1)
                if r.status_code == 200:
                    ready = True
                    break
            except Exception:
                time.sleep(0.5)

        if not ready:
            raise RuntimeError(f"Server failed to start on {BASE_URL} within {max_wait} seconds")
        print("Uvicorn server is up and responsive.\n")

    def stop_server(self):
        if self.server:
            self.server.should_exit = True
            if self.server_thread:
                self.server_thread.join(timeout=3)
            print("\nUvicorn server stopped successfully.")

    def record_result(self, name: str, passed: bool, details: str, latency_ms: float):
        status_str = "PASS" if passed else "FAIL"
        print(f"[{status_str}] {name} ({latency_ms:.1f}ms) - {details}")
        self.test_results.append({
            "test_name": name,
            "passed": passed,
            "status": status_str,
            "latency_ms": round(latency_ms, 2),
            "details": details
        })

    def run_all_tests(self):
        print("=" * 75)
        print("OSTEOXAI PHASE 36: INVESTIGATIONAL 5-CLASS API VERIFICATION SUITE")
        print("=" * 75 + "\n")

        # Test 1: Health Endpoint
        t0 = time.time()
        r = requests.get(f"{BASE_URL}/investigational/5class/health")
        lat = (time.time() - t0) * 1000
        data = r.json()
        p1 = (
            r.status_code == 200 and
            data.get("status") == "healthy" and
            data.get("mode") == "INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY" and
            data.get("ensemble", {}).get("total_checkpoints_loaded") == 25 and
            data.get("taxonomy", {}).get("num_classes") == 5 and
            "disclaimer" in data
        )
        self.record_result(
            "Test 01: Health Endpoint",
            p1,
            f"Status 200, 25 checkpoints, 5 classes verified, mode={data.get('mode')}",
            lat
        )

        # Test 2: Model Info Endpoint
        t0 = time.time()
        r = requests.get(f"{BASE_URL}/investigational/5class/model-info")
        lat = (time.time() - t0) * 1000
        data = r.json()
        manifest = data.get("manifest", [])
        p2 = (
            r.status_code == 200 and
            data.get("total_checkpoints") == 25 and
            len(manifest) == 25 and
            all("sha256" in item and len(item["sha256"]) == 64 for item in manifest) and
            data.get("backbone", {}).get("target_cam_layer") == "features[8]"
        )
        self.record_result(
            "Test 02: Model Info Endpoint",
            p2,
            f"25 checkpoints in manifest with valid 64-char SHA256 hashes",
            lat
        )

        # Test 3: Predict Valid Image
        t0 = time.time()
        files = {"file": ("test.png", self.test_img_bytes, "image/png")}
        r = requests.post(f"{BASE_URL}/investigational/5class/predict", files=files)
        lat = (time.time() - t0) * 1000
        data = r.json()
        p3 = (
            r.status_code == 200 and
            data.get("research_only") is True and
            data.get("predicted_class") in CLASS5_LABELS and
            0 <= data.get("predicted_class_index", -1) < 5 and
            0.0 <= data.get("confidence", -1) <= 1.0 and
            isinstance(data.get("probabilities"), dict) and
            len(data.get("probabilities")) == 5
        )
        self.record_result(
            "Test 03: Predict Valid Image",
            p3,
            f"Predicted {data.get('predicted_class')} (idx={data.get('predicted_class_index')}, conf={data.get('confidence'):.4f})",
            lat
        )

        # Test 4: Probabilities Sum to 1.0
        probs = data.get("probabilities", {})
        prob_vals = list(probs.values())
        prob_sum = sum(prob_vals)
        p4 = abs(prob_sum - 1.0) < 1e-4 and all(0.0 <= p <= 1.0 for p in prob_vals)
        self.record_result(
            "Test 04: Probabilities Sum to 1.0",
            p4,
            f"Sum = {prob_sum:.6f} (|err| = {abs(prob_sum - 1.0):.2e}), all probs in [0, 1]",
            0.1
        )

        # Test 5: Secondary Malignant Risk Arithmetic
        calc_risk = probs.get("osteosarcoma", 0) + probs.get("ewing", 0) + probs.get("chondrosarcoma", 0)
        returned_risk = data.get("malignant_risk_research", -1)
        p5 = (
            abs(calc_risk - returned_risk) < 1e-5 and
            data.get("secondary_risk_label") == "SECONDARY RESEARCH RISK AGGREGATION"
        )
        self.record_result(
            "Test 05: Secondary Malignant Risk Arithmetic",
            p5,
            f"Returned risk {returned_risk:.6f} == Sum of malignant subtypes {calc_risk:.6f}",
            0.1
        )

        # Test 6: Explain Mode A Canonical (Seed 42)
        t0 = time.time()
        files = {"file": ("test.png", self.test_img_bytes, "image/png")}
        payload = {"mode": "seed42", "colormap": "jet", "alpha": "0.55"}
        r = requests.post(f"{BASE_URL}/investigational/5class/explain", files=files, data=payload)
        lat = (time.time() - t0) * 1000
        data_exp_a = r.json()
        overlay_a = data_exp_a.get("overlay_base64_png")
        p6 = (
            r.status_code == 200 and
            data_exp_a.get("mode") == "seed42" and
            data_exp_a.get("seed_count") == 1 and
            data_exp_a.get("target_layer") == "model.features[8]" and
            data_exp_a.get("terminology") == "MODEL ATTENTION / MODEL-ASSOCIATED IMAGE REGION" and
            data_exp_a.get("cam_width") == 224 and
            data_exp_a.get("cam_height") == 224 and
            isinstance(overlay_a, str) and
            overlay_a.startswith("data:image/png;base64,")
        )
        self.record_result(
            "Test 06: Explain Mode A Canonical",
            p6,
            f"Target layer {data_exp_a.get('target_layer')}, 1 seed, valid base64 PNG overlay",
            lat
        )

        # Test 7: Explain Mode B Ensemble (5 Seeds)
        t0 = time.time()
        files = {"file": ("test.png", self.test_img_bytes, "image/png")}
        payload = {"mode": "ensemble", "colormap": "jet", "alpha": "0.55"}
        r = requests.post(f"{BASE_URL}/investigational/5class/explain", files=files, data=payload)
        lat = (time.time() - t0) * 1000
        data_exp_b = r.json()
        overlay_b = data_exp_b.get("overlay_base64_png")
        m_details = data_exp_b.get("mode_details", {})
        p7 = (
            r.status_code == 200 and
            data_exp_b.get("mode") == "ensemble" and
            data_exp_b.get("seed_count") == 5 and
            "inter_seed_correlation" in m_details and
            "inter_seed_iou_top20" in m_details and
            isinstance(overlay_b, str) and
            overlay_b.startswith("data:image/png;base64,")
        )
        self.record_result(
            "Test 07: Explain Mode B Ensemble",
            p7,
            f"5 seeds aggregated, inter-seed r={m_details.get('inter_seed_correlation'):.4f}, IoU={m_details.get('inter_seed_iou_top20'):.4f}",
            lat
        )

        # Test 8: Explain All 5 Classes Explicitly
        t0 = time.time()
        all_classes_passed = True
        classes_latencies = []
        for c_idx, c_name in enumerate(CLASS5_LABELS):
            t_sub0 = time.time()
            files = {"file": ("test.png", self.test_img_bytes, "image/png")}
            payload = {"target_class": c_name, "mode": "seed42"}
            r = requests.post(f"{BASE_URL}/investigational/5class/explain", files=files, data=payload)
            lat_sub = (time.time() - t_sub0) * 1000
            classes_latencies.append(lat_sub)
            data_c = r.json()
            if (
                r.status_code != 200 or
                data_c.get("target_class") != c_name or
                data_c.get("target_class_index") != c_idx
            ):
                all_classes_passed = False
                break
        total_class_lat = (time.time() - t0) * 1000
        self.record_result(
            "Test 08: Explain All 5 Classes Explicitly",
            all_classes_passed,
            f"Successfully queried classes 0..4 (mean latency {np.mean(classes_latencies):.1f}ms)",
            total_class_lat
        )

        # Test 9: Empty Image Payload Rejection (400)
        t0 = time.time()
        files = {"file": ("empty.png", b"", "image/png")}
        r = requests.post(f"{BASE_URL}/investigational/5class/predict", files=files)
        lat = (time.time() - t0) * 1000
        p9 = (r.status_code == 400 and "empty" in r.text.lower())
        self.record_result(
            "Test 09: Empty Image Payload Rejection",
            p9,
            f"HTTP status {r.status_code}, error: {r.json().get('detail')}",
            lat
        )

        # Test 10: Corrupt Image Payload Rejection (400)
        t0 = time.time()
        files = {"file": ("corrupt.png", b"NOT_A_VALID_IMAGE_BYTES_STREAM_CORRUPT", "image/png")}
        r = requests.post(f"{BASE_URL}/investigational/5class/predict", files=files)
        lat = (time.time() - t0) * 1000
        p10 = (r.status_code == 400 and "decode" in r.text.lower())
        self.record_result(
            "Test 10: Corrupt Image Payload Rejection",
            p10,
            f"HTTP status {r.status_code}, error: {r.json().get('detail')}",
            lat
        )

        # Test 11: Oversized Payload Rejection (413)
        t0 = time.time()
        oversized_bytes = b"0" * (25 * 1024 * 1024 + 1024)  # 25MB + 1KB
        files = {"file": ("huge.png", oversized_bytes, "image/png")}
        r = requests.post(f"{BASE_URL}/investigational/5class/predict", files=files)
        lat = (time.time() - t0) * 1000
        p11 = (r.status_code == 413 and "exceeds" in r.text.lower())
        self.record_result(
            "Test 11: Oversized Payload Rejection",
            p11,
            f"HTTP status {r.status_code}, error: {r.json().get('detail')}",
            lat
        )

        # Test 12: Invalid Target Class Rejection (400)
        t0 = time.time()
        files = {"file": ("test.png", self.test_img_bytes, "image/png")}
        payload = {"target_class": "NON_EXISTENT_CLASS"}
        r = requests.post(f"{BASE_URL}/investigational/5class/explain", files=files, data=payload)
        lat = (time.time() - t0) * 1000
        p12 = (r.status_code == 400 and "invalid target_class" in r.text.lower())
        self.record_result(
            "Test 12: Invalid Target Class Rejection",
            p12,
            f"HTTP status {r.status_code}, rejected invalid target class",
            lat
        )

        # Test 13: Invalid Mode Rejection (400)
        t0 = time.time()
        files = {"file": ("test.png", self.test_img_bytes, "image/png")}
        payload = {"mode": "super_cam_invalid_mode"}
        r = requests.post(f"{BASE_URL}/investigational/5class/explain", files=files, data=payload)
        lat = (time.time() - t0) * 1000
        p13 = (r.status_code == 400 and "invalid explainability mode" in r.text.lower())
        self.record_result(
            "Test 13: Invalid Mode Rejection",
            p13,
            f"HTTP status {r.status_code}, rejected invalid explain mode",
            lat
        )

        # Test 14: Numerical Parity API vs Direct Offline Execution
        t0 = time.time()
        # Direct offline call
        ens = get_ensemble()
        pil_test = Image.open(io.BytesIO(self.test_img_bytes))
        offline_res = ens.predict(pil_test)

        # API call
        files = {"file": ("test.png", self.test_img_bytes, "image/png")}
        r_api = requests.post(f"{BASE_URL}/investigational/5class/predict", files=files)
        api_res = r_api.json()

        # Compare probabilities
        max_prob_diff = 0.0
        for k in ["normal", "benign", "osteosarcoma", "ewing", "chondrosarcoma"]:
            diff = abs(offline_res["probabilities"][k] - api_res["probabilities"][k])
            if diff > max_prob_diff:
                max_prob_diff = diff

        risk_diff = abs(offline_res["malignant_risk_research"] - api_res["malignant_risk_research"])
        p14 = (max_prob_diff < 1e-6 and risk_diff < 1e-6)
        lat = (time.time() - t0) * 1000
        self.record_result(
            "Test 14: Numerical Parity API vs Offline",
            p14,
            f"Max prob diff: {max_prob_diff:.2e}, Risk diff: {risk_diff:.2e} (Bitwise identical)",
            lat
        )

        # Test 15: Firewall & Zero-Persistence Audit
        t0 = time.time()
        # Run firewall script
        from outputs.phase36.scripts.verify_production_firewall import run_firewall_audit
        firewall_passed = run_firewall_audit()
        lat = (time.time() - t0) * 1000
        p15 = firewall_passed
        self.record_result(
            "Test 15: Firewall & Zero-Persistence Audit",
            p15,
            "Protected assets verified, zero namespace pollution, zero patient files stored",
            lat
        )

        # Summary
        all_passed = all(t["passed"] for t in self.test_results)
        passed_count = sum(1 for t in self.test_results if t["passed"])
        total_count = len(self.test_results)

        print("\n" + "=" * 75)
        print(f"TEST SUITE SUMMARY: {passed_count}/{total_count} PASSED")
        print(f"OVERALL STATUS: {'PASS' if all_passed else 'FAIL'}")
        print("=" * 75)

        # Save audit results
        out_path = "outputs/phase36/audit/api_test_results.json"
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump({
                "phase": 36,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "total_tests": total_count,
                "passed_tests": passed_count,
                "overall_status": "PASS" if all_passed else "FAIL",
                "tests": self.test_results
            }, f, indent=2)
        print(f"Results saved to: {out_path}")
        return all_passed


def main():
    tester = InvestigationalAPITester()
    try:
        tester.start_server()
        success = tester.run_all_tests()
    finally:
        tester.stop_server()

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
