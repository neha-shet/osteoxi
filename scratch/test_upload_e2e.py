import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-gpu'])
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    
    t0 = time.time()
    page.goto('http://127.0.0.1:8001/', wait_until='commit', timeout=15000)
    print(f'Committed in {time.time() - t0:.2f}s', flush=True)
    page.wait_for_timeout(3500)
    
    # Hide loader
    page.evaluate("""() => {
        const ls = document.getElementById('loading-screen');
        if (ls) ls.style.display = 'none';
        const co = document.getElementById('curtain-overlay');
        if (co) co.style.display = 'none';
    }""")
    page.wait_for_timeout(500)
    
    # Scroll to Phase 02
    page.evaluate("window.__osteo_xai.scrollToSection('phase-02-intake');")
    page.wait_for_timeout(1500)
    
    # Upload knee radiograph file
    input_file = 'frontend/investigational_5class/assets/images/knee_ap_radiograph.png'
    file_input = page.locator('#hero-file-input')
    file_input.set_input_files(input_file)
    print('File selected via #hero-file-input', flush=True)
    page.wait_for_timeout(1500)
    
    # Screenshot Phase 02 preview state with selected radiograph
    page.screenshot(path='scratch/fresh_screenshots/p02_preview_state.png')
    print('Captured Phase 02 preview state to scratch/fresh_screenshots/p02_preview_state.png', flush=True)
    
    browser.close()
    print('Upload test completed successfully!', flush=True)
