from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={'width': 1920, 'height': 1080})
    page.goto('http://127.0.0.1:8001/', wait_until='domcontentloaded')
    page.wait_for_timeout(2000)
    
    for ch in ['01', '02', '03', '04', '07', '08', '09', '10', '11']:
        page.click(f".chapter-nav-item[data-chapter='{ch}']")
        page.wait_for_timeout(1500)
        res = page.evaluate(f'''() => {{
            const sec = document.querySelector(".narrative-section[id*='{ch}']") || document.querySelectorAll(".narrative-section")[parseInt('{ch}', 10) - 1];
            if (!sec) return null;
            const r = sec.getBoundingClientRect();
            const cs = window.getComputedStyle(sec);
            return {{
                ch: '{ch}',
                id: sec.id,
                scrollY: window.scrollY,
                top: Math.round(r.top),
                bottom: Math.round(r.bottom),
                height: Math.round(r.height),
                opacity: cs.opacity,
                display: cs.display,
                visibility: cs.visibility
            }};
        }}''')
        print(res)
    b.close()
