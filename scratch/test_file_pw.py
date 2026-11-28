import os
from playwright.sync_api import sync_playwright

file_path = os.path.abspath(r"frontend\investigational_5class\index.html")
file_url = f"file:///{file_path.replace(os.sep, '/')}"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-setuid-sandbox', '--allow-file-access-from-files'])
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    page.route("**/*fonts.gstatic.com*", lambda route: route.abort())
    page.route("**/*fonts.googleapis.com*", lambda route: route.abort())
    page.on("console", lambda msg: print(f"CONSOLE: {msg.text}", flush=True))
    print(f"Navigating to {file_url}...", flush=True)
    page.goto(file_url, wait_until='domcontentloaded', timeout=15000)
    print("Page loaded! Title:", page.title(), flush=True)
    browser.close()
