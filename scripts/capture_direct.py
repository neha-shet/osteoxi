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

def run():
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    
    with sync_playwright() as p:
        print("[Direct Capture] Starting browser...", flush=True)
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        
        print("[Direct Capture] Navigating with wait_until='commit'...", flush=True)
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
        
        # Trigger Osteosarcoma inference directly in JS
        print("[Direct Capture] Calling preset click in JS...", flush=True)
        page.evaluate("""() => {
            const btn = document.querySelector('.sample-preset-pill[data-preset="osteo"]');
            if (btn) btn.click();
        }""")
        
        # Wait up to 12s for inference
        for i in range(12):
            time.sleep(1)
            ready = page.evaluate("""() => {
                const t = document.getElementById('pred-class-title');
                return t && t.textContent.trim().length > 0;
            }""")
            if ready:
                print(f"[Direct Capture] Inference completed at {i+1}s!", flush=True)
                break
                
        # Capture each target
        for sec_id, filename in TARGETS:
            print(f"[Direct Capture] Scrolling to {sec_id} ...", flush=True)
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
                print(f"[Direct Capture] Saved {filename}", flush=True)
            except Exception as e:
                print(f"[Direct Capture] Error on {filename}: {e}", flush=True)
                
        browser.close()
        print("[Direct Capture] All done!", flush=True)

if __name__ == "__main__":
    run()
