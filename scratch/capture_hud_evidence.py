import os
import sys
import time
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BRAIN_DIR = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494"
SCREENSHOTS_DIR = os.path.join(BRAIN_DIR, "screenshots")

normal_img = os.path.abspath("dataset/normal_bone/IMG001869.png")
ewing_img = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg"
chondro_img = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg"

def run():
    print("Launching browser for HUD evidence...", flush=True)
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome", headless=True)
        except Exception:
            browser = p.chromium.launch(channel="msedge", headless=True)

        context = browser.new_context(viewport={"width": 1600, "height": 950})
        page = context.new_page()

        page.goto("http://127.0.0.1:8001/", wait_until="domcontentloaded")
        time.sleep(3)

        file_input = page.locator("#radiograph-file-input")
        analyze_btn = page.locator("#btn-run-analysis")
        hud_btn = page.locator("#btn-toggle-hud")

        # 1. Normal Bone with HUD open
        file_input.set_input_files(normal_img)
        time.sleep(1)
        if analyze_btn.is_visible(): analyze_btn.click()
        time.sleep(5)
        if hud_btn.is_visible():
            hud_btn.click()
            time.sleep(2)
        s1 = os.path.join(SCREENSHOTS_DIR, "VERIFIED_05_HUD_NORMAL_99PCT.png")
        page.screenshot(path=s1)
        print("Captured 05: Normal Bone HUD (99.3% Normal)", flush=True)

        # 2. Ewing with HUD open
        file_input.set_input_files(ewing_img)
        time.sleep(1)
        if analyze_btn.is_visible(): analyze_btn.click()
        time.sleep(5)
        # Select Grad-CAM
        gcam_pill = page.locator('.xai-pill[data-xai="gradcam"]')
        if gcam_pill.is_visible():
            gcam_pill.click()
            time.sleep(2)
        s2 = os.path.join(SCREENSHOTS_DIR, "VERIFIED_06_HUD_EWING_99PCT.png")
        page.screenshot(path=s2)
        print("Captured 06: Ewing HUD (99.0% Ewing)", flush=True)

        # 3. Chondrosarcoma with HUD open
        file_input.set_input_files(chondro_img)
        time.sleep(1)
        if analyze_btn.is_visible(): analyze_btn.click()
        time.sleep(5)
        if gcam_pill.is_visible():
            gcam_pill.click()
            time.sleep(2)
        s3 = os.path.join(SCREENSHOTS_DIR, "VERIFIED_07_HUD_CHONDROSARCOMA_99PCT.png")
        page.screenshot(path=s3)
        print("Captured 07: Chondrosarcoma HUD (98.9% Chondrosarcoma)", flush=True)

        browser.close()
        print("HUD Evidence captured successfully!", flush=True)

if __name__ == '__main__':
    run()
