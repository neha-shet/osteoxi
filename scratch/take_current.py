from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-gpu'])
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    page.goto('http://127.0.0.1:8001/', wait_until='commit', timeout=60000)
    page.wait_for_selector('#phase-01-hero', timeout=30000)
    page.wait_for_timeout(3000)
    page.screenshot(path='scratch/current_render_p01.png')
    page.evaluate("document.getElementById('phase-02-intake').scrollIntoView({behavior: 'instant'})")
    page.wait_for_timeout(2000)
    page.screenshot(path='scratch/current_render_p02.png')
    browser.close()
print('SUCCESS!')
