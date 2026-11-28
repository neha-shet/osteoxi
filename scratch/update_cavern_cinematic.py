# -*- coding: utf-8 -*-

with open('frontend/app.js', 'r', encoding='utf-8') as f:
    code = f.read()

start_marker = "function createLivingBoneCavern() {"
end_marker = "function loadSkeletonModel() {"

s_idx = code.find(start_marker)
e_idx = code.find(end_marker)

if s_idx == -1 or e_idx == -1:
    print("Markers not found!")
    exit(1)

new_cavern_func = """function createLivingBoneCavern() {
        if (!scene) return;
        cavernGroup = new THREE.Group();
        cavernGroup.name = "LivingBoneCavern";
        cavernGroup.visible = true;

        // 1. Procedural Fine Cancellous Bone Lattice (Smooth porous trabeculae without white dots)
        const bumpCanvas = document.createElement('canvas');
        bumpCanvas.width = 1024;
        bumpCanvas.height = 1024;
        const bCtx = bumpCanvas.getContext('2d');
        const imgData = bCtx.createImageData(1024, 1024);
        const data = imgData.data;

        for (let y = 0; y < 1024; y++) {
            const ny = y / 1024;
            for (let x = 0; x < 1024; x++) {
                const nx = x / 1024;
                const v1 = Math.sin(nx * 42.0 + Math.sin(ny * 32.0));
                const v2 = Math.cos(ny * 46.0 + Math.sin(nx * 36.0));
                const v3 = Math.sin((nx + ny) * 84.0) * 0.45;
                const v4 = Math.sin((nx - ny) * 112.0) * 0.25;
                let lattice = (v1 + v2 + v3 + v4) * 0.35 + 0.5;
                lattice = Math.pow(Math.max(0, Math.min(1, lattice)), 1.7);
                const val = Math.floor(40 + lattice * 130);
                const idx = (y * 1024 + x) * 4;
                data[idx] = val;                     // Warm mineral grey
                data[idx + 1] = Math.floor(val * 0.93);
                data[idx + 2] = Math.floor(val * 0.85);
                data[idx + 3] = 255;
            }
        }
        bCtx.putImageData(imgData, 0, 0);

        const trabecularTex = new THREE.CanvasTexture(bumpCanvas);
        trabecularTex.wrapS = THREE.RepeatWrapping;
        trabecularTex.wrapT = THREE.RepeatWrapping;
        trabecularTex.repeat.set(4, 3);
        trabecularTex.needsUpdate = true;

        // 2. Sculpted Organic Trabecular Mineral Bone Cavern (Smooth arching geometry)
        const landscapeGeo = new THREE.PlaneGeometry(6.0, 4.2, 220, 160);
        const pos = landscapeGeo.attributes.position;

        // Deep cavity centers in local geometry space:
        const cavities = [
            { cx: -0.65, cy: -0.05, r: 0.95, depth: 1.65 },  // Dominant center cavity
            { cx: 0.65,  cy: 0.75,  r: 0.75, depth: 1.30 },  // Upper right cavity
            { cx: 0.50,  cy: -0.80, r: 0.70, depth: 1.20 },  // Lower right cavity
            { cx: -0.45, cy: 1.05,  r: 0.55, depth: 0.95 },  // Top crest cavity
            { cx: 1.35,  cy: 0.05,  r: 0.75, depth: 1.15 }   // Far right flank cavity
        ];

        for (let i = 0; i < pos.count; i++) {
            let lx = pos.getX(i);
            let ly = pos.getY(i);

            // Base organic curved bone surface
            let lz = -0.18 + Math.sin((lx + 2.5) * 0.85) * 0.35 + Math.cos(ly * 0.95) * 0.22;

            // Smooth steep drop at the left edge (lx < -1.15) for clean negative space
            if (lx < -1.10) {
                const diff = -1.10 - lx;
                lz -= Math.pow(diff * 3.8, 1.8);
            }

            // Organic edge curvature backwards into deep darkness (no sharp rectangle edges!)
            const edgeDistX = Math.max(0, Math.abs(lx) - 1.8);
            const edgeDistY = Math.max(0, Math.abs(ly) - 1.2);
            const edgeDrop = Math.pow(edgeDistX * 1.6, 2.0) + Math.pow(edgeDistY * 2.2, 2.0);
            lz -= edgeDrop * 2.5;

            // Carve deep concave cavities
            for (let c = 0; c < cavities.length; c++) {
                const cav = cavities[c];
                const dx = lx - cav.cx;
                const dy = ly - cav.cy;
                const dist = Math.sqrt(dx * dx + dy * dy);
                if (dist < cav.r) {
                    const normD = dist / cav.r;
                    const depression = cav.depth * Math.cos(normD * (Math.PI * 0.5));
                    lz -= depression;
                }
            }

            // Spongy bone organic macro-undulation
            const poreNoise = Math.sin(lx * 10.0) * Math.cos(ly * 10.0) * 0.025
                            + Math.sin(lx * 22.0) * Math.cos(ly * 22.0) * 0.012;
            lz += poreNoise;

            pos.setXYZ(i, lx, ly, lz);
        }
        landscapeGeo.computeVertexNormals();

        // Realistic warm mineral grey bone material matching Master Reference Page 1 & Page 2
        // Exterior bone remains clearly grey mineral, NOT pink or red!
        const boneMat = new THREE.MeshStandardMaterial({
            color: 0x5a5349, // Warm charcoal ivory mineral bone
            roughness: 0.82,
            metalness: 0.04,
            map: trabecularTex,
            bumpMap: trabecularTex,
            bumpScale: 0.016,
            side: THREE.DoubleSide
        });

        const boneLandscape = new THREE.Mesh(landscapeGeo, boneMat);
        boneLandscape.position.set(0.80, 0.05, 0.15);
        cavernGroup.add(boneLandscape);

        // 3. Faceted Deep Ruby 3D Crystalline Formations Inside Cavities
        const crystalGeometries = [
            new THREE.OctahedronGeometry(0.068, 0),
            new THREE.TetrahedronGeometry(0.076, 0),
            new THREE.DodecahedronGeometry(0.056, 0),
            new THREE.IcosahedronGeometry(0.060, 0),
            new THREE.ConeGeometry(0.045, 0.14, 5) // Ruby crystal spikes
        ];

        livingBoneCrystals = [];

        // Distribute crystals strictly inside the cavity hollows
        for (let c = 0; c < cavities.length; c++) {
            const cav = cavities[c];
            const countInCavity = c === 0 ? 80 : 32;

            for (let k = 0; k < countInCavity; k++) {
                const geo = crystalGeometries[(c + k) % crystalGeometries.length].clone();
                // Deep saturated ruby crystal material with high refraction and brilliance
                const mat = new THREE.MeshPhysicalMaterial({
                    color: 0x880006,        // Deep crimson ruby
                    emissive: 0xd6041d,     // Rich scarlet glow
                    emissiveIntensity: 3.4 + Math.random() * 0.8,
                    roughness: 0.12,
                    metalness: 0.32,
                    transmission: 0.42,
                    ior: 1.85,
                    clearcoat: 1.0,
                    clearcoatRoughness: 0.06,
                    transparent: true,
                    opacity: 0.98
                });

                const crystal = new THREE.Mesh(geo, mat);
                const angle = Math.random() * Math.PI * 2;
                const rad = Math.random() * (cav.r * 0.82);
                const cx = cav.cx + Math.cos(angle) * rad;
                const cy = cav.cy + Math.sin(angle) * rad;
                const cz = -cav.depth * (0.32 + Math.random() * 0.58);

                crystal.position.set(cx, cy, cz);
                crystal.rotation.set(Math.random() * Math.PI, Math.random() * Math.PI, Math.random() * Math.PI);
                const sc = 0.60 + Math.random() * 0.75;
                crystal.scale.set(sc, sc, sc);

                crystal.userData = {
                    basePos: crystal.position.clone(),
                    velocity: new THREE.Vector3(0, 0, 0),
                    rotSpeed: new THREE.Vector3(
                        (Math.random() - 0.5) * 0.016,
                        (Math.random() - 0.5) * 0.016,
                        (Math.random() - 0.5) * 0.016
                    ),
                    pulsePhase: Math.random() * Math.PI * 2,
                    pulseSpeed: 1.8 + Math.random() * 1.5,
                    baseScale: sc,
                    baseEmissive: mat.emissiveIntensity
                };

                boneLandscape.add(crystal);
                livingBoneCrystals.push(crystal);
            }
        }

        // 4. Directional Surgical Key Light & Confined Cavity Internal Illumination
        // Key light grazing bone ridges from top-right
        const mineralKeyLight = new THREE.DirectionalLight(0xfff6ea, 1.9);
        mineralKeyLight.position.set(3.2, 4.0, 2.2);
        mineralKeyLight.target = boneLandscape;
        cavernGroup.add(mineralKeyLight.target);
        cavernGroup.add(mineralKeyLight);

        // Soft chiaroscuro bone fill ambient light
        const cavernAmbient = new THREE.AmbientLight(0x161412, 0.5);
        cavernGroup.add(cavernAmbient);

        // Confined ruby lights strictly inside the deep recesses of the cavities
        // (Tight distance & decay: does NOT escape to wash out exterior mineral bone)
        const mainCavityLight = new THREE.PointLight(0xff1224, 2.8, 1.3, 2.0);
        mainCavityLight.position.set(-0.65, -0.05, -0.60);
        boneLandscape.add(mainCavityLight);

        const upperCavityLight = new THREE.PointLight(0xff1224, 2.0, 1.0, 2.0);
        upperCavityLight.position.set(0.65, 0.75, -0.50);
        boneLandscape.add(upperCavityLight);

        const lowerCavityLight = new THREE.PointLight(0xff1224, 1.8, 0.9, 2.0);
        lowerCavityLight.position.set(0.50, -0.80, -0.45);
        boneLandscape.add(lowerCavityLight);

        // 5. Floating Dust & Ember Micro-Particles
        const emberGeo = new THREE.BufferGeometry();
        const emberCount = 200;
        const emberPositions = new Float32Array(emberCount * 3);
        for (let i = 0; i < emberCount; i++) {
            emberPositions[i * 3 + 0] = -0.2 + Math.random() * 2.8;
            emberPositions[i * 3 + 1] = -1.2 + Math.random() * 2.5;
            emberPositions[i * 3 + 2] = -0.8 + Math.random() * 1.5;
        }
        emberGeo.setAttribute('position', new THREE.BufferAttribute(emberPositions, 3));
        const emberMat = new THREE.PointsMaterial({
            color: 0xff3b4e,
            size: 0.020,
            transparent: true,
            opacity: 0.85,
            blending: THREE.AdditiveBlending
        });
        livingEmberParticles = new THREE.Points(emberGeo, emberMat);
        cavernGroup.add(livingEmberParticles);

        state.livingBoneCavern = cavernGroup;
        state.crystalMeshes = livingBoneCrystals;
        state.crystalDust = livingEmberParticles;
        state.mainCavityLight = mainCavityLight;
        scene.add(cavernGroup);
    }

    """

code = code[:s_idx] + new_cavern_func + code[e_idx:]

with open('frontend/app.js', 'w', encoding='utf-8') as f:
    f.write(code)

print("Updated createLivingBoneCavern with organic cancellous lattice and edge drop!")
