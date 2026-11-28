import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.goto("http://127.0.0.1:8001", wait_until="domcontentloaded")
    time.sleep(3)
    
    print("Initial camera:", page.evaluate("() => ({ pos: window.camera ? window.camera.position : null })"))
    
    # Scroll to Phase 05
    page.evaluate("""() => {
        const el = document.getElementById('phase-05-classify');
        el.scrollIntoView({ behavior: 'instant', block: 'center' });
        ScrollTrigger.refresh();
        ScrollTrigger.update();
    }""")
    time.sleep(2)
    
    print("After scroll camera:", page.evaluate("() => ({ pos: window.camera ? window.camera.position : null, target: window.controls ? window.controls.target : null })"))
    browser.close()
