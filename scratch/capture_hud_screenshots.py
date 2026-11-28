import os
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from playwright.sync_api import sync_playwright

BRAIN_DIR = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494"
SCREENSHOTS_DIR = os.path.join(BRAIN_DIR, "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

def capture_hud():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(viewport={"width": 1600, "height": 950})
        page = context.new_page()

        page.goto("http://127.0.0.1:8001/", wait_until="domcontentloaded")
        time.sleep(2)

        # Upload User Ewing case
        ewing_path = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg"
        file_input = page.locator("#radiograph-file-input")
        file_input.set_input_files(ewing_path)
        time.sleep(2)
        analyze_btn = page.locator("#btn-run-analysis")
        if analyze_btn.is_visible():
            analyze_btn.click()
            time.sleep(5)

        # Open Spatial HUD Drawer
        hud_btn = page.locator("#btn-toggle-hud")
        if hud_btn.is_visible():
            hud_btn.click()
            time.sleep(2)

        p_hud_ewing = os.path.join(SCREENSHOTS_DIR, "HIGH_ACCURACY_05_HUD_EWING_DISTRIBUTION.png")
        page.screenshot(path=p_hud_ewing)
        print("Captured 05: HUD Ewing Distribution", flush=True)

        # Now upload Chondrosarcoma
        file_input.set_input_files(r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg")
        time.sleep(2)
        if analyze_btn.is_visible():
            analyze_btn.click()
            time.sleep(5)

        p_hud_chondro = os.path.join(SCREENSHOTS_DIR, "HIGH_ACCURACY_06_HUD_CHONDROSARCOMA_DISTRIBUTION.png")
        page.screenshot(path=p_hud_chondro)
        print("Captured 06: HUD Chondrosarcoma Distribution", flush=True)

        browser.close()

if __name__ == '__main__':
    capture_hud()
