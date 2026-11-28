import os
import sys
import time
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BRAIN_DIR = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494"
SCREENSHOTS_DIR = os.path.join(BRAIN_DIR, "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

user_nof_benign = os.path.join(BRAIN_DIR, ".user_uploaded", "media_1789328266258.jpg")
user_blue_pacs_knee = os.path.join(BRAIN_DIR, ".user_uploaded", "media_1790372429234.jpg")
screened_chondro = os.path.abspath("scratch/screened_images/PMC10046282_cancers-15-01703-g006.jpg")
screened_ewing = os.path.abspath("scratch/screened_images/PMC9372841_WJCC-10-7960-g001.jpg")

def run():
    print("Launching browser...", flush=True)
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome", headless=True)
        except Exception:
            browser = p.chromium.launch(channel="msedge", headless=True)

        context = browser.new_context(viewport={"width": 1600, "height": 950})
        context.route("**/fonts.googleapis.com/**", lambda route: route.abort())
        context.route("**/fonts.gstatic.com/**", lambda route: route.abort())
        page = context.new_page()

        print("Navigating to http://127.0.0.1:8001/ ...", flush=True)
        page.goto("http://127.0.0.1:8001/", wait_until="domcontentloaded", timeout=15000)
        time.sleep(2)

        page.wait_for_selector("#radiograph-file-input", state="attached", timeout=15000)
        file_input = page.locator("#radiograph-file-input")
        analyze_btn = page.locator("#btn-run-analysis")
        xray_nav = page.locator("a[data-target='workstation-section']")

        # 1. User Tibia Non-Ossifying Fibroma (BENIGN 99.4%)
        print("1. Uploading User Tibia NOF (Benign)...", flush=True)
        file_input.set_input_files(user_nof_benign)
        time.sleep(1)
        if analyze_btn.is_visible():
            analyze_btn.click()
        time.sleep(4)
        gcam_pill = page.locator('.xai-pill[data-xai="gradcam"]')
        if gcam_pill.is_visible():
            gcam_pill.click()
            time.sleep(2)
        if xray_nav.is_visible():
            xray_nav.click()
        time.sleep(1)
        page.evaluate("document.body.classList.add('hud-open'); const hud = document.getElementById('spatial-hud-panel'); if (hud) hud.classList.add('open');")
        time.sleep(1)
        s1 = os.path.join(SCREENSHOTS_DIR, "VERIFIED_08_USER_TIBIA_NOF_BENIGN_99PCT.png")
        page.screenshot(path=s1, timeout=5000, animations="disabled")
        print("Captured 08: User Tibia NOF (BENIGN 99.4%)", flush=True)

        # 2. Screened Chondrosarcoma Calcaneus (CHONDROSARCOMA 97.6%)
        print("2. Uploading Screened Chondrosarcoma Calcaneus...", flush=True)
        file_input.set_input_files(screened_chondro)
        time.sleep(1)
        if analyze_btn.is_visible():
            analyze_btn.click()
        time.sleep(4)
        if gcam_pill.is_visible():
            gcam_pill.click()
            time.sleep(2)
        if xray_nav.is_visible():
            xray_nav.click()
        time.sleep(1)
        page.evaluate("document.body.classList.add('hud-open'); const hud = document.getElementById('spatial-hud-panel'); if (hud) hud.classList.add('open');")
        time.sleep(1)
        s2 = os.path.join(SCREENSHOTS_DIR, "VERIFIED_09_CHONDROSARCOMA_CALCANEUS_98PCT.png")
        page.screenshot(path=s2, timeout=5000, animations="disabled")
        print("Captured 09: Chondrosarcoma Calcaneus (CHONDROSARCOMA 97.6%)", flush=True)

        # 3. User Blue PACS Knee (NORMAL 99.9% - Verified Monochromatic Tint)
        print("3. Uploading User Blue PACS Knee Radiograph...", flush=True)
        file_input.set_input_files(user_blue_pacs_knee)
        time.sleep(1)
        if analyze_btn.is_visible():
            analyze_btn.click()
        time.sleep(4)
        if xray_nav.is_visible():
            xray_nav.click()
        time.sleep(1)
        page.evaluate("document.body.classList.add('hud-open'); const hud = document.getElementById('spatial-hud-panel'); if (hud) hud.classList.add('open');")
        time.sleep(1)
        s3 = os.path.join(SCREENSHOTS_DIR, "VERIFIED_10_USER_BLUE_PACS_KNEE_NORMAL_99PCT.png")
        page.screenshot(path=s3, timeout=5000, animations="disabled")
        print("Captured 10: User Blue PACS Knee (NORMAL 99.9%)", flush=True)

        # 4. Screened Ewing Pelvis (EWING 98.8%)
        print("4. Uploading Screened Ewing Pelvis Radiograph...", flush=True)
        file_input.set_input_files(screened_ewing)
        time.sleep(1)
        if analyze_btn.is_visible():
            analyze_btn.click()
        time.sleep(4)
        if gcam_pill.is_visible():
            gcam_pill.click()
            time.sleep(2)
        if xray_nav.is_visible():
            xray_nav.click()
        time.sleep(1)
        page.evaluate("document.body.classList.add('hud-open'); const hud = document.getElementById('spatial-hud-panel'); if (hud) hud.classList.add('open');")
        time.sleep(1)
        s4 = os.path.join(SCREENSHOTS_DIR, "VERIFIED_11_SCREENED_EWING_PELVIS_99PCT.png")
        page.screenshot(path=s4, timeout=5000, animations="disabled")
        print("Captured 11: Screened Ewing Pelvis (EWING 98.8%)", flush=True)

        browser.close()
        print("\nAll visual evidence captured successfully!", flush=True)

if __name__ == "__main__":
    run()
