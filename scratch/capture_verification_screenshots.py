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

def capture_ui():
    print("Launching Chrome...", flush=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(viewport={"width": 1600, "height": 950})
        page = context.new_page()

        print("Navigating to http://127.0.0.1:8001/ ...", flush=True)
        page.goto("http://127.0.0.1:8001/", wait_until="domcontentloaded")
        time.sleep(3)

        # 1. Capture Initial Fresh State
        p_init = os.path.join(SCREENSHOTS_DIR, "HIGH_ACCURACY_01_INITIAL_WORKSTATION.png")
        page.screenshot(path=p_init)
        print("Captured 01: Initial Workstation", flush=True)

        # 2. Upload Grayscale Natural Image (Tree) to test UI rejection
        tree_path = os.path.abspath("scratch/tree_crop.png")
        print(f"Uploading non-medical tree image {tree_path} ...", flush=True)
        file_input = page.locator("#radiograph-file-input")
        file_input.set_input_files(tree_path)
        time.sleep(3)
        p_ood = os.path.join(SCREENSHOTS_DIR, "HIGH_ACCURACY_02_OOD_TREE_REJECTED.png")
        page.screenshot(path=p_ood)
        print("Captured 02: OOD Tree Image Rejection", flush=True)

        # 3. Upload User Ewing Sarcoma radiograph
        ewing_path = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg"
        print("Uploading User Ewing Knee radiograph...", flush=True)
        file_input.set_input_files(ewing_path)
        time.sleep(2)
        analyze_btn = page.locator("#btn-run-analysis")
        if analyze_btn.is_visible():
            analyze_btn.click()
            time.sleep(6)
        page.locator("#workstation-section").scroll_into_view_if_needed()
        time.sleep(2)
        p_ewing = os.path.join(SCREENSHOTS_DIR, "HIGH_ACCURACY_03_USER_EWING_98PCT.png")
        page.screenshot(path=p_ewing)
        print("Captured 03: User Ewing Sarcoma Prediction", flush=True)

        # 4. Upload User Chondrosarcoma radiograph
        chondro_path = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg"
        print("Uploading User Chondrosarcoma radiograph...", flush=True)
        file_input.set_input_files(chondro_path)
        time.sleep(2)
        if analyze_btn.is_visible():
            analyze_btn.click()
            time.sleep(6)
        page.locator("#workstation-section").scroll_into_view_if_needed()
        time.sleep(2)
        p_chondro = os.path.join(SCREENSHOTS_DIR, "HIGH_ACCURACY_04_USER_CHONDROSARCOMA_98PCT.png")
        page.screenshot(path=p_chondro)
        print("Captured 04: User Chondrosarcoma Prediction", flush=True)

        browser.close()
        print("Playwright capture complete!", flush=True)

if __name__ == '__main__':
    capture_ui()
