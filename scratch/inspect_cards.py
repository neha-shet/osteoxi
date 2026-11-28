from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={'width': 1920, 'height': 1080})
    page.goto('http://127.0.0.1:8001/', wait_until='networkidle')
    page.wait_for_timeout(2500)

    # Let's inspect scene-03-discovery directly
    page.evaluate("() => window.__osteo_xai.scrollToSection('scene-03-discovery')")
    page.wait_for_timeout(1500)
    
    details = page.evaluate("""() => {
        const s3 = document.getElementById('scene-03-discovery');
        const card = s3.querySelector('.discovery-content-card');
        const cardCs = card ? window.getComputedStyle(card) : null;
        const allChildren = Array.from(s3.querySelectorAll('*')).map(el => ({
            tag: el.tagName,
            cls: el.className,
            opacity: window.getComputedStyle(el).opacity,
            visibility: window.getComputedStyle(el).visibility,
            display: window.getComputedStyle(el).display,
            rect: el.getBoundingClientRect()
        }));
        return {
            card: card ? {
                opacity: cardCs.opacity,
                visibility: cardCs.visibility,
                rect: card.getBoundingClientRect(),
                transform: cardCs.transform
            } : null,
            childCount: allChildren.length,
            childrenSample: allChildren.slice(0, 8)
        };
    }""")
    print("Scene 03 details:", details)

    # Take screenshot of scene 03
    page.screenshot(path="scratch/final_qa_artifacts/test_s3.png")

    # Let's do the same for scene-06-evidence
    page.evaluate("() => window.__osteo_xai.scrollToSection('scene-06-evidence')")
    page.wait_for_timeout(1500)
    details6 = page.evaluate("""() => {
        const s6 = document.getElementById('scene-06-evidence');
        const card = s6.querySelector('.evidence-workbench') || s6.firstElementChild;
        const cardCs = card ? window.getComputedStyle(card) : null;
        return {
            card: card ? {
                opacity: cardCs.opacity,
                visibility: cardCs.visibility,
                rect: card.getBoundingClientRect(),
                transform: cardCs.transform
            } : null
        };
    }""")
    print("Scene 06 details:", details6)
    page.screenshot(path="scratch/final_qa_artifacts/test_s6.png")

    b.close()
