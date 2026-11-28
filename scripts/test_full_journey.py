from playwright.sync_api import sync_playwright
import os
import shutil
import time

ARTIFACT_DIR = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494"
SCREENSHOT_DIR = "screenshots"

def test_journey():
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    
    with sync_playwright() as p:
        print("[Test] Launching browser...", flush=True)
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        
        # Listen to console messages and network responses
        page.on("console", lambda msg: print(f"  [Browser Console] {msg.type}: {msg.text[:120]}", flush=True))
        
        print("[Test] Navigating to http://127.0.0.1:8001/ui/index.html ...", flush=True)
        page.goto("http://127.0.0.1:8001/ui/index.html", wait_until="commit", timeout=20000)
        page.wait_for_selector("#phase-01-hero", state="attached", timeout=10000)
        
        # Dismiss loading screen / shutters / popovers
        page.evaluate("""() => {
            const ls = document.getElementById('loading-screen');
            if (ls) ls.remove();
            const curtain = document.getElementById('curtain-overlay');
            if (curtain) curtain.remove();
            const shutter = document.getElementById('scene-transition-shutter');
            if (shutter) shutter.remove();
            const popover = document.getElementById('regulatory-popover');
            if (popover) popover.style.display = 'none';
        }""")
        time.sleep(2)
        
        # Scroll down to Phase 02
        print("[Test] Scrolling to Phase 02 Intake...", flush=True)
        page.evaluate("() => document.getElementById('phase-02-intake').scrollIntoView()")
        time.sleep(1)
        
        # Click the Osteosarcoma benchmark preset button
        print("[Test] Clicking Osteosarcoma benchmark preset...", flush=True)
        osteo_btn = page.query_selector('.sample-preset-pill[data-preset="osteo"]')
        if osteo_btn:
            osteo_btn.click()
            print("[Test] Clicked osteo button, awaiting API inference...", flush=True)
        else:
            print("[Test] Warning: osteo button not found!", flush=True)
            
        # Wait up to 15 seconds for API inference to return
        for attempt in range(15):
            time.sleep(1)
            pred_done = page.evaluate("""() => {
                const badge = document.getElementById('pred-confidence-badge') || document.querySelector('.prediction-badge');
                const title = document.getElementById('pred-class-title');
                return {
                    badgeText: badge ? badge.textContent : '',
                    titleText: title ? title.textContent : '',
                    hasProbs: document.querySelectorAll('.prob-bar-fill').length > 0
                };
            }""")
            if pred_done.get('titleText') or pred_done.get('hasProbs'):
                print(f"[Test] Inference complete at attempt {attempt+1}: {pred_done}", flush=True)
                break
        
        # Check Phase 05 Classification
        page.evaluate("() => { const s = document.getElementById('phase-05-classify'); if (s) s.scrollIntoView(); }")
        time.sleep(1)
        p05_path = os.path.join(SCREENSHOT_DIR, "phase05_classification.png")
        page.screenshot(path=p05_path, full_page=False)
        shutil.copyfile(p05_path, os.path.join(ARTIFACT_DIR, "phase05_classification.png"))
        print(f"[Test] Captured Phase 05 -> {p05_path}", flush=True)
        
        # Check Phase 06 Explainability
        page.evaluate("() => { const s = document.getElementById('phase-06-explain'); if (s) s.scrollIntoView(); }")
        time.sleep(1)
        p06_path = os.path.join(SCREENSHOT_DIR, "phase06_explainability.png")
        page.screenshot(path=p06_path, full_page=False)
        shutil.copyfile(p06_path, os.path.join(ARTIFACT_DIR, "phase06_explainability.png"))
        print(f"[Test] Captured Phase 06 -> {p06_path}", flush=True)

        # Check Phase 07 Convergence
        page.evaluate("() => { const s = document.getElementById('phase-07-convergence') || document.getElementById('scene-09-connect'); if (s) s.scrollIntoView(); }")
        time.sleep(1)
        p07_path = os.path.join(SCREENSHOT_DIR, "phase07_convergence.png")
        page.screenshot(path=p07_path, full_page=False)
        shutil.copyfile(p07_path, os.path.join(ARTIFACT_DIR, "phase07_convergence.png"))
        print(f"[Test] Captured Phase 07 -> {p07_path}", flush=True)

        browser.close()
        print("[Test] Journey test complete!", flush=True)

if __name__ == "__main__":
    test_journey()
