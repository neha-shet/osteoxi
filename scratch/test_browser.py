import sys
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    
    page.on("console", lambda msg: print(f"[CONSOLE {msg.type}] {msg.text}"))
    page.on("pageerror", lambda err: print(f"[PAGE ERROR] {err}"))
    
    print("Navigating with domcontentloaded...", flush=True)
    resp = page.goto("http://127.0.0.1:8001/", wait_until="domcontentloaded", timeout=15000)
    print(f"Response status: {resp.status}", flush=True)
    print("Title:", page.title(), flush=True)
    
    print("Waiting for skeleton or loaded screen...", flush=True)
    try:
        page.wait_for_function("() => window.__osteo_xai && window.__osteo_xai.skeletonGroup && window.__osteo_xai.skeletonGroup.children.length > 0", timeout=20000)
        print("Skeleton loaded into scene!", flush=True)
    except Exception as e:
        print("Wait for skeleton notice:", e, flush=True)
        
    sk_info = page.evaluate("""() => {
        if (!window.__osteo_xai) return "NO_OSTEO_XAI";
        const sg = window.__osteo_xai.skeletonGroup;
        return {
            children: sg ? sg.children.length : 0,
            visible: sg ? sg.visible : false,
            camPos: [window.__osteo_xai.camera.position.x, window.__osteo_xai.camera.position.y, window.__osteo_xai.camera.position.z],
            camTarget: [window.__osteo_xai.controls.target.x, window.__osteo_xai.controls.target.y, window.__osteo_xai.controls.target.z]
        };
    }""")
    print("Skeleton Info:", sk_info, flush=True)
    
    page.wait_for_timeout(2000)
    page.screenshot(path="scratch/scene01_test.png")
    print("Saved scratch/scene01_test.png", flush=True)
    
    # Now scroll to Scene 04
    page.evaluate("() => { if (window.scrollToSection) window.scrollToSection('scene-04-upload', true); }")
    page.wait_for_timeout(2000)
    page.screenshot(path="scratch/scene04_test.png")
    print("Saved scratch/scene04_test.png", flush=True)
    browser.close()
