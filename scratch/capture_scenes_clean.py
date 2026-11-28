from playwright.sync_api import sync_playwright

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

print("Launching Playwright Chromium...", flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={'width': 1920, 'height': 1080})
    print("Navigating to http://127.0.0.1:8001/ ...", flush=True)
    page.goto('http://127.0.0.1:8001/', wait_until='domcontentloaded', timeout=60000)
    print("Page DOM loaded. Waiting 4 seconds for 3D model & initialization...", flush=True)
    page.wait_for_timeout(4000)

    for ch, sid, fname in scenes:
        print(f"\n--- Navigating to Scene {ch}: {sid} ---", flush=True)
        page.evaluate(f"() => window.__osteo_xai && window.__osteo_xai.scrollToSection('{sid}')")
        page.wait_for_timeout(1500)

        info = page.evaluate(f"""() => {{
            const el = document.getElementById('{sid}');
            if (!el) return null;
            const r = el.getBoundingClientRect();
            return {{
                top: Math.round(r.top),
                height: Math.round(r.height),
                scrollY: Math.round(window.scrollY),
                activeChapter: window.__osteo_xai ? window.__osteo_xai.state.currentChapterIndex + 1 : null
            }};
        }}""")
        print(f"Viewport Info: {info}", flush=True)

        path = f"scratch/final_qa_artifacts/clean_{fname}"
        page.screenshot(path=path)
        print(f"Captured: {path}", flush=True)

    b.close()
    print("\nAll 12 scenes successfully captured!", flush=True)
