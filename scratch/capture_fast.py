import os
import time
from playwright.sync_api import sync_playwright

os.makedirs('scratch/fresh_screenshots', exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-gpu'])
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    t0 = time.time()
    page.goto('http://127.0.0.1:8001/', wait_until='load', timeout=20000)
    print(f'Loaded in {time.time() - t0:.2f}s', flush=True)
    
    # Wait for Three.js initialization and curtain / loader animation to complete naturally
    page.wait_for_timeout(4000)
    
    # Ensure loader element is completely removed from display
    page.evaluate("""() => {
        const ls = document.getElementById('loading-screen') || document.querySelector('.loading-screen');
        if (ls) ls.style.display = 'none';
        const co = document.getElementById('curtain-overlay') || document.querySelector('.curtain-overlay');
        if (co) co.style.display = 'none';
    }""")
    page.wait_for_timeout(500)
    
    # Move mouse pointer over the bone cavity to demonstrate 3D particle swirl
    page.mouse.move(1120, 520)
    page.wait_for_timeout(600)
    
    # Capture Phase 01
    page.screenshot(path='scratch/fresh_screenshots/p01_live_clean.png')
    print('Phase 01 screenshot saved to scratch/fresh_screenshots/p01_live_clean.png', flush=True)
    
    # Scroll to Phase 02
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
    page.screenshot(path='scratch/fresh_screenshots/p02_live_clean.png')
    print('Phase 02 screenshot saved to scratch/fresh_screenshots/p02_live_clean.png', flush=True)
    
    browser.close()
    print('Done capturing fresh screenshots!', flush=True)
