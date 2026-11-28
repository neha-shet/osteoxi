import sys
from playwright.sync_api import sync_playwright

API_URL = "http://127.0.0.1:8001"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1600, "height": 900})
    page.goto(f"{API_URL}/", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)

    for ch, sc_id in [("04", "scene-04-upload"), ("05", "scene-05-transition"), ("06", "scene-06-evidence"), ("07", "scene-07-prediction"), ("08", "scene-08-gradcampp")]:
        page.click(f".chapter-nav-item[data-chapter='{ch}']")
        page.wait_for_timeout(1500)
        info = page.evaluate(f"""() => {{
            const el = document.getElementById('{sc_id}');
            if (!el) return {{ error: 'not found' }};
            const r = el.getBoundingClientRect();
            const cs = window.getComputedStyle(el);
            return {{
                id: el.id,
                scrollY: window.scrollY,
                rect: {{ top: r.top, left: r.left, width: r.width, height: r.height }},
                display: cs.display,
                visibility: cs.visibility,
                opacity: cs.opacity,
                bg: cs.backgroundColor
            }};
        }}""")
        print(f"Chapter {ch} ({sc_id}): {info}")

    browser.close()
