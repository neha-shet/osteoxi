import os
import time
from playwright.sync_api import sync_playwright

def run_browser_verification():
    screenshots_dir = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\screenshots"
    os.makedirs(screenshots_dir, exist_ok=True)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        
        print("Navigating to http://127.0.0.1:8000/ ...")
        page.goto("http://127.0.0.1:8000/", wait_until="networkidle")
        time.sleep(2)
        
        # 1. Scroll to Section 05: Explainability
        print("Scrolling to Section 05 (Explainability)...")
        sec5 = page.locator("#sec-explainability")
        sec5.scroll_into_view_if_needed()
        time.sleep(1.5)
        
        # Method 1: Grad-CAM++
        print("Verifying Grad-CAM++...")
        btn_gcpp = page.locator('.xai-pill[data-method="gradcam++"]')
        btn_gcpp.click()
        time.sleep(2.5)
        p1 = os.path.join(screenshots_dir, "XAI_01_SLIDER_GRADCAM_PLUS_PLUS.png")
        page.screenshot(path=p1)
        print(f"Captured: {p1}")
        
        # Method 2: Grad-CAM
        print("Verifying Grad-CAM...")
        btn_gcam = page.locator('.xai-pill[data-method="gradcam"]')
        btn_gcam.click()
        time.sleep(2.5)
        p2 = os.path.join(screenshots_dir, "XAI_02_SLIDER_GRADCAM.png")
        page.screenshot(path=p2)
        print(f"Captured: {p2}")
        
        # Method 3: Saliency / LIME
        print("Verifying LIME...")
        btn_lime = page.locator('.xai-pill[data-method="lime"]')
        btn_lime.click()
        time.sleep(4.0)
        p3 = os.path.join(screenshots_dir, "XAI_03_SLIDER_LIME.png")
        page.screenshot(path=p3)
        print(f"Captured: {p3}")
        
        # Method 4: Kernel SHAP
        print("Verifying SHAP...")
        btn_shap = page.locator('.xai-pill[data-method="shap"]')
        btn_shap.click()
        time.sleep(4.0)
        p4 = os.path.join(screenshots_dir, "XAI_04_SLIDER_SHAP.png")
        page.screenshot(path=p4)
        print(f"Captured: {p4}")
        
        # 2. Scroll to Section 06 and open Full Analysis Modal
        print("Opening Full Analysis Modal...")
        sec6 = page.locator("#sec-understanding")
        sec6.scroll_into_view_if_needed()
        time.sleep(1.0)
        
        analysis_btn = page.locator("#viewFullAnalysisBtn")
        analysis_btn.click()
        time.sleep(2.5)
        p5 = os.path.join(screenshots_dir, "XAI_05_ANALYSIS_MODAL_HEATMAP.png")
        page.screenshot(path=p5)
        print(f"Captured: {p5}")
        
        browser.close()
        print("\nAll browser XAI verification screenshots captured successfully!")

if __name__ == "__main__":
    run_browser_verification()
