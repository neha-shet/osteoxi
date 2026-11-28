# -*- coding: utf-8 -*-

with open('frontend/app.js', 'r', encoding='utf-8') as f:
    code = f.read()

# Locate crystal generation in createLivingBoneCavern
start_token = "// 3. Faceted Deep Ruby 3D Crystalline Formations Inside Cavities"
end_token = "// 4. Directional Surgical Key Light & Confined Cavity Internal Illumination"

s_idx = code.find(start_token)
e_idx = code.find(end_token)

if s_idx == -1 or e_idx == -1:
    print("Markers not found!")
    exit(1)

new_crystal_gen = """// 3. Faceted Deep Ruby 3D Crystalline Formations Inside Cavities (Master Reference Page 1 & 2)
        // Authentic ruby mineral druses nestled inside cavity pockets
        const crystalGeometries = [
            new THREE.OctahedronGeometry(0.042, 0),
            new THREE.TetrahedronGeometry(0.048, 0),
            new THREE.DodecahedronGeometry(0.038, 0),
            new THREE.IcosahedronGeometry(0.040, 0),
            new THREE.ConeGeometry(0.030, 0.09, 5) // Ruby crystal spikes
        ];

        livingBoneCrystals = [];

        // Distribute crystals nestled strictly against the concave cavity hollows
        for (let c = 0; c < cavities.length; c++) {
            const cav = cavities[c];
            const countInCavity = c === 0 ? 95 : 36;

            for (let k = 0; k < countInCavity; k++) {
                const geo = crystalGeometries[(c + k) % crystalGeometries.length].clone();
                // Deep saturated ruby mineral material: rich crimson base, sharp specular facet gleam, internal glow
                const mat = new THREE.MeshPhysicalMaterial({
                    color: 0xaa0614,        // Deep crimson ruby mineral
                    emissive: 0x770008,     // Saturated ruby core glow (not pink)
                    emissiveIntensity: 1.6 + Math.random() * 0.8,
                    roughness: 0.18,
                    metalness: 0.20,
                    clearcoat: 1.0,
                    clearcoatRoughness: 0.08,
                    reflectivity: 0.9,
                    transparent: false
                });

                const crystal = new THREE.Mesh(geo, mat);
                const angle = Math.random() * Math.PI * 2;
                const normD = Math.pow(Math.random(), 0.65) * 0.85; // denser towards center of cavity
                const rad = normD * cav.r;
                const cx = cav.cx + Math.cos(angle) * rad;
                const cy = cav.cy + Math.sin(angle) * rad;

                // Compute exact local bone surface height at (cx, cy)
                let baseSurfaceZ = -0.18 + Math.sin((cx + 2.5) * 0.85) * 0.35 + Math.cos(cy * 0.95) * 0.22;
                const depression = cav.depth * Math.cos(normD * (Math.PI * 0.5));
                baseSurfaceZ -= depression;

                // Nestled securely on the cavity surface wall
                const cz = baseSurfaceZ + 0.02 + Math.random() * 0.06;

                crystal.position.set(cx, cy, cz);
                crystal.rotation.set(Math.random() * Math.PI, Math.random() * Math.PI, Math.random() * Math.PI);
                const sc = 0.55 + Math.random() * 0.70;
                crystal.scale.set(sc, sc * (0.9 + Math.random() * 0.5), sc);

                crystal.userData = {
                    basePos: crystal.position.clone(),
                    velocity: new THREE.Vector3(0, 0, 0),
                    rotSpeed: new THREE.Vector3(
                        (Math.random() - 0.5) * 0.014,
                        (Math.random() - 0.5) * 0.014,
                        (Math.random() - 0.5) * 0.014
                    ),
                    pulsePhase: Math.random() * Math.PI * 2,
                    pulseSpeed: 1.6 + Math.random() * 1.4,
                    baseScale: sc,
                    baseEmissive: mat.emissiveIntensity
                };

                boneLandscape.add(crystal);
                livingBoneCrystals.push(crystal);
            }
        }

        """

code = code[:s_idx] + new_crystal_gen + code[e_idx:]

with open('frontend/app.js', 'w', encoding='utf-8') as f:
    f.write(code)

print("Saved updated ruby crystals in frontend/app.js!")
