"""
OsteoXAI Phase 36: Live Smoke Test on Non-Production Port 8001
Spins up uvicorn server on 127.0.0.1:8001, executes live HTTP requests against all
endpoints, measures request latencies, and logs full request/response diagnostics.
"""

import os
import sys
import io
import time
import json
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

from backend.investigational_5class.api import app

HOST = "127.0.0.1"
PORT = 8001
BASE_URL = f"http://{HOST}:{PORT}"


def generate_sample_image() -> bytes:
    """Generates synthetic bone lesion density pattern for smoke testing."""
    np.random.seed(42)
    grid = np.zeros((224, 224), dtype=np.float32)
    # Background soft tissue
    grid += 40.0
    # Bone cortex ellipse
    y, x = np.ogrid[:224, :224]
    mask_bone = ((x - 112) ** 2) / (50 ** 2) + ((y - 112) ** 2) / (90 ** 2) <= 1.0
    grid[mask_bone] = 180.0
    # Focal lesion region
    mask_lesion = ((x - 110) ** 2) + ((y - 130) ** 2) <= (22 ** 2)
    grid[mask_lesion] = 95.0
    # Add noise
    grid += np.random.normal(0, 5, grid.shape)
    img_arr = np.clip(grid, 0, 255).astype(np.uint8)
    img_rgb = np.stack([img_arr, img_arr, img_arr], axis=-1)
    buf = io.BytesIO()
    Image.fromarray(img_rgb).save(buf, format="PNG")
    return buf.getvalue()


def run_smoke_test():
    print("=" * 70)
    print("OSTEOXAI PHASE 36: PORT 8001 LIVE SMOKE TEST")
    print(f"Target: {BASE_URL}")
    print("=" * 70)

    # Start uvicorn server in daemon thread
    config = uvicorn.Config(app=app, host=HOST, port=PORT, log_level="error", access_log=False)
    server = uvicorn.Server(config)
    t = threading.Thread(target=server.run, daemon=True)
    t.start()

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
        raise RuntimeError("Failed to connect to investigational server on port 8001")

    img_bytes = generate_sample_image()
    audit_log = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "base_url": BASE_URL,
        "endpoints_tested": []
    }

    try:
        # 1. Health
        t0 = time.time()
        r1 = requests.get(f"{BASE_URL}/investigational/5class/health")
        lat1 = (time.time() - t0) * 1000
        print(f"[SMOKE] GET /health -> HTTP {r1.status_code} ({lat1:.2f}ms)")
        audit_log["endpoints_tested"].append({
            "endpoint": "/investigational/5class/health",
            "method": "GET",
            "status_code": r1.status_code,
            "latency_ms": round(lat1, 2),
            "response": r1.json()
        })

        # 2. Model-Info
        t0 = time.time()
        r2 = requests.get(f"{BASE_URL}/investigational/5class/model-info")
        lat2 = (time.time() - t0) * 1000
        data2 = r2.json()
        print(f"[SMOKE] GET /model-info -> HTTP {r2.status_code} ({lat2:.2f}ms) [{data2.get('total_checkpoints')} checkpoints]")
        audit_log["endpoints_tested"].append({
            "endpoint": "/investigational/5class/model-info",
            "method": "GET",
            "status_code": r2.status_code,
            "latency_ms": round(lat2, 2),
            "total_checkpoints": data2.get("total_checkpoints"),
            "manifest_sample": data2.get("manifest", [])[:2]
        })

        # 3. Predict
        t0 = time.time()
        files = {"file": ("radiograph.png", img_bytes, "image/png")}
        r3 = requests.post(f"{BASE_URL}/investigational/5class/predict", files=files)
        lat3 = (time.time() - t0) * 1000
        data3 = r3.json()
        print(f"[SMOKE] POST /predict -> HTTP {r3.status_code} ({lat3:.2f}ms) Pred: {data3.get('predicted_class')} (Conf: {data3.get('confidence'):.4f})")
        audit_log["endpoints_tested"].append({
            "endpoint": "/investigational/5class/predict",
            "method": "POST",
            "status_code": r3.status_code,
            "latency_ms": round(lat3, 2),
            "response": data3
        })

        # 4. Explain Mode A (seed42)
        t0 = time.time()
        files = {"file": ("radiograph.png", img_bytes, "image/png")}
        payload4 = {"mode": "seed42", "target_class": data3.get("predicted_class"), "colormap": "jet", "alpha": "0.55"}
        r4 = requests.post(f"{BASE_URL}/investigational/5class/explain", files=files, data=payload4)
        lat4 = (time.time() - t0) * 1000
        data4 = r4.json()
        overlay_len4 = len(data4.get("overlay_base64_png", ""))
        print(f"[SMOKE] POST /explain (Mode A) -> HTTP {r4.status_code} ({lat4:.2f}ms) Overlay: {overlay_len4} chars")
        # Save truncated overlay for audit file
        data4_log = dict(data4)
        data4_log["overlay_base64_png"] = data4_log["overlay_base64_png"][:60] + "...[TRUNCATED]"
        audit_log["endpoints_tested"].append({
            "endpoint": "/investigational/5class/explain",
            "method": "POST",
            "mode": "seed42",
            "status_code": r4.status_code,
            "latency_ms": round(lat4, 2),
            "response": data4_log
        })

        # 5. Explain Mode B (ensemble)
        t0 = time.time()
        files = {"file": ("radiograph.png", img_bytes, "image/png")}
        payload5 = {"mode": "ensemble", "target_class": data3.get("predicted_class"), "colormap": "jet", "alpha": "0.55"}
        r5 = requests.post(f"{BASE_URL}/investigational/5class/explain", files=files, data=payload5)
        lat5 = (time.time() - t0) * 1000
        data5 = r5.json()
        overlay_len5 = len(data5.get("overlay_base64_png", ""))
        print(f"[SMOKE] POST /explain (Mode B) -> HTTP {r5.status_code} ({lat5:.2f}ms) Overlay: {overlay_len5} chars")
        data5_log = dict(data5)
        data5_log["overlay_base64_png"] = data5_log["overlay_base64_png"][:60] + "...[TRUNCATED]"
        audit_log["endpoints_tested"].append({
            "endpoint": "/investigational/5class/explain",
            "method": "POST",
            "mode": "ensemble",
            "status_code": r5.status_code,
            "latency_ms": round(lat5, 2),
            "response": data5_log
        })

    finally:
        server.should_exit = True
        t.join(timeout=3)
        print("Server shutdown complete.")

    out_file = "outputs/phase36/audit/smoke_test_port8001.json"
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(audit_log, f, indent=2)

    print(f"\nSmoke test audit saved to: {out_file}")
    all_ok = all(e["status_code"] == 200 for e in audit_log["endpoints_tested"])
    print(f"SMOKE TEST STATUS: {'SUCCESS' if all_ok else 'FAILED'}")
    return all_ok


if __name__ == "__main__":
    success = run_smoke_test()
    sys.exit(0 if success else 1)
