import json
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    
    console_logs = []
    page.on("console", lambda m: console_logs.append(f"[{m.type}] {m.text}"))
    page.on("pageerror", lambda e: console_logs.append(f"[PAGE ERROR] {e}"))
    
    print("Navigating to http://127.0.0.1:8001/ ...")
    page.goto('http://127.0.0.1:8001/', wait_until='domcontentloaded')
    
    # Wait 8 seconds
    page.wait_for_timeout(8000)
    
    info = page.evaluate("""() => {
        return {
            hasOsteo: typeof window.__osteo_xai !== 'undefined',
            hasScene: window.__osteo_xai && !!window.__osteo_xai.scene,
            hasSkeletonGroup: window.__osteo_xai && !!window.__osteo_xai.skeletonGroup,
            skeletonChildren: window.__osteo_xai && window.__osteo_xai.skeletonGroup ? window.__osteo_xai.skeletonGroup.children.length : -1,
            sceneChildrenCount: window.__osteo_xai && window.__osteo_xai.scene ? window.__osteo_xai.scene.children.length : -1,
            sceneChildrenTypes: window.__osteo_xai && window.__osteo_xai.scene ? window.__osteo_xai.scene.children.map(c => c.type + ':' + (c.name || 'unnamed')) : [],
            loaderText: document.getElementById('loader-status-text') ? document.getElementById('loader-status-text').textContent : null,
            loadingClass: document.getElementById('loading-screen') ? document.getElementById('loading-screen').className : null
        };
    }""")
    print("PAGE DIAGNOSTIC INFO:")
    print(json.dumps(info, indent=2))
    print("\nCONSOLE LOGS:")
    for log in console_logs:
        print(log)
        
    browser.close()
