from playwright.sync_api import sync_playwright
import time

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    t0 = time.time()
    page.on("console", lambda msg: print(f"[{time.time()-t0:.2f}s] CONSOLE: {msg.text}", flush=True))
    print("Navigating with commit...", flush=True)
    page.goto("http://127.0.0.1:8001/", wait_until='commit', timeout=60000)
    print(f"[{time.time()-t0:.2f}s] Waiting for loading-screen.loaded...", flush=True)
    page.wait_for_function("() => document.getElementById('loading-screen') && document.getElementById('loading-screen').classList.contains('loaded')", timeout=60000)
    print(f"[{time.time()-t0:.2f}s] Loaded successfully! Title: {page.title()}", flush=True)
    browser.close()
