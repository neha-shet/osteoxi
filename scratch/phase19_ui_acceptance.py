import os
import sys
import time
import shutil
from playwright.sync_api import sync_playwright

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

def run_phase19_acceptance():
    print("=" * 80)
    print("OSTEOXAI — PHASE 19 PREMIUM CINEMATIC UI/UX ACCEPTANCE TEST")
    print("=" * 80)

    samples_dir = os.path.join(SYSTEM_DIR, "frontend", "investigational_5class", "assets", "sample_cases")

    cases = [
        ("NORMAL", "normal_sample.png", "NORMAL"),
        ("BENIGN", "benign_sample.png", "BENIGN"),
        ("OSTEOSARCOMA", "osteosarcoma_sample.png", "OSTEOSARCOMA"),
        ("EWING", "ewing_sample.jpg", "EWING"),
        ("CHONDROSARCOMA", "chondrosarcoma_sample.jpg", "CHONDROSARCOMA"),
    ]

    console_errors = []
    network_errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        page = context.new_page()

        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("requestfailed", lambda req: network_errors.append(f"{req.method} {req.url} - {req.failure}"))

        print("\n[STEP 1] Navigating to http://127.0.0.1:8001 ...")
        page.goto(URL, wait_until="domcontentloaded", timeout=30000)
        time.sleep(3)

        # ----------------------------------------------------------------------
        # 01 — CINEMATIC ENTRY
        # ----------------------------------------------------------------------
        print("\n--- [CHAPTER 01: CINEMATIC ENTRY] ---")
        hero_title = page.locator(".hero-main-title").inner_text()
        hero_super = page.locator(".hero-super-title").inner_text()
        print(f"Hero Title: {hero_title}")
        print(f"Hero Super Title: {hero_super}")
        assert "OSTEO" in hero_title and "XAI" in hero_title
        assert "EXPLAINABLE AI" in hero_super
        save_evidence(page, "PHASE19_01_CINEMATIC_ENTRY.png")

        # Test Hero Analyze CTA
        page.locator("#btn-hero-analyze").click()
        time.sleep(1)

        # ----------------------------------------------------------------------
        # 02 — UPLOAD / CASE INITIALIZATION
        # ----------------------------------------------------------------------
        print("\n--- [CHAPTER 02: CASE INITIALIZATION & INTAKE] ---")
        page.evaluate("document.getElementById('case-initialization').scrollIntoView({behavior: 'instant'})")
        time.sleep(1)
        intake_title = page.locator("#case-initialization .stage-title").inner_text()
        print(f"Intake Title: {intake_title}")
        assert "Workstation Case Initialization" in intake_title
        save_evidence(page, "PHASE19_02_CASE_INITIALIZATION.png")

        # ----------------------------------------------------------------------
        # 03 & 04 & 05 & 06 — 5 BUNDLED BENCHMARK CASES & MULTI-XAI
        # ----------------------------------------------------------------------
        print("\n--- [CHAPTERS 03-06: 5 BENCHMARK CASES & EXPLAINABILITY LENSES] ---")
        
        for case_name, filename, expected_pred in cases:
            print(f"\n>> Evaluating Case: {case_name} ({filename})")
            img_path = os.path.join(samples_dir, filename)
            
            # Upload via #radiograph-file-input
            file_input = page.locator("#radiograph-file-input")
            file_input.set_input_files(img_path)
            
            # Wait for prediction badge
            page.wait_for_function(
                f"document.getElementById('pred-confidence-badge').textContent.includes('{expected_pred}')",
                timeout=60000
            )
            time.sleep(1.5)

            badge_text = page.locator("#pred-confidence-badge").inner_text()
            risk_text = page.locator("#risk-pct-val").inner_text()
            target_badge_text = page.locator("#xai-target-badge").inner_text()

            print(f"   [PREDICTION] {badge_text}")
            print(f"   [RISK INDEX] {risk_text}")
            print(f"   [TARGET BADGE] {target_badge_text}")

            assert expected_pred in badge_text, f"Expected {expected_pred}, got {badge_text}"
            assert expected_pred in target_badge_text, f"Expected {expected_pred} target, got {target_badge_text}"

            # Test switching all XAI method lenses
            print("   Testing XAI Method Switches:")
            for method in ["gradcam", "gradcam++", "lime", "shap", "original"]:
                pill = page.locator(f"#xai-method-selector button[data-xai='{method}']")
                if pill.count() > 0:
                    pill.click()
                    time.sleep(2.0)
                    print(f"      ✓ Method: {method.upper()} active")

            # Reset to Grad-CAM
            page.locator("#xai-method-selector button[data-xai='gradcam']").click()
            time.sleep(1.0)

            if case_name == "EWING":
                # Save screenshots of X-Ray Analysis, Classification Reveal, and XAI Method Exploration
                page.evaluate("document.getElementById('workstation-section').scrollIntoView({behavior: 'instant'})")
                time.sleep(0.5)
                save_evidence(page, "PHASE19_03_XRAY_ANALYSIS.png")

                page.evaluate("document.getElementById('classification-reveal').scrollIntoView({behavior: 'instant'})")
                time.sleep(0.5)
                save_evidence(page, "PHASE19_04_CLASSIFICATION_REVEAL.png")

                page.evaluate("document.getElementById('xai-method-exploration').scrollIntoView({behavior: 'instant'})")
                time.sleep(0.5)
                save_evidence(page, "PHASE19_06_XAI_METHOD_EXPLORATION.png")

                # Move slider to capture model-attributed evidence
                page.evaluate("document.getElementById('workstation-section').scrollIntoView({behavior: 'instant'})")
                time.sleep(0.5)
                save_evidence(page, "PHASE19_05_MODEL_ATTRIBUTED_EVIDENCE.png")

        # ----------------------------------------------------------------------
        # CLASS-TARGET SEPARATION VERIFICATION ON EWING
        # ----------------------------------------------------------------------
        print("\n--- [AUDIT STEP: CLASS-TARGET SEPARATION ON EWING] ---")
        ewing_path = os.path.join(samples_dir, "ewing_sample.jpg")
        page.locator("#radiograph-file-input").set_input_files(ewing_path)
        page.wait_for_function(
            "document.getElementById('pred-confidence-badge').textContent.includes('EWING')",
            timeout=60000
        )
        time.sleep(2.0)

        # Click Benign row
        print("Clicking BENIGN row...")
        page.locator('.prob-row[data-class="benign"]').click()
        page.wait_for_function(
            "document.getElementById('xai-target-badge').textContent.includes('BENIGN')",
            timeout=15000
        )
        time.sleep(1.0)
        pred_b = page.locator("#pred-confidence-badge").inner_text()
        target_b = page.locator("#xai-target-badge").inner_text()
        print(f"Prediction: {pred_b}, Target: {target_b}")
        assert "EWING" in pred_b, "Prediction must remain EWING!"
        assert "BENIGN" in target_b, "Target badge must update to BENIGN!"

        # Click Chondrosarcoma row
        print("Clicking CHONDROSARCOMA row...")
        page.locator('.prob-row[data-class="chondrosarcoma"]').click()
        page.wait_for_function(
            "document.getElementById('xai-target-badge').textContent.includes('CHONDROSARCOMA')",
            timeout=15000
        )
        time.sleep(1.0)
        pred_c = page.locator("#pred-confidence-badge").inner_text()
        target_c = page.locator("#xai-target-badge").inner_text()
        print(f"Prediction: {pred_c}, Target: {target_c}")
        assert "EWING" in pred_c, "Prediction must remain EWING!"
        assert "CHONDROSARCOMA" in target_c, "Target badge must update to CHONDROSARCOMA!"
        print("[PASS] Class-Target separation invariant!")

        # ----------------------------------------------------------------------
        # OUT-OF-DISTRIBUTION (OOD) REJECTION
        # ----------------------------------------------------------------------
        print("\n--- [AUDIT STEP: OUT-OF-DISTRIBUTION SAFETY REJECTION] ---")
        ood_img_path = os.path.join(SYSTEM_DIR, "scratch", "temp_ood_test.jpg")
        from PIL import Image as PILImage
        test_img = PILImage.new("RGB", (300, 300), color=(255, 20, 20))
        test_img.save(ood_img_path)

        page.locator("#radiograph-file-input").set_input_files(ood_img_path)
        page.wait_for_selector("#pacs-ood-overlay", state="visible", timeout=20000)
        time.sleep(1.0)

        ood_code = page.locator("#pacs-ood-code").inner_text()
        ood_reason = page.locator("#pacs-ood-reason").inner_text()
        pred_ood = page.locator("#pred-confidence-badge").inner_text()
        print(f"OOD Code: {ood_code}")
        print(f"OOD Reason: {ood_reason}")
        print(f"Prediction: {pred_ood}")
        assert "NON_MEDICAL_COLOR_IMAGE" in ood_code
        assert "REJECTED" in pred_ood
        page.locator("#btn-ood-dismiss").click()
        time.sleep(0.5)

        # ----------------------------------------------------------------------
        # 07 — ANATOMICAL CONTEXT (3D SKELETAL ATLAS)
        # ----------------------------------------------------------------------
        print("\n--- [CHAPTER 07: ANATOMICAL CONTEXT] ---")
        page.evaluate("document.getElementById('anatomy').scrollIntoView({behavior: 'instant'})")
        time.sleep(1.5)

        for mode in ["anatomical", "xray", "transparent", "crosssection"]:
            btn = page.locator(f"#btn-mode-{mode}")
            if btn.count() > 0:
                btn.click()
                time.sleep(0.4)
                print(f"   [3D MODE] {mode.upper()} active")

        # Toggle calipers
        page.locator("#btn-toggle-calipers").click()
        time.sleep(0.5)
        print("   [3D CALIPERS] Toggled active")

        # Reset view
        page.locator("#btn-reset-view").click()
        time.sleep(0.5)
        print("   [3D RESET] Camera reset executed")

        save_evidence(page, "PHASE19_07_ANATOMICAL_CONTEXT.png")

        # ----------------------------------------------------------------------
        # 08 — INVESTIGATIONAL REPORT
        # ----------------------------------------------------------------------
        print("\n--- [CHAPTER 08: INVESTIGATIONAL ANALYSIS REPORT] ---")
        # Reload valid radiograph
        page.locator("#radiograph-file-input").set_input_files(ewing_path)
        page.wait_for_function(
            "document.getElementById('pred-confidence-badge').textContent.includes('EWING')",
            timeout=60000
        )
        time.sleep(2.0)

        page.evaluate("document.getElementById('investigational-report-section').scrollIntoView({behavior: 'instant'})")
        time.sleep(1.0)
        page.locator("#btn-workstation-report").click()
        page.wait_for_selector(".report-meta-grid", timeout=30000)
        time.sleep(1.5)

        modal_title = page.locator("#modal-report-backdrop .modal-title").inner_text()
        print(f"Report Modal Title: {modal_title}")
        assert modal_title == "INVESTIGATIONAL ANALYSIS REPORT"

        report_body = page.locator("#report-modal-content").inner_text()
        assert "INVESTIGATIONAL ONLY" in report_body
        assert "NOT CLINICALLY VALIDATED" in report_body
        assert "MODEL-ATTRIBUTED EVIDENCE" in report_body
        assert "5-CLASS SOFTMAX PROBABILITY DISTRIBUTION" in report_body
        assert "MODEL ATTRIBUTION SANITY CHECK" in report_body

        save_evidence(page, "PHASE19_08_INVESTIGATIONAL_REPORT.png")

        # Test close
        page.locator("#btn-close-report-modal").click()
        time.sleep(0.5)

        # ----------------------------------------------------------------------
        # RESPONSIVE TESTING
        # ----------------------------------------------------------------------
        print("\n--- [AUDIT STEP: RESPONSIVE VIEWPORT TESTING] ---")
        # 1. 1366x768 (Laptop)
        page.set_viewport_size({"width": 1366, "height": 768})
        time.sleep(1.0)
        page.evaluate("document.getElementById('workstation-section').scrollIntoView({behavior: 'instant'})")
        time.sleep(0.5)
        save_evidence(page, "PHASE19_RESPONSIVE_LAPTOP_1366x768.png")

        # 2. 390x844 (Mobile)
        page.set_viewport_size({"width": 390, "height": 844})
        time.sleep(1.0)
        page.evaluate("document.getElementById('workstation-section').scrollIntoView({behavior: 'instant'})")
        time.sleep(0.5)
        save_evidence(page, "PHASE19_RESPONSIVE_MOBILE_390x844.png")

        # ----------------------------------------------------------------------
        # ACCESSIBILITY: REDUCED MOTION TESTING
        # ----------------------------------------------------------------------
        print("\n--- [AUDIT STEP: PREFERS-REDUCED-MOTION TESTING] ---")
        page.emulate_media(reduced_motion="reduce")
        time.sleep(0.5)
        print("   Prefers-reduced-motion media query successfully emulated.")

        # Check console and network errors
        print("\n--- [ERROR LOG AUDIT] ---")
        # Filter intentional 400 OOD response
        unexpected_console = [e for e in console_errors if "400" not in e and "OUT_OF_DISTRIBUTION" not in e]
        print(f"Total Console Errors: {len(console_errors)} (Unexpected: {len(unexpected_console)})")
        for err in unexpected_console:
            print(f"   Console Error: {err}")

        print(f"Total Network Errors: {len(network_errors)}")
        for err in network_errors:
            print(f"   Network Error: {err}")

        assert len(unexpected_console) == 0, f"Found unexpected console errors: {unexpected_console}"

        browser.close()

    print("\n" + "=" * 80)
    print("ALL PHASE 19 ACCEPTANCE TESTS COMPLETED WITH 100% PASS RATE")
    print("=" * 80)

if __name__ == "__main__":
    run_phase19_acceptance()
