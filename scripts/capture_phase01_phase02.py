from playwright.sync_api import sync_playwright
import os
import shutil
import time

ARTIFACT_DIR = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494"
SCREENSHOT_DIR = "screenshots"

def capture():
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    
    with sync_playwright() as p:
        print("[Playwright] Launching headless browser...", flush=True)
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        
        print("[Playwright] Navigating with wait_until='commit' ...", flush=True)
        page.goto("http://127.0.0.1:8001/ui/index.html", wait_until="commit", timeout=20000)
        
        print("[Playwright] Waiting for #phase-01-hero (attached)...", flush=True)
        page.wait_for_selector("#phase-01-hero", state="attached", timeout=10000)
        
        # Clean up any initial overlay shutters & loading screen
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
        
        # Wait 4 seconds for Three.js engine and background image to fully render
        time.sleep(4)
        
        # Scroll to top explicitly
        page.evaluate("() => window.scrollTo(0, 0)")
        time.sleep(1)
        
        # Capture Phase 01 Viewport
        p01_local = os.path.join(SCREENSHOT_DIR, "phase01_live_viewport.png")
        page.screenshot(path=p01_local, full_page=False)
        p01_artifact = os.path.join(ARTIFACT_DIR, "phase01_live_viewport.png")
        shutil.copyfile(p01_local, p01_artifact)
        print(f"[Playwright] Captured Phase 01 -> {p01_local}", flush=True)
        
        # Smoothly scroll to Phase 02 Intake
        page.evaluate("""() => {
            const p02 = document.getElementById('phase-02-intake');
            if (p02) p02.scrollIntoView({ behavior: 'instant' });
        }""")
        time.sleep(2)
        
        # Capture Phase 02 Viewport
        p02_local = os.path.join(SCREENSHOT_DIR, "phase02_live_viewport.png")
        page.screenshot(path=p02_local, full_page=False)
        p02_artifact = os.path.join(ARTIFACT_DIR, "phase02_live_viewport.png")
        shutil.copyfile(p02_local, p02_artifact)
        print(f"[Playwright] Captured Phase 02 -> {p02_local}", flush=True)
        
        browser.close()
        print("[Playwright] All screenshots captured successfully!", flush=True)

if __name__ == "__main__":
    capture()
