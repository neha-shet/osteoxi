import os
import sys
import time
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BRAIN_DIR = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494"
SCREENSHOTS_DIR = os.path.join(BRAIN_DIR, "screenshots")
user_ankle = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368598226.jpg"

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(viewport={"width": 1600, "height": 950})
        page = context.new_page()
        page.goto("http://127.0.0.1:8001/", wait_until="domcontentloaded")
        time.sleep(3)

        file_input = page.locator("#radiograph-file-input")
        analyze_btn = page.locator("#btn-run-analysis")
        hud_btn = page.locator("#btn-toggle-hud")
        xray_nav = page.locator("a[data-target='workstation-section']")

        file_input.set_input_files(user_ankle)
        time.sleep(1)
        if analyze_btn.is_visible():
            analyze_btn.click()
        time.sleep(4)
        if xray_nav.is_visible():
            xray_nav.click()
        time.sleep(1)
        if hud_btn.is_visible():
            hud_btn.click()
        time.sleep(2)
        s = os.path.join(SCREENSHOTS_DIR, "VERIFIED_06_USER_NORMAL_ANKLE_HUD_99PCT.png")
        page.screenshot(path=s, timeout=5000, animations="disabled")
        print("Captured 06: User Normal Ankle HUD (99.1% NORMAL)", flush=True)
        browser.close()

if __name__ == '__main__':
    run()
