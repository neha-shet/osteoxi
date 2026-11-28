import sys
import time
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(line_buffering=True)
print("[Test] Testing evaluateImage end-to-end...", flush=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})

    page.on("console", lambda msg: print(f"[Browser Console] {msg.type}: {msg.text}", flush=True))
    page.on("pageerror", lambda err: print(f"[Browser PageError] {err}", flush=True))

    page.add_init_script("""
        try {
            if (window.FontFaceSet) {
                Object.defineProperty(FontFaceSet.prototype, 'ready', {
                    get: () => Promise.resolve(),
                    configurable: true
                });
                Object.defineProperty(FontFaceSet.prototype, 'status', {
                    get: () => 'loaded',
                    configurable: true
                });
            }
        } catch (e) {}
    """)

    page.route(lambda url: "fonts.googleapis" in url or "fonts.gstatic" in url, lambda route: route.fulfill(
        status=200, content_type="text/css", body="/* mock */"
    ))

    page.goto("http://127.0.0.1:8001/ui/index.html", wait_until="load", timeout=25000)
    time.sleep(3)

    # Clean overlays
    page.evaluate("""() => {
        const ls = document.getElementById('loading-screen'); if (ls) ls.remove();
        const c = document.getElementById('curtain-overlay'); if (c) c.remove();
        const s = document.getElementById('scene-transition-shutter'); if (s) s.remove();
    }""")

    # Call evaluateImage with osteosarcoma_sample.png
    print("[Test] Evaluating osteosarcoma_sample.png...", flush=True)
    eval_res = page.evaluate("""async () => {
        const resp = await fetch('assets/sample_cases/osteosarcoma_sample.png');
        const blob = await resp.blob();
        const file = new File([blob], 'osteosarcoma_sample.png', { type: 'image/png' });
        await window.__osteo_xai.evaluateImage(file);
        
        return {
            predClass: window.__osteo_xai.state.predictions?.predicted_class,
            conf: window.__osteo_xai.state.predictions?.confidence,
            badge: document.getElementById('pred-confidence-badge')?.textContent,
            score: document.getElementById('p05-confidence-score')?.textContent,
            valOsteo: document.getElementById('val-osteosarcoma')?.textContent
        };
    }""")
    print(f"[Test] Eval result: {eval_res}", flush=True)

    # Wait 3s for multi-XAI background prefetch to complete
    time.sleep(4)

    p08_res = page.evaluate("""() => {
        const art = document.getElementById('p08-anatomy-art');
        const overlay = document.getElementById('p08-anatomy-overlay');
        const callout = document.getElementById('p08-callout-site');
        return {
            artSrc: art ? art.src.substring(0, 40) : null,
            overlaySrc: overlay ? overlay.src.substring(0, 40) : null,
            overlayDisplay: overlay ? overlay.style.display : null,
            callout: callout ? callout.textContent : null
        };
    }""")
    print(f"[Test] Phase 08 PACS State: {p08_res}", flush=True)

    p09_res = page.evaluate("""() => {
        const title = document.getElementById('p09-pred-title');
        const desc = document.getElementById('p09-pred-desc');
        return {
            title: title ? title.textContent : null,
            desc: desc ? desc.textContent : null
        };
    }""")
    print(f"[Test] Phase 09 Clinical Pathway: {p09_res}", flush=True)

    browser.close()
