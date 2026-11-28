import os
import time
from playwright.sync_api import sync_playwright

os.makedirs('scratch/fresh_screenshots', exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-gpu'])
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    
    t0 = time.time()
    print("Navigating to http://127.0.0.1:8001/ ...", flush=True)
    page.goto('http://127.0.0.1:8001/', wait_until='commit', timeout=15000)
    print(f'Committed in {time.time() - t0:.2f}s', flush=True)
    
    # Wait for Three.js initialization and scene creation
    page.wait_for_timeout(4000)
    
    # Remove loader and curtain from DOM completely
    page.evaluate("""() => {
        const ls = document.getElementById('loading-screen');
        if (ls) ls.remove();
        const co = document.getElementById('curtain-overlay');
        if (co) co.remove();
    }""")
    page.wait_for_timeout(1000)
    
    # Capture Phase 01 pristine view
    p1_path = 'scratch/fresh_screenshots/p01_living_bone_cavern.png'
    page.screenshot(path=p1_path)
    print(f'Phase 01 screenshot saved to {p1_path}', flush=True)
    
    # Move mouse pointer over the bone cavern and particles to demonstrate 3D particle swirl & parallax
    print("Moving cursor over bone cavern (Lando Norris interaction test)...", flush=True)
    page.mouse.move(1250, 520)
    page.wait_for_timeout(400)
    page.mouse.move(1380, 480)
    page.wait_for_timeout(500)
    
    p1_interactive_path = 'scratch/fresh_screenshots/p01_interactive_swarm.png'
    page.screenshot(path=p1_interactive_path)
    print(f'Phase 01 interactive screenshot saved to {p1_interactive_path}', flush=True)
    
    # Scroll to Phase 02 Intake
    print("Scrolling to Phase 02 Intake...", flush=True)
    page.evaluate("""() => {
        if (window.__osteo_xai && window.__osteo_xai.scrollToSection) {
            window.__osteo_xai.scrollToSection('phase-02-intake');
        } else {
            const p2 = document.getElementById('phase-02-intake');
            if (p2) p2.scrollIntoView({ behavior: 'instant' });
            document.body.classList.add('phase-02-active');
        }
    }""")
    page.wait_for_timeout(2000)
    
    # Capture Phase 02 empty upload state (clean view)
    p2_path = 'scratch/fresh_screenshots/p02_living_bone_cavern.png'
    page.screenshot(path=p2_path)
    print(f'Phase 02 screenshot saved to {p2_path}', flush=True)
    
    # Test uploading a radiograph
    input_file = 'frontend/assets/images/knee_ap_radiograph.png'
    if os.path.exists(input_file):
        print(f"Testing radiograph file selection from {input_file}...", flush=True)
        page.locator('#hero-file-input').set_input_files(input_file)
        page.wait_for_timeout(1500)
        p2_uploaded = 'scratch/fresh_screenshots/p02_uploaded_preview.png'
        page.screenshot(path=p2_uploaded)
        print(f'Phase 02 uploaded screenshot saved to {p2_uploaded}', flush=True)
    
    browser.close()
    print('All visual verification captures completed successfully!', flush=True)
