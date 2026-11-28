from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={'width': 1920, 'height': 1080})
    failed_reqs = []
    page.on('requestfailed', lambda req: failed_reqs.append((req.url, req.failure)))
    page.goto('http://127.0.0.1:8001/', wait_until='load')
    page.wait_for_timeout(2000)
    bg1 = page.evaluate('() => window.getComputedStyle(document.getElementById("scene-01-void")).backgroundImage')
    bg9 = page.evaluate('() => window.getComputedStyle(document.getElementById("scene-09-connect")).backgroundImage')
    print('Scene 01 bg:', bg1)
    print('Scene 09 bg:', bg9)
    print('Failed reqs count:', len(failed_reqs))
    for f in failed_reqs:
        print('Failed:', f)
    b.close()
