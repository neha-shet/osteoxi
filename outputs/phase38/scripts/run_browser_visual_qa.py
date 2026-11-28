"""
OsteoXAI Phase 38: Browser-Level Visual QA & PACS Interaction Tester
Uses Playwright with Microsoft Edge to conduct exhaustive browser visual verification
across Desktop (1920x1080), Laptop (1366x768), and Tablet (768x1024) viewports.
"""

import os
import sys
import time
import json
import threading
import uvicorn
from playwright.sync_api import sync_playwright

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
AUDIT_DIR = os.path.join(PROJECT_ROOT, "outputs", "phase38", "audit")
os.makedirs(AUDIT_DIR, exist_ok=True)


class BrowserVisualQATester:
    def __init__(self):
        self.server = None
        self.server_thread = None
        self.console_logs = []
        self.page_errors = []
        self.qa_results = []

    def start_server(self):
        print(f"Starting in-process Uvicorn server on {HOST}:{PORT}...")
        config = uvicorn.Config(app=app, host=HOST, port=PORT, log_level="error", access_log=False)
        self.server = uvicorn.Server(config)
        self.server_thread = threading.Thread(target=self.server.run, daemon=True)
        self.server_thread.start()

        # Wait for readiness
        import requests
        max_wait = 15
        start_t = time.time()
        while time.time() - start_t < max_wait:
            try:
                r = requests.get(f"{BASE_URL}/investigational/5class/health", timeout=1)
                if r.status_code == 200:
                    break
            except Exception:
                time.sleep(0.4)
        print("Uvicorn server ready.")

    def stop_server(self):
        if self.server:
            self.server.should_exit = True
            if self.server_thread:
                self.server_thread.join(timeout=3)
            print("Uvicorn server stopped.")

    def record_check(self, name: str, passed: bool, details: str):
        status_str = "PASS" if passed else "FAIL"
        print(f"[{status_str}] {name} - {details}")
        self.qa_results.append({
            "check": name,
            "passed": passed,
            "status": status_str,
            "details": details
        })

    def run_qa(self) -> bool:
        print("=" * 75)
        print("OSTEOXAI PHASE 38: PLAYWRIGHT BROWSER VISUAL QA")
        print("=" * 75 + "\n")

        with sync_playwright() as p:
            browser = p.chromium.launch(channel="msedge", headless=True)
            
            # -------------------------------------------------------------
            # 1. Desktop Viewport (1920x1080)
            # -------------------------------------------------------------
            print("--- 1. Testing Desktop Viewport (1920x1080) ---")
            context_desktop = browser.new_context(viewport={"width": 1920, "height": 1080})
            page = context_desktop.new_page()

            page.on("console", lambda msg: self.console_logs.append(f"[{msg.type}] {msg.text}"))
            page.on("pageerror", lambda exc: self.page_errors.append(str(exc)))

            page.goto(BASE_URL, wait_until="networkidle")
            time.sleep(1)

            # Check header and regulatory strip
            title = page.title()
            p_title = "OsteoXAI" in title and "PACS" in title
            self.record_check("Desktop: Page Title", p_title, f"Title: '{title}'")

            reg_text = page.locator(".reg-text").text_content()
            p_reg = "NOT FOR CLINICAL DIAGNOSTIC USE" in reg_text
            self.record_check("Desktop: Regulatory Strip", p_reg, "Mandatory regulatory notice visible")

            # Check API status display
            api_ping = page.locator("#api-ping-display").text_content()
            p_ping = "ms" in api_ping and "OFFLINE" not in api_ping
            self.record_check("Desktop: API Ping Display", p_ping, f"API ping indicator: {api_ping}")

            # Capture initial desktop screenshot
            shot_desktop = os.path.join(AUDIT_DIR, "screenshot_desktop_1920x1080.png")
            page.screenshot(path=shot_desktop, full_page=False)
            self.record_check("Desktop: Screenshot Captured", True, f"Saved to {os.path.basename(shot_desktop)}")

            # -------------------------------------------------------------
            # 2. Testing Model Manifest Modal
            # -------------------------------------------------------------
            print("\n--- 2. Testing Model Manifest Modal ---")
            page.click("#btn-open-manifest")
            page.wait_for_selector("#manifest-modal:not(.hidden)", timeout=5000)
            modal_visible = page.locator("#manifest-modal").is_visible()
            self.record_check("Modal: Open Manifest", modal_visible, "Manifest dialog is visible")

            page.wait_for_selector("#manifest-table-body tr", timeout=5000)
            rows_count = page.locator("#manifest-table-body tr").count()
            self.record_check("Modal: 25 Checkpoints Rendered", rows_count == 25, f"Found {rows_count} checkpoint rows in manifest table")

            page.click("#btn-close-modal")
            time.sleep(0.5)
            modal_hidden = not page.locator("#manifest-modal").is_visible()
            self.record_check("Modal: Close Manifest", modal_hidden, "Manifest dialog dismissed")

            # -------------------------------------------------------------
            # 3. Interactive Workflow with Preset Case
            # -------------------------------------------------------------
            print("\n--- 3. Testing Preset Case Loading & Evaluation ---")
            # Click NORMAL preset
            page.click("button[data-preset='normal_sample.png']")
            page.wait_for_selector("#active-file-card:not(.hidden)", timeout=5000)
            page.wait_for_selector("#btn-run-evaluation:not([disabled])", timeout=5000)

            file_card_visible = page.locator("#active-file-card").is_visible()
            site_val = page.locator("#meta-site").input_value()
            self.record_check("Preset Load: NORMAL", file_card_visible and "Femur" in site_val, f"Active file card visible, site: {site_val}")

            # Click Run Evaluation
            page.click("#btn-run-evaluation")
            # Wait for evaluation to finish (look for probability value populated)
            page.wait_for_selector("#prob-val-0:not(:empty)", timeout=15000)
            time.sleep(1.5)

            # Check probabilities and classification
            pred_class = page.locator("#diag-class-name").text_content()
            diag_prob = page.locator("#diag-confidence-val").text_content()
            risk_val = page.locator("#risk-val-display").text_content()

            p_eval = pred_class in ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]
            self.record_check("Prediction: Primary Category", p_eval, f"Predicted: {pred_class} (Model Probability: {diag_prob})")

            # Probability sum check
            probs = []
            for i in range(5):
                val_txt = page.locator(f"#prob-val-{i}").text_content().replace("%", "")
                probs.append(float(val_txt))
            prob_sum = sum(probs)
            p_sum = abs(prob_sum - 100.0) < 0.2
            self.record_check("Prediction: Probability Sum ≈ 100%", p_sum, f"Sum: {prob_sum:.1f}%")

            # Secondary Risk check
            p_risk = "%" in risk_val and float(risk_val.replace("%", "")) >= 0.0
            self.record_check("Prediction: Secondary Risk Display", p_risk, f"Secondary Malignant Risk: {risk_val}")

            # -------------------------------------------------------------
            # 4. Attention Analysis & Mode Switching
            # -------------------------------------------------------------
            print("\n--- 4. Testing Attention Analysis & Mode Switching ---")
            # Check Mode A metrics
            metric_max = page.locator("#metric-cam-max").text_content()
            metric_zero = page.locator("#metric-cam-zero-var").text_content()
            p_cam_a = metric_max != "--" and "PASS" in metric_zero
            self.record_check("XAI: Mode A (Seed 42 Fold 0)", p_cam_a, f"Peak: {metric_max}, Gradient status: {metric_zero}")

            # Switch to Mode B (Ensemble)
            page.click("#mode-ensemble")
            time.sleep(2)
            val_r = page.locator("#val-inter-seed-r").text_content()
            val_iou = page.locator("#val-top20-iou").text_content()
            p_cam_b = val_r != "--" and val_iou != "--"
            self.record_check("XAI: Mode B (5-Seed Mean & Uncertainty)", p_cam_b, f"Inter-seed r: {val_r}, Top-20% IoU: {val_iou}")

            shot_mode_b = os.path.join(AUDIT_DIR, "screenshot_mode_b_active.png")
            page.screenshot(path=shot_mode_b)

            # -------------------------------------------------------------
            # 5. Interactive Target Class Selection
            # -------------------------------------------------------------
            print("\n--- 5. Testing Interactive Class Targeting ---")
            # Target class 2 (Osteosarcoma)
            page.click("#row-class-2")
            time.sleep(2)
            active_target = page.locator("#cam-active-target").text_content()
            p_target = "OSTEOSARCOMA" in active_target
            self.record_check("XAI: Interactive Class Targeting", p_target, f"Active target updated to: {active_target}")

            shot_target = os.path.join(AUDIT_DIR, "screenshot_target_osteo.png")
            page.screenshot(path=shot_target)

            # -------------------------------------------------------------
            # 6. PACS Viewport View Modes (Split & Dual)
            # -------------------------------------------------------------
            print("\n--- 6. Testing PACS Viewport View Modes ---")
            # Split / Wipe View
            page.click("#tab-split")
            time.sleep(0.5)
            split_visible = page.locator("#split-divider").is_visible()
            self.record_check("PACS: Split / Wipe View", split_visible, "Split wipe divider active")
            shot_split = os.path.join(AUDIT_DIR, "screenshot_split_wipe.png")
            page.screenshot(path=shot_split)

            # Dual Synced View
            page.click("#tab-side")
            time.sleep(0.5)
            orig_visible = page.locator("#frame-original").is_visible()
            attn_visible = page.locator("#frame-attention").is_visible()
            self.record_check("PACS: Dual Synced View", orig_visible and attn_visible, "Both original and attention canvases visible")
            shot_dual = os.path.join(AUDIT_DIR, "screenshot_dual_synced.png")
            page.screenshot(path=shot_dual)

            # Switch back to Overlay
            page.click("#tab-attention")

            # -------------------------------------------------------------
            # 7. PACS Toolbar Controls
            # -------------------------------------------------------------
            print("\n--- 7. Testing PACS Toolbar Controls ---")
            # Invert Grayscale
            page.click("#tool-invert")
            time.sleep(0.3)
            inv_active = "active" in (page.locator("#tool-invert").get_attribute("class") or "")
            self.record_check("PACS Toolbar: Invert Grayscale", inv_active, "Invert toggle toggled on")
            page.click("#tool-invert")  # toggle back

            # Zoom
            page.click("#tool-zoom-in")
            zoom_txt = page.locator("#hud-val-zoom").text_content()
            p_zoom = int(zoom_txt.replace("%", "")) > 100
            self.record_check("PACS Toolbar: Zoom In", p_zoom, f"Zoom updated to: {zoom_txt}")

            # Reset Fit
            page.click("#tool-fit")
            zoom_fit = page.locator("#hud-val-zoom").text_content()
            self.record_check("PACS Toolbar: Fit / 1:1 Reset", zoom_fit == "100%", f"Zoom reset to {zoom_fit}")

            # -------------------------------------------------------------
            # 8. Reset & File Upload Workflow
            # -------------------------------------------------------------
            print("\n--- 8. Testing Reset & User Radiograph Upload ---")
            page.click("#btn-clear-workspace")
            time.sleep(0.5)
            diag_cleared = page.locator("#diag-class-name").text_content() == "--"
            self.record_check("Workspace: Reset Clear", diag_cleared, "Workspace cleared successfully")

            # Upload real file
            upload_path = os.path.abspath("data/external/verified_rare_cases/ewing/EW_PMC12648448_Fig1.jpg")
            page.set_input_files("#radiograph-file-input", upload_path)
            time.sleep(1)

            uploaded_card_visible = page.locator("#active-file-card").is_visible()
            uploaded_name = page.locator("#active-file-name").text_content()
            self.record_check("Upload: User Radiograph", uploaded_card_visible, f"Uploaded: {uploaded_name}")

            # Run evaluation on uploaded case
            page.click("#btn-run-evaluation")
            page.wait_for_selector("#prob-val-3:not(:empty)", timeout=15000)
            time.sleep(1.5)

            up_pred = page.locator("#diag-class-name").text_content()
            up_prob = page.locator("#diag-confidence-val").text_content()
            self.record_check("Upload: Inference on User Image", up_pred in ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"], f"Classified as {up_pred} ({up_prob})")

            shot_upload = os.path.join(AUDIT_DIR, "screenshot_user_upload_eval.png")
            page.screenshot(path=shot_upload)

            context_desktop.close()

            # -------------------------------------------------------------
            # 9. Laptop Viewport (1366x768)
            # -------------------------------------------------------------
            print("\n--- 9. Testing Laptop Viewport (1366x768) ---")
            context_laptop = browser.new_context(viewport={"width": 1366, "height": 768})
            page_laptop = context_laptop.new_page()
            page_laptop.goto(BASE_URL, wait_until="networkidle")
            time.sleep(1)

            # Check for horizontal overflow
            scroll_width = page_laptop.evaluate("() => document.documentElement.scrollWidth")
            client_width = page_laptop.evaluate("() => document.documentElement.clientWidth")
            p_overflow_laptop = (scroll_width <= client_width + 5)
            self.record_check("Laptop: No Horizontal Overflow", p_overflow_laptop, f"scrollWidth={scroll_width} vs clientWidth={client_width}")

            shot_laptop = os.path.join(AUDIT_DIR, "screenshot_laptop_1366x768.png")
            page_laptop.screenshot(path=shot_laptop)
            self.record_check("Laptop: Screenshot Captured", True, f"Saved to {os.path.basename(shot_laptop)}")
            context_laptop.close()

            # -------------------------------------------------------------
            # 10. Tablet Viewport (768x1024)
            # -------------------------------------------------------------
            print("\n--- 10. Testing Tablet Viewport (768x1024) ---")
            context_tablet = browser.new_context(viewport={"width": 768, "height": 1024})
            page_tablet = context_tablet.new_page()
            page_tablet.goto(BASE_URL, wait_until="networkidle")
            time.sleep(1)

            scroll_width_t = page_tablet.evaluate("() => document.documentElement.scrollWidth")
            client_width_t = page_tablet.evaluate("() => document.documentElement.clientWidth")
            p_overflow_tablet = (scroll_width_t <= client_width_t + 5)
            self.record_check("Tablet: No Horizontal Overflow", p_overflow_tablet, f"scrollWidth={scroll_width_t} vs clientWidth={client_width_t}")

            shot_tablet = os.path.join(AUDIT_DIR, "screenshot_tablet_768x1024.png")
            page_tablet.screenshot(path=shot_tablet)
            self.record_check("Tablet: Screenshot Captured", True, f"Saved to {os.path.basename(shot_tablet)}")
            context_tablet.close()

            browser.close()

        # Check console logs and page errors
        print("\n--- 11. Console & Exception Audit ---")
        p_no_errors = len(self.page_errors) == 0
        self.record_check("Console: Zero Page Exceptions", p_no_errors, f"Exceptions found: {len(self.page_errors)}")
        if self.page_errors:
            print("Errors:", self.page_errors)

        all_passed = all(item["passed"] for item in self.qa_results)
        passed_count = sum(1 for item in self.qa_results if item["passed"])
        total_count = len(self.qa_results)

        print("\n" + "=" * 75)
        print(f"BROWSER QA SUMMARY: {passed_count}/{total_count} PASSED")
        print(f"OVERALL STATUS: {'PASS' if all_passed else 'FAIL'}")
        print("=" * 75)

        # Save audit log
        out_json = os.path.join(AUDIT_DIR, "browser_qa_results.json")
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump({
                "phase": 38,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "total_checks": total_count,
                "passed_checks": passed_count,
                "overall_status": "PASS" if all_passed else "FAIL",
                "console_logs_count": len(self.console_logs),
                "page_errors_count": len(self.page_errors),
                "checks": self.qa_results
            }, f, indent=2)
        print(f"QA audit results saved to: {out_json}")
        return all_passed


def main():
    tester = BrowserVisualQATester()
    try:
        tester.start_server()
        success = tester.run_qa()
    finally:
        tester.stop_server()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
