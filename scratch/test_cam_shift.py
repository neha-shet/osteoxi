from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={'width': 1920, 'height': 1080})
    page.goto('http://127.0.0.1:8001/', wait_until='networkidle')
    page.wait_for_timeout(2500)

    # Test camera position in Scene 01
    page.evaluate("""() => {
        // Move camera to place skeleton on the right side
        const cam = window.__osteo_xai.camera;
        const ctrl = window.__osteo_xai.controls;
        cam.position.set(-0.75, 0.12, 4.1);
        ctrl.target.set(-0.25, 0.08, 0);
        ctrl.update();
    }""")
    page.wait_for_timeout(800)
    page.screenshot(path="scratch/final_qa_artifacts/test_scene01_shifted.png")
    print("Captured test_scene01_shifted.png")
    b.close()
