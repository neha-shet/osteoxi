"""
OsteoXAI Medical-Data & Dynamic-Behavior Audit Verification Script
Tests all 5 diagnostic categories against FastAPI Port 8001 and UI in Playwright.
Saves proof screenshots to screenshots/audit_proof/
"""

import os
import sys
import time
import json
import requests
from playwright.sync_api import sync_playwright

API_BASE = "http://127.0.0.1:8001"
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "screenshots", "audit_proof")
os.makedirs(OUTPUT_DIR, exist_ok=True)

CASES = [
    {
        "name": "OSTEOSARCOMA",
        "file": "frontend/investigational_5class/assets/sample_cases/osteosarcoma_sample.png",
        "preset_id": "osteo",
        "expected_class": "OSTEOSARCOMA"
    },
    {
        "name": "BENIGN",
        "file": "frontend/investigational_5class/assets/sample_cases/benign_sample.png",
        "preset_id": "benign",
        "expected_class": "BENIGN"
    },
    {
        "name": "NORMAL",
        "file": "frontend/investigational_5class/assets/sample_cases/normal_sample.png",
        "preset_id": "normal",
        "expected_class": "NORMAL"
    },
    {
        "name": "EWING",
        "file": "frontend/investigational_5class/assets/sample_cases/ewing_sample.jpg",
        "preset_id": "ewing",
        "expected_class": "EWING"
    },
    {
        "name": "CHONDROSARCOMA",
        "file": "frontend/investigational_5class/assets/sample_cases/chondrosarcoma_sample.jpg",
        "preset_id": "chondro",
        "expected_class": "CHONDROSARCOMA"
    }
]

def test_backend_api():
    print("=" * 70)
    print("PART 1: BACKEND DIRECT ENDPOINT AUDIT (Port 8001)")
    print("=" * 70)

    for case in CASES:
        print(f"\n--- Testing Case: {case['name']} ({case['file']}) ---")
        if not os.path.exists(case["file"]):
            print(f"Error: file not found: {case['file']}")
            continue

        with open(case["file"], "rb") as f:
            file_bytes = f.read()

        # 1. /investigational/5class/predict
        r_pred = requests.post(f"{API_BASE}/investigational/5class/predict", files={"file": (os.path.basename(case["file"]), file_bytes, "image/png")})
        assert r_pred.status_code == 200, f"Predict failed: {r_pred.status_code}"
        pred_json = r_pred.json()

        print(f"  [PREDICT RESPONSE]")
        print(f"  - predicted_class: {pred_json.get('predicted_class')}")
        print(f"  - confidence: {pred_json.get('confidence'):.4f} ({pred_json.get('confidence')*100:.2f}%)")
        print(f"  - probabilities: {pred_json.get('probabilities')}")
        print(f"  - secondary_malignant_risk: {pred_json.get('malignant_risk_research'):.4f} ({pred_json.get('malignant_risk_research')*100:.2f}%)")
        
        # Verify what the backend DOES NOT provide
        print("  [BACKEND LIMITATION VERIFICATION]")
        print(f"  - anatomical_site in response? {'anatomical_site' in pred_json} (BACKEND DOES NOT DETECT ANATOMY)")
        print(f"  - stage in response? {'stage' in pred_json} (BACKEND DOES NOT PREDICT STAGE)")
        print(f"  - grade in response? {'grade' in pred_json} (BACKEND DOES NOT PREDICT HISTOLOGIC GRADE)")
        print(f"  - measurements in response? {'measurements' in pred_json} (BACKEND DOES NOT COMPUTE 3D MM/CM³)")

        # 2. /investigational/5class/explain
        r_xai = requests.post(f"{API_BASE}/investigational/5class/explain", files={"file": (os.path.basename(case["file"]), file_bytes, "image/png")}, data={"method": "gradcam++"})
        assert r_xai.status_code == 200, f"Explain failed: {r_xai.status_code}"
        xai_json = r_xai.json()
        print(f"  [EXPLAIN RESPONSE (Grad-CAM++)]")
        print(f"  - status: {xai_json.get('status', 'computed')}")
        print(f"  - is_normal_healthy: {xai_json.get('is_normal_healthy', False)}")
        print(f"  - heatmap_suppressed: {xai_json.get('heatmap_suppressed', False)}")
        print(f"  - has overlay_b64: {'overlay_b64' in xai_json}")

