from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    page.on("console", lambda msg: print(f"[CONSOLE {msg.type}] {msg.text}", flush=True))
    page.on("pageerror", lambda err: print(f"[PAGE ERROR] {err}", flush=True))
    
    page.goto("http://127.0.0.1:8001/", wait_until="load", timeout=90000)
    page.wait_for_timeout(4000)
    
    info = page.evaluate("""() => {
        const ox = window.__osteo_xai;
        if (!ox) return "NO_OX";
        const sg = ox.skeletonGroup;
        let meshCount = 0;
        let boxInfo = null;
        if (sg) {
            sg.traverse(c => { if (c.isMesh) meshCount++; });
            const box = new THREE.Box3().setFromObject(sg);
            boxInfo = {
                min: [box.min.x, box.min.y, box.min.z],
                max: [box.max.x, box.max.y, box.max.z],
                size: [box.max.x - box.min.x, box.max.y - box.min.y, box.max.z - box.min.z]
            };
        }
        return {
            skeletonGroupExists: !!sg,
            visible: sg ? sg.visible : false,
            childrenCount: sg ? sg.children.length : 0,
            meshCount: meshCount,
            boxInfo: boxInfo,
            camPos: [ox.camera.position.x, ox.camera.position.y, ox.camera.position.z],
            camTarget: [ox.controls.target.x, ox.controls.target.y, ox.controls.target.z]
        };
    }""")
    print("Skeleton debug info:", info, flush=True)
    browser.close()
