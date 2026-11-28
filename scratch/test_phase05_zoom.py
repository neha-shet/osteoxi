import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.goto("http://127.0.0.1:8001", wait_until="domcontentloaded")
    time.sleep(3)
    
    result = page.evaluate("""() => {
        const testConfigs = [
            { name: "Z=1.40, X=1.15", pos: [1.15, -0.26, 1.40], target: [1.15, -0.32, 0.0] },
            { name: "Z=1.40, X=1.20", pos: [1.20, -0.26, 1.40], target: [1.20, -0.32, 0.0] },
            { name: "Z=1.35, X=1.12", pos: [1.12, -0.26, 1.35], target: [1.12, -0.32, 0.0] },
            { name: "Z=1.35, X=1.18", pos: [1.18, -0.26, 1.35], target: [1.18, -0.32, 0.0] },
            { name: "Z=1.30, X=1.10", pos: [1.10, -0.26, 1.30], target: [1.10, -0.32, 0.0] },
        ];
        
        const knee = new THREE.Vector3(0.38, -0.33, 0.05);
        const cam = new THREE.PerspectiveCamera(45, 1920/1080, 0.05, 50);
        
        return testConfigs.map(c => {
            cam.position.set(c.pos[0], c.pos[1], c.pos[2]);
            cam.lookAt(new THREE.Vector3(c.target[0], c.target[1], c.target[2]));
            cam.updateMatrixWorld();
            cam.updateProjectionMatrix();
            
            const p = knee.clone().project(cam);
            const sx = (p.x * 0.5 + 0.5) * 1920;
            const sy = (-(p.y * 0.5) + 0.5) * 1080;
            return { name: c.name, pos: c.pos, target: c.target, sx, sy };
        });
    }""")
    for r in result:
        print(f"{r['name']}: pos={r['pos']}, target={r['target']} => screen X={r['sx']:.1f}px, Y={r['sy']:.1f}px")
    browser.close()
