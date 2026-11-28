#!/usr/bin/env python3
"""
OsteoXAI Demo Verification Script
Quick pre-presentation smoke check to verify backend reachability, model readiness,
analysis inference, XAI rendering, and report generation on permitted demo cases.
DOES NOT touch locked-test data or alter model weights.
"""

import sys
import time
import requests

BASE_URL = "http://localhost:8000"

def run_health_check():
    print("=" * 70)
    print("  OsteoXAI • Pre-Demo Health & Verification Check")
    print("=" * 70)

    # 1. Check Server Reachability & /health
    print("\n[1/5] Checking Server Reachability & Health Endpoint...")
    try:
        r = requests.get(f"{BASE_URL}/health", timeout=5)
        if r.status_code != 200:
            print(f"  [FAIL] /health returned status code {r.status_code}")
            return False
        h_data = r.json()
        print(f"  [OK] Service: {h_data.get('service')}")
        print(f"  [OK] Status:  {h_data.get('status')} | Device: {h_data.get('device')}")
        if not h_data.get("model_loaded"):
            print("  [FAIL] Model is not loaded in backend memory!")
            return False
    except Exception as e:
        print(f"  [FAIL] Could not connect to server at {BASE_URL}: {e}")
        print("  -> Ensure 'python run.py' is running.")
        return False

    # 2. Check /api/cases
    print("\n[2/5] Checking Clinical Demonstration Cases...")
    try:
        r = requests.get(f"{BASE_URL}/api/cases", timeout=5)
        if r.status_code != 200:
            print(f"  [FAIL] /api/cases returned status code {r.status_code}")
            return False
        cases_data = r.json().get("cases", [])
        print(f"  [OK] Successfully retrieved {len(cases_data)} demonstration cases:")
        for c in cases_data:
            print(f"       * {c['id']}: {c['title']} ({c['category']})")
        if len(cases_data) < 5:
            print("  [WARN] Fewer than 5 cases found.")
    except Exception as e:
        print(f"  [FAIL] Failed to retrieve cases: {e}")
        return False

    # 3. Test Representative Analysis (CASE-OS-01)
    demo_case_id = "CASE-OS-01"
    print(f"\n[3/5] Testing Analysis Pipeline on '{demo_case_id}'...")
    try:
        t0 = time.time()
        r = requests.post(f"{BASE_URL}/api/analyze", data={"case_id": demo_case_id}, timeout=30)
        elapsed = time.time() - t0
        if r.status_code != 200:
            print(f"  [FAIL] Analysis failed with code {r.status_code}: {r.text}")
            return False
        data = r.json()
        diag = data.get("diagnosis", {})
        print(f"  [OK] Analysis finished in {elapsed:.2f}s")
        print(f"  [OK] Classification: {diag.get('predicted_class')} (Model Confidence: {diag.get('confidence', 0)*100:.1f}%)")
        print(f"  [OK] MSTS Stage:     {diag.get('msts_stage')}")
        print(f"  [OK] Radiomics:      {len(data.get('radiomics', {}))} features extracted")
    except Exception as e:
        print(f"  [FAIL] Analysis execution error: {e}")
        return False

    # 4. Verify Explainable AI (XAI) Generation
    print("\n[4/5] Checking Explainable AI (XAI) Attribution Layers...")
    xai = data.get("xai", {})
    heatmaps = xai.get("heatmaps", {})
    required_layers = ["grad_cam_b64", "grad_cam_pp_b64", "saliency_b64", "lime_overlay_b64"]
    for layer in required_layers:
        if layer in heatmaps and len(heatmaps[layer]) > 100:
            print(f"  [OK] {layer.replace('_b64', '').upper()} generated ({len(heatmaps[layer])} chars)")
        else:
            print(f"  [FAIL] Missing or empty XAI layer: {layer}")
            return False
    if "shap" in xai:
        print(f"  [OK] SHAP Drivers: {len(xai['shap'].get('top_drivers_positive', []))} pos / {len(xai['shap'].get('top_drivers_negative', []))} neg")

    # 5. Check Report Generation
    print("\n[5/5] Checking Clinical Consultation Report Generation...")
    try:
        r = requests.get(f"{BASE_URL}/api/report", timeout=10)
        if r.status_code != 200:
            print(f"  [FAIL] Report generation returned status code {r.status_code}")
            return False
        html = r.text
        print(f"  [OK] Report generated successfully ({len(html)} bytes)")
        
        # Verify safety disclosures in report
        mandatory_disclaimer = "Clinical validity, regulatory clearance, and suitability for autonomous clinical diagnosis are NOT ESTABLISHED."
        if mandatory_disclaimer in html:
            print("  [OK] Mandatory regulatory disclaimer present.")
        else:
            print("  [FAIL] Mandatory regulatory disclaimer missing from report.")
            return False
    except Exception as e:
        print(f"  [FAIL] Report generation error: {e}")
        return False

    print("\n" + "=" * 70)
    print("  ALL DEMO HEALTH CHECKS PASSED — READY FOR DEMONSTRATION!")
    print("=" * 70)
    return True

if __name__ == "__main__":
    success = run_health_check()
    sys.exit(0 if success else 1)
