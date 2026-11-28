import os
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    page.on("console", lambda msg: print(f"[CONSOLE {msg.type}] {msg.text}", flush=True))
    page.on("pageerror", lambda err: print(f"[PAGE ERROR] {err}", flush=True))
    
    print("Navigating to http://127.0.0.1:8001/...", flush=True)
    page.goto("http://127.0.0.1:8001/", wait_until="load", timeout=90000)
    print("Page load event fired!", flush=True)
    
    # Check loading screen every 2s for up to 16s
    for i in range(8):
        page.wait_for_timeout(2000)
        status = page.evaluate("""() => {
            const ls = document.getElementById('loading-screen');
            const hasOsteo = !!window.__osteo_xai;
            return {
                lsFound: !!ls,
                lsClass: ls ? ls.className : null,
                isLoaded: ls ? ls.classList.contains('loaded') : null,
                hasOsteo: hasOsteo
            };
        }""")
        print(f"Check {i+1} ({(i+1)*2}s): {status}", flush=True)
        if status.get("isLoaded"):
            break
            
    page.screenshot(path="scratch/check_loaded.png")
    print("Saved scratch/check_loaded.png", flush=True)
    browser.close()
