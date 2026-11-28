import sys
from playwright.sync_api import sync_playwright

API_URL = "http://127.0.0.1:8001"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1600, "height": 900})
    page.goto(f"{API_URL}/", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)

    dims = page.evaluate("""() => {
        const sk = window.__osteo_xai?.state;
        const cam = window.__osteo_xai?.camera;
        const ctrl = window.__osteo_xai?.controls;
        return {
            camPos: cam ? { x: cam.position.x, y: cam.position.y, z: cam.position.z } : null,
            ctrlTarget: ctrl ? { x: ctrl.target.x, y: ctrl.target.y, z: ctrl.target.z } : null
        };
    }""")
    print("Camera on load:", dims)
    browser.close()
