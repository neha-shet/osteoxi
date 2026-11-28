from playwright.sync_api import sync_playwright
import time

scenes = [
    ("01", "scene-01-intro", "scene01_void.png"),
    ("02", "scene-02-framework", "scene02_framework.png"),
    ("03", "scene-03-discovery", "scene03_discovery.png"),
    ("04", "scene-04-upload", "scene04_upload.png"),
    ("06", "scene-06-evidence", "scene06_evidence.png"),
    ("07", "scene-07-prediction", "scene07_prediction.png"),
    ("08", "scene-08-gradcampp", "scene08_gradcampp.png"),
    ("09", "scene-09-multi-xai", "scene09_multi_xai.png"),
    ("10", "scene-10-connection", "scene10_connection.png"),
    ("11", "scene-11-cases", "scene11_cases.png"),
    ("12", "scene-12-research", "scene12_research.png"),
    ("13", "scene-13-conclusion", "scene13_conclusion.png")
]

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={'width': 1920, 'height': 1080})
    page.goto('http://127.0.0.1:8001/', wait_until='networkidle')
    page.wait_for_timeout(3000)

    for ch, sid, fname in scenes:
        # First ensure element exists
        exists = page.evaluate(f"() => !!document.getElementById('{sid}')")
        if not exists:
            print(f"[{sid}] DOES NOT EXIST IN DOM")
            continue
            
        # Scroll using Lenis or scrollIntoView
        page.evaluate(f"""() => {{
            const el = document.getElementById('{sid}');
            el.scrollIntoView({{ behavior: 'instant', block: 'start' }});
            if (window.lenis) {{
                window.lenis.scrollTo(el, {{ immediate: true, offset: 0 }});
            }}
        }}""")
        page.wait_for_timeout(1000)
        
        # Check computed styles & rect
        info = page.evaluate(f"""() => {{
            const el = document.getElementById('{sid}');
            const rect = el.getBoundingClientRect();
            const cs = window.getComputedStyle(el);
            return {{
                top: Math.round(rect.top),
                height: Math.round(rect.height),
                opacity: cs.opacity,
                display: cs.display,
                visibility: cs.visibility,
                scrollY: window.scrollY
            }};
        }}""")
        
        path = f"scratch/final_qa_artifacts/v2_{fname}"
        page.screenshot(path=path)
        print(f"Scene {ch} ({sid}): {info} -> saved {path}")

    b.close()
