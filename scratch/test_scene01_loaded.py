import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    print("Navigating to http://127.0.0.1:8001/ ...")
    page.goto('http://127.0.0.1:8001/', wait_until='networkidle')
    
    # Wait until skeleton is fully loaded into Three.js scene
    print("Waiting for skeleton model to load...")
    page.wait_for_function("() => window.__osteo_xai && window.__osteo_xai.skeletonGroup && window.__osteo_xai.skeletonGroup.children.length > 0", timeout=30000)
    print("Skeleton model loaded!")
    
    # Wait for curtain animation and initial fly-in
    page.wait_for_timeout(2000)
    
    # Take Scene 01 screenshot
    page.screenshot(path="scratch/final_qa_artifacts/clean_scene01_void_loaded.png")
    print("Saved scratch/final_qa_artifacts/clean_scene01_void_loaded.png")
    
    browser.close()
