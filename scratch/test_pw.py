from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-setuid-sandbox'])
    page = browser.new_page()
    page.route("**/*fonts.gstatic.com*", lambda route: route.abort())
    page.route("**/*fonts.googleapis.com*", lambda route: route.abort())
    page.on("console", lambda msg: print(f"CONSOLE: {msg.text}", flush=True))
    print("Starting goto with font routes aborted...", flush=True)
    page.goto("http://127.0.0.1:8001/", wait_until='domcontentloaded', timeout=15000)
    print("Goto completed successfully! Title:", page.title(), flush=True)
    browser.close()
