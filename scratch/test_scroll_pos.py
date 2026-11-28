import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.goto("http://127.0.0.1:8001", wait_until="domcontentloaded")
    time.sleep(3)
    
    page.evaluate("""() => {
        const el = document.getElementById('phase-05-classify');
        const top = el.getBoundingClientRect().top + window.scrollY;
        if (window.__osteo_xai && window.__osteo_xai.scrollToSection) {
            window.__osteo_xai.scrollToSection('phase-05-classify', true);
        }
        if (window.lenis) {
            window.lenis.scrollTo(top, { immediate: true });
        }
        window.scrollTo(0, top);
        if (window.ScrollTrigger) {
            ScrollTrigger.refresh();
            ScrollTrigger.update();
        }
    }""")
    time.sleep(1)
    
    rect = page.evaluate("() => document.getElementById('phase-05-classify').getBoundingClientRect()")
    scroll_y = page.evaluate("() => window.scrollY")
    print(f"Scroll Y: {scroll_y}, Rect: {rect}")
    browser.close()
