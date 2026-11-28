"""
OsteoXAI Phase 40: Multi-XAI API Integration & Verification Suite
Tests the unified Multi-XAI service layer (Grad-CAM, LIME, SHAP) against
the live investigational FastAPI backend on port 8001.

Covers:
1. Grad-CAM explain endpoint
2. Image LIME explain endpoint
3. Sampled KernelSHAP explain endpoint
4. All 5 target classes (0-4) resolution
5. Predicted vs Target class distinction
6. Probability parity and sum-to-one
7. Map dimension invariance (224, 224)
8. Numerical integrity: No NaN
9. Numerical integrity: No Inf
10. Zero-variance handling
11. Unified response metadata contract
12. SHAP exact_enumeration == False
13. LIME surrogate fidelity metadata
14. Grad-CAM features[8] metadata
15. Invalid method error handling (400)
16. Invalid class error handling (400)
17. Malformed image error handling (400)
18. Synchronized compare endpoint (/compare)
19. Production firewall integrity (server.py, hybrid_classifier.py)
20. Locked test firewall isolation (test_split_LOCKED.csv, features_test_locked.npz)
"""

import os
import sys
import io
import time
import json
import hashlib
import threading
from typing import Dict, Any, List
import requests
import uvicorn
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(MODULE_DIR, "..", "..", ".."))
os.chdir(PROJECT_ROOT)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.api import app

HOST = "127.0.0.1"
PORT = 8001
BASE_URL = f"http://{HOST}:{PORT}"

PROTECTED_ASSETS = {
    "backend/server.py": "7e4c034f60b4a48f68063dc383a1415fede1503171b5b80b95ffbb81ab04e82d",
    "backend/hybrid_classifier.py": "46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c",
    "outputs/splits/test_split_LOCKED.csv": "b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b",
    "outputs/cache/features_test_locked.npz": "d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842"
}

