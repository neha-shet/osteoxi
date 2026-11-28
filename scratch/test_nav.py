import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page()
    page.on("console", lambda m: print(f"CONSOLE [{m.type}]: {m.text}"))
    page.on("pageerror", lambda e: print(f"PAGE ERROR: {e}"))
    page.goto("http://127.0.0.1:8001/", wait_until="networkidle")
    time.sleep(2)
    classes = page.evaluate("() => document.getElementById('loading-screen').className")
    print(f"Loading screen classes: '{classes}'")
    browser.close()
