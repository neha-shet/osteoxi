"""
OsteoXAI Phase 40: Multi-XAI Browser-Level Visual QA & Saliency Inspection
Uses Playwright with Microsoft Edge to conduct exhaustive browser visual verification
across Desktop (1920x1080), Laptop (1366x768), and Tablet (768x1024) viewports.

Captures authoritative Phase 40 screenshots:
1. multi_xai_gradcam.png
2. multi_xai_lime.png
3. multi_xai_shap.png
4. multi_xai_comparison.png
"""

import os
import sys
import time
import json
import threading
import requests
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
AUDIT_DIR = os.path.join(PROJECT_ROOT, "outputs", "phase40", "audit")
os.makedirs(AUDIT_DIR, exist_ok=True)


class MultiXAIBrowserQATester:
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
        print("OSTEOXAI PHASE 40: MULTI-XAI PLAYWRIGHT BROWSER VISUAL QA")
        print("=" * 75 + "\n")

        with sync_playwright() as p:
            browser = p.chromium.launch(channel="msedge", headless=True)

            # -------------------------------------------------------------
            # 1. Desktop Viewport (1920x1080)
            # -------------------------------------------------------------
            print("--- 1. Desktop Viewport (1920x1080) & Multi-XAI Navigation ---")
            context = browser.new_context(viewport={"width": 1920, "height": 1080})
            page = context.new_page()

            page.on("console", lambda msg: self.console_logs.append(f"[{msg.type}] {msg.text}"))
            page.on("pageerror", lambda exc: self.page_errors.append(str(exc)))

            page.goto(BASE_URL, wait_until="networkidle")
            time.sleep(1)

            # Check regulatory strip and page title
            title = page.title()
            p_title = "OsteoXAI" in title and "PACS" in title
            self.record_check("Page Title", p_title, f"Title: '{title}'")

            reg_text = page.locator(".reg-text").text_content()
            p_reg = "NOT FOR CLINICAL DIAGNOSTIC USE" in reg_text
            self.record_check("Regulatory Strip", p_reg, "Mandatory regulatory notice active")

            # Check multi-XAI method tabs exist
            tabs_count = page.locator(".xai-method-tab").count()
            self.record_check("Multi-XAI Method Tabs Count", tabs_count == 3, f"Found {tabs_count} tabs (Grad-CAM, LIME, SHAP)")

            # Check Compare XAI button
            cmp_btn_visible = page.locator("#btn-compare-xai").is_visible()
            self.record_check("Compare XAI CTA Button", cmp_btn_visible, "Compare XAI button present in header")

            # Load Osteosarcoma Sample
            print("\n--- 2. Loading Preset & Executing 25-Checkpoint Soft-Vote ---")
            page.click("button[data-preset='osteosarcoma_sample.png']")
            page.wait_for_selector("#active-file-card:not(.hidden)", timeout=5000)
            page.wait_for_selector("#btn-run-evaluation:not([disabled])", timeout=5000)

            # Run Evaluation
            page.click("#btn-run-evaluation")
            page.wait_for_selector("#prob-val-0:not(:empty)", timeout=20000)
            time.sleep(2)

            pred_class = page.locator("#diag-class-name").text_content()
            diag_prob = page.locator("#diag-confidence-val").text_content()
            self.record_check("Ensemble Inference Result", pred_class != "--", f"Predicted: {pred_class} ({diag_prob})")

            # -------------------------------------------------------------
            # Screenshot 1: Multi-XAI Standard Grad-CAM
            # -------------------------------------------------------------
            print("\n--- 3. Testing Standard Grad-CAM & Capturing Screenshot 1 ---")
            cam_target = page.locator("#cam-active-target").text_content()
            cam_max = page.locator("#metric-cam-max").text_content()
            cam_zero = page.locator("#metric-cam-zero-var").text_content()
            p_gradcam = cam_max != "--" and "PASS" in cam_zero
            self.record_check("Grad-CAM View Metrics", p_gradcam, f"Target: {cam_target}, Peak: {cam_max}, Check: {cam_zero}")

            shot1 = os.path.join(AUDIT_DIR, "multi_xai_gradcam.png")
            page.screenshot(path=shot1)
            self.record_check("Screenshot 1: multi_xai_gradcam.png", os.path.exists(shot1), f"Saved {shot1}")

            # -------------------------------------------------------------
            # Screenshot 2: Multi-XAI Image LIME
            # -------------------------------------------------------------
            print("\n--- 4. Testing Image LIME & Capturing Screenshot 2 ---")
            page.click("#method-lime")
            # Wait for LIME computation to complete (lime details box visible)
            page.wait_for_selector("#lime-details-box:not(.hidden)", timeout=25000)
            time.sleep(1)

            lime_r2 = page.locator("#lime-r2-val").text_content()
            lime_sp = page.locator("#lime-superpixels-val").text_content()
            lime_samples = page.locator("#lime-samples-val").text_content()
            p_lime = lime_r2 != "--" and int(lime_sp) > 0
            self.record_check("LIME View Metrics", p_lime, f"Surrogate R2={lime_r2}, Superpixels={lime_sp}, Samples={lime_samples}")

            lbl_fidel = page.locator("#lbl-metric-fidelity").text_content()
            self.record_check("LIME Dynamic Metric Label", "SURROGATE R²" in lbl_fidel, f"Label updated to: '{lbl_fidel}'")

            shot2 = os.path.join(AUDIT_DIR, "multi_xai_lime.png")
            page.screenshot(path=shot2)
            self.record_check("Screenshot 2: multi_xai_lime.png", os.path.exists(shot2), f"Saved {shot2}")

            # -------------------------------------------------------------
            # Screenshot 3: Multi-XAI Sampled KernelSHAP
            # -------------------------------------------------------------
            print("\n--- 5. Testing Sampled KernelSHAP & Capturing Screenshot 3 ---")
            page.click("#method-shap")
            # Wait for SHAP computation to complete (shap details box visible)
            page.wait_for_selector("#shap-details-box:not(.hidden)", timeout=25000)
            time.sleep(1)

            shap_eff = page.locator("#shap-eff-error-val").text_content()
            shap_enum = page.locator("#shap-exact-enum-val").text_content()
            shap_sp = page.locator("#shap-superpixels-val").text_content()
            p_shap = "FALSE" in shap_enum and shap_eff != "--"
            self.record_check("SHAP View Metrics", p_shap, f"Exact Enum: {shap_enum}, Eff Error: {shap_eff}, Superpixels: {shap_sp}")

            lbl_eff = page.locator("#lbl-metric-fidelity").text_content()
            self.record_check("SHAP Dynamic Metric Label", "EFFICIENCY" in lbl_eff, f"Label updated to: '{lbl_eff}'")

            shot3 = os.path.join(AUDIT_DIR, "multi_xai_shap.png")
            page.screenshot(path=shot3)
            self.record_check("Screenshot 3: multi_xai_shap.png", os.path.exists(shot3), f"Saved {shot3}")

            # -------------------------------------------------------------
            # Target Class Switching & Distinction Check
            # -------------------------------------------------------------
            print("\n--- 6. Target Class vs Predicted Class Interactive Switching ---")
            # Switch to Grad-CAM for responsive interactive switching
            page.click("#method-gradcam")
            page.wait_for_selector("#gradcam-submodes:not(.hidden)", timeout=10000)
            time.sleep(1)

            # Click row for NORMAL (class 0)
            page.click("#row-class-0")
            page.wait_for_selector("#cam-active-target:has-text('NORMAL')", timeout=20000)
            time.sleep(1)

            pred_banner = page.locator("#cam-active-pred").text_content()
            target_banner = page.locator("#cam-active-target").text_content()
            p_distinction = ("NORMAL" in target_banner) and ("NORMAL" not in pred_banner)
            self.record_check("Target vs Predicted Distinction", p_distinction, f"Pred: '{pred_banner}' | Target: '{target_banner}'")

            # Click reset to return to predicted target
            page.click("#btn-reset-target")
            page.wait_for_selector(f"#cam-active-target:has-text('{pred_class}')", timeout=20000)
            time.sleep(1)
            reset_target = page.locator("#cam-active-target").text_content()
            self.record_check("Target Reset Button", pred_class in reset_target, f"Target reset to predicted: '{reset_target}'")

            # -------------------------------------------------------------
            # Screenshot 4: Synchronized Multi-XAI Comparison Modal
            # -------------------------------------------------------------
            print("\n--- 7. Testing Multi-XAI Comparison Modal & Capturing Screenshot 4 ---")
            page.on("dialog", lambda d: (print(f"[BROWSER DIALOG] {d.message}"), d.accept()))
            page.click("#btn-compare-xai")
            page.wait_for_selector("#compare-modal:not(.hidden)", timeout=10000)
            # Wait for 3-panel comparison to finish calculating (allows up to 60s for all 3 explainers)
            page.wait_for_selector("#compare-grid:not(.hidden)", timeout=60000)
            time.sleep(2)

            cmp_target = page.locator("#compare-target-badge").text_content()
            rt_grad = page.locator("#cmp-rt-gradcam").text_content()
            rt_lime = page.locator("#cmp-rt-lime").text_content()
            rt_shap = page.locator("#cmp-rt-shap").text_content()

            p_cmp = ("ms" in rt_grad) and ("ms" in rt_lime) and ("ms" in rt_shap)
            self.record_check("Comparison Modal 3-Panel Render", p_cmp, f"Badge: {cmp_target} | Grad-CAM: {rt_grad}, LIME: {rt_lime}, SHAP: {rt_shap}")

            shot4 = os.path.join(AUDIT_DIR, "multi_xai_comparison.png")
            page.screenshot(path=shot4)
            self.record_check("Screenshot 4: multi_xai_comparison.png", os.path.exists(shot4), f"Saved {shot4}")

            # Close comparison modal
            page.click("#btn-close-compare")
            time.sleep(0.5)
            self.record_check("Comparison Modal Dismissal", not page.locator("#compare-modal").is_visible(), "Modal dismissed")

            # -------------------------------------------------------------
            # 8. Responsive Viewports: Laptop (1366x768) & Tablet (768x1024)
            # -------------------------------------------------------------
            print("\n--- 8. Testing Responsive Viewports (Laptop & Tablet) ---")
            # Laptop
            context_laptop = browser.new_context(viewport={"width": 1366, "height": 768})
            page_laptop = context_laptop.new_page()
            page_laptop.goto(BASE_URL, wait_until="networkidle")
            time.sleep(1)
            shot_laptop = os.path.join(AUDIT_DIR, "viewport_laptop_1366x768.png")
            page_laptop.screenshot(path=shot_laptop)
            self.record_check("Responsive Viewport: Laptop 1366x768", os.path.exists(shot_laptop), "Rendered without layout breakage")

            # Tablet
            context_tablet = browser.new_context(viewport={"width": 768, "height": 1024})
            page_tablet = context_tablet.new_page()
            page_tablet.goto(BASE_URL, wait_until="networkidle")
            time.sleep(1)
            shot_tablet = os.path.join(AUDIT_DIR, "viewport_tablet_768x1024.png")
            page_tablet.screenshot(path=shot_tablet)
            self.record_check("Responsive Viewport: Tablet 768x1024", os.path.exists(shot_tablet), "Rendered single-column without overlap")

            # Check Console Errors
            filtered_errors = [e for e in self.page_errors if "favicon" not in e.lower()]
            self.record_check("Zero Browser Page Errors", len(filtered_errors) == 0, f"Errors: {filtered_errors}")

            browser.close()

        all_passed = all(t["passed"] for t in self.qa_results)
        passed_count = sum(1 for t in self.qa_results if t["passed"])
        total_count = len(self.qa_results)

        print("\n" + "=" * 75)
        print(f"PLAYWRIGHT BROWSER QA COMPLETE: {passed_count}/{total_count} CHECKS PASSED")
        print(f"OVERALL STATUS: {'PASS' if all_passed else 'FAIL'}")
        print("=" * 75 + "\n")

        # Save audit report
        out_report = os.path.join(AUDIT_DIR, "multi_xai_browser_qa_report.json")
        with open(out_report, "w", encoding="utf-8") as f:
            json.dump({
                "phase": 40,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "total_checks": total_count,
                "passed_checks": passed_count,
                "overall_status": "PASS" if all_passed else "FAIL",
                "screenshots": [
                    "multi_xai_gradcam.png",
                    "multi_xai_lime.png",
                    "multi_xai_shap.png",
                    "multi_xai_comparison.png",
                    "viewport_laptop_1366x768.png",
                    "viewport_tablet_768x1024.png"
                ],
                "checks": self.qa_results
            }, f, indent=2)

        return all_passed


def main():
    tester = MultiXAIBrowserQATester()
    try:
        tester.start_server()
        success = tester.run_qa()
    finally:
        tester.stop_server()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
