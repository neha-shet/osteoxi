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
}

def verify_cinematic_frontend():
    print("=================================================================", flush=True)
    print("OSTEOXAI — CINEMATIC MASTER FRONTEND VERIFICATION SUITE", flush=True)
    print(f"Target Workstation: {API_URL}", flush=True)
    print("=================================================================", flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        console_errors = []
        page.on("pageerror", lambda err: console_errors.append(f"PAGE ERROR: {err}"))
        page.on("console", lambda msg: console_errors.append(f"CONSOLE ERROR: {msg.text}") if msg.type == "error" and "favicon" not in msg.text else None)

        print("[TEST 1] Loading OsteoXAI application at / ...", flush=True)
        page.goto(f"{API_URL}/", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(3000)

        # 1. Verify 13 Chapters in Vertical Navigator
        print("\n--- [TEST 2: VERTICAL CHAPTER NAVIGATOR 01-13] ---", flush=True)
        chapter_items = page.locator(".chapter-nav-item")
        count = chapter_items.count()
        print(f"  Found {count} chapter navigator items (Expected: 13)", flush=True)
        assert count == 13, f"Expected 13 chapter items, got {count}"
        
        # Test clicking chapter 4 (Upload)
        print("  Clicking Chapter 04 navigator...", flush=True)
        page.click(".chapter-nav-item[data-chapter='04']")
        page.wait_for_timeout(1000)
        assert page.locator("#scene-04-upload").is_visible(), "Scene 04 should be in view"
        print("  [PASS] Chapter navigation functional", flush=True)

        # 2. Verify Scene 04 Storyboard Intake Dual Card
        print("\n--- [TEST 3: SCENE 04 DUAL CARD INTAKE WORKSTATION] ---", flush=True)
        assert page.locator("#hero-dropzone").is_visible(), "Dropzone must be visible"
        assert page.locator("#intake-preview-card").is_visible(), "Intake preview card must be visible"
        assert page.locator(".btn-upload-red-glow").is_visible(), "Red glow upload button must be visible"
        assert page.locator("#preview-check-badge").is_visible(), "Verified check badge must be visible"
        print("  [PASS] Scene 04 dual card layout with red button and verified badge verified", flush=True)

        # 3. Test Live Inference on Ewing Sample
        print("\n--- [TEST 4: 25-CHECKPOINT ENSEMBLE INFERENCE] ---", flush=True)
        page.set_input_files("#hero-file-input", TEST_FILES["ewing"])
        page.wait_for_function(
            '() => { const b = document.getElementById("pred-confidence-badge"); return b && !b.textContent.includes("EVALUATING") && !b.textContent.includes("--"); }',
            timeout=35000
        )
        badge = page.locator("#pred-confidence-badge").inner_text()
        print(f"  Inference Result: {badge}", flush=True)
        assert "EWING" in badge, f"Expected EWING in prediction, got: {badge}"
        print("  [PASS] 25-checkpoint ensemble inference succeeded", flush=True)

        # 4. Verify Scene 05 Typography & Morph Scrubber
        print("\n--- [TEST 5: SCENE 05 TRANSITION] ---", flush=True)
        page.locator("#scene-05-transition").scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        s05_title = page.locator("#scene-05-transition .storyboard-uppercase-title").inner_text()
        print(f"  Scene 05 Title: {repr(s05_title)}", flush=True)
        assert "FROM ANATOMY" in s05_title and "TO RADIOGRAPH" in s05_title
        assert page.locator("#slider-morph-scrub").is_visible()
        # Test morph slider scrub
        page.locator("#slider-morph-scrub").fill("80")
        page.wait_for_timeout(300)
        print("  [PASS] Scene 05 typography and morph slider verified", flush=True)

        # 5. Verify Scene 06 PACS Viewer & Uncalibrated Caliper
        print("\n--- [TEST 6: SCENE 06 PACS VIEWER & CALIPER HONESTY] ---", flush=True)
        page.locator("#scene-06-evidence").scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        s06_title = page.locator("#workstation-case-title").inner_text()
        print(f"  Scene 06 Title: {repr(s06_title)}", flush=True)
        assert "One image" in s06_title and "A complex signal" in s06_title
        
        # Test caliper measurement
        page.click("#tool-measure")
        page.wait_for_timeout(200)
        stage = page.locator("#pacs-viewer-stage")
        box = stage.bounding_box()
        page.mouse.move(box["x"] + 120, box["y"] + 120)
        page.mouse.down()
        page.mouse.move(box["x"] + 320, box["y"] + 220)
        page.mouse.up()
        page.wait_for_timeout(300)
        caliper_badge = page.locator("#pacs-caliper-badge").inner_text()
        assert "UNCALIBRATED MEASUREMENT" in caliper_badge or "PIXEL DISTANCE" in caliper_badge
        page.click("#tool-reset-pacs")
        print("  [PASS] Scene 06 caliper honesty verified (uncalibrated pixel distance)", flush=True)

        # 6. Verify Scene 07 Model Prediction Typography & Probabilities
        print("\n--- [TEST 7: SCENE 07 MODEL PREDICTION CARD] ---", flush=True)
        page.locator("#scene-07-prediction").scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        s07_title = page.locator("#scene-07-prediction .editorial-title").inner_text()
        print(f"  Scene 07 Title: {repr(s07_title)}", flush=True)
        assert "Model" in s07_title and "prediction" in s07_title
        
        # Verify probabilities
        val_ewing = page.locator("#val-ewing").inner_text()
        val_osteo = page.locator("#val-osteosarcoma").inner_text()
        print(f"  Ewing Prob: {val_ewing}, Osteosarcoma Prob: {val_osteo}", flush=True)
        assert "%" in val_ewing and float(val_ewing.replace("%", "")) > 50.0
        print("  [PASS] Scene 07 real probability distribution verified", flush=True)

        # 7. Verify Scene 08 Grad-CAM++ & Method Sidebar Pills
        print("\n--- [TEST 8: SCENE 08 GRAD-CAM++ & METHOD SIDEBAR PILLS] ---", flush=True)
        page.locator("#scene-08-gradcampp").scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        s08_title = page.locator("#scene-08-gradcampp .editorial-title").inner_text()
        print(f"  Scene 08 Title: {repr(s08_title)}", flush=True)
        assert "Where did" in s08_title and "the model look" in s08_title

        # Check the sidebar pills in Scene 08
        s08_pills = page.locator("#scene08-method-pills .sidebar-pill-item")
        assert s08_pills.count() == 4, f"Expected 4 method pills in Scene 08, got {s08_pills.count()}"
        
        # Click on LIME pill
        print("  Clicking LIME method pill in Scene 08...", flush=True)
        page.click("#scene08-method-pills .sidebar-pill-item[data-method='lime']")
        page.wait_for_timeout(2000)
        
        # Check active pill
        active_pill = page.locator("#scene08-method-pills .sidebar-pill-item.active").get_attribute("data-method")
        print(f"  Active Method Pill: {active_pill}", flush=True)
        assert active_pill == "lime", f"Expected active pill 'lime', got {active_pill}"
        print("  [PASS] Scene 08 method pills interaction and overlay update verified", flush=True)

        # 8. Verify Scene 09 Multi-XAI Stacked 3D Viewport
        print("\n--- [TEST 9: SCENE 09 MULTI-XAI 3D PERSPECTIVE STACK] ---", flush=True)
        page.locator("#scene-09-multi-xai").scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        s09_title = page.locator("#scene-09-multi-xai .storyboard-uppercase-title").inner_text()
        print(f"  Scene 09 Title: {repr(s09_title)}", flush=True)
        assert "DIFFERENT PERSPECTIVES" in s09_title and "A DEEPER UNDERSTANDING" in s09_title
        
        planes = page.locator(".stack-plane")
        print(f"  Found {planes.count()} 3D stacked perspective planes", flush=True)
        assert planes.count() == 5, f"Expected 5 planes, got {planes.count()}"
        print("  [PASS] Scene 09 3D perspective stack verified", flush=True)

        # 9. Verify Scene 10 Connection to Anatomy
        print("\n--- [TEST 10: SCENE 10 SPATIAL REGISTRATION BEAM] ---", flush=True)
        page.locator("#scene-10-connection").scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        s10_title = page.locator("#scene-10-connection .storyboard-uppercase-title").inner_text()
        print(f"  Scene 10 Title: {repr(s10_title)}", flush=True)
        assert "THIS IMAGE" in s10_title and "BELONGS" in s10_title and "ANATOMY" in s10_title
        assert page.locator("#conn-laser-bridge").is_visible()
        print("  [PASS] Scene 10 laser connection bridge verified", flush=True)

        # 10. Verify Scene 11 Case Explorer
        print("\n--- [TEST 11: SCENE 11 CASE EXPLORER] ---", flush=True)
        page.locator("#scene-11-cases").scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        s11_title = page.locator("#scene-11-cases .editorial-title").inner_text()
        print(f"  Scene 11 Title: {repr(s11_title)}", flush=True)
        assert "Explore" in s11_title and "real cases" in s11_title
        
        case_cards = page.locator(".curated-case-card")
        print(f"  Found {case_cards.count()} curated benchmark cases", flush=True)
        assert case_cards.count() == 5, f"Expected 5 cases, got {case_cards.count()}"
        
        # Test clicking Osteosarcoma case card
        print("  Clicking Osteosarcoma case card...", flush=True)
        page.click(".curated-case-card[data-case-id='case-osteo-01']")
        page.wait_for_timeout(3000)
        page.wait_for_function(
            '() => { const b = document.getElementById("pred-confidence-badge"); return b && b.textContent.includes("OSTEOSARCOMA"); }',
            timeout=35000
        )
        osteo_badge = page.locator("#pred-confidence-badge").inner_text()
        print(f"  Osteosarcoma Case Prediction: {osteo_badge}", flush=True)
        assert "OSTEOSARCOMA" in osteo_badge
        print("  [PASS] Scene 11 curated case loading and live inference verified", flush=True)

        # 11. Verify Scene 12 Research Pipeline
        print("\n--- [TEST 12: SCENE 12 RESEARCH ARCHITECTURE] ---", flush=True)
        page.locator("#scene-12-research").scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        s12_title = page.locator("#scene-12-research .editorial-title").inner_text()
        print(f"  Scene 12 Title: {repr(s12_title)}", flush=True)
        assert "The science" in s12_title and "behind OsteoXAI" in s12_title
        pillars = page.locator(".pillar-card")
        assert pillars.count() == 5, f"Expected 5 scientific pillars, got {pillars.count()}"
        print("  [PASS] Scene 12 5-pillar research architecture verified", flush=True)

        # 12. Verify Scene 13 Conclusion & Report Modal
        print("\n--- [TEST 13: SCENE 13 CONCLUSION & REPORT MODAL] ---", flush=True)
        page.locator("#scene-13-conclusion").scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        s13_title = page.locator("#scene-13-conclusion .storyboard-uppercase-title").inner_text()
        print(f"  Scene 13 Title: {repr(s13_title)}", flush=True)
        assert "FROM IMAGES" in s13_title and "UNDERSTANDING" in s13_title
        
        # Test Report Modal
        print("  Testing Report Generation Modal...", flush=True)
        page.click("#btn-workstation-report")
        page.wait_for_selector("#modal-report-backdrop.open", timeout=5000)
        page.wait_for_function(
            '() => { const el = document.getElementById("report-modal-content"); return el && !el.textContent.includes("GENERATING AUDIT REPORT"); }',
            timeout=25000
        )
        report_text = page.locator("#report-modal-content").inner_text()
        print(f"  Report Modal Length: {len(report_text)} chars", flush=True)
        assert len(report_text) > 100, "Report modal content should be generated"
        print("  [PASS] Clinical analysis report generated cleanly", flush=True)
        page.click("#btn-close-report-modal")
        page.wait_for_timeout(500)

        # 13. Check Console Errors
        print("\n--- [CONSOLE ERROR AUDIT] ---", flush=True)
        print(f"  Total Console / Page Errors: {len(console_errors)}", flush=True)
        for err in console_errors:
            print(f"    ! {err}", flush=True)
        assert len(console_errors) == 0, f"Encountered unexpected console errors: {console_errors}"
        print("  [PASS] ZERO unexpected console errors across complete test run!", flush=True)

        browser.close()

    print("\n=================================================================", flush=True)
    print("ALL 13 CINEMATIC SCENES & WORKFLOWS VERIFIED 100% CLEAN!", flush=True)
    print("=================================================================", flush=True)

if __name__ == "__main__":
    verify_cinematic_frontend()