def compute_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def make_test_image_bytes(color=(128, 128, 128), size=(224, 224)) -> bytes:
    img = Image.new("RGB", size, color=color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


class MultiXAIAPITester:
    def __init__(self):
        self.server = None
        self.server_thread = None
        self.test_results: List[Dict[str, Any]] = []

    def start_server(self):
        print(f"Starting in-process uvicorn server on {HOST}:{PORT}...")
        config = uvicorn.Config(app=app, host=HOST, port=PORT, log_level="error", access_log=False)
        self.server = uvicorn.Server(config)
        self.server_thread = threading.Thread(target=self.server.run, daemon=True)
        self.server_thread.start()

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
                time.sleep(0.3)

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
        print("OSTEOXAI PHASE 40: MULTI-XAI API VERIFICATION SUITE (20 TESTS)")
        print("=" * 75 + "\n")

        # Load real sample radiograph for realistic inference
        sample_path = "frontend/investigational_5class/assets/sample_cases/osteosarcoma_sample.png"
        if os.path.exists(sample_path):
            with open(sample_path, "rb") as f:
                sample_bytes = f.read()
        else:
            sample_bytes = make_test_image_bytes()

        # -------------------------------------------------------------
        # Test 01: Grad-CAM Explain Endpoint
        # -------------------------------------------------------------
        t0 = time.time()
        r1 = requests.post(
            f"{BASE_URL}/investigational/5class/explain",
            files={"file": ("sample.png", sample_bytes, "image/png")},
            data={"method": "gradcam", "mode": "seed42"}
        )
        lat = (time.time() - t0) * 1000
        d1 = r1.json() if r1.status_code == 200 else {}
        p1 = (
            r1.status_code == 200 and
            d1.get("method") == "gradcam" and
            "overlay_b64" in d1 and
            "map" in d1 and
            len(d1["map"]) == 224
        )
        self.record("Test 01: Grad-CAM Explain Endpoint", p1, f"Status 200, returned Grad-CAM heatmap ({d1.get('runtime_ms')}ms)", lat)

        # -------------------------------------------------------------
        # Test 02: Image LIME Explain Endpoint
        # -------------------------------------------------------------
        t0 = time.time()
        r2 = requests.post(
            f"{BASE_URL}/investigational/5class/explain",
            files={"file": ("sample.png", sample_bytes, "image/png")},
            data={"method": "lime", "mode": "fast"}
        )
        lat = (time.time() - t0) * 1000
        d2 = r2.json() if r2.status_code == 200 else {}
        p2 = (
            r2.status_code == 200 and
            d2.get("method") == "lime" and
            "overlay_b64" in d2 and
            "surrogate_r2" in d2.get("metadata", {})
        )
        self.record("Test 02: Image LIME Explain Endpoint", p2, f"Status 200, R2={d2.get('metadata', {}).get('surrogate_r2')} ({d2.get('runtime_ms')}ms)", lat)

        # -------------------------------------------------------------
        # Test 03: Sampled KernelSHAP Explain Endpoint
        # -------------------------------------------------------------
        t0 = time.time()
        r3 = requests.post(
            f"{BASE_URL}/investigational/5class/explain",
            files={"file": ("sample.png", sample_bytes, "image/png")},
            data={"method": "shap", "mode": "fast"}
        )
        lat = (time.time() - t0) * 1000
        d3 = r3.json() if r3.status_code == 200 else {}
        p3 = (
            r3.status_code == 200 and
            d3.get("method") == "shap" and
            "overlay_b64" in d3 and
            "efficiency_error" in d3.get("metadata", {})
        )
        self.record("Test 03: Sampled KernelSHAP Explain Endpoint", p3, f"Status 200, eff_error={d3.get('metadata', {}).get('efficiency_error')} ({d3.get('runtime_ms')}ms)", lat)

        # -------------------------------------------------------------
        # Test 04: All 5 Target Classes Resolution
        # -------------------------------------------------------------
        t0 = time.time()
        classes_ok = True
        for target_idx in range(5):
            r_c = requests.post(
                f"{BASE_URL}/investigational/5class/explain",
                files={"file": ("sample.png", sample_bytes, "image/png")},
                data={"method": "gradcam", "target_class": str(target_idx)}
            )
            if r_c.status_code != 200 or r_c.json().get("target_class_index") != target_idx:
                classes_ok = False
                break
        lat = (time.time() - t0) * 1000
        self.record("Test 04: Target Class Resolution (0..4)", classes_ok, "All 5 classes (0=Normal..4=Chondro) resolved", lat)

        # -------------------------------------------------------------
        # Test 05: Predicted vs Target Class Distinction
        # -------------------------------------------------------------
        t0 = time.time()
        # Explicitly ask for class 0 (NORMAL) when sample is Osteosarcoma (class 2)
        r5 = requests.post(
            f"{BASE_URL}/investigational/5class/explain",
            files={"file": ("sample.png", sample_bytes, "image/png")},
            data={"method": "gradcam", "target_class": "NORMAL"}
        )
        lat = (time.time() - t0) * 1000
        d5 = r5.json() if r5.status_code == 200 else {}
        p5 = (
            r5.status_code == 200 and
            d5.get("target_class_index") == 0 and
            d5.get("predicted_class_index") != 0 and
            d5.get("target_class_label") == "NORMAL" and
            d5.get("predicted_class_label") != "NORMAL"
        )
        self.record("Test 05: Predicted vs Target Distinction", p5, f"Target={d5.get('target_class_label')} != Pred={d5.get('predicted_class_label')}", lat)

        # -------------------------------------------------------------
        # Test 06: Probability Parity & Sum-to-One
        # -------------------------------------------------------------
        t0 = time.time()
        probs = d1.get("probabilities", {})
        prob_sum = sum(probs.values())
        p6 = abs(prob_sum - 1.0) < 1e-4 and abs(d1.get("predicted_probability", 0) - max(probs.values())) < 1e-4
        lat = (time.time() - t0) * 1000
        self.record("Test 06: Probability Parity & Sum-to-One", p6, f"Sum={prob_sum:.6f}, max prob matches predicted", lat)

        # -------------------------------------------------------------
        # Test 07: Map Dimension Invariance (224, 224)
        # -------------------------------------------------------------
        t0 = time.time()
        map1 = np.array(d1.get("map"))
        map2 = np.array(d2.get("map"))
        map3 = np.array(d3.get("map"))
        p7 = (map1.shape == (224, 224) and map2.shape == (224, 224) and map3.shape == (224, 224))
        lat = (time.time() - t0) * 1000
        self.record("Test 07: Map Dimensions Invariance (224, 224)", p7, f"Grad-CAM={map1.shape}, LIME={map2.shape}, SHAP={map3.shape}", lat)

        # -------------------------------------------------------------
        # Test 08: Numerical Integrity (No NaN)
        # -------------------------------------------------------------
        t0 = time.time()
        p8 = not (np.isnan(map1).any() or np.isnan(map2).any() or np.isnan(map3).any())
        lat = (time.time() - t0) * 1000
        self.record("Test 08: Numerical Integrity (No NaN)", p8, "Zero NaNs in all 3 explainers", lat)

        # -------------------------------------------------------------
        # Test 09: Numerical Integrity (No Inf)
        # -------------------------------------------------------------
        t0 = time.time()
        p9 = not (np.isinf(map1).any() or np.isinf(map2).any() or np.isinf(map3).any())
        lat = (time.time() - t0) * 1000
        self.record("Test 09: Numerical Integrity (No Inf)", p9, "Zero Infs in all 3 explainers", lat)

        # -------------------------------------------------------------
        # Test 10: Zero-Variance Handling
        # -------------------------------------------------------------
        t0 = time.time()
        flat_bytes = make_test_image_bytes(color=(0, 0, 0))
        r10 = requests.post(
            f"{BASE_URL}/investigational/5class/explain",
            files={"file": ("flat.png", flat_bytes, "image/png")},
            data={"method": "gradcam"}
        )
        lat = (time.time() - t0) * 1000
        d10 = r10.json() if r10.status_code == 200 else {}
        p10 = r10.status_code == 200 and "is_zero_variance" in d10
        self.record("Test 10: Zero-Variance Handling", p10, f"Handled flat input; is_zero_variance={d10.get('is_zero_variance')}", lat)

        # -------------------------------------------------------------
        # Test 11: Unified Response Metadata Contract
        # -------------------------------------------------------------
        t0 = time.time()
        required_keys = [
            "method", "method_display_name", "target_class_index", "target_class_label",
            "predicted_class_index", "predicted_class_label", "model_probability",
            "runtime_ms", "map", "map_min", "map_max", "normalization", "metadata",
            "disclaimer", "regulatory_status"
        ]
        p11 = all(k in d1 for k in required_keys) and all(k in d2 for k in required_keys) and all(k in d3 for k in required_keys)
        lat = (time.time() - t0) * 1000
        self.record("Test 11: Unified Metadata Contract", p11, "All 15 standard schema fields present across methods", lat)

        # -------------------------------------------------------------
        # Test 12: SHAP Exact Enumeration Explicitly False
        # -------------------------------------------------------------
        t0 = time.time()
        shap_meta = d3.get("metadata", {})
        p12 = (
            shap_meta.get("exact_enumeration") is False and
            shap_meta.get("method_type") == "sampled_kernelshap_style"
        )
        lat = (time.time() - t0) * 1000
        self.record("Test 12: SHAP Exact Enumeration False", p12, f"exact_enumeration={shap_meta.get('exact_enumeration')}, type={shap_meta.get('method_type')}", lat)

        # -------------------------------------------------------------
        # Test 13: LIME Surrogate Fidelity Metadata
        # -------------------------------------------------------------
        t0 = time.time()
        lime_meta = d2.get("metadata", {})
        p13 = (
            "surrogate_r2" in lime_meta and
            "superpixel_count" in lime_meta and
            "perturbation_samples" in lime_meta and
            isinstance(lime_meta["surrogate_r2"], (int, float))
        )
        lat = (time.time() - t0) * 1000
        self.record("Test 13: LIME Surrogate Fidelity Metadata", p13, f"R2={lime_meta.get('surrogate_r2')}, segments={lime_meta.get('superpixel_count')}", lat)

        # -------------------------------------------------------------
        # Test 14: Grad-CAM features[8] Target Layer Metadata
        # -------------------------------------------------------------
        t0 = time.time()
        g_meta = d1.get("metadata", {})
        p14 = (
            g_meta.get("target_layer") == "model.features[8]" and
            "mode" in g_meta
        )
        lat = (time.time() - t0) * 1000
        self.record("Test 14: Grad-CAM features[8] Layer Metadata", p14, f"target_layer={g_meta.get('target_layer')}, mode={g_meta.get('mode')}", lat)

        # -------------------------------------------------------------
        # Test 15: Invalid Method Error (400 Bad Request)
        # -------------------------------------------------------------
        t0 = time.time()
        r15 = requests.post(
            f"{BASE_URL}/investigational/5class/explain",
            files={"file": ("sample.png", sample_bytes, "image/png")},
            data={"method": "invalid_explainer"}
        )
        lat = (time.time() - t0) * 1000
        p15 = r15.status_code == 400 and "Invalid explainability method" in r15.text
        self.record("Test 15: Invalid Method Error (400)", p15, f"HTTP {r15.status_code}: {r15.json().get('detail')}", lat)

        # -------------------------------------------------------------
        # Test 16: Invalid Class Error (400 Bad Request)
        # -------------------------------------------------------------
        t0 = time.time()
        r16 = requests.post(
            f"{BASE_URL}/investigational/5class/explain",
            files={"file": ("sample.png", sample_bytes, "image/png")},
            data={"method": "gradcam", "target_class": "99"}
        )
        lat = (time.time() - t0) * 1000
        p16 = r16.status_code == 400 and "out of range" in r16.text
        self.record("Test 16: Invalid Class Error (400)", p16, f"HTTP {r16.status_code}: {r16.json().get('detail')}", lat)

        # -------------------------------------------------------------
        # Test 17: Malformed Image Error (400 Bad Request)
        # -------------------------------------------------------------
        t0 = time.time()
        r17 = requests.post(
            f"{BASE_URL}/investigational/5class/explain",
            files={"file": ("corrupt.png", b"NOT_A_REAL_IMAGE_BYTES", "image/png")},
            data={"method": "gradcam"}
        )
        lat = (time.time() - t0) * 1000
        p17 = r17.status_code == 400 and "Failed to decode image" in r17.text
        self.record("Test 17: Malformed Image Error (400)", p17, f"HTTP {r17.status_code}: {r17.json().get('detail')}", lat)

        # -------------------------------------------------------------
        # Test 18: Synchronized Multi-XAI Compare Endpoint
        # -------------------------------------------------------------
        t0 = time.time()
        r18 = requests.post(
            f"{BASE_URL}/investigational/5class/compare",
            files={"file": ("sample.png", sample_bytes, "image/png")},
            data={"target_class": "OSTEOSARCOMA"}
        )
        lat = (time.time() - t0) * 1000
        d18 = r18.json() if r18.status_code == 200 else {}
        methods = d18.get("methods", {})
        p18 = (
            r18.status_code == 200 and
            "gradcam" in methods and
            "lime" in methods and
            "shap" in methods and
            "total_runtime_ms" in d18 and
            d18.get("target_class_label") == "OSTEOSARCOMA"
        )
        self.record("Test 18: Multi-XAI Compare Endpoint (/compare)", p18, f"Returned all 3 methods in {d18.get('total_runtime_ms')}ms", lat)

        # -------------------------------------------------------------
        # Test 19: Production Firewall Integrity
        # -------------------------------------------------------------
        t0 = time.time()
        server_hash = compute_sha256("backend/server.py")
        hybrid_hash = compute_sha256("backend/hybrid_classifier.py")
        p19 = (
            server_hash == PROTECTED_ASSETS["backend/server.py"] and
            hybrid_hash == PROTECTED_ASSETS["backend/hybrid_classifier.py"]
        )
        lat = (time.time() - t0) * 1000
        self.record("Test 19: Production Firewall Invariance", p19, f"server.py={server_hash[:8]}... hybrid_classifier.py={hybrid_hash[:8]}...", lat)

        # -------------------------------------------------------------
        # Test 20: Locked Test Data Firewall Isolation
        # -------------------------------------------------------------
        t0 = time.time()
        test_split_hash = compute_sha256("outputs/splits/test_split_LOCKED.csv")
        test_npz_hash = compute_sha256("outputs/cache/features_test_locked.npz")
        p20 = (
            test_split_hash == PROTECTED_ASSETS["outputs/splits/test_split_LOCKED.csv"] and
            test_npz_hash == PROTECTED_ASSETS["outputs/cache/features_test_locked.npz"]
        )
        lat = (time.time() - t0) * 1000
        self.record("Test 20: Locked Test Sealed Invariance", p20, f"test_split={test_split_hash[:8]}... features_npz={test_npz_hash[:8]}...", lat)

        # Summary
        all_passed = all(t["passed"] for t in self.test_results)
        passed_count = sum(1 for t in self.test_results if t["passed"])
        total_count = len(self.test_results)

        print("\n" + "=" * 75)
        print(f"VERIFICATION COMPLETE: {passed_count}/{total_count} TESTS PASSED")
        print(f"OVERALL STATUS: {'SUCCESS' if all_passed else 'FAILURE'}")
        print("=" * 75 + "\n")

        # Save results log
        out_json = "outputs/phase40/audit/multi_xai_api_test_results.json"
        os.makedirs(os.path.dirname(out_json), exist_ok=True)
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump({
                "phase": 40,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "passed_count": passed_count,
                "total_count": total_count,
                "overall_status": "PASS" if all_passed else "FAIL",
                "tests": self.test_results
            }, f, indent=2)

        return all_passed


def main():
    tester = MultiXAIAPITester()
    try:
        tester.start_server()
        success = tester.run_tests()
        if not success:
            sys.exit(1)
    finally:
        tester.stop_server()


if __name__ == "__main__":
    main()
