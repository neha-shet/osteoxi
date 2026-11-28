from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    page.goto("http://127.0.0.1:8001/", wait_until="load", timeout=90000)
    page.wait_for_timeout(3000)
    
    pos = page.evaluate("""() => {
        const el = document.getElementById('scene-04-upload');
        return {
            offsetTop: el.offsetTop,
            scrollHeight: el.scrollHeight,
            clientHeight: el.clientHeight,
            rect: el.getBoundingClientRect()
        };
    }""")
    print("Scene 04 pos before scroll:", pos)
    
    # Scroll directly to el.offsetTop
    page.evaluate(f"() => window.scrollTo(0, {pos['offsetTop']})")
    page.wait_for_timeout(1000)
    
    rect_after = page.evaluate("() => document.getElementById('scene-04-upload').getBoundingClientRect()")
    print("Scene 04 rect after scroll:", rect_after)
    
    page.screenshot(path="scratch/scene04_rect_test.png")
    print("Saved scratch/scene04_rect_test.png")
    browser.close()
