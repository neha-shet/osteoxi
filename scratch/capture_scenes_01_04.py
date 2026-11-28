from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    page.goto("http://127.0.0.1:8001/", wait_until="load", timeout=90000)
    
    # Wait for skeleton to have loaded meshes
    page.wait_for_function("() => window.__osteo_xai && window.__osteo_xai.skeletonGroup && window.__osteo_xai.skeletonGroup.children.length > 0", timeout=30000)
    page.wait_for_timeout(1500)
    
    page.screenshot(path="scratch/scene01_skeleton_rendered.png")
    print("Saved scene 01 with skeleton!", flush=True)
    
    # Scroll to scene 04
    page.evaluate("() => { if (window.scrollToSection) window.scrollToSection('scene-04-upload', true); }")
    page.wait_for_timeout(1500)
    page.screenshot(path="scratch/scene04_workstation_rendered.png")
    print("Saved scene 04 workstation!", flush=True)
    
    browser.close()
