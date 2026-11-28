import os
import time
from playwright.sync_api import sync_playwright

print("Starting Playwright capture...", flush=True)
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-gpu'])
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    
    print("Navigating to http://127.0.0.1:8001/ ...", flush=True)
    page.goto('http://127.0.0.1:8001/', wait_until='domcontentloaded', timeout=30000)
    
    print("Waiting 3s for loading screen to clear and scene to render...", flush=True)
    page.wait_for_timeout(3500)
    
    # Hide loading screen if still persisting
    page.evaluate("""() => {
        const ls = document.getElementById('loading-screen');
        if (ls) ls.classList.add('loaded');
        const co = document.getElementById('curtain-overlay');
        if (co) co.classList.add('curtain-open');
    }""")
    page.wait_for_timeout(1000)
    
    print("Taking Phase 01 screenshot...", flush=True)
    os.makedirs('scratch/fresh_screenshots', exist_ok=True)
    page.screenshot(path='scratch/fresh_screenshots/fresh_phase01.png')
    print("Phase 01 captured: scratch/fresh_screenshots/fresh_phase01.png", flush=True)
    
    # Move mouse around to trigger Lando Norris particle physics and take screenshot of swirling particles!
    print("Triggering Lando Norris particle interaction with pointer...", flush=True)
    page.mouse.move(960, 540)
    page.wait_for_timeout(500)
    page.mouse.move(1200, 500)
    page.wait_for_timeout(500)
    page.mouse.move(1350, 480)
    page.wait_for_timeout(600)
    page.screenshot(path='scratch/fresh_screenshots/fresh_phase01_particle_interaction.png')
    print("Phase 01 with particle swirl captured!", flush=True)
    
    # Scroll to Phase 02
    print("Transitioning to Phase 02...", flush=True)
    page.evaluate("""() => {
        if (window.__osteo_xai && window.__osteo_xai.scrollToSection) {
            window.__osteo_xai.scrollToSection('phase-02-intake');
        } else {
            const p2 = document.getElementById('phase-02-intake');
            if (p2) p2.scrollIntoView({ behavior: 'smooth' });
        }
    }""")
    page.wait_for_timeout(2500)
    page.screenshot(path='scratch/fresh_screenshots/fresh_phase02.png')
    print("Phase 02 captured: scratch/fresh_screenshots/fresh_phase02.png", flush=True)
    
    browser.close()
    print("Done!", flush=True)
