from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.on("request", lambda r: print(f">> REQ: {r.url.split('/')[-1]}", flush=True))
    page.on("response", lambda r: print(f"<< RES: {r.status} {r.url.split('/')[-1]}", flush=True))
    page.goto("http://127.0.0.1:8001/", wait_until="commit", timeout=10000)
    print("Page committed, waiting 8 seconds...", flush=True)
    page.wait_for_timeout(8000)
    ready_state = page.evaluate("() => document.readyState")
    print(f"Ready state: {ready_state}", flush=True)
    has_app = page.evaluate("() => typeof window.__osteo_xai !== 'undefined'")
    print(f"window.__osteo_xai: {has_app}", flush=True)
    browser.close()
