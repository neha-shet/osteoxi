from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.goto("http://127.0.0.1:8001/ui/index.html", wait_until="commit")
    page.wait_for_selector("#phase-01-hero", state="attached")
    
    info = page.evaluate("""() => {
        const s = document.getElementById('phase-06-explain');
        if (!s) return "phase-06-explain element NOT FOUND";
        const st = window.getComputedStyle(s);
        return {
            display: st.display,
            visibility: st.visibility,
            opacity: st.opacity,
            rect: s.getBoundingClientRect(),
            childrenCount: s.children.length,
            child0: s.children[0] ? {
                tag: s.children[0].tagName,
                class: s.children[0].className,
                display: window.getComputedStyle(s.children[0]).display,
                opacity: window.getComputedStyle(s.children[0]).opacity,
                rect: s.children[0].getBoundingClientRect()
            } : null
        };
    }""")
    print("info:", info)
    browser.close()
