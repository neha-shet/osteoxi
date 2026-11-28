import os
import time
from playwright.sync_api import sync_playwright

output_dir = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\scratch"
os.makedirs(output_dir, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    
    # Intercept Google Fonts if hanging in sandboxed environment
    page.route("**/fonts.googleapis.com/**", lambda route: route.fulfill(status=200, content_type="text/css", body=""))
    page.route("**/fonts.gstatic.com/**", lambda route: route.fulfill(status=200, content_type="font/woff2", body=b""))
    
    print("Navigating to http://127.0.0.1:8001/ui/index.html ...", flush=True)
    page.goto("http://127.0.0.1:8001/ui/index.html", wait_until="domcontentloaded", timeout=45000)
    print("Waiting 4s for Three.js render...", flush=True)
    time.sleep(4)
    
    # Ensure on Phase 01
    page.evaluate("""() => {
        window.scrollTo(0, 0);
        document.body.classList.remove('phase-02-active', 'phase-03-active', 'phase-04-active', 'phase-05-active', 'phase-06-active', 'phase-07-active', 'phase-08-active', 'phase-09-active', 'phase-10-active');
        document.body.classList.add('phase-01-active');
    }""")
    time.sleep(1)
    
    out_path = os.path.join(output_dir, "phase01_test_render.png")
    page.screenshot(path=out_path)
    print(f"Captured screenshot to: {out_path}", flush=True)
    browser.close()
