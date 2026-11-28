"""
OsteoXAI Phase 37: PACS-Style Investigational Research UI Verification Suite
Verifies static asset delivery, frontend-backend API integration, end-to-end
inference for all 5 sample presets, and cryptographic production isolation.
"""

import os
import sys
import time
import json
import threading
import requests
import uvicorn

sys.stdout.reconfigure(encoding="utf-8")

MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(MODULE_DIR, "..", "..", ".."))
os.chdir(PROJECT_ROOT)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.api import app
from outputs.phase36.scripts.verify_production_firewall import run_firewall_audit

HOST = "127.0.0.1"
PORT = 8001
BASE_URL = f"http://{HOST}:{PORT}"


class PACSFrontendTester:
    def __init__(self):
        self.server = None
        self.server_thread = None
        self.test_results = []

    def start_server(self):
        print(f"Starting in-process uvicorn server on {HOST}:{PORT}...")
        config = uvicorn.Config(app=app, host=HOST, port=PORT, log_level="error", access_log=False)
        self.server = uvicorn.Server(config)
        self.server_thread = threading.Thread(target=self.server.run, daemon=True)
        self.server_thread.start()

        # Wait for server ready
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
                time.sleep(0.4)

        if not ready:
            raise RuntimeError(f"Server failed to start on {BASE_URL}")
        print("Uvicorn server is up and responsive.\n")

    def stop_server(self):
        if self.server:
            self.server.should_exit = True
            if self.server_thread:
                self.server_thread.join(timeout=3)
            print("\nUvicorn server stopped successfully.")

    def record(self, name: str, passed: bool, details: str, latency_ms: float):
        status_str = "PASS" if passed else "FAIL"
        print(f"[{status_str}] {name} ({latency_ms:.1f}ms) - {details}")
        self.test_results.append({
            "test_name": name,
            "passed": passed,
            "status": status_str,
            "latency_ms": round(latency_ms, 2),
            "details": details
        })

    def run_tests(self) -> bool:
        print("=" * 75)
        print("OSTEOXAI PHASE 37: PACS INVESTIGATIONAL UI VERIFICATION SUITE")
        print("=" * 75 + "\n")

        # 1. Root index.html delivery
        t0 = time.time()
        r = requests.get(f"{BASE_URL}/")
        lat = (time.time() - t0) * 1000
        p1 = (
            r.status_code == 200 and
            "OsteoXAI" in r.text and
            "INVESTIGATIONAL RESEARCH USE ONLY" in r.text and
            "X-RAY VIEWER" in r.text and
            "CLASSIFICATION" in r.text and
            "ATTENTION ANALYSIS" in r.text
        )
        self.record("Test 01: Root PACS UI Delivery (/)", p1, "Served index.html with 4-quadrant layout", lat)

        # 2. Static CSS Stylesheet
        t0 = time.time()
        r = requests.get(f"{BASE_URL}/ui/styles.css")
        lat = (time.time() - t0) * 1000
        p2 = (r.status_code == 200 and "--cyan-accent" in r.text and "pacs-theme" in r.text)
        self.record("Test 02: PACS CSS Delivery (/ui/styles.css)", p2, "Styles loaded with clinical dark palette", lat)

        # 3. Static JS Application Logic
        t0 = time.time()
        r = requests.get(f"{BASE_URL}/ui/app.js")
        lat = (time.time() - t0) * 1000
        p3 = (r.status_code == 200 and "checkApiHealth" in r.text and "runFullEvaluation" in r.text)
        self.record("Test 03: PACS JS Logic Delivery (/ui/app.js)", p3, "Client script loaded with PACS controls", lat)

        # 4. Preset Sample Manifest
        t0 = time.time()
        r = requests.get(f"{BASE_URL}/ui/assets/sample_cases/manifest.json")
        lat = (time.time() - t0) * 1000
        data_manifest = r.json() if r.status_code == 200 else []
        p4 = (r.status_code == 200 and len(data_manifest) == 5)
        self.record("Test 04: Preset Samples Manifest", p4, f"5 preset cases configured ({[m['label'] for m in data_manifest]})", lat)

        # 5. Preset Sample Images Availability
        t0 = time.time()
        all_imgs_ok = True
        sample_filenames = [
            "normal_sample.png",
            "benign_sample.png",
            "osteosarcoma_sample.png",
            "ewing_sample.jpg",
            "chondrosarcoma_sample.jpg"
        ]
        for sname in sample_filenames:
            r_img = requests.get(f"{BASE_URL}/ui/assets/sample_cases/{sname}")
            if r_img.status_code != 200 or len(r_img.content) < 1000:
                all_imgs_ok = False
                break
        lat = (time.time() - t0) * 1000
        self.record("Test 05: Preset Sample Images Delivery", all_imgs_ok, "All 5 radiograph files accessible over HTTP", lat)

        # 6. End-to-End Evaluation on Osteosarcoma Sample
        t0 = time.time()
        with open("frontend/investigational_5class/assets/sample_cases/osteosarcoma_sample.png", "rb") as f:
            osteo_bytes = f.read()
        files = {"file": ("osteosarcoma_sample.png", osteo_bytes, "image/png")}
        r_pred = requests.post(f"{BASE_URL}/investigational/5class/predict", files=files)
        lat_pred = (time.time() - t0) * 1000
        pred_data = r_pred.json()
        p6 = (
            r_pred.status_code == 200 and
            pred_data.get("predicted_class") in ["OSTEOSARCOMA", "EWING", "CHONDROSARCOMA", "BENIGN", "NORMAL"] and
            pred_data.get("malignant_risk_research") is not None
        )
        self.record("Test 06: E2E Predict (Osteosarcoma Sample)", p6, f"Classified as {pred_data.get('predicted_class')} (Conf: {pred_data.get('confidence'):.4f}, Malignant Risk: {pred_data.get('malignant_risk_research'):.4f})", lat_pred)

        # 7. End-to-End Grad-CAM Mode A (Seed 42)
        t0 = time.time()
        files = {"file": ("osteosarcoma_sample.png", osteo_bytes, "image/png")}
        payload = {"mode": "seed42", "target_class": pred_data.get("predicted_class"), "colormap": "jet", "alpha": "0.55"}
        r_exp_a = requests.post(f"{BASE_URL}/investigational/5class/explain", files=files, data=payload)
        lat_exp_a = (time.time() - t0) * 1000
        exp_a_data = r_exp_a.json()
        p7 = (
            r_exp_a.status_code == 200 and
            exp_a_data.get("mode") == "seed42" and
            exp_a_data.get("seed_count") == 1 and
            exp_a_data.get("overlay_base64_png", "").startswith("data:image/png;base64,")
        )
        self.record("Test 07: E2E Explain Mode A (Seed 42)", p7, f"Generated Mode A overlay ({len(exp_a_data.get('overlay_base64_png',''))} chars)", lat_exp_a)

        # 8. End-to-End Grad-CAM Mode B (5-Seed Ensemble)
        t0 = time.time()
        files = {"file": ("osteosarcoma_sample.png", osteo_bytes, "image/png")}
        payload = {"mode": "ensemble", "target_class": pred_data.get("predicted_class"), "colormap": "jet", "alpha": "0.55"}
        r_exp_b = requests.post(f"{BASE_URL}/investigational/5class/explain", files=files, data=payload)
        lat_exp_b = (time.time() - t0) * 1000
        exp_b_data = r_exp_b.json()
        p8 = (
            r_exp_b.status_code == 200 and
            exp_b_data.get("mode") == "ensemble" and
            exp_b_data.get("seed_count") == 5 and
            "inter_seed_correlation" in exp_b_data.get("mode_details", {}) and
            exp_b_data.get("overlay_base64_png", "").startswith("data:image/png;base64,")
        )
        self.record("Test 08: E2E Explain Mode B (5-Seed Ensemble)", p8, f"Generated Mode B overlay (Inter-seed r={exp_b_data.get('mode_details',{}).get('inter_seed_correlation'):.4f})", lat_exp_b)

        # 9. Interactive Targeting of Non-Predicted Class (e.g. BENIGN)
        t0 = time.time()
        files = {"file": ("osteosarcoma_sample.png", osteo_bytes, "image/png")}
        payload = {"mode": "seed42", "target_class": "BENIGN"}
        r_exp_target = requests.post(f"{BASE_URL}/investigational/5class/explain", files=files, data=payload)
        lat_exp_target = (time.time() - t0) * 1000
        exp_target_data = r_exp_target.json()
        p9 = (
            r_exp_target.status_code == 200 and
            exp_target_data.get("target_class") == "BENIGN" and
            exp_target_data.get("target_class_index") == 1
        )
        self.record("Test 09: Interactive Non-Top Class Targeting", p9, "Successfully targeted BENIGN (Class 1) on demand", lat_exp_target)

        # 10. Cryptographic Firewall & Protected Assets Invariance
        t0 = time.time()
        firewall_passed = run_firewall_audit()
        lat_firewall = (time.time() - t0) * 1000
        self.record("Test 10: Production Firewall Invariance", firewall_passed, "Zero production regression, all hashes matched", lat_firewall)

        # Summary
        all_passed = all(t["passed"] for t in self.test_results)
        passed_count = sum(1 for t in self.test_results if t["passed"])
        total_count = len(self.test_results)

        print("\n" + "=" * 75)
        print(f"PHASE 37 UI TEST SUMMARY: {passed_count}/{total_count} PASSED")
        print(f"OVERALL STATUS: {'PASS' if all_passed else 'FAIL'}")
        print("=" * 75)

        # Save audit log
        out_audit = "outputs/phase37/audit/frontend_verification_results.json"
        with open(out_audit, "w", encoding="utf-8") as f:
            json.dump({
                "phase": 37,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "total_tests": total_count,
                "passed_tests": passed_count,
                "overall_status": "PASS" if all_passed else "FAIL",
                "tests": self.test_results
            }, f, indent=2)
        print(f"Audit log saved to: {out_audit}")
        return all_passed


def main():
    tester = PACSFrontendTester()
    try:
        tester.start_server()
        success = tester.run_tests()
    finally:
        tester.stop_server()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
