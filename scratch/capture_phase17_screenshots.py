"""
Playwright Automation Script for Phase 17 UI Visual Verification
Captures live browser interactions on port 8001 across desktop, laptop, and mobile viewports.
"""

import os
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from playwright.sync_api import sync_playwright

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
SCREENSHOTS_DIR = os.path.join(PROJECT_ROOT, "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
BRAIN_SCREENSHOTS = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\screenshots"
os.makedirs(BRAIN_SCREENSHOTS, exist_ok=True)


def save_screen(page, filename):
    p1 = os.path.join(PROJECT_ROOT, filename)
    p2 = os.path.join(SCREENSHOTS_DIR, filename)
    p3 = os.path.join(BRAIN_SCREENSHOTS, filename)
    page.screenshot(path=p1, full_page=False)
    page.screenshot(path=p2, full_page=False)
    page.screenshot(path=p3, full_page=False)
    print(f"[OK] Captured: {filename}")


def capture_all():
    print("=== STARTING PLAYWRIGHT UI EVIDENCE CAPTURE ===")
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)

        # 1. Desktop Standard Viewport (1920x1080)
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        page = context.new_page()

        print("[NAV] Navigating to http://127.0.0.1:8001/ ...")
        page.goto("http://127.0.0.1:8001/", wait_until="domcontentloaded")
        time.sleep(3)

        # Scroll to PACS workstation
        page.evaluate("document.getElementById('workstation-section').scrollIntoView({behavior: 'instant'})")
        time.sleep(1)

        # Capture Desktop Workstation Base with Standard Grad-CAM
        save_screen(page, "PHASE17_WORKSTATION_1920x1080.png")

        # Click Grad-CAM++ pill
        print("[ACTION] Clicking GRAD-CAM++ pill...")
        gcpp_btn = page.query_selector('button[data-xai="gradcam++"]')
        if gcpp_btn:
            gcpp_btn.click()
            time.sleep(2)
            save_screen(page, "PHASE17_WORKSTATION_GRADCAM_PLUSPLUS.png")

        # Click Image LIME pill
        print("[ACTION] Clicking IMAGE LIME pill...")
        lime_btn = page.query_selector('button[data-xai="lime"]')
        if lime_btn:
            lime_btn.click()
            time.sleep(3)
            save_screen(page, "PHASE17_WORKSTATION_LIME.png")

        # Click Sampled KernelSHAP pill
        print("[ACTION] Clicking SAMPLED KERNELSHAP pill...")
        shap_btn = page.query_selector('button[data-xai="shap"]')
        if shap_btn:
            shap_btn.click()
            time.sleep(3)
            save_screen(page, "PHASE17_WORKSTATION_SHAP.png")

        # Click Generate Analysis Report button to open modal
        print("[ACTION] Opening Investigational Analysis Report Modal...")
        report_btn = page.query_selector('#btn-workstation-report')
        if report_btn:
            report_btn.click()
            time.sleep(3)
            save_screen(page, "PHASE17_INVESTIGATIONAL_REPORT_MODAL.png")
            # Close modal
            close_btn = page.query_selector('#btn-close-report-modal')
            if close_btn:
                close_btn.click()
                time.sleep(1)

        context.close()

        # 2. Laptop Viewport (1366x768)
        print("[VIEWPORT] Testing Laptop Viewport (1366x768)...")
        context_laptop = browser.new_context(viewport={"width": 1366, "height": 768})
        page_laptop = context_laptop.new_page()
        page_laptop.goto("http://127.0.0.1:8001/", wait_until="domcontentloaded")
        time.sleep(2)
        page_laptop.evaluate("document.getElementById('workstation-section').scrollIntoView({behavior: 'instant'})")
        time.sleep(1)
        save_screen(page_laptop, "PHASE17_VIEWPORT_LAPTOP_1366x768.png")
        context_laptop.close()

        # 3. Mobile Viewport (390x844)
        print("[VIEWPORT] Testing Mobile Viewport (390x844)...")
        context_mobile = browser.new_context(viewport={"width": 390, "height": 844})
        page_mobile = context_mobile.new_page()
        page_mobile.goto("http://127.0.0.1:8001/", wait_until="domcontentloaded")
        time.sleep(2)
        page_mobile.evaluate("document.getElementById('workstation-section').scrollIntoView({behavior: 'instant'})")
        time.sleep(1)
        save_screen(page_mobile, "PHASE17_VIEWPORT_MOBILE_390x844.png")
        context_mobile.close()

        browser.close()
        print("=== PLAYWRIGHT UI EVIDENCE CAPTURE COMPLETE ===")


if __name__ == "__main__":
    capture_all()
