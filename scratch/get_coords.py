from playwright.sync_api import sync_playwright
import pprint

with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={'width': 1920, 'height': 1080})
    page.goto('http://127.0.0.1:8001/', wait_until='domcontentloaded', timeout=60000)
    page.wait_for_function("() => document.getElementById('loading-screen') && document.getElementById('loading-screen').classList.contains('loaded')", timeout=30000)
    page.wait_for_timeout(2000)
    res = page.evaluate("""() => {
        const ox = window.__osteo_xai;
        const legMeshes = [];
        if (ox.skeletonGroup) {
            ox.skeletonGroup.traverse(c => {
                if (c.isMesh) {
                    const n = (c.name || "").toLowerCase();
                    if (n.includes("femur") || n.includes("tibia") || n.includes("patella") || n.includes("fibula")) {
                        const box = new THREE.Box3().setFromObject(c);
                        const center = box.getCenter(new THREE.Vector3());
                        legMeshes.push({
                            name: c.name,
                            center: { x: center.x, y: center.y, z: center.z },
                            min: { x: box.min.x, y: box.min.y, z: box.min.z },
                            max: { x: box.max.x, y: box.max.y, z: box.max.z }
                        });
                    }
                }
            });
        }
        return legMeshes;
    }""")
    pprint.pprint(res)
    b.close()
