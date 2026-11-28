from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={'width': 1920, 'height': 1080})
    page.goto('http://127.0.0.1:8001/', wait_until='networkidle')
    page.wait_for_timeout(2000)

    # Check all sections
    sections = [
        "scene-01-intro", "scene-02-framework", "scene-03-discovery",
        "scene-04-upload", "scene-06-evidence", "scene-07-prediction",
        "scene-08-gradcampp", "scene-09-multi-xai", "scene-10-connection",
        "scene-11-cases", "scene-12-research", "scene-13-conclusion"
    ]
    
    for sid in sections:
        page.evaluate(f"() => window.__osteo_xai.scrollToSection('{sid}')")
        page.wait_for_timeout(1000)
        status = page.evaluate(f"""() => {{
            const el = document.getElementById('{sid}');
            if (!el) return {{ error: 'not found' }};
            const r = el.getBoundingClientRect();
            const cs = window.getComputedStyle(el);
            const bodyH = document.body.scrollHeight;
            return {{
                scrollY: window.scrollY,
                rectTop: Math.round(r.top),
                rectBottom: Math.round(r.bottom),
                rectHeight: Math.round(r.height),
                opacity: cs.opacity,
                display: cs.display,
                visibility: cs.visibility,
                children: el.children.length
            }};
        }}""")
        print(f"[{sid}] -> {status}")
        
    b.close()
