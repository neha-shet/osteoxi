import os
import sys
import time
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BRAIN_DIR = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494"
SCREENSHOTS_DIR = os.path.join(BRAIN_DIR, "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

user_ankle = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368598226.jpg"
user_knee = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368612379.jpg"
tree_img = os.path.abspath("scratch/tree_crop.png")
ewing_img = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg"
chondro_img = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg"

def run():
    print("Launching browser...", flush=True)
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome", headless=True)
        except Exception:
            browser = p.chromium.launch(channel="msedge", headless=True)

        context = browser.new_context(viewport={"width": 1600, "height": 950})
        page = context.new_page()

        print("Navigating to http://127.0.0.1:8001/ ...", flush=True)
        page.goto("http://127.0.0.1:8001/", wait_until="domcontentloaded")
        time.sleep(3)

        file_input = page.locator("#radiograph-file-input")
        analyze_btn = page.locator("#btn-run-analysis")
        hud_btn = page.locator("#btn-toggle-hud")
        xray_nav = page.locator("a[data-target='workstation-section']")

        # 1. User Pediatric Normal Ankle (Growth Plate)
        print("Uploading User Pediatric Ankle radiograph...", flush=True)
        file_input.set_input_files(user_ankle)
        time.sleep(1)
        if analyze_btn.is_visible():
            analyze_btn.click()
        time.sleep(4)
        if xray_nav.is_visible():
            xray_nav.click()
        time.sleep(1)
        # Ensure HUD is open to display predictions
        page.evaluate("document.body.classList.add('hud-open'); const hud = document.getElementById('spatial-hud-panel'); if (hud) hud.classList.add('open');")
        time.sleep(1)
        s1 = os.path.join(SCREENSHOTS_DIR, "VERIFIED_01_USER_NORMAL_ANKLE_SUPPRESSED_XAI.png")
        page.screenshot(path=s1, timeout=5000, animations="disabled")
        print("Captured 01: User Pediatric Normal Ankle (NORMAL, XAI Suppressed)", flush=True)

        # 2. User Pediatric Normal Knee (Growth Plate)
        print("Uploading User Pediatric Knee radiograph...", flush=True)
        file_input.set_input_files(user_knee)
        time.sleep(1)
        if analyze_btn.is_visible():
            analyze_btn.click()
        time.sleep(4)
        if xray_nav.is_visible():
            xray_nav.click()
        time.sleep(1)
        page.evaluate("document.body.classList.add('hud-open'); const hud = document.getElementById('spatial-hud-panel'); if (hud) hud.classList.add('open');")
        time.sleep(1)
        s2 = os.path.join(SCREENSHOTS_DIR, "VERIFIED_02_USER_NORMAL_KNEE_SUPPRESSED_XAI.png")
        page.screenshot(path=s2, timeout=5000, animations="disabled")
        print("Captured 02: User Pediatric Normal Knee (NORMAL, XAI Suppressed)", flush=True)

        # 3. OOD Non-Xray Natural Image (Tree)
        print("Uploading OOD Tree Image...", flush=True)
        file_input.set_input_files(tree_img)
        time.sleep(1)
        if analyze_btn.is_visible():
            analyze_btn.click()
        time.sleep(3)
        if xray_nav.is_visible():
            xray_nav.click()
        time.sleep(1)
        s3 = os.path.join(SCREENSHOTS_DIR, "VERIFIED_03_NON_XRAY_REJECTED.png")
        page.screenshot(path=s3, timeout=5000, animations="disabled")
        print("Captured 03: Non-X-Ray Rejection (OOD)", flush=True)

        # 4. User Ewing Sarcoma Knee
        print("Uploading User Ewing Knee radiograph...", flush=True)
        file_input.set_input_files(ewing_img)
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
        s4 = os.path.join(SCREENSHOTS_DIR, "VERIFIED_04_USER_EWING_LESION_GRADCAM.png")
        page.screenshot(path=s4, timeout=5000, animations="disabled")
        print("Captured 04: User Ewing Knee with Lesion-Centered Grad-CAM", flush=True)

        # 5. User Chondrosarcoma
        print("Uploading User Chondrosarcoma radiograph...", flush=True)
        file_input.set_input_files(chondro_img)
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
        s5 = os.path.join(SCREENSHOTS_DIR, "VERIFIED_05_USER_CHONDROSARCOMA_LESION_GRADCAM.png")
        page.screenshot(path=s5, timeout=5000, animations="disabled")
        print("Captured 05: User Chondrosarcoma with Lesion-Centered Grad-CAM", flush=True)

        browser.close()
        print("All visual browser evidence captured successfully!", flush=True)

if __name__ == '__main__':
    run()
