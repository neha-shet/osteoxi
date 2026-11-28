from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={'width': 1440, 'height': 900})
    page.goto('http://127.0.0.1:8001/', wait_until='commit')
    page.wait_for_load_state('domcontentloaded')
    page.wait_for_timeout(2000)
    items = page.evaluate("""() => {
        return Array.from(document.querySelectorAll('.chapter-nav-item')).map(el => ({
            chapter: el.getAttribute('data-chapter'),
            target: el.getAttribute('data-target'),
            visible: el.offsetParent !== null,
            rect: el.getBoundingClientRect()
        }));
    }""")
    for it in items:
        print(it)
    b.close()
