import sys
from playwright.sync_api import sync_playwright

API_URL = "http://127.0.0.1:8001"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1600, "height": 900})
    page.goto(f"{API_URL}/", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)

    # Scroll directly to element
    el5 = page.locator("#scene-05-transition")
    el5.scroll_into_view_if_needed()
    page.wait_for_timeout(1000)
    page.screenshot(path="scratch/qa_snapshots/debug_scene05.png")

    el7 = page.locator("#scene-07-prediction")
    el7.scroll_into_view_if_needed()
    page.wait_for_timeout(1000)
    page.screenshot(path="scratch/qa_snapshots/debug_scene07.png")

    el8 = page.locator("#scene-08-gradcampp")
    el8.scroll_into_view_if_needed()
    page.wait_for_timeout(1000)
    page.screenshot(path="scratch/qa_snapshots/debug_scene08.png")

    browser.close()
    print("Done")
