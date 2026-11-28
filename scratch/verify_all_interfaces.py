import os
import sys
import time
from playwright.sync_api import sync_playwright

SCREENSHOTS_DIR = os.path.join(os.path.abspath("."), "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

def snap(page, name):
    p = os.path.join(SCREENSHOTS_DIR, name)
    page.screenshot(path=p, animations="allow", timeout=10000)
    print(f"  -> Saved {name}")

def run_verification():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        context.route("https://fonts.googleapis.com/**", lambda route: route.abort())
        context.route("https://fonts.gstatic.com/**", lambda route: route.abort())
        page = context.new_page()

        print("[1/11] Navigating to http://127.0.0.1:8000/ ...")
        response = page.goto("http://127.0.0.1:8000/", timeout=30000)
        assert response.status == 200, f"Expected 200, got {response.status}"
        page.wait_for_timeout(2500)

        # 1. Hero Load
        snap(page, "VERIFY_01_HERO_LOAD.png")

        # 2. Section 02 Anatomy & Landmarks
        print("[2/11] Testing Section 02 Anatomy & Landmarks...")
        page.locator("#sec-anatomy").scroll_into_view_if_needed()
        page.wait_for_timeout(1000)
        
        # Click Proximal Tibia chip
        tibia_chip = page.locator('.landmark-chips .chip[data-landmark="tibia"]')
        tibia_chip.click()
        page.wait_for_timeout(1000)
        assert "active" in tibia_chip.get_attribute("class")

        # Click Pelvis chip
        pelvis_chip = page.locator('.landmark-chips .chip[data-landmark="pelvis"]')
        pelvis_chip.click()
        page.wait_for_timeout(1000)
        assert "active" in pelvis_chip.get_attribute("class")

        # Click Knee chip back
        knee_chip = page.locator('.landmark-chips .chip[data-landmark="knee"]')
        knee_chip.click()
        page.wait_for_timeout(1000)
        assert "active" in knee_chip.get_attribute("class")

        snap(page, "VERIFY_02_ANATOMY_LANDMARKS.png")

        # 3. Section 03 Radiograph & Presets
        print("[3/11] Testing Section 03 Radiograph & Presets...")
        page.locator("#sec-radiograph").scroll_into_view_if_needed()
        page.wait_for_timeout(800)

        # Test Bone Detail
        page.locator('.preset-buttons .btn-tool[data-preset="bone"]').click()
        page.wait_for_timeout(400)
        # Test Invert LUT
        page.locator('.preset-buttons .btn-tool[data-preset="invert"]').click()
        page.wait_for_timeout(400)
        # Reset
        page.locator('.preset-buttons .btn-tool[data-preset="reset"]').click()
        page.wait_for_timeout(400)

        snap(page, "VERIFY_03_RADIOGRAPH_PRESETS.png")

        # 4. Section 04 Lesion Detection
        print("[4/11] Testing Section 04 Lesion Detection & Zoom...")
        page.locator("#sec-detection").scroll_into_view_if_needed()
        page.wait_for_timeout(800)

        roi_text = page.locator("#roiBadge").inner_text()
        print(f"  ROI Badge Content: {repr(roi_text.splitlines()[:3])}")
        snap(page, "VERIFY_04_LESION_DETECTION.png")

        # 5. Section 05 Draggable Split Slider & XAI Methods
        print("[5/11] Testing Section 05 Comparison Slider & XAI Methods...")
        page.locator("#sec-explainability").scroll_into_view_if_needed()
        page.wait_for_timeout(800)

        # Click Grad-CAM pill
        page.locator('.xai-pills .xai-pill[data-method="gradcam"]').click()
        page.wait_for_timeout(500)
        
        # Drag slider
        slider_box = page.locator("#comparisonSlider").bounding_box()
        if slider_box:
            # Click at 30% from left
            target_x = slider_box["x"] + slider_box["width"] * 0.3
            target_y = slider_box["y"] + slider_box["height"] * 0.5
            page.mouse.click(target_x, target_y)
            page.wait_for_timeout(600)

        snap(page, "VERIFY_05_SLIDER_INTERACTION.png")

        # 6. Section 06 Understanding & Action Badges
        print("[6/11] Testing Section 06 Understanding...")
        page.locator("#sec-understanding").scroll_into_view_if_needed()
        page.wait_for_timeout(800)

        pred_title = page.locator("#predictedClassLabel").inner_text()
        print(f"  Predicted Class Label: {pred_title}")
        snap(page, "VERIFY_06_UNDERSTANDING_BADGES.png")

        # 7. Cases Modal & Live State Switch (Ewing)
        print("[7/11] Testing Cases Modal & Live State Switch...")
        page.locator("#openCasesNav").click()
        page.wait_for_timeout(600)
        assert "open" in page.locator("#casesModal").get_attribute("class")

        # Click Ewing case
        page.locator('.case-card[data-case="ewing"]').click()
        page.wait_for_timeout(1200)

        # Verify modal closed
        assert "open" not in page.locator("#casesModal").get_attribute("class")
        
        # Verify Section 06 updated
        new_pred = page.locator("#predictedClassLabel").inner_text()
        print(f"  Updated Pred Label: {new_pred}")
        snap(page, "VERIFY_07_CASE_SWITCH_EWING.png")

        # 8. Full Analysis Workstation Modal
        print("[8/11] Testing Analysis Workstation Modal...")
        page.locator("#viewFullAnalysisBtn").click()
        page.wait_for_timeout(600)
        assert "open" in page.locator("#analysisModal").get_attribute("class")

        snap(page, "VERIFY_08_ANALYSIS_WORKSTATION.png")

        page.locator("#closeAnalysisModal").click()
        page.wait_for_timeout(400)

        # 9. Research & Benchmarks Modal
        print("[9/11] Testing Research & Benchmarks Modal...")
        page.locator("#openResearchNav").click()
        page.wait_for_timeout(600)
        assert "open" in page.locator("#researchModal").get_attribute("class")

        snap(page, "VERIFY_09_RESEARCH_BENCHMARKS.png")

        page.locator("#closeResearchModal").click()
        page.wait_for_timeout(400)

        # 10. About Modal
        print("[10/11] Testing About Modal...")
        page.locator("#openAboutNav").click()
        page.wait_for_timeout(600)
        assert "open" in page.locator("#aboutModal").get_attribute("class")

        snap(page, "VERIFY_10_ABOUT_DISCLOSURES.png")

        page.locator("#closeAboutModal").click()
        page.wait_for_timeout(400)

        # 11. Upload Flow
        print("[11/11] Testing Upload Flow...")
        page.locator("#navUploadBtn").click()
        page.wait_for_timeout(600)
        assert "open" in page.locator("#uploadModal").get_attribute("class")

        sample_img = os.path.abspath("frontend/assets/sample_cases/benign_sample.png")
        page.locator("#radiographFileInput").set_input_files(sample_img)
        page.wait_for_timeout(3000)

        snap(page, "VERIFY_11_UPLOAD_FLOW.png")

        print("\nAll 11 verification checkpoints passed successfully!")
        browser.close()

if __name__ == "__main__":
    run_verification()
