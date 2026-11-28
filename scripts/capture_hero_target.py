from playwright.sync_api import sync_playwright
import os
import time

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.goto("http://127.0.0.1:8001/ui/index.html", wait_until="domcontentloaded")
    time.sleep(3)
    page.evaluate("""() => {
        const shutter = document.getElementById('scene-transition-shutter');
        if (shutter) shutter.remove();
        const curtain = document.getElementById('curtain-overlay');
        if (curtain) curtain.remove();
        const ls = document.getElementById('loading-screen');
        if (ls) ls.remove();
    }""")
    time.sleep(1)
    os.makedirs("screenshots/audit_proof", exist_ok=True)
    page.locator("#phase-01-hero").screenshot(path="screenshots/audit_proof/phase01_hero_verified.png")
    page.evaluate("() => window.scrollToSection('phase-04-target', true)")
    time.sleep(1.5)
    page.locator("#phase-04-target").screenshot(path="screenshots/audit_proof/phase04_target_verified.png")
    browser.close()

print("Hero and Target screenshots captured successfully!")
