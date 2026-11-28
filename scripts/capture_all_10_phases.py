from playwright.sync_api import sync_playwright
import os
import shutil
import time

ARTIFACT_DIR = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494"
SCREENSHOT_DIR = "screenshots"

PHASES = [
    ("phase-01-hero", "phase01_hero.png"),
    ("phase-02-intake", "phase02_intake.png"),
    ("phase-03-journey", "phase03_framework.png"),
    ("phase-04-target", "phase04_localization.png"),
    ("phase-05-classify", "phase05_classification.png"),
    ("phase-06-explain", "phase06_explainability.png"),
    ("phase-07-convergence", "phase07_convergence.png"),
    ("phase-08-lesion3d", "phase08_lesion3d.png"),
    ("phase-09-decision", "phase09_decision.png"),
    ("phase-10-report", "phase10_report.png"),
]

def run():
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    
    with sync_playwright() as p:
        print("[Capture All] Launching browser...", flush=True)
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        
        # Abort hanging external font requests so screenshot never times out waiting for fonts
        page = context.new_page()
        page.route("**/fonts.googleapis.com/**", lambda route: route.abort())
        page.route("**/fonts.gstatic.com/**", lambda route: route.abort())
        
        print("[Capture All] Navigating to http://127.0.0.1:8001/ui/index.html ...", flush=True)
        page.goto("http://127.0.0.1:8001/ui/index.html", wait_until="commit", timeout=20000)
        page.wait_for_selector("#phase-01-hero", state="attached", timeout=10000)
        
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
        time.sleep(3)
        
        # 1. Capture Phase 01 at top
        p01_path = os.path.join(SCREENSHOT_DIR, "phase01_hero.png")
        page.screenshot(path=p01_path, full_page=False, timeout=10000)
        shutil.copyfile(p01_path, os.path.join(ARTIFACT_DIR, "phase01_hero.png"))
        print("[Capture All] Captured Phase 01", flush=True)
        
        # 2. Scroll to Phase 02 and trigger inference
        page.evaluate("""() => {
            const s = document.getElementById('phase-02-intake');
            if (window.lenis) window.lenis.scrollTo(s, { immediate: true });
            else s.scrollIntoView();
        }""")
        time.sleep(1.5)
        
        # Click Osteosarcoma preset
        osteo_btn = page.query_selector('.sample-preset-pill[data-preset="osteo"]')
        if osteo_btn:
            osteo_btn.click()
            print("[Capture All] Clicked Osteosarcoma preset, awaiting inference...", flush=True)
        
        # Wait for inference completion (up to 15s)
        for i in range(15):
            time.sleep(1)
            done = page.evaluate("""() => {
                const title = document.getElementById('pred-class-title');
                return title && title.textContent.trim().length > 0;
            }""")
            if done:
                print(f"[Capture All] Inference complete after {i+1}s", flush=True)
                break
                
        # Now capture each phase from Phase 02 to Phase 10
        for sec_id, filename in PHASES[1:]:
            print(f"[Capture All] Scrolling to {sec_id} ...", flush=True)
            page.evaluate(f"""() => {{
                const s = document.getElementById('{sec_id}');
                if (s) {{
                    if (window.lenis) window.lenis.scrollTo(s, {{ immediate: true }});
                    else s.scrollIntoView();
                }}
            }}""")
            time.sleep(1.8)
            local_path = os.path.join(SCREENSHOT_DIR, filename)
            page.screenshot(path=local_path, full_page=False, timeout=10000)
            shutil.copyfile(local_path, os.path.join(ARTIFACT_DIR, filename))
            print(f"[Capture All] Captured {filename}", flush=True)
            
        browser.close()
        print("[Capture All] All 10 phases successfully captured!", flush=True)

if __name__ == "__main__":
    run()
