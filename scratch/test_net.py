from playwright.sync_api import sync_playwright
import time

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    t0 = time.time()
    page.on("request", lambda req: print(f"[{time.time()-t0:.2f}s] REQ: {req.url}", flush=True))
    page.on("response", lambda resp: print(f"[{time.time()-t0:.2f}s] RESP ({resp.status}): {resp.url}", flush=True))
    page.on("requestfailed", lambda req: print(f"[{time.time()-t0:.2f}s] FAILED: {req.url} - {req.failure}", flush=True))
    page.on("console", lambda msg: print(f"[{time.time()-t0:.2f}s] CONSOLE ({msg.type}): {msg.text}", flush=True))
    print("Calling goto with commit...", flush=True)
    page.goto("http://127.0.0.1:8001/", wait_until='commit')
    print("Commit done! Waiting 10 seconds to observe network...", flush=True)
    page.wait_for_timeout(10000)
    print("Done waiting!", flush=True)
    browser.close()
