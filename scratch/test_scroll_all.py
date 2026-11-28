from playwright.sync_api import sync_playwright

test_scenes = [
    'scene-02-framework',
    'scene-03-discovery',
    'scene-04-upload',
    'scene-06-evidence',
    'scene-07-prediction',
    'scene-08-gradcampp',
    'scene-09-multi-xai',
    'scene-10-connection',
    'scene-11-cases',
    'scene-12-research',
    'scene-13-conclusion'
]

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={'width': 1920, 'height': 1080})
    page.goto('http://127.0.0.1:8001/', wait_until='networkidle')
    page.wait_for_timeout(2000)

    for sid in test_scenes:
        page.evaluate(f"() => window.__osteo_xai.scrollToSection('{sid}')")
        page.wait_for_timeout(1500)
        res = page.evaluate(f"""() => {{
            const el = document.getElementById('{sid}');
            return {{
                sid: '{sid}',
                scrollY: window.scrollY,
                rectTop: Math.round(el.getBoundingClientRect().top)
            }};
        }}""")
        print(res)

    b.close()
