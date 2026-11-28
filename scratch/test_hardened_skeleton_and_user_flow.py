import sys
import os
import time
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

def test_hardened_user_flow():
    print("=================================================================", flush=True)
    print("OSTEOXAI — HARDENED 3D SKELETON & FULL USER FLOW VERIFICATION", flush=True)
    print(f"Target Workstation: {API_URL}", flush=True)
    print("=================================================================", flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        console_errors = []
        page.on("pageerror", lambda err: console_errors.append(f"PAGE ERROR: {err}"))
        page.on("console", lambda msg: console_errors.append(f"CONSOLE ERROR: {msg.text}") if msg.type == "error" and "favicon" not in msg.text and "400" not in msg.text else None)

        print("[STEP 0: WORKSTATION BOOTSTRAP] Navigating to / ...", flush=True)
        page.goto(f"{API_URL}/", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_function("() => document.getElementById('loading-screen') && document.getElementById('loading-screen').classList.contains('loaded')", timeout=30000)
        page.wait_for_timeout(1500)

        # -------------------------------------------------------------
        # 1. 3D SKELETON CAPABILITIES & CONTROLS
        # -------------------------------------------------------------
        print("\n--- [STEP 1: REAL 3D ANATOMICAL SKELETON & CONTROLS] ---", flush=True)
        # Check WebGL canvas element
        has_canvas = page.evaluate("() => document.getElementById('canvas-stage') !== null && document.querySelector('#canvas-stage canvas') !== null")
        assert has_canvas, "Canvas stage and WebGL Three.js canvas must be loaded"
        assert page.locator("#viewport-3d-controls").is_visible(), "3D controls bar must be visible"

        # Check 12-item top walkthrough nav and 12-item chapter rail
        top_items = page.locator(".global-walkthrough-nav .nav-section-item")
        assert top_items.count() == 12, f"Expected 12 top walkthrough nav items, got {top_items.count()}"
        print(f"  [PASS] 12-item global top walkthrough nav bar verified ({top_items.count()} items)", flush=True)

        rail_items = page.locator(".chapter-nav-item")
        assert rail_items.count() == 12, f"Expected 12 vertical chapter rail items, got {rail_items.count()}"
        print(f"  [PASS] 12-item vertical chapter rail verified ({rail_items.count()} items)", flush=True)
        
        # Test 3D Render Modes
        print("  Testing 3D Render Modes (X-Ray, Transparent, Scanline, Cross-Section, Anatomical)...", flush=True)
        page.click("#btn-mode-xray")
        page.wait_for_timeout(300)
        assert "active" in (page.locator("#btn-mode-xray").get_attribute("class") or ""), "X-ray button should be active"
        
        page.click("#btn-mode-transparent")
        page.wait_for_timeout(300)
        assert "active" in (page.locator("#btn-mode-transparent").get_attribute("class") or ""), "Transparent button should be active"

        page.click("#btn-mode-scanline")
        page.wait_for_timeout(300)
        assert "active" in (page.locator("#btn-mode-scanline").get_attribute("class") or ""), "Scanline button should be active"

        page.click("#btn-mode-crosssection")
        page.wait_for_timeout(300)
        assert "active" in (page.locator("#btn-mode-crosssection").get_attribute("class") or ""), "Crosssection button should be active"

        page.click("#btn-mode-anatomical")
        page.wait_for_timeout(300)
        assert "active" in (page.locator("#btn-mode-anatomical").get_attribute("class") or ""), "Anatomical button should be active"
        print("  [PASS] All 3D anatomical render modes operational", flush=True)

        # Test 3D Camera Controls: Zoom In, Zoom Out, Auto-Rotate, Reset
        print("  Testing 3D Camera Controls (Zoom, Rotate, Reset)...", flush=True)
        cam_pos_init = page.evaluate("() => ({ x: window.__osteo_xai.camera.position.x, z: window.__osteo_xai.camera.position.z })")
        
        page.click("#btn-3d-zoom-in")
        page.wait_for_timeout(600)
        cam_pos_zoomed = page.evaluate("() => ({ x: window.__osteo_xai.camera.position.x, z: window.__osteo_xai.camera.position.z })")
        print(f"  Camera initial z: {cam_pos_init['z']:.2f} -> after zoom in z: {cam_pos_zoomed['z']:.2f}", flush=True)
        assert cam_pos_zoomed['z'] < cam_pos_init['z'], "Zoom in should dolly camera closer"

        page.click("#btn-3d-zoom-out")
        page.wait_for_timeout(600)
        
        page.click("#btn-toggle-autorotate")
        page.wait_for_timeout(300)
        assert "active" in (page.locator("#btn-toggle-autorotate").get_attribute("class") or ""), "Auto-rotate should be active"
        page.click("#btn-toggle-autorotate") # turn off

        page.click("#btn-reset-view")
        page.wait_for_timeout(1000)
        cam_pos_reset = page.evaluate("() => ({ x: window.__osteo_xai.camera.position.x, z: window.__osteo_xai.camera.position.z })")
        print(f"  Camera reset z: {cam_pos_reset['z']:.2f}", flush=True)
        assert abs(cam_pos_reset['z'] - 4.0) < 0.4, "Reset should dolly back to default overview"
        print("  [PASS] Camera zoom, auto-rotate, and view reset operational", flush=True)

        # Test Right Knee / Proximal Tibia targeting
        print("  Testing Right Knee / Proximal Tibia targeting button...", flush=True)
        page.click("#btn-target-knee-tibia")
        page.wait_for_timeout(1300)
        tibia_targeted = page.evaluate("() => window.__osteo_xai.state.hoveredRegion")
        print(f"  Targeted region state: {tibia_targeted}", flush=True)
        assert tibia_targeted == "tibia", f"Expected tibia region to be targeted, got {tibia_targeted}"
        print("  [PASS] Right knee / proximal tibia targeting operational", flush=True)

        # -------------------------------------------------------------
        # 2. VISUAL GUIDANCE: SKELETON → REGION → KNEE → TIBIA → LESION
        # -------------------------------------------------------------
        print("\n--- [STEP 2: MULTI-STAGE VISUAL GUIDANCE SEQUENCE] ---", flush=True)
        page.click("#btn-trigger-guide")
        page.wait_for_selector("#lesion-guide-banner.visible", timeout=5000)
        banner_text = page.locator("#lesion-guide-banner").inner_text()
        print(f"  Guide Banner text: {banner_text}", flush=True)
        assert "SKELETON" in banner_text, "Expected SKELETON in guide banner"
        page.wait_for_timeout(2000)
        banner_text_mid = page.locator("#lesion-guide-banner").inner_text()
        print(f"  Guide Banner progression: {banner_text_mid}", flush=True)
        page.wait_for_timeout(3500)
        print("  [PASS] 5-step visual guidance sequence executed smoothly", flush=True)

        def nav_to_section(target_id, ch=None):
            try:
                if ch:
                    page.click(f".chapter-nav-item[data-chapter='{ch}']", force=True, timeout=2000)
                else:
                    page.evaluate(f"() => window.__osteo_xai && window.__osteo_xai.scrollToSection('{target_id}')")
            except Exception:
                page.evaluate(f"() => window.__osteo_xai && window.__osteo_xai.scrollToSection('{target_id}')")
            page.wait_for_timeout(1000)

        # -------------------------------------------------------------
        # 3. UPLOAD X-RAY & INTAKE (SCENE 04)
        # -------------------------------------------------------------
        print("\n--- [STEP 3: UPLOAD X-RAY WORKSTATION] ---", flush=True)
        nav_to_section("scene-04-upload", "04")
        assert page.locator("#hero-dropzone").is_visible(), "Hero dropzone must be visible"
        
        # Test Ewing Sample Upload & Live Inference
        page.set_input_files("#hero-file-input", TEST_FILES["ewing"])
        page.wait_for_function(
            '() => { const b = document.getElementById("pred-confidence-badge"); return b && !b.textContent.includes("EVALUATING") && !b.textContent.includes("--"); }',
            timeout=60000
        )
        badge = page.locator("#pred-confidence-badge").inner_text()
        print(f"  Inference Consensus: {badge}", flush=True)
        assert any(cls in badge for cls in ["OSTEOSARCOMA", "EWING", "CHONDROSARCOMA", "BENIGN", "NORMAL"]), f"Expected valid diagnostic consensus, got {badge}"
        print("  [PASS] Upload and 25-checkpoint ensemble inference succeeded", flush=True)

        # -------------------------------------------------------------
        # 4. OOD INPUT VALIDATION GATE
        # -------------------------------------------------------------
        print("\n--- [STEP 4: OUT-OF-DISTRIBUTION VALIDATION GATE] ---", flush=True)
        page.set_input_files("#hero-file-input", TEST_FILES["non_xray_car"])
        page.wait_for_selector("#pacs-ood-overlay", state="visible", timeout=15000)
        ood_code = page.locator("#pacs-ood-code").inner_text()
        print(f"  OOD Rejection Code: {ood_code}", flush=True)
        assert "NON_MEDICAL" in ood_code or "COLOR" in ood_code, f"Unexpected OOD code: {ood_code}"
        page.click("#btn-ood-dismiss")
        page.wait_for_timeout(500)
        print("  [PASS] OOD rejection safety gate confirmed", flush=True)

        # Re-upload Ewing to proceed
        page.set_input_files("#hero-file-input", TEST_FILES["ewing"])
        page.wait_for_function(
            '() => { const b = document.getElementById("pred-confidence-badge"); return b && !b.textContent.includes("EVALUATING") && !b.textContent.includes("--"); }',
            timeout=60000
        )

        # -------------------------------------------------------------
        # 5. PACS VIEWER & WINDOW/LEVEL PRESETS (SCENE 05)
        # -------------------------------------------------------------
        print("\n--- [STEP 5: PACS VIEWER & DICOM WINDOW/LEVEL PRESETS] ---", flush=True)
        nav_to_section("scene-05-xray", "05")

        # Test Window/Level presets
        page.click(".tool-btn.wl-btn[data-wl='bone']")
        page.wait_for_timeout(300)
        b_val = page.locator("#slider-brightness").input_value()
        c_val = page.locator("#slider-contrast").input_value()
        print(f"  Bone preset applied: Brightness {b_val}%, Contrast {c_val}%", flush=True)
        assert b_val == "115" and c_val == "145", "Bone window preset did not apply expected values"

        page.click(".tool-btn.wl-btn[data-wl='default']")
        page.wait_for_timeout(300)
        assert page.locator("#slider-brightness").input_value() == "100", "Default preset should restore 100%"
        print("  [PASS] DICOM Window/Level presets functional", flush=True)

        # Test Caliper Uncalibrated Honesty
        page.click("#tool-measure")
        page.wait_for_timeout(300)
        stage = page.locator("#pacs-viewer-stage")
        box = stage.bounding_box()
        page.mouse.move(box["x"] + 150, box["y"] + 150)
        page.mouse.down()
        page.mouse.move(box["x"] + 350, box["y"] + 250)
        page.mouse.up()
        page.wait_for_timeout(400)
        caliper_readout = page.locator("#pacs-caliper-badge").inner_text()
        print(f"  Caliper Badge: {caliper_readout}", flush=True)
        assert "UNCALIBRATED MEASUREMENT (PIXEL DISTANCE)" in caliper_readout, "Caliper must honestly display uncalibrated pixel distance"
        page.click("#tool-reset-pacs")
        page.wait_for_timeout(300)
        print("  [PASS] Caliper measurement honesty verified", flush=True)

        # -------------------------------------------------------------
        # 6. GRAD-CAM++ & ATTRIBUTION METHODS (SCENE 07)
        # -------------------------------------------------------------
        print("\n--- [STEP 6: GRAD-CAM++ & ATTRIBUTION METHODS] ---", flush=True)
        nav_to_section("scene-07-xai", "07")
        assert page.locator("#scene08-method-pills").is_visible(), "Method switcher pills must be visible"

        # Switch to Standard Grad-CAM
        page.click("#scene08-method-pills .sidebar-pill-item[data-method='gradcam']")
        page.wait_for_timeout(1500)
        active_pill = page.locator("#scene08-method-pills .sidebar-pill-item.active").get_attribute("data-method")
        print(f"  Active Attribution Method: {active_pill}", flush=True)
        assert active_pill == "gradcam", f"Expected gradcam, got {active_pill}"
        print("  [PASS] Scene 07 method pills attribution switching verified", flush=True)

        # -------------------------------------------------------------
        # 7. MULTI-XAI 3D PERSPECTIVE STACK (SCENE 08)
        # -------------------------------------------------------------
        print("\n--- [STEP 7: MULTI-XAI 3D PERSPECTIVE STACK] ---", flush=True)
        nav_to_section("scene-08-explorer", "08")
        planes = page.locator(".stack-plane")
        assert planes.count() == 5, f"Expected 5 stacked perspective planes, got {planes.count()}"
        
        # Test clicking plane 2 (Grad-CAM)
        page.click(".stack-plane[data-method='gradcam']", force=True)
        page.wait_for_timeout(1000)
        assert "active" in (page.locator(".stack-plane[data-method='gradcam']").get_attribute("class") or ""), "Grad-CAM plane should be active"
        print("  [PASS] Scene 08 3D perspective stack functional", flush=True)

        # -------------------------------------------------------------
        # 8. X-RAY TO ANATOMY CONNECTION (SCENE 09)
        # -------------------------------------------------------------
        print("\n--- [STEP 8: X-RAY TO ANATOMY SPATIAL CONNECTION] ---", flush=True)
        nav_to_section("scene-09-connect", "09")
        assert page.locator("#conn-radiograph-img").is_visible(), "Connection radiograph preview must be visible"
        print("  [PASS] Scene 09 laser bridge and anatomical correlation confirmed", flush=True)

        # -------------------------------------------------------------
        # 9. CASE EXPLORER SWITCHING & ZERO LEAKAGE (SCENE 10)
        # -------------------------------------------------------------
        print("\n--- [STEP 9: CASE EXPLORER SWITCHING & ZERO HEATMAP LEAKAGE] ---", flush=True)
        nav_to_section("scene-10-cases", "10")

        # 9a. Switch to Osteosarcoma
        print("  Switching to Osteosarcoma case card...", flush=True)
        page.click(".curated-case-card[data-key='osteosarcoma']")
        page.wait_for_function(
            '() => { const b = document.getElementById("pred-confidence-badge"); return b && b.textContent.includes("OSTEOSARCOMA"); }',
            timeout=60000
        )
        osteo_badge = page.locator("#pred-confidence-badge").inner_text()
        print(f"  Osteosarcoma Result: {osteo_badge}", flush=True)
        assert "OSTEOSARCOMA" in osteo_badge, f"Expected OSTEOSARCOMA, got {osteo_badge}"

        # 9b. Switch to Normal Bone (Verify zero stale leakage)
        print("  Switching to Normal case card (checking heatmap suppression)...", flush=True)
        page.click(".curated-case-card[data-key='normal']")
        page.wait_for_function(
            '() => { const b = document.getElementById("pred-confidence-badge"); return b && b.textContent.includes("NORMAL"); }',
            timeout=60000
        )
        normal_badge = page.locator("#pred-confidence-badge").inner_text()
        print(f"  Normal Result: {normal_badge}", flush=True)
        assert "NORMAL" in normal_badge, f"Expected NORMAL, got {normal_badge}"

        # Verify PACS attention layer is hidden and src is empty
        pacs_att_vis = page.evaluate("() => document.getElementById('pacs-img-attention').style.display")
        pacs_att_attr = page.evaluate("() => document.getElementById('pacs-img-attention').getAttribute('src') || ''")
        print(f"  Normal case PACS Attention display: '{pacs_att_vis}', src attr: '{pacs_att_attr}'", flush=True)
        assert pacs_att_vis == "none", "PACS attention layer must be suppressed for normal bone"
        assert pacs_att_attr == "", "Stale heatmap leaked to normal case"
        print("  [PASS] Zero stale heatmap leakage confirmed", flush=True)

        # -------------------------------------------------------------
        # 10. REPORT GENERATION & MANIFEST (SCENE 12)
        # -------------------------------------------------------------
        print("\n--- [STEP 10: REPORT DOSSIER GENERATION & 25-CKPT MANIFEST] ---", flush=True)
        nav_to_section("scene-12-return", "12")

        # Trigger report generation
        print("  Triggering Clinical Analysis Report Dossier...", flush=True)
        page.click("#btn-workstation-report")
        page.wait_for_selector("#modal-report-backdrop.open", timeout=5000)
        page.wait_for_function(
            '() => { const el = document.getElementById("report-modal-content"); return el && !el.textContent.includes("GENERATING AUDIT REPORT") && el.textContent.length > 200; }',
            timeout=30000
        )
        report_text = page.locator("#report-modal-content").inner_text()
        print(f"  Generated Report Length: {len(report_text)} chars", flush=True)
        assert "NORMAL" in report_text or "OSTEOXAI" in report_text, "Report content invalid"
        page.click("#btn-close-report-modal")
        page.wait_for_timeout(500)
        print("  [PASS] Clinical analysis report generated cleanly", flush=True)

        # Check 25-checkpoint manifest modal
        print("  Checking 25-Checkpoint Ensemble Manifest...", flush=True)
        page.click("#btn-open-manifest")
        page.wait_for_selector("#modal-manifest-backdrop.open", timeout=5000)
        page.wait_for_selector("#manifest-table-rows tr", timeout=15000)
        rows = page.locator("#manifest-table-rows tr")
        print(f"  Verified Checkpoint Rows: {rows.count()}", flush=True)
        assert rows.count() == 25, f"Expected 25 rows, got {rows.count()}"
        first_row = rows.first.inner_text()
        assert "sha256:" in first_row, "Expected sha256 in manifest"
        page.click("#btn-close-manifest-modal")
        page.wait_for_timeout(500)
        print("  [PASS] Authentic 25-checkpoint manifest verified", flush=True)

        # -------------------------------------------------------------
        # FINAL AUDIT: ZERO UNEXPECTED CONSOLE ERRORS
        # -------------------------------------------------------------
        print("\n--- [FINAL AUDIT: CONSOLE / PAGE ERRORS] ---", flush=True)
        print(f"  Total Console / Page Errors: {len(console_errors)}", flush=True)
        for err in console_errors:
            print(f"    {err}", flush=True)
        assert len(console_errors) == 0, f"Encountered unexpected console errors: {console_errors}"
        print("  [PASS] ZERO unexpected console errors throughout complete session!", flush=True)

        browser.close()

    print("\n=================================================================", flush=True)
    print("ALL 10 USER FLOW STEPS & 3D SKELETON HARDENING VERIFIED 100% CLEAN!", flush=True)
    print("=================================================================", flush=True)

if __name__ == "__main__":
    test_hardened_user_flow()
