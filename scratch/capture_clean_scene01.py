import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    print("Navigating to http://127.0.0.1:8001/ ...")
    page.goto('http://127.0.0.1:8001/', wait_until='domcontentloaded')
    
    # Wait until skeleton is loaded and loading screen is dismissed
    print("Waiting for workstation to initialize...")
    page.wait_for_function("() => window.__osteo_xai && window.__osteo_xai.skeletonGroup && window.__osteo_xai.skeletonGroup.children.length > 0 && document.getElementById('loading-screen').classList.contains('loaded')", timeout=15000)
    
    # Wait 2 seconds for curtain opening and camera positioning
    page.wait_for_timeout(2000)
    
    # Ensure chapter 1 camera view
    page.evaluate("() => { if (window.__osteo_xai && window.__osteo_xai.cameraWaypoints) { window.__osteo_xai.camera.position.copy(window.__osteo_xai.cameraWaypoints.scene01.pos); window.__osteo_xai.controls.target.copy(window.__osteo_xai.cameraWaypoints.scene01.target); window.__osteo_xai.controls.update(); } }")
    page.wait_for_timeout(1000)
    
    path = "scratch/final_qa_artifacts/clean_scene01_void.png"
    page.screenshot(path=path)
    print(f"Captured {path} successfully!")
    
    browser.close()
