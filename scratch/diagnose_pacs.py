from playwright.sync_api import sync_playwright
import pprint

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={'width': 1920, 'height': 1080})
    page.goto('http://127.0.0.1:8001/', wait_until='domcontentloaded')
    page.wait_for_function("() => document.getElementById('loading-screen') && document.getElementById('loading-screen').classList.contains('loaded')", timeout=30000)
    page.evaluate("() => window.__osteo_xai && window.__osteo_xai.scrollToSection('scene-05-xray')")
    page.wait_for_timeout(2000)
    el = page.locator(".tool-btn.wl-btn[data-wl='bone']")
    print('Count:', el.count())
    print('Is visible:', el.is_visible())
    info = page.evaluate('''() => {
        const btn = document.querySelector(".tool-btn.wl-btn[data-wl='bone']");
        if (!btn) return 'btn not found';
        let cur = btn;
        let chain = [];
        while (cur && cur !== document.body) {
            const cs = window.getComputedStyle(cur);
            const r = cur.getBoundingClientRect();
            chain.push({
                tag: cur.tagName,
                id: cur.id,
                cls: cur.className,
                display: cs.display,
                visibility: cs.visibility,
                opacity: cs.opacity,
                rect: {top: r.top, bottom: r.bottom, left: r.left, right: r.right, width: r.width, height: r.height}
            });
            cur = cur.parentElement;
        }
        return chain;
    }''')
    pprint.pprint(info)
    b.close()
