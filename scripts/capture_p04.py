from playwright.sync_api import sync_playwright
import os
import shutil
import time

ARTIFACT_DIR = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494"
SCREENSHOT_DIR = "screenshots"

def run():
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    
    with sync_playwright() as p:
        print("[P04 Capture] Starting browser...", flush=True)
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.route("**/fonts.googleapis.com/**", lambda r: r.abort())
        page.route("**/fonts.gstatic.com/**", lambda r: r.abort())
        
        print("[P04 Capture] Navigating with wait_until='commit'...", flush=True)
        page.goto("http://127.0.0.1:8001/ui/index.html", wait_until="commit", timeout=20000)
        time.sleep(3)
        
        # Clean overlays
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
        time.sleep(1)
        
        # Trigger Osteosarcoma inference
        print("[P04 Capture] Clicking osteo preset in JS...", flush=True)
        page.evaluate("""() => {
            const btn = document.querySelector('.sample-preset-pill[data-preset="osteo"]');
            if (btn) btn.click();
        }""")
        time.sleep(2)
        
        # Scroll to phase-04-target
        print("[P04 Capture] Scrolling to phase-04-target...", flush=True)
        page.evaluate("""() => {
            const s = document.getElementById('phase-04-target');
            if (s) {
                if (window.lenis) window.lenis.scrollTo(s, { immediate: true });
                else s.scrollIntoView();
            }
        }""")
        time.sleep(2)
        
        local_path = os.path.join(SCREENSHOT_DIR, "phase04_localization.png")
        page.screenshot(path=local_path, full_page=False, timeout=15000)
        shutil.copyfile(local_path, os.path.join(ARTIFACT_DIR, "phase04_localization.png"))
        print("[P04 Capture] Saved phase04_localization.png!", flush=True)
        
        browser.close()

if __name__ == "__main__":
    run()
