# -*- coding: utf-8 -*-
import re

with open('frontend/app.js', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update createLivingBoneCavern:
# Replace the dark obsidian bone and harsh red lights with realistic warm grey mineral bone and confined internal cavity lights
old_cavern_marker = "function createLivingBoneCavern() {"
end_cavern_marker = "function loadSkeletonModel() {"

cavern_start = content.find(old_cavern_marker)
cavern_end = content.find(end_cavern_marker)

if cavern_start == -1 or cavern_end == -1:
    print("ERROR: Could not locate createLivingBoneCavern!")
    exit(1)

new_cavern_code = """function createLivingBoneCavern() {
        if (!scene) return;
        cavernGroup = new THREE.Group();
        cavernGroup.name = "LivingBoneCavern";
        cavernGroup.visible = true;

        // 1. Procedural Fine Cancellous Bone Micro-Texture (Porous trabeculae without harsh noise)
        const bumpCanvas = document.createElement('canvas');
        bumpCanvas.width = 1024;
        bumpCanvas.height = 1024;
        const bCtx = bumpCanvas.getContext('2d');
        bCtx.fillStyle = '#8a8377';
        bCtx.fillRect(0, 0, 1024, 1024);

        // Fine organic bone pores
        for (let i = 0; i < 6000; i++) {
            const px = Math.random() * 1024;
            const py = Math.random() * 1024;
            const pr = 0.8 + Math.random() * 2.6;
            const tone = Math.floor(40 + Math.random() * 50);
            bCtx.fillStyle = `rgb(${tone},${tone},${tone})`;
            bCtx.beginPath();
            bCtx.arc(px, py, pr, 0, Math.PI * 2);
            bCtx.fill();
        }
        const trabecularBumpTex = new THREE.CanvasTexture(bumpCanvas);
        trabecularBumpTex.wrapS = THREE.RepeatWrapping;
        trabecularBumpTex.wrapT = THREE.RepeatWrapping;
        trabecularBumpTex.repeat.set(5, 3.5);
        trabecularBumpTex.needsUpdate = true;

        // 2. Sculpted Trabecular Mineral Bone Landscape (Page 2 Reference)
        // Authentic mineral grey/ivory bone contours with porous cavern pockets
        const landscapeGeo = new THREE.PlaneGeometry(5.2, 3.5, 220, 160);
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
            let lz = -0.15 + Math.sin((lx + 2.5) * 0.95) * 0.32 + Math.cos(ly * 1.1) * 0.20;

            // Smooth steep drop at the left edge (lx < -1.10) for clean negative space
            if (lx < -1.10) {
                const diff = -1.10 - lx;
                lz -= Math.pow(diff * 3.8, 1.8);
            }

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

            // Organic bone trabecular waviness
            const poreNoise = Math.sin(lx * 14.0) * Math.cos(ly * 14.0) * 0.024
                            + Math.sin(lx * 32.0) * Math.cos(ly * 32.0) * 0.012;
            lz += poreNoise;

            pos.setXYZ(i, lx, ly, lz);
        }
        landscapeGeo.computeVertexNormals();

        // Authentic warm mineral ivory/grey bone material (Page 2 Source of Truth)
        // Bone itself remains grey/mineral/realistic, not red!
        const boneMat = new THREE.MeshStandardMaterial({
            color: 0x888176, // Warm mineral ivory/grey tone matching master reference
            roughness: 0.76,
            metalness: 0.06,
            bumpMap: trabecularBumpTex,
            bumpScale: 0.014, // Subtle organic porous texture without granular red noise
            side: THREE.DoubleSide
        });

        const boneLandscape = new THREE.Mesh(landscapeGeo, boneMat);
        boneLandscape.position.set(0.80, 0.05, 0.15);
        cavernGroup.add(boneLandscape);

        // 3. Faceted Real 3D Ruby Crystalline Formations Inside Cavities
        const crystalGeometries = [
            new THREE.OctahedronGeometry(0.068, 0),
            new THREE.TetrahedronGeometry(0.078, 0),
            new THREE.DodecahedronGeometry(0.058, 0),
            new THREE.IcosahedronGeometry(0.062, 0)
        ];

        livingBoneCrystals = [];

        // Distribute crystals strictly inside the cavity hollows
        for (let c = 0; c < cavities.length; c++) {
            const cav = cavities[c];
            const countInCavity = c === 0 ? 75 : 28;

            for (let k = 0; k < countInCavity; k++) {
                const geo = crystalGeometries[(c + k) % crystalGeometries.length].clone();
                const mat = new THREE.MeshPhysicalMaterial({
                    color: 0x90000a,
                    emissive: 0xcc0515,
                    emissiveIntensity: 2.8 + Math.random() * 0.8,
                    roughness: 0.15,
                    metalness: 0.10,
                    transmission: 0.55,
                    ior: 1.76,
                    clearcoat: 1.0,
                    clearcoatRoughness: 0.08,
                    transparent: true,
                    opacity: 0.95
                });

                const crystal = new THREE.Mesh(geo, mat);
                const angle = Math.random() * Math.PI * 2;
                const rad = Math.random() * (cav.r * 0.82);
                const cx = cav.cx + Math.cos(angle) * rad;
                const cy = cav.cy + Math.sin(angle) * rad;
                const cz = -cav.depth * (0.35 + Math.random() * 0.55);

                crystal.position.set(cx, cy, cz);
                crystal.rotation.set(Math.random() * Math.PI, Math.random() * Math.PI, Math.random() * Math.PI);
                const sc = 0.55 + Math.random() * 0.75;
                crystal.scale.set(sc, sc, sc);

                crystal.userData = {
                    basePos: crystal.position.clone(),
                    velocity: new THREE.Vector3(0, 0, 0),
                    rotSpeed: new THREE.Vector3(
                        (Math.random() - 0.5) * 0.018,
                        (Math.random() - 0.5) * 0.018,
                        (Math.random() - 0.5) * 0.018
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

        // 4. Directional Surgical Key Light & Confined Internal Cavity Point Lighting
        // Clean warm key light grazing the mineral bone ridges from top-right
        const mineralKeyLight = new THREE.DirectionalLight(0xfff8ee, 2.2);
        mineralKeyLight.position.set(3.2, 4.0, 2.2);
        mineralKeyLight.target = boneLandscape;
        cavernGroup.add(mineralKeyLight.target);
        cavernGroup.add(mineralKeyLight);

        // Soft chiaroscuro bone fill ambient light
        const cavernAmbient = new THREE.AmbientLight(0x1a1e24, 0.65);
        cavernGroup.add(cavernAmbient);

        // Confined ruby lights strictly inside the deep recesses of the cavities
        // (Tight distance & decay: does NOT escape to wash out exterior bone surface)
        const mainCavityLight = new THREE.PointLight(0xff1828, 2.2, 1.3, 2.0);
        mainCavityLight.position.set(-0.65, -0.05, -0.55);
        boneLandscape.add(mainCavityLight);

        const upperCavityLight = new THREE.PointLight(0xff1828, 1.6, 1.0, 2.0);
        upperCavityLight.position.set(0.65, 0.75, -0.45);
        boneLandscape.add(upperCavityLight);

        const lowerCavityLight = new THREE.PointLight(0xff1828, 1.4, 0.9, 2.0);
        lowerCavityLight.position.set(0.50, -0.80, -0.40);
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
            size: 0.022,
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

content = content[:cavern_start] + new_cavern_code + content[cavern_end:]
print("Updated createLivingBoneCavern!")

# 2. Update createProximalTibiaLesion:
# Remove fake tumor sphere, replace with calibrated non-fabricated optical reticle
old_lesion_marker = "function createProximalTibiaLesion(targetPos) {"
end_lesion_marker = "function createLesionCalipers(targetPos) {"

l_start = content.find(old_lesion_marker)
l_end = content.find(end_lesion_marker)

if l_start == -1 or l_end == -1:
    print("ERROR: Could not locate createProximalTibiaLesion!")
    exit(1)

new_lesion_code = """function createProximalTibiaLesion(targetPos) {
        const lesionGroup = new THREE.Group();

        // Medical Honesty: NO fake tumor sphere or fabricated lesion geometry.
        // Calibrated optical diagnostic reticle / indicative focus beacon.
        const reticleGeo = new THREE.RingGeometry(0.024, 0.028, 32);
        const reticleMat = new THREE.MeshBasicMaterial({
            color: 0xe52b38,
            side: THREE.DoubleSide,
            transparent: true,
            opacity: 0.85
        });
        const reticleMesh = new THREE.Mesh(reticleGeo, reticleMat);
        reticleMesh.rotation.x = Math.PI / 2;
        lesionGroup.add(reticleMesh);

        // Outer pulse ring
        const pulseRingGeo = new THREE.RingGeometry(0.038, 0.042, 32);
        const pulseRingMat = new THREE.MeshBasicMaterial({
            color: 0xff3b4e,
            side: THREE.DoubleSide,
            transparent: true,
            opacity: 0.45
        });
        const pulseRingMesh = new THREE.Mesh(pulseRingGeo, pulseRingMat);
        pulseRingMesh.rotation.x = Math.PI / 2;
        lesionGroup.add(pulseRingMesh);

        // Indicative focal light
        const beaconLight = new THREE.PointLight(0xe52b38, 1.4, 0.5);
        lesionGroup.add(beaconLight);

        lesionGroup.position.copy(targetPos || new THREE.Vector3(0.355, -0.455, 0.01));
        lesionGroup.userData = {
            isLesion: true,
            isIndicativeBeacon: true,
            name: "Model-Attributed Focus (Indicative)",
            reticleMesh,
            pulseRingMesh,
            beaconLight
        };

        scene.add(lesionGroup);
        state.lesionMesh = lesionGroup;
    }

    """

content = content[:l_start] + new_lesion_code + content[l_end:]
print("Updated createProximalTibiaLesion (removed fake sphere)!")

# 3. Update scene transitions in ScrollTrigger to ensure cavern remains visible persistently
# Find ScrollTrigger.create inside scenesConfig.forEach
old_sc_pattern = r"if \(sc\.num === 1 \|\| sc\.num === 2\) \{[\s\S]*?\} else if \(sc\.num === 3 \|\| sc\.num === 4\) \{[\s\S]*?\} else \{[\s\S]*?if \(sc\.num === 10\) \{[\s\S]*?\}\s*\}"

new_sc_transitions = """if (sc.num === 1 || sc.num === 2) {
                        if (cavernGroup) {
                            cavernGroup.visible = true;
                            gsap.to(cavernGroup.position, { x: 0, y: 0, z: 0, duration: 1.0 });
                        }
                        if (skeletonGroup) skeletonGroup.visible = false;
                        if (state.platform) state.platform.visible = false;
                        document.body.classList.remove('spatial-anchors-active', 'phase-08-active');
                    } else if (sc.num === 3 || sc.num === 4) {
                        // World Continuity: Cavern remains persistently visible behind skeleton
                        if (cavernGroup) {
                            cavernGroup.visible = true;
                            gsap.to(cavernGroup.position, { x: 0.5, y: 0.2, z: -3.2, duration: 1.2 });
                        }
                        if (skeletonGroup) skeletonGroup.visible = true;
                        document.body.classList.add('spatial-anchors-active');
                        document.body.classList.remove('phase-08-active');
                    } else {
                        // All later phases: Cavern persists in deep background
                        if (cavernGroup) {
                            cavernGroup.visible = true;
                            gsap.to(cavernGroup.position, { x: 0.8, y: 0.3, z: -4.5, duration: 1.2 });
                        }
                        if (skeletonGroup) skeletonGroup.visible = (sc.num <= 8);
                        document.body.classList.remove('spatial-anchors-active');
                        if (sc.num === 6) {
                            document.body.classList.add('phase-06-active');
                            highlightAnatomicalRegion(null);
                        } else {
                            document.body.classList.remove('phase-06-active');
                        }
                        if (sc.num === 7) {
                            document.body.classList.add('phase-07-active');
                            if (typeof updatePhase07LaserConvergence === 'function') updatePhase07LaserConvergence();
                        } else {
                            document.body.classList.remove('phase-07-active');
                        }
                        if (sc.num === 8) {
                            document.body.classList.add('phase-08-active');
                        } else {
                            document.body.classList.remove('phase-08-active');
                        }
                        if (sc.num === 9) {
                            document.body.classList.add('phase-09-active');
                        } else {
                            document.body.classList.remove('phase-09-active');
                        }
                        if (sc.num === 10) {
                            document.body.classList.add('phase-10-active');
                        } else {
                            document.body.classList.remove('phase-10-active');
                        }
                    }"""

match = re.search(old_sc_pattern, content)
if match:
    content = content[:match.start()] + new_sc_transitions + content[match.end():]
    print("Updated scene transitions for World Continuity!")
else:
    print("WARNING: Could not find exact scene transition regex match; checking manual substring...")

# 4. Update renderLoop crystal physics
old_loop_marker = "if (state.livingBoneCavern && state.livingBoneCavern.visible) {"
end_loop_marker = "// Turntable Auto-Rotation"

rl_start = content.find(old_loop_marker)
rl_end = content.find(end_loop_marker)

if rl_start != -1 and rl_end != -1:
    new_loop_code = """if (state.livingBoneCavern && state.livingBoneCavern.visible) {
            // Gentle cavern breathing rotation & parallax
            state.livingBoneCavern.rotation.y = -0.06 + Math.sin(elapsedTime * 0.35) * 0.015 + (state.mouseX || 0) * 0.03;
            state.livingBoneCavern.rotation.x = -0.04 + Math.cos(elapsedTime * 0.28) * 0.012 + (state.mouseY || 0) * 0.02;

            // Interactive 3D Crystal Dynamics with Spring-Damped Physics & Cursor Attraction/Repulsion
            if (state.crystalMeshes && state.crystalMeshes.length > 0) {
                const mouseXNorm = state.mouseX || 0;
                const mouseYNorm = state.mouseY || 0;
                const cursorLocalX = mouseXNorm * 2.2 - 0.4;
                const cursorLocalY = mouseYNorm * 1.6;

                for (let i = 0; i < state.crystalMeshes.length; i++) {
                    const crystal = state.crystalMeshes[i];
                    const u = crystal.userData;
                    if (!u) continue;

                    // Distance to cursor in local plane
                    const dx = crystal.position.x - cursorLocalX;
                    const dy = crystal.position.y - cursorLocalY;
                    const dist = Math.sqrt(dx * dx + dy * dy);

                    // Proximity repulsion / scatter force (within 0.75 radius)
                    if (dist < 0.75 && dist > 0.001) {
                        const force = (0.75 - dist) / 0.75;
                        const pushX = (dx / dist) * force * 0.012;
                        const pushY = (dy / dist) * force * 0.012;
                        const pushZ = force * 0.016;
                        u.velocity.x += pushX;
                        u.velocity.y += pushY;
                        u.velocity.z += pushZ;
                    }

                    // Damped spring restoration force towards basePos
                    const sx = (u.basePos.x - crystal.position.x) * 0.07;
                    const sy = (u.basePos.y - crystal.position.y) * 0.07;
                    const sz = (u.basePos.z - crystal.position.z) * 0.07;
                    u.velocity.x += sx;
                    u.velocity.y += sy;
                    u.velocity.z += sz;

                    // Velocity damping
                    u.velocity.x *= 0.86;
                    u.velocity.y *= 0.86;
                    u.velocity.z *= 0.86;

                    // Apply velocity
                    crystal.position.x += u.velocity.x;
                    crystal.position.y += u.velocity.y;
                    crystal.position.z += u.velocity.z;

                    // Autonomous subtle faceted rotation
                    crystal.rotation.x += u.rotSpeed.x;
                    crystal.rotation.y += u.rotSpeed.y;
                    crystal.rotation.z += u.rotSpeed.z;

                    // Dynamic breathing pulse & proximity brilliance
                    const pulse = Math.sin(elapsedTime * u.pulseSpeed + u.pulsePhase);
                    const proxGlow = dist < 0.75 ? (0.75 - dist) * 1.8 : 0;
                    if (crystal.material) {
                        crystal.material.emissiveIntensity = u.baseEmissive * (0.85 + 0.3 * pulse) + proxGlow;
                    }
                }
            }

            // Drifting ruby crystal embers
            if (state.crystalDust) {
                const dPos = state.crystalDust.geometry.attributes.position;
                for (let i = 0; i < dPos.count; i++) {
                    dPos.array[i * 3 + 1] += 0.0008;
                    if (dPos.array[i * 3 + 1] > 1.5) dPos.array[i * 3 + 1] = -1.2;
                }
                dPos.needsUpdate = true;
            }
        }

        """
    content = content[:rl_start] + new_loop_code + content[rl_end:]
    print("Updated renderLoop with crystal spring physics!")

with open('frontend/app.js', 'w', encoding='utf-8') as f:
    f.write(content)

print("Saved frontend/app.js successfully!")
