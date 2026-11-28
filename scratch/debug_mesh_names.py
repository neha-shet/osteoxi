from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.goto('http://127.0.0.1:8001/', wait_until='domcontentloaded', timeout=15000)
    pg.wait_for_timeout(4000)
    result = pg.evaluate('''() => {
        const ox = window.__osteo_xai;
        if (!ox || !ox.skeletonGroup) return "no skeleton";
        const meshes = [];
        ox.skeletonGroup.traverse(c => {
            if (c.isMesh) {
                meshes.push({
                    name: c.name,
                    regionKey: c.userData ? c.userData.regionKey : null
                });
            }
        });
        return {
            totalMeshes: meshes.length,
            hipMeshes: meshes.filter(m => m.name.toLowerCase().includes("hip")),
            allPelvis: meshes.filter(m => m.regionKey === "pelvis"),
            statePelvis: ox.state && ox.state.anatomicalMeshes ? ox.state.anatomicalMeshes.pelvis.length : null
        };
    }''')
    print("Evaluation result:", result)
    b.close()
