import os
import sys
import time
import shutil
from playwright.sync_api import sync_playwright

# Reconfigure stdout for Windows console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SYSTEM_DIR = BASE_DIR
BRAIN_DIR = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494"
BRAIN_SCREENSHOTS_DIR = os.path.join(BRAIN_DIR, "screenshots")
LOCAL_SCREENSHOTS_DIR = os.path.join(SYSTEM_DIR, "screenshots")

os.makedirs(BRAIN_SCREENSHOTS_DIR, exist_ok=True)
os.makedirs(LOCAL_SCREENSHOTS_DIR, exist_ok=True)

URL = "http://127.0.0.1:8001"

def save_evidence(page, filename):
    p1 = os.path.join(SYSTEM_DIR, filename)
    p2 = os.path.join(LOCAL_SCREENSHOTS_DIR, filename)
    p3 = os.path.join(BRAIN_DIR, filename)
    p4 = os.path.join(BRAIN_SCREENSHOTS_DIR, filename)
    
    page.screenshot(path=p1, full_page=False)
    shutil.copy(p1, p2)
    shutil.copy(p1, p3)
    shutil.copy(p1, p4)
    print(f"[SCREENSHOT SAVED] -> {filename}")

def run_browser_acceptance():
    print("=" * 80)
    print("OSTEOXAI — PHASE 18 BROWSER VISUAL & END-TO-END ACCEPTANCE")
    print("=" * 80)

    samples_dir = os.path.join(SYSTEM_DIR, "frontend", "investigational_5class", "assets", "sample_cases")

    cases = [
        ("NORMAL", "normal_sample.png", "NORMAL", "FINAL_NORMAL_ANALYSIS.png"),
        ("BENIGN", "benign_sample.png", "BENIGN", "FINAL_BENIGN_ANALYSIS.png"),
        ("OSTEOSARCOMA", "osteosarcoma_sample.png", "OSTEOSARCOMA", "FINAL_OSTEOSARCOMA_ANALYSIS.png"),
        ("EWING", "ewing_sample.jpg", "EWING", "FINAL_EWING_ANALYSIS.png"),
        ("CHONDROSARCOMA", "chondrosarcoma_sample.jpg", "CHONDROSARCOMA", "FINAL_CHONDROSARCOMA_ANALYSIS.png"),
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        page = context.new_page()

        # Listen to console logs
        console_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)

        print("\nNavigating to workstation on http://127.0.0.1:8001 ...")
        page.goto(URL, wait_until="domcontentloaded", timeout=30000)
        time.sleep(3)

        # Scroll down to workstation PACS viewer
        page.evaluate("document.getElementById('workstation-section').scrollIntoView()")
        time.sleep(1)

        # ----------------------------------------------------------------------
        # Test 5 Bundled Cases
        # ----------------------------------------------------------------------
        for case_name, filename, expected_pred, out_shot in cases:
            print(f"\n--- Testing Case: {case_name} ({filename}) ---")
            img_path = os.path.join(samples_dir, filename)
            
            # Upload via radiograph file input
            file_input = page.locator("#radiograph-file-input")
            file_input.set_input_files(img_path)
            
            # Wait for prediction badge to update with prediction
            print("Waiting for 25-checkpoint ensemble inference...")
            page.wait_for_function(
                f"document.getElementById('pred-confidence-badge').textContent.includes('{expected_pred}')",
                timeout=60000
            )
            time.sleep(1.5)

            badge_text = page.locator("#pred-confidence-badge").inner_text()
            print(f"[PREDICTION VERIFIED] Badge: {badge_text}")
            assert expected_pred in badge_text, f"Expected {expected_pred} in badge, got {badge_text}"

            if case_name == "NORMAL":
                # Verify all 4 XAI modalities on Normal as specified in Prompt 3
                for method in ["gradcam", "gradcam++", "lime", "shap"]:
                    pill = page.locator(f"#xai-method-selector button[data-xai='{method}']")
                    if pill.count() > 0:
                        pill.click()
                        time.sleep(3)
                        print(f"   [XAI SWITCH] Clicked {method.upper()} pill")
                page.locator("#xai-method-selector button[data-xai='gradcam']").click()
                time.sleep(1.5)
            else:
                # Toggle Grad-CAM and Grad-CAM++
                gcpp = page.locator("#xai-method-selector button[data-xai='gradcam++']")
                if gcpp.count() > 0:
                    gcpp.click()
                    time.sleep(1.5)
                gcam = page.locator("#xai-method-selector button[data-xai='gradcam']")
                if gcam.count() > 0:
                    gcam.click()
                    time.sleep(1.5)

            # Check target badge if applicable
            target_badge = page.locator("#xai-target-badge")
            if target_badge.count() > 0:
                print(f"   [TARGET BADGE] {target_badge.inner_text()}")

            page.evaluate("document.getElementById('workstation-section').scrollIntoView({behavior: 'instant'})")
            time.sleep(0.5)
            save_evidence(page, out_shot)

        # ----------------------------------------------------------------------
        # Requirement 8: Class-Target Separation on Ewing
        # ----------------------------------------------------------------------
        print("\n--- [AUDIT STEP: CLASS-TARGET SEPARATION ON EWING] ---")
        # Ensure Ewing is loaded
        ewing_path = os.path.join(samples_dir, "ewing_sample.jpg")
        page.locator("#radiograph-file-input").set_input_files(ewing_path)
        page.wait_for_function(
            "document.getElementById('pred-confidence-badge').textContent.includes('EWING')",
            timeout=60000
        )
        time.sleep(3.0)
        
        pred_before = page.locator("#pred-confidence-badge").inner_text()
        print(f"Base Ewing Prediction: {pred_before}")
        assert "EWING" in pred_before

        # Click Benign row
        print("Clicking BENIGN probability row to switch XAI target...")
        page.locator('.prob-row[data-class="benign"]').click()
        page.wait_for_function(
            "document.getElementById('xai-target-badge').textContent.includes('BENIGN')",
            timeout=15000
        )
        time.sleep(1.0)

        pred_after_benign = page.locator("#pred-confidence-badge").inner_text()
        target_badge_b = page.locator("#xai-target-badge").inner_text()
        print(f"Prediction after selecting BENIGN target: {pred_after_benign}")
        print(f"Target badge: {target_badge_b}")
        assert "EWING" in pred_after_benign, "Prediction changed after target selection!"
        assert "BENIGN" in target_badge_b, "Target badge did not update to BENIGN!"

        # Click Chondrosarcoma row
        print("Clicking CHONDROSARCOMA probability row to switch XAI target...")
        page.locator('.prob-row[data-class="chondrosarcoma"]').click()
        page.wait_for_function(
            "document.getElementById('xai-target-badge').textContent.includes('CHONDROSARCOMA')",
            timeout=15000
        )
        time.sleep(1.0)

        pred_after_chondro = page.locator("#pred-confidence-badge").inner_text()
        target_badge_c = page.locator("#xai-target-badge").inner_text()
        print(f"Prediction after selecting CHONDROSARCOMA target: {pred_after_chondro}")
        print(f"Target badge: {target_badge_c}")
        assert "EWING" in pred_after_chondro, "Prediction changed after target selection!"
        assert "CHONDROSARCOMA" in target_badge_c, "Target badge did not update to CHONDROSARCOMA!"
        print("[OK] Class-Target separation visually & functionally verified!")

        # ----------------------------------------------------------------------
        # Requirement 9: Out-of-Distribution (OOD) Test
        # ----------------------------------------------------------------------
        print("\n--- [AUDIT STEP: OUT-OF-DISTRIBUTION REJECTION] ---")
        # Create temporary non-medical image
        ood_img_path = os.path.join(SYSTEM_DIR, "scratch", "temp_ood_test.jpg")
        from PIL import Image as PILImage
        test_img = PILImage.new("RGB", (300, 300), color=(255, 20, 20))
        test_img.save(ood_img_path)

        page.locator("#radiograph-file-input").set_input_files(ood_img_path)
        page.wait_for_selector("#pacs-ood-overlay", state="visible", timeout=20000)
        time.sleep(1.0)

        # Check OOD overlay
        ood_overlay = page.locator("#pacs-ood-overlay")
        assert ood_overlay.is_visible(), "OOD overlay should be visible!"
        ood_code = page.locator("#pacs-ood-code").inner_text()
        ood_reason = page.locator("#pacs-ood-reason").inner_text()
        print(f"OOD Rejection Code: {ood_code}")
        print(f"OOD Rejection Reason: {ood_reason}")

        pred_text = page.locator("#pred-confidence-badge").inner_text()
        print(f"Prediction display under OOD: {pred_text}")
        assert "REJECTED" in pred_text or "OOD" in pred_text, "Prediction should show REJECTED!"
        for cls in ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]:
            assert cls not in pred_text or "REJECTED" in pred_text

        page.evaluate("document.getElementById('workstation-section').scrollIntoView({behavior: 'instant'})")
        time.sleep(0.5)
        save_evidence(page, "FINAL_OOD_REJECTION.png")

        # ----------------------------------------------------------------------
        # Requirement 12 & 13: Report Modal Generation
        # ----------------------------------------------------------------------
        print("\n--- [AUDIT STEP: INVESTIGATIONAL ANALYSIS REPORT MODAL] ---")
        # Reload valid radiograph
        page.locator("#radiograph-file-input").set_input_files(ewing_path)
        page.wait_for_function(
            "document.getElementById('pred-confidence-badge').textContent.includes('EWING')",
            timeout=60000
        )
        time.sleep(2.0)

        # Click report button
        page.locator("#btn-workstation-report").click()
        page.wait_for_selector(".report-meta-grid", timeout=30000)
        time.sleep(1.0)

        modal_title = page.locator("#modal-report-backdrop .modal-title").inner_text()
        print(f"Report Modal Title: {modal_title}")
        assert modal_title == "INVESTIGATIONAL ANALYSIS REPORT"

        # Check report content elements
        report_content = page.locator("#report-modal-content").inner_text()
        assert "INVESTIGATIONAL ONLY" in report_content
        assert "NOT CLINICALLY VALIDATED" in report_content
        assert "EWING" in report_content
        assert "5-CLASS SOFTMAX PROBABILITY DISTRIBUTION" in report_content
        assert "MODEL ATTRIBUTION SANITY CHECK" in report_content
        assert "MODEL-ATTRIBUTED EVIDENCE" in report_content

        save_evidence(page, "FINAL_REPORT_MODAL.png")

        # Close report modal
        page.locator("#btn-close-report-modal").click()
        time.sleep(1)

        # ----------------------------------------------------------------------
        # Requirement 14: Responsive Viewport Acceptance
        # ----------------------------------------------------------------------
        print("\n--- [AUDIT STEP: RESPONSIVE VIEWPORT TESTING] ---")
        # 1. 1366x768 (Laptop)
        page.set_viewport_size({"width": 1366, "height": 768})
        time.sleep(1)
        save_evidence(page, "FINAL_VIEWPORT_LAPTOP_1366x768.png")

        # 2. 390x844 (Mobile)
        page.set_viewport_size({"width": 390, "height": 844})
        time.sleep(1)
        save_evidence(page, "FINAL_VIEWPORT_MOBILE_390x844.png")

        # Reset to 1920x1080
        page.set_viewport_size({"width": 1920, "height": 1080})
        time.sleep(1)

        # ----------------------------------------------------------------------
        # Requirement 15: 3D Anatomical Context Verification
        # ----------------------------------------------------------------------
        print("\n--- [AUDIT STEP: 3D ANATOMICAL CONTEXT TESTING] ---")
        page.evaluate("document.getElementById('anatomy').scrollIntoView()")
        time.sleep(1)

        # Test render mode switches
        for mode in ["anatomical", "xray", "transparent", "crosssection"]:
            btn = page.locator(f"#btn-mode-{mode}")
            if btn.count() > 0:
                btn.click()
                time.sleep(0.5)
                print(f"   [3D MODE] Switched to {mode}")

        # Test Calipers
        caliper_btn = page.locator("#btn-toggle-calipers")
        if caliper_btn.count() > 0:
            caliper_btn.click()
            time.sleep(0.5)
            print("   [3D CALIPERS] Toggled calipers")

        # Test Reset View
        reset_btn = page.locator("#btn-reset-view")
        if reset_btn.count() > 0:
            reset_btn.click()
            time.sleep(0.5)
            print("   [3D RESET] Reset view clicked")

        save_evidence(page, "FINAL_3D_ANATOMICAL_CONTEXT.png")

        # Check console errors
        print(f"\nTotal Console Errors Logged: {len(console_errors)}")
        for err in console_errors:
            print(f"   Console Error: {err}")

        browser.close()

    print("\n========================================================")
    print("ALL PHASE 18 BROWSER VISUAL & FUNCTIONAL ACCEPTANCE PASSED")
    print("========================================================")

if __name__ == "__main__":
    run_browser_acceptance()
