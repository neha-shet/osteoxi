from playwright.sync_api import sync_playwright
import os
import shutil
import time

ARTIFACT_DIR = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494"
SCREENSHOT_DIR = "screenshots"

TARGETS = [
    ("phase-04-target", "phase04_localization.png"),
    ("phase-07-convergence", "phase07_convergence.png"),
    ("phase-08-lesion3d", "phase08_lesion3d.png"),
    ("phase-09-decision", "phase09_decision.png"),
    ("phase-10-report", "phase10_report.png"),
]

def capture_targets():
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    
    with sync_playwright() as p:
        print("[Capture] Starting headless browser...", flush=True)
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        page = context.new_page()
        
        # Abort external font network calls
        page.route("**/fonts.googleapis.com/**", lambda route: route.abort())
        page.route("**/fonts.gstatic.com/**", lambda route: route.abort())
        
        print("[Capture] Navigating...", flush=True)
        page.goto("http://127.0.0.1:8001/ui/index.html", wait_until="commit", timeout=20000)
        time.sleep(4)
        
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
        
        # Scroll to Phase 02 and trigger Osteosarcoma inference
        print("[Capture] Triggering Osteosarcoma inference...", flush=True)
        page.evaluate("""() => {
            const s = document.getElementById('phase-02-intake');
            if (s) {
                if (window.lenis) window.lenis.scrollTo(s, { immediate: true });
                else s.scrollIntoView();
            }
        }""")
        time.sleep(1.5)
        
        btn = page.query_selector('.sample-preset-pill[data-preset="osteo"]')
        if btn:
            btn.click()
            print("[Capture] Preset clicked, awaiting model predictions...", flush=True)
            
        # Await inference
        for i in range(15):
            time.sleep(1)
            done = page.evaluate("""() => {
                const title = document.getElementById('pred-class-title');
                return title && title.textContent.trim().length > 0;
            }""")
            if done:
                print(f"[Capture] Inference complete at {i+1}s!", flush=True)
                break
                
        for sec_id, filename in TARGETS:
            print(f"[Capture] Scrolling to {sec_id}...", flush=True)
            page.evaluate(f"""() => {{
                const s = document.getElementById('{sec_id}');
                if (s) {{
                    if (window.lenis) window.lenis.scrollTo(s, {{ immediate: true }});
                    else s.scrollIntoView();
                }}
            }}""")
            time.sleep(2)
            
            local_path = os.path.join(SCREENSHOT_DIR, filename)
            try:
                page.screenshot(path=local_path, full_page=False, timeout=8000)
                shutil.copyfile(local_path, os.path.join(ARTIFACT_DIR, filename))
                print(f"[Capture] Successfully saved {filename}", flush=True)
            except Exception as e:
                print(f"[Capture] Warning on {filename}: {e}", flush=True)
                
        browser.close()
        print("[Capture] Complete!", flush=True)

if __name__ == "__main__":
    capture_targets()
