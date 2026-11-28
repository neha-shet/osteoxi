from playwright.sync_api import sync_playwright
import time

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.goto("http://127.0.0.1:8001/ui/index.html", wait_until="commit")
    page.wait_for_selector("#phase-01-hero", state="attached")
    time.sleep(2)
    
    # Check Lenis and window.scrollY before and after scrollIntoView
    res = page.evaluate("""() => {
        const s = document.getElementById('phase-06-explain');
        const beforeY = window.scrollY;
        if (window.lenis) {
            window.lenis.scrollTo(s, { immediate: true });
        } else {
            s.scrollIntoView();
        }
        return {
            hasLenis: !!window.lenis,
            beforeY,
            afterY: window.scrollY,
            sTop: s ? s.offsetTop : null
        };
    }""")
    print("res:", res)
    time.sleep(1)
    print("after sleep scrollY:", page.evaluate("() => window.scrollY"))
    
    page.screenshot(path="screenshots/test_p06_scroll.png")
    browser.close()