def test_frontend_dynamic_ui():
    print("\n" + "=" * 70)
    print("PART 2: PLAYWRIGHT FRONTEND AUDIT & SCREENSHOT CAPTURE")
    print("=" * 70)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        page = context.new_page()

        page.goto(f"{API_BASE}/ui/index.html", wait_until="domcontentloaded")
        time.sleep(3)

        # Remove shutters, overlays and transitions that might darken screenshots
        page.evaluate("""() => {
            const shutter = document.getElementById('scene-transition-shutter');
            if (shutter) shutter.remove();
            const curtain = document.getElementById('curtain-overlay');
            if (curtain) curtain.remove();
            const ls = document.getElementById('loading-screen');
            if (ls) ls.remove();
            const style = document.createElement('style');
            style.innerHTML = `
                .scene-transition-shutter, .curtain-overlay { display: none !important; opacity: 0 !important; }
                body.scene-transitioning .scene-transition-shutter { display: none !important; }
            `;
            document.head.appendChild(style);
        }""")
        time.sleep(1)

        for case in CASES:
            print(f"\n[E2E] Testing & Capturing Case: {case['name']}...")
            rel_file = case["file"].replace("frontend/investigational_5class/", "")

            # Load case directly via window.loadCaseByFile
            page.evaluate(f"""async () => {{
                await window.loadCaseByFile("{rel_file}", "{case['name']}");
            }}""")

            # Wait for prediction to arrive with correct expected class
            page.wait_for_function(
                f"() => window.state && window.state.predictions && window.state.predictions.predicted_class === '{case['expected_class']}'",
                timeout=20000
            )
            time.sleep(2)

            # Extract displayed DOM values
            dom_data = page.evaluate("""() => {
                return {
                    p05Diagnosis: document.getElementById('pred-confidence-badge')?.textContent?.trim(),
                    p05Score: document.getElementById('p05-confidence-score')?.textContent?.trim(),
                    p05Stage: document.getElementById('p05-stage-val')?.textContent?.trim(),
                    p05Risk: document.getElementById('risk-pct-val')?.textContent?.trim(),
                    p04Site: document.getElementById('disc-site-val')?.textContent?.trim(),
                    p04Centroid: document.getElementById('disc-centroid-val')?.textContent?.trim(),
                    p04Conf: document.getElementById('phase04-confidence-val')?.textContent?.trim(),
                    p08Span: document.getElementById('p08-metric-span')?.textContent?.trim(),
                    p08Breach: document.getElementById('p08-metric-breach')?.textContent?.trim(),
                    p09Kicker: document.querySelector('#view-clinician-content .psc-kicker')?.textContent?.trim(),
                    p09Title: document.querySelector('#view-clinician-content .psc-title')?.textContent?.trim(),
                    p09Warning: document.querySelector('#view-clinician-content .pathway-warning-card')?.textContent?.trim()
                };
            }""")

            print(f"  Displayed Diagnosis: {dom_data['p05Diagnosis']}")
            print(f"  Displayed Confidence: {dom_data['p05Score']}")
            print(f"  Displayed Stage: {dom_data['p05Stage']}")
            print(f"  Displayed Risk: {dom_data['p05Risk']}")
            print(f"  Displayed Anatomical Site: {dom_data['p04Site']}")
            print(f"  Displayed Centroid: {dom_data['p04Centroid']}")
            print(f"  Displayed P08 Volumetric Span: {dom_data['p08Span']}")
            print(f"  Displayed P09 Step 1 Title: {dom_data['p09Title']}")

            # Verification assertions
            assert dom_data['p05Diagnosis'] == case['expected_class'], f"Diagnosis mismatch! Expected {case['expected_class']} but got {dom_data['p05Diagnosis']}"
            assert dom_data['p05Score'] != "83.27%" or case['expected_class'] != "NORMAL", "Hardcoded 83.27% was displayed!"
            assert "NOT AVAILABLE" in dom_data['p05Stage'], f"Stage was not labeled NOT AVAILABLE! Got: {dom_data['p05Stage']}"
            assert "NOT AVAILABLE" in dom_data['p08Span'], f"P08 Span was not NOT AVAILABLE! Got: {dom_data['p08Span']}"

            # Phase 09 Safety & 4-Stage Assertions
            p09_checks = page.evaluate("""() => {
                const kickers = Array.from(document.querySelectorAll('#view-clinician-content .psc-kicker')).map(e => e.textContent.trim());
                const statusVals = Array.from(document.querySelectorAll('#view-clinician-content .pss-val')).map(e => e.textContent.trim());
                const warningText = document.querySelector('#view-clinician-content .pathway-warning-card')?.textContent?.trim() || "";
                return { kickers, statusVals, warningText };
            }""")
            print(f"  Phase 09 Stages Verified: {p09_checks['kickers']}")
            assert len(p09_checks['kickers']) == 4, f"Expected 4 Phase 09 stages, found {len(p09_checks['kickers'])}"
            assert "MODEL FINDING" in p09_checks['kickers'][0], f"Stage 1 not MODEL FINDING! Got: {p09_checks['kickers'][0]}"
            assert "REQUIRED CLINICAL CONFIRMATION" in p09_checks['kickers'][1], f"Stage 2 not REQUIRED CLINICAL CONFIRMATION!"
            assert "POTENTIAL PATHWAY" in p09_checks['kickers'][2], f"Stage 3 not POTENTIAL PATHWAY!"
            assert "SPECIALIST DECISION" in p09_checks['kickers'][3], f"Stage 4 not SPECIALIST DECISION!"
            assert all("NOT AVAILABLE" in s for s in p09_checks['statusVals']), f"Expected all uncomputed params to be NOT AVAILABLE! Got: {p09_checks['statusVals']}"
            assert "NOT AN AUTOMATIC TREATMENT ORDER" in p09_checks['warningText'], "Safety notice missing automatic treatment warning!"

            # Capture screenshots of Phase 05, Phase 06, Phase 08, Phase 09
            # Phase 05
            page.evaluate("() => window.scrollToSection('phase-05-classify', true)")
            time.sleep(1)
            page.locator("#phase-05-classify").screenshot(path=os.path.join(OUTPUT_DIR, f"{case['preset_id']}_phase05_classification.png"))

            # Phase 06 (XAI Spatial Stack)
            page.evaluate("() => window.scrollToSection('phase-06-explain', true)")
            time.sleep(1)
            page.locator("#phase-06-explain").screenshot(path=os.path.join(OUTPUT_DIR, f"{case['preset_id']}_phase06_spatial_stack.png"))

            # Phase 08 (Lesion 3D)
            page.evaluate("() => window.scrollToSection('phase-08-lesion3d', true)")
            time.sleep(1)
            page.locator("#phase-08-lesion3d").screenshot(path=os.path.join(OUTPUT_DIR, f"{case['preset_id']}_phase08_lesion_indicative.png"))

            # Phase 09 (Clinical Decision Pathway)
            page.evaluate("() => window.scrollToSection('phase-09-decision', true)")
            time.sleep(1)
            page.locator("#phase-09-decision").screenshot(path=os.path.join(OUTPUT_DIR, f"{case['preset_id']}_phase09_decision_pathway.png"))

        print("\nAll 5 cases evaluated and screenshots captured successfully!")
        browser.close()

if __name__ == "__main__":
    test_backend_api()
    test_frontend_dynamic_ui()
