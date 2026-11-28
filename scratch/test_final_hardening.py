import sys
import os
import time
import json
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

API_URL = "http://127.0.0.1:8001"

TEST_FILES = {
    "normal": r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\normal_sample.png",
    "ewing": r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\ewing_sample.jpg",
    "chondrosarcoma": r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\chondrosarcoma_sample.jpg",
    "osteosarcoma": r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\osteosarcoma_sample.png",
    "benign": r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\benign_sample.png",
    "non_xray_car": r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\scratch\test_images\non_xray_car_photo.jpg"
}

def wait_for_inference(page, timeout=35000):
    page.wait_for_function(
        '() => { const b = document.getElementById("pred-confidence-badge"); return b && !b.textContent.includes("EVALUATING") && !b.textContent.includes("--"); }',
        timeout=timeout
    )

def wait_for_ood(page, timeout=15000):
    page.wait_for_selector("#pacs-ood-overlay", state="visible", timeout=timeout)

def get_probabilities(page):
    return {
        "NORMAL": page.locator("#val-normal").inner_text(),
        "BENIGN": page.locator("#val-benign").inner_text(),
        "OSTEOSARCOMA": page.locator("#val-osteosarcoma").inner_text(),
        "EWING": page.locator("#val-ewing").inner_text(),
        "CHONDROSARCOMA": page.locator("#val-chondrosarcoma").inner_text(),
    }

