import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.goto("http://127.0.0.1:8001", wait_until="domcontentloaded")
    time.sleep(3)
    
    # Evaluate Three.js screen projection
    result = page.evaluate("""() => {
        const testConfigs = [
            { name: "Current", pos: [0.20, -0.25, 1.75], target: [1.38, -0.32, 0.0] },
            { name: "Shift 1", pos: [1.20, -0.25, 1.75], target: [1.20, -0.32, 0.0] },
            { name: "Shift 2", pos: [1.35, -0.26, 1.75], target: [1.35, -0.32, 0.0] },
            { name: "Shift 3", pos: [1.45, -0.26, 1.75], target: [1.45, -0.32, 0.0] },
            { name: "Shift 4", pos: [1.55, -0.26, 1.75], target: [1.55, -0.32, 0.0] },
            { name: "Shift 5", pos: [1.60, -0.26, 1.75], target: [1.60, -0.32, 0.0] },
            { name: "Shift 6", pos: [1.65, -0.26, 1.75], target: [1.65, -0.32, 0.0] },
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
