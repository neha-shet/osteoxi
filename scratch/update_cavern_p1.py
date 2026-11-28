# -*- coding: utf-8 -*-
with open('frontend/app.js', 'r', encoding='utf-8') as f:
    content = f.read()

start_marker = '    function createLivingBoneCavern() {'
end_marker = '    function loadSkeletonModel() {'

s_pos = content.find(start_marker)
e_pos = content.find(end_marker)

if s_pos == -1 or e_pos == -1:
    print('Failed to find markers!', s_pos, e_pos)
    exit(1)

new_func = '''    function createLivingBoneCavern() {
        if (!scene) return;
        cavernGroup = new THREE.Group();
        cavernGroup.name = "LivingBoneCavern";
        cavernGroup.visible = true;

        // 1. High-Fidelity Cancellous Bone Textures (Porous Trabecular Sponge Network)
        const textureLoader = new THREE.TextureLoader();
        const trabecularDiffuse = textureLoader.load('assets/images/trabecular_bone_porous.png');
        trabecularDiffuse.wrapS = THREE.RepeatWrapping;
        trabecularDiffuse.wrapT = THREE.RepeatWrapping;
        trabecularDiffuse.repeat.set(5.5, 3.8);

        const trabecularBump = textureLoader.load('assets/images/trabecular_bone_bump.png');
        trabecularBump.wrapS = THREE.RepeatWrapping;
        trabecularBump.wrapT = THREE.RepeatWrapping;
        trabecularBump.repeat.set(5.5, 3.8);

        // 2. Sculpted Organic Trabecular Mineral Bone Cavern (Matching Master Reference Page 2)
        const landscapeGeo = new THREE.PlaneGeometry(8.2, 5.4, 280, 200);
        const pos = landscapeGeo.attributes.position;

        // Deep cavity centers in local geometry space:
        // Main dominant center-left cavity (cx: -0.55, cy: 0.04), matching reference crater
        const cavities = [
            { cx: -0.55, cy: 0.04,  r: 0.90, depth: 1.75 }, // Dominant ruby crater
            { cx: 0.80,  cy: 0.75,  r: 0.65, depth: 1.35 }, // Upper right cavern
            { cx: 0.65,  cy: -0.75, r: 0.60, depth: 1.25 }, // Lower right shelf
            { cx: -0.30, cy: 1.15,  r: 0.50, depth: 1.05 }, // Top crest cavity
            { cx: 1.50,  cy: 0.10,  r: 0.60, depth: 1.15 }  // Far right flank cavity
        ];

        for (let i = 0; i < pos.count; i++) {
            let lx = pos.getX(i);
            let ly = pos.getY(i);

            // Base organic forward arch
            let lz = 0.12 + Math.sin((lx + 1.8) * 0.80) * 0.35 + Math.cos(ly * 0.90) * 0.25;

            // Left edge falloff into deep blackness (for clean editorial negative space)
            if (lx < -0.62) {
                const diff = -0.62 - lx;
                lz -= Math.pow(diff * 2.6, 1.8);
            }

            // Top, bottom, right edge curvature backwards into darkness
            const edgeDistX = Math.max(0, Math.abs(lx) - 2.8);
            const edgeDistY = Math.max(0, Math.abs(ly) - 1.9);
            const edgeDrop = Math.pow(edgeDistX * 1.6, 2.0) + Math.pow(edgeDistY * 2.0, 2.0);
            lz -= edgeDrop * 2.0;

            // Carve deep concave cavities
            for (let c = 0; c < cavities.length; c++) {
                const cav = cavities[c];
                const dx = lx - cav.cx;
                const dy = ly - cav.cy;
                const dist = Math.sqrt(dx * dx + dy * dy);
                if (dist < cav.r) {
                    const normD = dist / cav.r;
                    const depression = cav.depth * Math.pow(Math.cos(normD * (Math.PI * 0.5)), 1.25);
                    lz -= depression;
                }
            }

            // Organic trabecular bridging struts across cavity rim
            const bridge = Math.max(0, Math.cos(lx * 16.0 + ly * 6.0) - 0.72) * 0.05;
            lz += bridge;

            // Spongy bone organic cellular micro-relief
            const poreNoise = Math.sin(lx * 14.0) * Math.cos(ly * 14.0) * 0.016
                            + Math.sin(lx * 28.0) * Math.cos(ly * 28.0) * 0.007;
            lz += poreNoise;

            pos.setXYZ(i, lx, ly, lz);
        }
        landscapeGeo.computeVertexNormals();

        // Realistic warm mineral grey bone material matching Master Reference Page 1 & Page 2
        // Exterior bone remains clearly grey mineral, NOT pink or red!
        const boneMat = new THREE.MeshStandardMaterial({
            color: 0x6e675d,        // Realistic warm mineral ash bone
            roughness: 0.84,        // Matte porous bone relief
            metalness: 0.02,        // Non-metallic mineral
            map: trabecularDiffuse,
            bumpMap: trabecularBump,
            bumpScale: 0.024,       // Microscopic porous relief
            roughnessMap: trabecularBump,
            side: THREE.DoubleSide
        });

        const boneLandscape = new THREE.Mesh(landscapeGeo, boneMat);
        boneLandscape.position.set(0.78, 0.06, 0.0);
        boneLandscape.rotation.set(-0.06, -0.16, 0.02);
        cavernGroup.add(boneLandscape);

        // 3. Faceted Deep Ruby Crystalline Mineral Formations (Master Reference Page 2)
        // Small, restrained, faceted gems and columnar prisms nestled strictly inside cavities
        const crystalGeometries = [
            new THREE.OctahedronGeometry(0.018, 0),
            new THREE.CylinderGeometry(0.007, 0.010, 0.034, 6),
            new THREE.DodecahedronGeometry(0.015, 0),
            new THREE.ConeGeometry(0.009, 0.026, 6)
        ];

        livingBoneCrystals = [];

        // Ruby material: deep blood crimson, sharp specular facets, rich smoldering core (NOT pink!)
        const rubyMat = new THREE.MeshPhysicalMaterial({
            color: 0x82000c,         // Deep blood crimson ruby
            emissive: 0x3d0006,      // Saturated garnet core glow
            emissiveIntensity: 0.65, // Restrained, NOT pink!
            roughness: 0.10,         // Crisp specular facet reflection
            metalness: 0.05,
            clearcoat: 1.0,          // Optical gemstone luster
            clearcoatRoughness: 0.05,
            reflectivity: 0.95,
            transmission: 0.30,      // Subsurface mineral depth
            ior: 1.76                // Real optical ruby IOR
        });

        // Distribute crystals strictly nestled on the sunken floor of the cavities
        const cavitySpecs = [
            { cav: cavities[0], count: 42, maxRadiusNorm: 0.35 }, // Cavity 0 floor (dominant geode)
            { cav: cavities[1], count: 10, maxRadiusNorm: 0.30 }, // Cavity 1 floor
            { cav: cavities[2], count: 8,  maxRadiusNorm: 0.30 }  // Cavity 2 floor
        ];

        cavitySpecs.forEach(({ cav, count, maxRadiusNorm }) => {
            for (let k = 0; k < count; k++) {
                const geo = crystalGeometries[k % crystalGeometries.length].clone();
                const crystal = new THREE.Mesh(geo, rubyMat);

                // Natural clustering tightly inside the concave floor
                let angle = Math.random() * Math.PI * 2;
                let normD = Math.pow(Math.random(), 0.70) * maxRadiusNorm;

                const rad = normD * cav.r;
                const cx = cav.cx + Math.cos(angle) * rad;
                const cy = cav.cy + Math.sin(angle) * rad;

                // Compute exact local bone surface height at (cx, cy)
                let baseSurfaceZ = 0.12 + Math.sin((cx + 1.8) * 0.80) * 0.35 + Math.cos(cy * 0.90) * 0.25;
                if (cx < -0.62) {
                    baseSurfaceZ -= Math.pow((-0.62 - cx) * 2.6, 1.8);
                }
                const depression = cav.depth * Math.pow(Math.cos(normD * (Math.PI * 0.5)), 1.25);
                baseSurfaceZ -= depression;

                // Partially embedded directly in the bone wall (restrained height)
                const cz = baseSurfaceZ + 0.003 + Math.random() * 0.012;

                crystal.position.set(cx, cy, cz);
                crystal.rotation.set(
                    Math.random() * Math.PI * 0.4,
                    Math.random() * Math.PI * 2,
                    Math.random() * Math.PI * 0.4
                );
                const sc = 0.65 + Math.random() * 0.55;
                crystal.scale.set(sc, sc * (0.9 + Math.random() * 0.4), sc);

                crystal.userData = {
                    basePos: crystal.position.clone(),
                    velocity: new THREE.Vector3(0, 0, 0),
                    rotSpeed: new THREE.Vector3(
                        (Math.random() - 0.5) * 0.002,
                        (Math.random() - 0.5) * 0.002,
                        (Math.random() - 0.5) * 0.002
                    ),
                    pulsePhase: Math.random() * Math.PI * 2,
                    pulseSpeed: 1.0 + Math.random() * 0.8,
                    baseScale: sc,
                    baseEmissive: 0.65
                };

                boneLandscape.add(crystal);
                livingBoneCrystals.push(crystal);
            }
        });

        // 4. Directional Surgical Key Light & Confined Cavity Internal Illumination
        const mineralKeyLight = new THREE.DirectionalLight(0xfff2e2, 1.6);
        mineralKeyLight.position.set(2.6, 3.8, 2.0);
        mineralKeyLight.target = boneLandscape;
        cavernGroup.add(mineralKeyLight.target);
        cavernGroup.add(mineralKeyLight);

        // Ambient Fill Light (Maintains deep chiaroscuro contrast)
        const cavernAmbient = new THREE.AmbientLight(0x0c0b0a, 0.40);
        cavernGroup.add(cavernAmbient);

        // Calculate floor Z of Cavity 0 for perfect submerged light placement
        let cav0FloorZ = 0.12 + Math.sin((-0.55 + 1.8) * 0.80) * 0.35 + Math.cos(0.04 * 0.90) * 0.25 - 1.75;

        // Confined deep ruby internal illumination strictly inside Cavity 0
        const mainCavityLight = new THREE.PointLight(0xaa000e, 2.4, 1.35, 2.0);
        mainCavityLight.position.set(-0.55, 0.04, cav0FloorZ + 0.20);
        boneLandscape.add(mainCavityLight);

        const cavityWarmthLight = new THREE.PointLight(0x880008, 1.3, 0.90, 2.0);
        cavityWarmthLight.position.set(-0.55, 0.04, cav0FloorZ + 0.40);
        boneLandscape.add(cavityWarmthLight);

        // Submerged lights inside secondary cavities
        let cav1FloorZ = 0.12 + Math.sin((0.80 + 1.8) * 0.80) * 0.35 + Math.cos(0.75 * 0.90) * 0.25 - 1.35;
        const upperCavityLight = new THREE.PointLight(0xaa000e, 1.2, 0.85, 2.2);
        upperCavityLight.position.set(0.80, 0.75, cav1FloorZ + 0.15);
        boneLandscape.add(upperCavityLight);

        let cav2FloorZ = 0.12 + Math.sin((0.65 + 1.8) * 0.80) * 0.35 + Math.cos(-0.75 * 0.90) * 0.25 - 1.25;
        const lowerCavityLight = new THREE.PointLight(0xaa000e, 1.0, 0.75, 2.2);
        lowerCavityLight.position.set(0.65, -0.75, cav2FloorZ + 0.15);
        boneLandscape.add(lowerCavityLight);

        // 5. Restrained Micro-Ember Motes (Subtle floating flecks inside Cavity 0 only)
        const emberGeo = new THREE.BufferGeometry();
        const emberCount = 50;
        const emberPositions = new Float32Array(emberCount * 3);
        for (let i = 0; i < emberCount; i++) {
            const angle = Math.random() * Math.PI * 2;
            const r = Math.random() * 0.32;
            emberPositions[i * 3 + 0] = -0.55 + Math.cos(angle) * r;
            emberPositions[i * 3 + 1] = 0.04 + Math.sin(angle) * r;
            emberPositions[i * 3 + 2] = cav0FloorZ + 0.05 + Math.random() * 0.35;
        }
        emberGeo.setAttribute('position', new THREE.BufferAttribute(emberPositions, 3));
        const emberMat = new THREE.PointsMaterial({
            color: 0xcc2233,
            size: 0.006,
            transparent: true,
            opacity: 0.50,
            blending: THREE.AdditiveBlending
        });
        livingEmberParticles = new THREE.Points(emberGeo, emberMat);
        boneLandscape.add(livingEmberParticles);

        state.livingBoneCavern = cavernGroup;
        state.crystalMeshes = livingBoneCrystals;
        state.crystalDust = livingEmberParticles;
        state.mainCavityLight = mainCavityLight;
        scene.add(cavernGroup);
    }
'''

content = content[:s_pos] + new_func + '\n' + content[e_pos:]

with open('frontend/app.js', 'w', encoding='utf-8') as f:
    f.write(content)

with open('frontend/investigational_5class/app.js', 'w', encoding='utf-8') as f:
    f.write(content)

print('Updated both app.js files with perfected composition and lighting!')