def run_final_hardening_pass():
    print("=================================================================", flush=True)
    print("OSTEOXAI — FINAL COMPREHENSIVE HARDENING PASS", flush=True)
    print(f"Target: {API_URL} (25-Checkpoint Ensemble + Saliency Engine)", flush=True)
    print("=================================================================", flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        console_errors = []
        page.on("pageerror", lambda err: console_errors.append(f"PAGE ERROR: {err}"))
        page.on("console", lambda msg: console_errors.append(f"CONSOLE ERROR: {msg.text}") if msg.type == "error" and "favicon" not in msg.text else None)

        print("[INIT] Loading OsteoXAI application...", flush=True)
        page.goto(f"{API_URL}/", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(3000)

        # -------------------------------------------------------------
        # PRIORITY 2: VERIFY REAL MODEL MANIFEST & DATA SOURCES
        # -------------------------------------------------------------
        print("\n--- [PRIORITY 2: VERIFY AUTHENTIC MODEL MANIFEST] ---", flush=True)
        page.click("#btn-open-manifest")
        page.wait_for_selector("#modal-manifest-backdrop.open", timeout=5000)
        page.wait_for_selector("#manifest-table-rows tr", timeout=15000)

        manifest_rows = page.locator("#manifest-table-rows tr")
        row_count = manifest_rows.count()
        print(f"  Verified Checkpoint Rows in Manifest: {row_count}", flush=True)
        assert row_count == 25, f"Expected exactly 25 checkpoint rows, got {row_count}"
        
        # Verify first row has real sha256 hash
        first_row_text = manifest_rows.first.inner_text()
        print(f"  Sample Checkpoint Row: {first_row_text}", flush=True)
        assert "sha256:" in first_row_text, "Expected real sha256 prefix in manifest"
        assert "NOT AVAILABLE" not in first_row_text, "Manifest should not have NOT AVAILABLE for verified checkpoints"
        print("  [PASS] Authentic 25-checkpoint manifest loaded from backend", flush=True)
        
        page.click("#btn-close-manifest-modal")
        page.wait_for_timeout(500)

        # -------------------------------------------------------------
        # PRIORITY 3: DIGITAL CALIPER MEASUREMENT CALIBRATION
        # -------------------------------------------------------------
        print("\n--- [PRIORITY 3: CALIPER UNCALIBRATED CALIBRATION VERIFICATION] ---", flush=True)
        page.locator("#pacs-viewer-stage").scroll_into_view_if_needed()
        page.wait_for_timeout(500)
        page.click("#tool-measure")
        page.wait_for_timeout(300)
        
        # Draw measurement line across PACS viewer
        stage = page.locator("#pacs-viewer-stage")
        box = stage.bounding_box()
        assert box is not None, "PACS stage box not found"
        
        page.mouse.move(box["x"] + 150, box["y"] + 150)
        page.mouse.down()
        page.mouse.move(box["x"] + 350, box["y"] + 250)
        page.mouse.up()
        page.wait_for_timeout(500)

        badge_text = page.locator("#pacs-caliper-badge").inner_text()
        print(f"  Caliper Badge Readout: {badge_text}", flush=True)
        assert "UNCALIBRATED MEASUREMENT" in badge_text or "PIXEL DISTANCE" in badge_text, f"Expected UNCALIBRATED label, got: {badge_text}"
        assert "px" in badge_text, "Expected pixel distance in badge"
        print("  [PASS] Caliper explicitly and honestly labels uncalibrated pixel distance without fabricated mm", flush=True)

        # Reset PACS
        page.click("#tool-reset-pacs")
        page.wait_for_timeout(300)
        print("  [PASS] Caliper and PACS tools reset cleanly", flush=True)

        # -------------------------------------------------------------
        # PRIORITY 10: SEQUENTIAL MULTI-CASE HARDENING
        # NORMAL -> EWING -> CHONDROSARCOMA -> OSTEOSARCOMA -> BENIGN -> NON-X-RAY -> NORMAL
        # -------------------------------------------------------------
        print("\n--- [PRIORITY 10: SEQUENTIAL INFERENCE & STALE STATE LEAKAGE TEST] ---", flush=True)

        # STEP 1: NORMAL
        print("\n[STEP 1: NORMAL X-RAY]", flush=True)
        page.set_input_files("#hero-file-input", TEST_FILES["normal"])
        wait_for_inference(page)
        badge = page.locator("#pred-confidence-badge").inner_text()
        print(f"  Prediction: {badge}", flush=True)
        assert "NORMAL" in badge, f"Expected NORMAL, got {badge}"
        
        # Verify heatmap suppression
        pacs_att_disp = page.evaluate("() => document.getElementById('pacs-img-attention').style.display")
        assert pacs_att_disp == "none", "Normal bone attention heatmap must be suppressed"
        print("  [PASS] Normal bone confirmed, attention overlay suppressed", flush=True)
        
        page.click("#tool-reset-pacs")

        # STEP 2: EWING SARCOMA
        print("\n[STEP 2: EWING SARCOMA X-RAY]", flush=True)
        page.set_input_files("#hero-file-input", TEST_FILES["ewing"])
        wait_for_inference(page)
        badge = page.locator("#pred-confidence-badge").inner_text()
        print(f"  Prediction: {badge}", flush=True)
        assert "EWING" in badge, f"Expected EWING, got {badge}"
        
        # Verify Grad-CAM++ overlay loaded
        page.wait_for_function('() => { const el = document.getElementById("wipe-img-overlay"); return el && el.src && el.src.startsWith("data:image"); }', timeout=15000)
        wipe_src = page.locator("#wipe-img-overlay").get_attribute("src") or ""
        assert wipe_src.startswith("data:image"), "Expected valid base64 overlay for Ewing"
        print("  [PASS] Ewing inference and Grad-CAM++ overlay verified", flush=True)
        
        page.click("#tool-reset-pacs")

        # STEP 3: CHONDROSARCOMA
        print("\n[STEP 3: CHONDROSARCOMA X-RAY]", flush=True)
        page.set_input_files("#hero-file-input", TEST_FILES["chondrosarcoma"])
        wait_for_inference(page)
        badge = page.locator("#pred-confidence-badge").inner_text()
        print(f"  Prediction: {badge}", flush=True)
        assert "CHONDROSARCOMA" in badge, f"Expected CHONDROSARCOMA, got {badge}"
        risk = page.locator("#risk-pct-val").inner_text()
        print(f"  Malignant Risk: {risk}", flush=True)
        assert float(risk.replace("%", "")) > 90.0, "Expected >90% malignant risk"
        print("  [PASS] Chondrosarcoma consensus and secondary risk verified", flush=True)

        page.click("#tool-reset-pacs")

        # STEP 4: OSTEOSARCOMA
        print("\n[STEP 4: OSTEOSARCOMA X-RAY]", flush=True)
        page.set_input_files("#hero-file-input", TEST_FILES["osteosarcoma"])
        wait_for_inference(page)
        badge = page.locator("#pred-confidence-badge").inner_text()
        print(f"  Prediction: {badge}", flush=True)
        assert "OSTEOSARCOMA" in badge, f"Expected OSTEOSARCOMA, got {badge}"

        # Counterfactual hypothesis test: switch to NORMAL
        page.click(".btn-hypo[data-target-class='NORMAL']")
        page.wait_for_function('() => { const el = document.getElementById("xai-target-badge"); return el && el.textContent.includes("NORMAL"); }', timeout=15000)
        t_badge = page.locator("#xai-target-badge").inner_text()
        assert "NORMAL" in t_badge, "Expected target badge to update to NORMAL"
        print("  [PASS] Osteosarcoma inference and counterfactual switch verified", flush=True)

        page.click("#tool-reset-pacs")

        # STEP 5: BENIGN
        print("\n[STEP 5: BENIGN X-RAY]", flush=True)
        page.set_input_files("#hero-file-input", TEST_FILES["benign"])
        wait_for_inference(page)
        badge = page.locator("#pred-confidence-badge").inner_text()
        print(f"  Prediction: {badge}", flush=True)
        assert "BENIGN" in badge, f"Expected BENIGN, got {badge}"

        # Test Grad-CAM, LIME, SHAP stack
        page.click("button.xai-pill[data-xai='gradcam']")
        page.wait_for_function('() => { const el = document.getElementById("stack-img-gradcam"); return el && el.src && el.src.startsWith("data:image"); }', timeout=20000)
        assert (page.locator("#stack-img-gradcam").get_attribute("src") or "").startswith("data:image"), "Grad-CAM stack image failed"
        
        page.click("button.xai-pill[data-xai='lime']")
        page.wait_for_function('() => { const el = document.getElementById("stack-img-lime"); return el && el.src && el.src.startsWith("data:image"); }', timeout=60000)
        assert (page.locator("#stack-img-lime").get_attribute("src") or "").startswith("data:image"), "LIME stack image failed"

        page.click("button.xai-pill[data-xai='shap']")
        page.wait_for_function('() => { const el = document.getElementById("stack-img-shap"); return el && el.src && el.src.startsWith("data:image"); }', timeout=60000)
        assert (page.locator("#stack-img-shap").get_attribute("src") or "").startswith("data:image"), "SHAP stack image failed"
        print("  [PASS] Benign multi-method XAI stack (Grad-CAM, LIME, SHAP) verified", flush=True)

        page.click("#tool-reset-pacs")

        # STEP 6: NON-X-RAY OOD REJECTION
        print("\n[STEP 6: NON-X-RAY OOD INPUT REJECTION]", flush=True)
        page.set_input_files("#hero-file-input", TEST_FILES["non_xray_car"])
        wait_for_ood(page)
        ood_code = page.locator("#pacs-ood-code").inner_text()
        print(f"  OOD Rejection Code: {ood_code}", flush=True)
        assert "NON_MEDICAL" in ood_code or "COLOR" in ood_code, f"Unexpected OOD code: {ood_code}"
        page.click("#btn-ood-dismiss")
        page.wait_for_timeout(500)
        print("  [PASS] OOD rejection safety gate verified", flush=True)

        # STEP 7: RETURN TO NORMAL — VERIFY ZERO STALE LEAKAGE
        print("\n[STEP 7: RETURN TO NORMAL — VERIFY NO STALE HEATMAP LEAKAGE]", flush=True)
        page.set_input_files("#hero-file-input", TEST_FILES["normal"])
        wait_for_inference(page)
        badge_return = page.locator("#pred-confidence-badge").inner_text()
        assert "NORMAL" in badge_return, f"Expected NORMAL, got {badge_return}"
        
        # Check attention image
        pacs_att_attr = page.evaluate("() => document.getElementById('pacs-img-attention').getAttribute('src') || ''")
        pacs_att_src = page.evaluate("() => document.getElementById('pacs-img-attention').src")
        pacs_att_vis = page.evaluate("() => document.getElementById('pacs-img-attention').style.display")
        print(f"  PACS Attention visible: {pacs_att_vis}, src empty: {pacs_att_src == ''}, attr: '{pacs_att_attr}'", flush=True)
        assert pacs_att_vis == "none", "PACS attention layer must be hidden for Normal case"
        assert pacs_att_attr == "" or "blob:" in pacs_att_attr, f"Stale tumor heatmap leaked to attention layer: {pacs_att_attr}"

        clarify_text = page.locator("#xai-target-clarification").inner_text()
        print(f"  Reassurance clarify text: {clarify_text}", flush=True)
        assert "suppressed" in clarify_text.lower(), "Reassurance message not displayed"
        print("  [PASS] Zero stale heatmap/state leakage verified when returning to Normal case", flush=True)

        # -------------------------------------------------------------
        # 3D SKELETON WORKFLOW & INTERACTION
        # -------------------------------------------------------------
        print("\n--- [PRIORITY 5 & 7: 3D SKELETON WORKFLOW & INTERACTION] ---", flush=True)
        # Test hotspot card click
        knee_card = page.locator(".hotspot-card[data-bone='Knee']")
        knee_card.dispatch_event("click")
        page.wait_for_timeout(1000)
        disc_val = page.locator("#disc-site-val").inner_text()
        assert "KNEE" in disc_val.upper(), f"Expected KNEE in telemetry, got {disc_val}"

        # Test regional selector button
        tibia_btn = page.locator(".btn-drs[data-region='tibia']")
        tibia_btn.dispatch_event("click")
        page.wait_for_timeout(500)
        assert "active" in (tibia_btn.get_attribute("class") or ""), "Tibia button not active"
        print("  [PASS] 3D Skeleton hotspot and regional selection interaction verified", flush=True)

        # -------------------------------------------------------------
        # FINAL AUDIT: CONSOLE ERRORS
        # -------------------------------------------------------------
        print("\n--- [FINAL AUDIT: CONSOLE ERRORS] ---", flush=True)
        # Filter expected OOD 400 status error
        real_errors = [e for e in console_errors if "400" not in e and "favicon" not in e.lower()]
        print(f"  Total Unexpected Console Errors: {len(real_errors)}", flush=True)
        if real_errors:
            for re in real_errors:
                print(f"    ! {re}", flush=True)
        assert len(real_errors) == 0, f"Found {len(real_errors)} unexpected console errors"
        print("  [PASS] 0 unexpected console errors across complete multi-case session", flush=True)

        print("\n=================================================================", flush=True)
        print("FINAL HARDENING PASS COMPLETE: 100% ACCEPTANCE CRITERIA SATISFIED", flush=True)
        print("=================================================================", flush=True)

        browser.close()

if __name__ == "__main__":
    run_final_hardening_pass()
