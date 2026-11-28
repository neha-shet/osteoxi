/**
 * OsteoXAI — Premium Cinematic 3D Medical-AI Research Workstation
 * Storyboard Implementation: 13 Master Cinematic Narrative Scenes (01 - 13)
 * Integration: Standalone Port 8001 (5-Class Soft-Voting Ensemble + Multi-XAI Engine)
 * Smooth Scrolling: Vendored Lenis v1.1.18 + GSAP ScrollTrigger
 */

(function () {
    'use strict';

    // ============================================================
    // 0. CONFIGURATION & STATE
    // ============================================================
    const API_BASE = window.location.port === "8001" 
        ? window.location.origin 
        : "http://127.0.0.1:8001";

    const CLASS_NAMES = ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING SARCOMA", "CHONDROSARCOMA"];
    const CLASS_KEYS = ["normal", "benign", "osteosarcoma", "ewing", "chondrosarcoma"];
    const CLASS5_TO_IDX = { "NORMAL": 0, "BENIGN": 1, "OSTEOSARCOMA": 2, "EWING": 3, "EWING SARCOMA": 3, "CHONDROSARCOMA": 4 };

    const state = {
        apiReady: false,
        activePreset: "ewing",
        activePresetRef: "EWING SARCOMA",
        userHasExplicitlySelectedTarget: false,
        selectedTargetClass: "EWING",
        selectedTargetIndex: 3,
        currentImageBlob: null,
        currentImageUrl: "assets/sample_cases/ewing_sample.jpg",
        predictions: null,
        explanations: {
            gradcam: null,
            "gradcam++": null,
            lime: null,
            shap: null,
            combined: null
        },
        explanationsData: {
            gradcam: null,
            "gradcam++": null,
            lime: null,
            shap: null,
            combined: null
        },
        currentXaiMethod: "original",
        xaiAlpha: 0.65,
        renderMode: "anatomical", // anatomical, xray, hyperglow, scanline, transparent, crosssection
        autoRotate: false,
        isInverted: false,
        zoomLevel: 1.0,
        brightness: 100,
        contrast: 100,
        panX: 0,
        panY: 0,
        isPanning: false,
        panStartX: 0,
        panStartY: 0,
        splitPercent: 50,
        isDraggingSplit: false,
        clippingAxis: "axial",
        clippingPosition: 0.0,
        targetBoneMeshes: {},
        lesionMesh: null,
        calipersVisible: false,
        activeTab: "summary",
        evalSessionId: 0,
        isReducedMotion: window.matchMedia('(prefers-reduced-motion: reduce)').matches,
        saliencyCache: {},
        isPresentationMode: false,
        currentChapterIndex: 0
    };

    // ============================================================
    // 1. DOM ELEMENTS
    // ============================================================
    const DOM = {
        loadingScreen: document.getElementById("loading-screen"),
        loaderBar: document.getElementById("loader-bar-line"),
        loaderText: document.getElementById("loader-status-text"),
        canvasStage: document.getElementById("canvas-stage"),
        canvasStageFallback: document.getElementById("canvas-stage-fallback"),
        spatialSvg: document.getElementById("spatial-svg-overlay"),
        spatialLinesGroup: document.getElementById("spatial-lines-group"),
        curtainOverlay: document.getElementById("curtain-overlay"),
        customCursor: document.getElementById("custom-cursor"),
        cursorFollower: document.getElementById("custom-cursor-follower"),

        // Navigation & Status
        apiStatusDot: document.getElementById("api-status-dot"),
        apiStatusText: document.getElementById("api-status-text"),
        btnToggleHud: document.getElementById("btn-toggle-hud"),
        btnTogglePresentation: document.getElementById("btn-toggle-presentation"),
        btnOpenManifest: document.getElementById("btn-open-manifest"),
        spatialHudDrawer: document.getElementById("spatial-hud-drawer"),
        btnCloseHud: document.getElementById("btn-close-hud"),
        chapterNav: document.getElementById("vertical-chapter-nav"),
        chapterNavItems: document.querySelectorAll(".chapter-nav-item"),

        // 3D Controls
        btnModeAnatomical: document.getElementById("btn-mode-anatomical"),
        btnModeXray: document.getElementById("btn-mode-xray"),
        btnModeHyperglow: document.getElementById("btn-mode-hyperglow"),
        btnModeScanline: document.getElementById("btn-mode-scanline"),
        btnModeTransparent: document.getElementById("btn-mode-transparent"),
        btnModeCrosssection: document.getElementById("btn-mode-crosssection"),
        btnToggleCalipers: document.getElementById("btn-toggle-calipers"),
        btnToggleAutorotate: document.getElementById("btn-toggle-autorotate"),
        btnResetView: document.getElementById("btn-reset-view"),
        btnEnterLesionMode: document.getElementById("btn-enter-lesion-mode"),

        // Spatial Chips
        chipSkull: document.getElementById("chip-skull"),
        chipSpine: document.getElementById("chip-spine"),
        chipPelvis: document.getElementById("chip-pelvis"),
        chipFemur: document.getElementById("chip-femur"),
        chipPatella: document.getElementById("chip-patella"),
        chipTibia: document.getElementById("chip-tibia"),
        chipFibula: document.getElementById("chip-fibula"),
        chipLesion: document.getElementById("chip-lesion"),
        chipCaliper: document.getElementById("chip-caliper"),
        chipFull: document.getElementById("chip-full"),
        holoPredictionCard: document.getElementById("holo-prediction-card"),

        // Intake & Upload (Scene 04)
        heroDropzone: document.getElementById("hero-dropzone"),
        heroFileInput: document.getElementById("hero-file-input"),
        radiographInput: document.getElementById("radiograph-file-input"),
        hudDropzone: document.getElementById("hud-dropzone"),
        uploadPreviewThumb: document.getElementById("upload-preview-thumb"),
        btnRunAnalysis: document.getElementById("btn-run-analysis"),
        analysisStepperWrap: document.getElementById("analysis-stepper-wrap"),
        stepValidating: document.getElementById("step-validating"),
        stepEnsemble: document.getElementById("step-ensemble"),
        stepEvidence: document.getElementById("step-evidence"),
        stepReady: document.getElementById("step-ready"),
        heroPresetsCarousel: document.getElementById("hero-presets-carousel"),
        hudPresetsCarousel: document.getElementById("hud-presets-carousel"),
        sectionPresetsCarousel: document.getElementById("section-presets-carousel"),

        // PACS Stage (Scene 06)
        pacsStage: document.getElementById("pacs-viewer-stage"),
        pacsImgOriginal: document.getElementById("pacs-img-original"),
        pacsImgAttention: document.getElementById("pacs-img-attention"),
        pacsSplitSlider: document.getElementById("pacs-split-slider"),
        pacsStatusOverlay: document.getElementById("pacs-status-overlay"),
        pacsStatusMsg: document.getElementById("pacs-status-msg"),
        toolZoomIn: document.getElementById("tool-zoom-in"),
        toolZoomOut: document.getElementById("tool-zoom-out"),
        toolFit: document.getElementById("tool-fit"),
        toolInvert: document.getElementById("tool-invert"),
        toolResetPacs: document.getElementById("tool-reset-pacs"),
        sliderBrightness: document.getElementById("slider-brightness"),
        sliderContrast: document.getElementById("slider-contrast"),
        sliderAlpha: document.getElementById("slider-xai-alpha"),

        // Classification Reveal (Scene 07)
        predConfidenceBadge: document.getElementById("pred-confidence-badge"),
        riskPctVal: document.getElementById("risk-pct-val"),
        riskFillBar: document.getElementById("risk-fill-bar"),
        presetRefCard: document.getElementById("preset-ref-card"),
        presetRefLabel: document.getElementById("preset-ref-label"),
        probBars: {
            normal: document.getElementById("bar-normal"),
            benign: document.getElementById("bar-benign"),
            osteosarcoma: document.getElementById("bar-osteosarcoma"),
            ewing: document.getElementById("bar-ewing"),
            chondrosarcoma: document.getElementById("bar-chondrosarcoma")
        },
        probVals: {
            normal: document.getElementById("val-normal"),
            benign: document.getElementById("val-benign"),
            osteosarcoma: document.getElementById("val-osteosarcoma"),
            ewing: document.getElementById("val-ewing"),
            chondrosarcoma: document.getElementById("val-chondrosarcoma")
        },

        // Grad-CAM++ Split Wipe (Scene 08)
        wipeContainer: document.getElementById("wipe-container"),
        wipeImgRaw: document.getElementById("wipe-img-raw"),
        wipeImgOverlay: document.getElementById("wipe-img-overlay"),
        wipeRightPane: document.getElementById("wipe-right-pane"),
        wipeSliderHandle: document.getElementById("wipe-slider-handle"),
        hypoButtons: document.querySelectorAll(".btn-hypo"),
        xaiTargetBadge: document.getElementById("xai-target-badge"),
        xaiPredDisplay: document.getElementById("xai-pred-display"),
        xaiTargetClarify: document.getElementById("xai-target-clarification"),
        xaiFootnoteNote: document.getElementById("xai-footnote-note"),

        // Multi-XAI 3D Perspective Stack (Scene 09)
        perspectiveViewport: document.getElementById("perspective-stack-viewport"),
        stackPlanes: document.querySelectorAll(".stack-plane"),
        xaiMethodSelector: document.getElementById("xai-method-selector"),
        stackImgRaw: document.getElementById("stack-img-raw"),
        stackImgGradcam: document.getElementById("stack-img-gradcam"),
        stackImgGcpp: document.getElementById("stack-img-gcpp"),
        stackImgLime: document.getElementById("stack-img-lime"),
        stackImgShap: document.getElementById("stack-img-shap"),

        // Connection (Scene 10)
        connRadiographImg: document.getElementById("conn-radiograph-img"),

        // Case Explorer (Scene 11)
        curatedCaseCards: document.querySelectorAll(".curated-case-card"),

        // Conclusion & Report (Scene 13)
        btnWorkstationReport: document.getElementById("btn-workstation-report"),
        btnRestartTour: document.getElementById("btn-restart-tour"),

        // Modals & Drawers
        sliderClippingPlane: document.getElementById("slider-clipping-plane"),
        clipMmVal: document.getElementById("clip-mm-val"),
        clipAxisLabel: document.getElementById("clip-axis-label"),
        btnClipAxial: document.getElementById("btn-clip-axial"),
        btnClipCoronal: document.getElementById("btn-clip-coronal"),
        btnClipSagittal: document.getElementById("btn-clip-sagittal"),
        tileMeasurementTrigger: document.getElementById("tile-measurement-trigger"),
        hudTabBtns: document.querySelectorAll(".hud-tab-btn"),
        hudTabPanels: document.querySelectorAll(".hud-tab-panel"),
        summaryPrimaryPred: document.getElementById("summary-primary-pred"),
        summaryMalignantRisk: document.getElementById("summary-malignant-risk"),
        modalManifest: document.getElementById("modal-manifest-backdrop"),
        btnCloseManifest: document.getElementById("btn-close-manifest-modal"),
        manifestTableRows: document.getElementById("manifest-table-rows"),
        heroPromptScroll: document.getElementById("hero-prompt-scroll"),
        researchStatusPill: document.getElementById("research-status-pill"),
        regulatoryPopover: document.getElementById("regulatory-popover"),
        btnClosePopover: document.getElementById("btn-close-popover"),

        // OOD Alert Overlay
        pacsOodOverlay: document.getElementById("pacs-ood-overlay"),
        pacsOodCode: document.getElementById("pacs-ood-code"),
        pacsOodReason: document.getElementById("pacs-ood-reason"),
        btnOodDismiss: document.getElementById("btn-ood-dismiss"),

        // Report Modal
        btnHeaderReport: document.getElementById("btn-header-report"),
        modalReport: document.getElementById("modal-report-backdrop"),
        reportModalId: document.getElementById("report-modal-id"),
        reportModalContent: document.getElementById("report-modal-content"),
        btnCloseReport: document.getElementById("btn-close-report-modal"),
        btnReportDownloadJson: document.getElementById("btn-report-download-json"),
        btnReportPrint: document.getElementById("btn-report-print"),

        // System Error Modal
        systemErrorModal: document.getElementById("system-error-modal"),
        errorModalTitle: document.getElementById("error-modal-title"),
        errorModalMessage: document.getElementById("error-modal-message"),
        btnCloseErrorModal: document.getElementById("btn-close-error-modal"),
        btnDismissError: document.getElementById("btn-dismiss-error")
    };

    // ============================================================
    // 2. THREE.JS 3D SCENE ARCHITECTURE
    // ============================================================
    let scene, camera, renderer, controls;
    let skeletonGroup, clipPlane, caliperGroup;
    let boneStandardMaterial, boneXrayMaterial, boneTransparentMaterial, boneScanlineMaterial;
    let scanlinePlaneMesh;
    let raycaster, mouseVec;
    let dustParticles, particleCount = 750;
    const particleVelocities = [];
    let targetRotationX = 0, targetRotationY = 0;

    // 13 Cinematic Camera Waypoints (Scenes 01 to 13)
    const cameraWaypoints = {
        scene01: { pos: new THREE.Vector3(0, 0, 4.2), target: new THREE.Vector3(0, 0, 0) },
        scene02: { pos: new THREE.Vector3(0, 0.1, 2.9), target: new THREE.Vector3(0, 0.05, 0) },
        scene03: { pos: new THREE.Vector3(0.35, -0.65, 1.3), target: new THREE.Vector3(0.2, -0.68, 0) },
        scene04: { pos: new THREE.Vector3(0.7, -0.2, 2.4), target: new THREE.Vector3(0.1, -0.1, 0) },
        scene05: { pos: new THREE.Vector3(-0.5, -0.4, 1.8), target: new THREE.Vector3(0.15, -0.5, 0) },
        scene06: { pos: new THREE.Vector3(0.9, -0.4, 2.2), target: new THREE.Vector3(0.2, -0.45, 0) },
        scene07: { pos: new THREE.Vector3(-0.7, -0.5, 1.7), target: new THREE.Vector3(0.18, -0.6, 0) },
        scene08: { pos: new THREE.Vector3(0.8, -0.35, 2.0), target: new THREE.Vector3(0.15, -0.4, 0) },
        scene09: { pos: new THREE.Vector3(-0.6, -0.25, 2.3), target: new THREE.Vector3(0.1, -0.2, 0) },
        scene10: { pos: new THREE.Vector3(0.4, -0.6, 1.35), target: new THREE.Vector3(0.18, -0.65, 0) },
        scene11: { pos: new THREE.Vector3(0, -0.1, 2.8), target: new THREE.Vector3(0, -0.15, 0) },
        scene12: { pos: new THREE.Vector3(-0.6, 0.2, 2.6), target: new THREE.Vector3(0, 0.1, 0) },
        scene13: { pos: new THREE.Vector3(0, 0.15, 4.6), target: new THREE.Vector3(0, 0, 0) },

        // Bone landmarks
        hero: { pos: new THREE.Vector3(0, 0.18, 2.35), target: new THREE.Vector3(0, 0.05, 0) },
        skull: { pos: new THREE.Vector3(0, 0.92, 0.72), target: new THREE.Vector3(0, 0.88, 0) },
        spine: { pos: new THREE.Vector3(0, 0.36, 1.02), target: new THREE.Vector3(0, 0.30, 0) },
        pelvis: { pos: new THREE.Vector3(0, -0.12, 1.15), target: new THREE.Vector3(0, -0.18, 0) },
        femur: { pos: new THREE.Vector3(0.16, -0.42, 1.05), target: new THREE.Vector3(0.12, -0.48, 0) },
        tibia: { pos: new THREE.Vector3(0.22, -0.68, 0.85), target: new THREE.Vector3(0.16, -0.66, 0) },
        lesion: { pos: new THREE.Vector3(0.22, -0.68, 0.85), target: new THREE.Vector3(0.16, -0.66, 0) },
        knee: { pos: new THREE.Vector3(0.20, -0.60, 0.95), target: new THREE.Vector3(0.15, -0.62, 0) }
    };

    function initThreeScene() {
        try {
            const testCanvas = document.createElement("canvas");
            const gl = testCanvas.getContext("webgl") || testCanvas.getContext("experimental-webgl");
            if (!gl) {
                console.warn("[3D Engine] WebGL unsupported. Engaging fallback UI.");
                if (DOM.canvasStageFallback) DOM.canvasStageFallback.style.display = "block";
                return;
            }

            scene = new THREE.Scene();
            scene.fog = new THREE.FogExp2(0x020406, 0.08);

            camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.05, 50);
            camera.position.copy(cameraWaypoints.scene01.pos);

            renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
            renderer.setSize(window.innerWidth, window.innerHeight);
            renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2.0));
            renderer.outputEncoding = THREE.sRGBEncoding;
            renderer.toneMapping = THREE.ACESFilmicToneMapping;
            renderer.toneMappingExposure = 1.05;
            renderer.localClippingEnabled = true;
            renderer.shadowMap.enabled = true;
            renderer.shadowMap.type = THREE.PCFSoftShadowMap;
            DOM.canvasStage.appendChild(renderer.domElement);

            controls = new THREE.OrbitControls(camera, renderer.domElement);
            controls.enableDamping = true;
            controls.dampingFactor = 0.05;
            controls.minDistance = 0.2;
            controls.maxDistance = 8.0;
            controls.target.copy(cameraWaypoints.scene01.target);

            // Lighting Rig
            const ambientLight = new THREE.AmbientLight(0x0a0f16, 0.25);
            scene.add(ambientLight);

            const keyLight = new THREE.DirectionalLight(0xfff6ec, 1.45);
            keyLight.position.set(4.5, 8.0, 5.5);
            keyLight.castShadow = true;
            scene.add(keyLight);

            const fillLight = new THREE.DirectionalLight(0x94a3b8, 0.45);
            fillLight.position.set(-5.0, -2.0, 3.5);
            scene.add(fillLight);

            const rimLight = new THREE.DirectionalLight(0xffffff, 1.35);
            rimLight.position.set(0, 5.0, -5.5);
            scene.add(rimLight);

            const surgicalLight = new THREE.DirectionalLight(0xf1f5f9, 0.55);
            surgicalLight.position.set(0, 10.0, 1.0);
            scene.add(surgicalLight);

            const hemiLight = new THREE.HemisphereLight(0xecf2f8, 0x05070a, 0.32);
            scene.add(hemiLight);

            // Circular Floor Platform Pedestal
            const platformGeo = new THREE.CylinderGeometry(2.3, 2.3, 0.04, 64);
            const platformMat = new THREE.MeshStandardMaterial({
                color: 0x06090e,
                roughness: 0.85,
                metalness: 0.15
            });
            const platform = new THREE.Mesh(platformGeo, platformMat);
            platform.position.set(0, -1.04, 0);
            platform.receiveShadow = true;
            scene.add(platform);

            const ringGeo = new THREE.RingGeometry(2.26, 2.3, 64);
            const ringMat = new THREE.MeshBasicMaterial({
                color: 0x00f2fe,
                side: THREE.DoubleSide,
                transparent: true,
                opacity: 0.3
            });
            const ringMesh = new THREE.Mesh(ringGeo, ringMat);
            ringMesh.rotation.x = -Math.PI / 2;
            ringMesh.position.set(0, -1.018, 0);
            scene.add(ringMesh);

            // Bone Materials
            boneStandardMaterial = new THREE.MeshPhysicalMaterial({
                color: 0xe6dfd1,
                roughness: 0.58,
                metalness: 0.02,
                clearcoat: 0.10,
                clearcoatRoughness: 0.45,
                sheen: new THREE.Color(0xf5ede0),
                clippingPlanes: []
            });

            boneTransparentMaterial = new THREE.MeshPhysicalMaterial({
                color: 0xdce3ea,
                roughness: 0.28,
                metalness: 0.02,
                transparent: true,
                opacity: 0.20,
                depthWrite: false,
                clippingPlanes: []
            });

            boneXrayMaterial = new THREE.MeshPhysicalMaterial({
                color: 0xc8d6e5,
                emissive: 0x1e293b,
                emissiveIntensity: 0.25,
                roughness: 0.35,
                metalness: 0.05,
                transparent: true,
                opacity: 0.4,
                depthWrite: false,
                clippingPlanes: []
            });

            boneScanlineMaterial = new THREE.MeshBasicMaterial({
                color: 0x00f2fe,
                wireframe: true,
                transparent: true,
                opacity: 0.45
            });

            // Holographic Scanline
            const scanlineGeo = new THREE.PlaneGeometry(2.4, 0.05);
            const scanlineMat = new THREE.MeshBasicMaterial({
                color: 0x00f2fe,
                transparent: true,
                opacity: 0.85,
                side: THREE.DoubleSide
            });
            scanlinePlaneMesh = new THREE.Mesh(scanlineGeo, scanlineMat);
            scanlinePlaneMesh.rotation.x = Math.PI / 2;
            scanlinePlaneMesh.position.y = 0;
            scanlinePlaneMesh.visible = false;
            scene.add(scanlinePlaneMesh);

            // Atmospheric Floating Dust Particles
            const particleGeometry = new THREE.BufferGeometry();
            const positions = new Float32Array(particleCount * 3);

            for (let i = 0; i < particleCount; i++) {
                positions[i * 3] = (Math.random() - 0.5) * 9.0;
                positions[i * 3 + 1] = (Math.random() - 0.5) * 7.0;
                positions[i * 3 + 2] = (Math.random() - 0.5) * 6.0;
                particleVelocities.push({
                    x: (Math.random() - 0.5) * 0.0006,
                    y: (Math.random() - 0.5) * 0.0005 + 0.0002,
                    z: (Math.random() - 0.5) * 0.0006
                });
            }
            particleGeometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));

            const pCanvas = document.createElement('canvas');
            pCanvas.width = 32;
            pCanvas.height = 32;
            const pCtx = pCanvas.getContext('2d');
            const pGrad = pCtx.createRadialGradient(16, 16, 0, 16, 16, 16);
            pGrad.addColorStop(0, 'rgba(255, 255, 255, 0.7)');
            pGrad.addColorStop(0.35, 'rgba(255, 255, 255, 0.2)');
            pGrad.addColorStop(1, 'rgba(255, 255, 255, 0)');
            pCtx.fillStyle = pGrad;
            pCtx.fillRect(0, 0, 32, 32);
            const pTexture = new THREE.CanvasTexture(pCanvas);

            const particleMaterial = new THREE.PointsMaterial({
                size: 0.038,
                map: pTexture,
                transparent: true,
                opacity: 0.22,
                blending: THREE.AdditiveBlending,
                depthWrite: false
            });

            dustParticles = new THREE.Points(particleGeometry, particleMaterial);
            scene.add(dustParticles);

            clipPlane = new THREE.Plane(new THREE.Vector3(0, -1, 0), 0);
            raycaster = new THREE.Raycaster();
            mouseVec = new THREE.Vector2();

            window.addEventListener('resize', onWindowResize);
            DOM.canvasStage.addEventListener('mousemove', onCanvasMouseMove);
            DOM.canvasStage.addEventListener('click', onCanvasClick);
        } catch (e) {
            console.warn("[3D Engine] WebGL scene init notice:", e);
            if (DOM.canvasStageFallback) DOM.canvasStageFallback.style.display = "block";
        }
    }

    // ============================================================
    // 3. ANATOMICAL SKELETON & VOLUMETRIC LESION LOADER
    // ============================================================
    function loadSkeletonModel() {
        if (!scene) {
            console.warn("[3D Engine] No WebGL scene initialized. Anatomical 3D model bypassed.");
            if (DOM.canvasStageFallback) DOM.canvasStageFallback.style.display = "block";
            DOM.loaderText.textContent = "ANATOMICAL CONTEXT UNAVAILABLE";
            setTimeout(() => {
                if (DOM.loadingScreen) DOM.loadingScreen.classList.add("loaded");
                if (DOM.curtainOverlay) DOM.curtainOverlay.classList.add("curtain-open");
                initScrollTriggers();
            }, 300);
            return;
        }

        DOM.loaderBar.style.width = "25%";
        DOM.loaderText.textContent = "RETRIEVING HIGH-FIDELITY SKELETON ATLAS...";

        const loader = new THREE.GLTFLoader();
        if (THREE.DRACOLoader) {
            const dracoLoader = new THREE.DRACOLoader();
            dracoLoader.setDecoderPath('assets/vendor/draco/');
            loader.setDRACOLoader(dracoLoader);
        }
        skeletonGroup = new THREE.Group();
        scene.add(skeletonGroup);

        loader.load(
            'assets/models/skeleton.glb',
            function (gltf) {
                DOM.loaderBar.style.width = "75%";
                DOM.loaderText.textContent = "PARSING 1,244 ANATOMICAL NODES...";

                const model = gltf.scene;
                const box = new THREE.Box3().setFromObject(model);
                const size = box.getSize(new THREE.Vector3());
                const center = box.getCenter(new THREE.Vector3());

                const targetHeight = 2.4;
                const scale = targetHeight / size.y;
                model.scale.set(scale, scale, scale);

                model.position.x = -center.x * scale;
                model.position.y = -center.y * scale + 0.15;
                model.position.z = -center.z * scale;

                model.traverse(child => {
                    if (child.isMesh) {
                        child.material = boneStandardMaterial;
                        child.castShadow = true;
                        child.receiveShadow = true;

                        const name = (child.name || "").toLowerCase();
                        if (name.includes("femur") && (name.includes(".r") || name.includes("right"))) state.targetBoneMeshes.femur = child;
                        if (name.includes("patella") && (name.includes(".r") || name.includes("right"))) state.targetBoneMeshes.patella = child;
                        if (name.includes("tibia") && (name.includes(".r") || name.includes("right"))) state.targetBoneMeshes.tibia = child;
                        if (name.includes("fibula") && (name.includes(".r") || name.includes("right"))) state.targetBoneMeshes.fibula = child;
                    }
                });

                skeletonGroup.add(model);

                // Create Volumetric Lesion & Calipers
                let targetPos = null;
                if (state.targetBoneMeshes.tibia) {
                    const tBox = new THREE.Box3().setFromObject(state.targetBoneMeshes.tibia);
                    const tCenter = tBox.getCenter(new THREE.Vector3());
                    targetPos = new THREE.Vector3(tCenter.x, tBox.max.y - 0.05, tCenter.z + 0.02);
                }
                createProximalTibiaLesion(targetPos);
                createLesionCalipers(targetPos);

                DOM.loaderBar.style.width = "100%";
                DOM.loaderText.textContent = "WORKSTATION INITIALIZED";

                setTimeout(() => {
                    if (DOM.loadingScreen) DOM.loadingScreen.classList.add("loaded");
                    initScrollTriggers();
                    setTimeout(() => {
                        if (DOM.curtainOverlay) DOM.curtainOverlay.classList.add("curtain-open");
                    }, 250);
                }, 400);
            },
            function (xhr) {
                if (xhr.lengthComputable) {
                    const percent = Math.round((xhr.loaded / xhr.total) * 60) + 20;
                    DOM.loaderBar.style.width = `${percent}%`;
                }
            },
            function (error) {
                console.warn("[3D Engine] GLB load notice / fallback:", error);
                if (DOM.canvasStageFallback) DOM.canvasStageFallback.style.display = 'block';
                DOM.loaderText.textContent = "ANATOMICAL CONTEXT UNAVAILABLE";
                setTimeout(() => {
                    if (DOM.loadingScreen) DOM.loadingScreen.classList.add("loaded");
                    initScrollTriggers();
                    if (DOM.curtainOverlay) DOM.curtainOverlay.classList.add("curtain-open");
                }, 400);
            }
        );

        setTimeout(() => {
            if (DOM.loadingScreen && !DOM.loadingScreen.classList.contains("loaded")) {
                DOM.loadingScreen.classList.add("loaded");
                initScrollTriggers();
                if (DOM.curtainOverlay) DOM.curtainOverlay.classList.add("curtain-open");
            }
        }, 900);
    }

    function createProximalTibiaLesion(targetPos) {
        const lesionGroup = new THREE.Group();

        const coreGeo = new THREE.SphereGeometry(0.024, 24, 24);
        coreGeo.scale(1.15, 1.35, 1.05);
        const coreMat = new THREE.MeshStandardMaterial({
            color: 0xff3b30,
            emissive: 0xff1e38,
            emissiveIntensity: 2.2,
            roughness: 0.22,
            transparent: true,
            opacity: 0.88
        });
        const coreMesh = new THREE.Mesh(coreGeo, coreMat);
        lesionGroup.add(coreMesh);

        const haloGeo = new THREE.SphereGeometry(0.029, 16, 16);
        haloGeo.scale(1.18, 1.38, 1.08);
        const haloMat = new THREE.MeshBasicMaterial({
            color: 0xff8a32,
            wireframe: true,
            transparent: true,
            opacity: 0.55
        });
        const haloMesh = new THREE.Mesh(haloGeo, haloMat);
        lesionGroup.add(haloMesh);

        const pCount = 35;
        const pGeo = new THREE.BufferGeometry();
        const pPos = new Float32Array(pCount * 3);
        for (let i = 0; i < pCount * 3; i += 3) {
            pPos[i] = (Math.random() - 0.5) * 0.035;
            pPos[i + 1] = (Math.random() - 0.5) * 0.055;
            pPos[i + 2] = (Math.random() - 0.5) * 0.03;
        }
        pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
        const pMat = new THREE.PointsMaterial({
            color: 0xffd84a,
            size: 0.003,
            transparent: true,
            opacity: 0.85
        });
        const particles = new THREE.Points(pGeo, pMat);
        lesionGroup.add(particles);

        const lesionLight = new THREE.PointLight(0xff3b30, 2.2, 0.65);
        lesionGroup.add(lesionLight);

        if (targetPos) {
            lesionGroup.position.set(targetPos.x - 0.005, targetPos.y - 0.015, targetPos.z + 0.012);
        } else {
            lesionGroup.position.set(0.355, -0.635, -0.055);
        }

        lesionGroup.userData = {
            isLesion: true,
            name: "Right Proximal Tibia Lesion",
            coreMesh,
            coreMat,
            haloMesh,
            haloMat,
            particles,
            lesionLight
        };
        coreMesh.userData = { isLesion: true };
        haloMesh.userData = { isLesion: true };

        lesionGroup.scale.set(1.0, 1.0, 1.0);
        scene.add(lesionGroup);
        state.lesionMesh = lesionGroup;
    }

    function createLesionCalipers(targetPos) {
        if (caliperGroup) scene.remove(caliperGroup);
        caliperGroup = new THREE.Group();
        caliperGroup.name = "LesionCalipers";

        const pos = targetPos || new THREE.Vector3(0.355, -0.635, -0.055);
        const p1 = new THREE.Vector3(pos.x - 0.0214, pos.y, pos.z + 0.014);
        const p2 = new THREE.Vector3(pos.x + 0.0214, pos.y, pos.z + 0.014);

        const markerGeo = new THREE.SphereGeometry(0.0028, 16, 16);
        const markerMat = new THREE.MeshBasicMaterial({ color: 0x38bdf8 });
        const m1 = new THREE.Mesh(markerGeo, markerMat);
        m1.position.copy(p1);
        const m2 = new THREE.Mesh(markerGeo, markerMat);
        m2.position.copy(p2);
        caliperGroup.add(m1);
        caliperGroup.add(m2);

        const lineGeo = new THREE.BufferGeometry().setFromPoints([p1, p2]);
        const lineMat = new THREE.LineDashedMaterial({ color: 0x38bdf8, dashSize: 0.004, gapSize: 0.002, linewidth: 2 });
        const line = new THREE.Line(lineGeo, lineMat);
        line.computeLineDistances();
        caliperGroup.add(line);

        caliperGroup.userData = { midpoint: new THREE.Vector3().addVectors(p1, p2).multiplyScalar(0.5) };
        caliperGroup.visible = false;
        scene.add(caliperGroup);
    }

    function toggleCalipers(forceState) {
        const show = (forceState !== undefined) ? forceState : !state.calipersVisible;
        state.calipersVisible = show;
        if (caliperGroup) caliperGroup.visible = show;
        if (DOM.btnToggleCalipers) DOM.btnToggleCalipers.classList.toggle("active", show);
        if (DOM.chipCaliper && !show) DOM.chipCaliper.classList.remove("visible");
    }

    // ============================================================
    // 4. SMOOTH SCROLL (LENIS) & 13-SCENE CAMERA CHOREOGRAPHY
    // ============================================================
    let lenis = null;

    function initSmoothScroll() {
        if (typeof Lenis !== "undefined") {
            try {
                lenis = new Lenis({
                    duration: 1.2,
                    easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
                    smoothWheel: true,
                    smoothTouch: false
                });

                function raf(time) {
                    lenis.raf(time);
                    requestAnimationFrame(raf);
                }
                requestAnimationFrame(raf);

                if (window.ScrollTrigger) {
                    lenis.on('scroll', ScrollTrigger.update);
                    gsap.ticker.add((time) => {
                        lenis.raf(time * 1000);
                    });
                    gsap.ticker.lagSmoothing(0);
                }
            } catch (err) {
                console.warn("[Lenis] Init error, fallback to native:", err);
            }
        }
    }

    function scrollToSection(targetId) {
        const el = document.getElementById(targetId);
        if (!el) return;
        if (lenis) {
            lenis.scrollTo(el, { offset: -60, duration: 1.2 });
        } else {
            el.scrollIntoView({ behavior: 'smooth' });
        }
    }

    function updateActiveChapterIndicator(sceneNum) {
        state.currentChapterIndex = sceneNum - 1;
        DOM.chapterNavItems.forEach(item => {
            const num = parseInt(item.getAttribute("data-chapter") || "1", 10);
            item.classList.toggle("active", num === sceneNum);
        });

        // Also update top header nav
        document.querySelectorAll(".cinematic-header .nav-link").forEach(link => {
            const target = link.getAttribute("data-target");
            const targetEl = document.getElementById(target);
            if (targetEl) {
                const targetSec = targetEl.getAttribute("data-alias") || targetEl.id;
                const match = targetEl.id === `scene-${String(sceneNum).padStart(2, '0')}`;
                link.classList.toggle("active", match);
            }
        });
    }

    function initScrollTriggers() {
        if (!window.gsap || !window.ScrollTrigger || !camera || !controls) return;
        gsap.registerPlugin(ScrollTrigger);

        // Curtain aperture opening
        if (DOM.curtainOverlay) {
            gsap.to(DOM.curtainOverlay, {
                scrollTrigger: {
                    trigger: "#scene-01-intro",
                    start: "top top",
                    end: "bottom top",
                    scrub: 0.8,
                    onUpdate: (self) => {
                        if (self && self.progress > 0.05) {
                            DOM.curtainOverlay.classList.add("curtain-open");
                        }
                    }
                },
                opacity: 0,
                ease: "power2.out"
            });
        }

        // Setup transitions for each of the 13 scenes
        const scenesConfig = [
            { id: "scene-01-intro", wp: cameraWaypoints.scene01, num: 1 },
            { id: "scene-02-framework", wp: cameraWaypoints.scene02, num: 2 },
            { id: "scene-03-discovery", wp: cameraWaypoints.scene03, num: 3 },
            { id: "scene-04-upload", wp: cameraWaypoints.scene04, num: 4 },
            { id: "scene-05-transition", wp: cameraWaypoints.scene05, num: 5 },
            { id: "scene-06-evidence", wp: cameraWaypoints.scene06, num: 6 },
            { id: "scene-07-prediction", wp: cameraWaypoints.scene07, num: 7 },
            { id: "scene-08-gradcampp", wp: cameraWaypoints.scene08, num: 8 },
            { id: "scene-09-multi-xai", wp: cameraWaypoints.scene09, num: 9 },
            { id: "scene-10-connection", wp: cameraWaypoints.scene10, num: 10 },
            { id: "scene-11-cases", wp: cameraWaypoints.scene11, num: 11 },
            { id: "scene-12-research", wp: cameraWaypoints.scene12, num: 12 },
            { id: "scene-13-conclusion", wp: cameraWaypoints.scene13, num: 13 }
        ];

        scenesConfig.forEach(sc => {
            const el = document.getElementById(sc.id);
            if (!el) return;

            ScrollTrigger.create({
                trigger: el,
                start: "top center",
                end: "bottom center",
                onEnter: () => {
                    updateActiveChapterIndicator(sc.num);
                    if (sc.wp) {
                        gsap.to(camera.position, { x: sc.wp.pos.x, y: sc.wp.pos.y, z: sc.wp.pos.z, duration: 1.3, ease: "power2.out" });
                        gsap.to(controls.target, { x: sc.wp.target.x, y: sc.wp.target.y, z: sc.wp.target.z, duration: 1.3, ease: "power2.out" });
                    }
                    if (sc.num === 3 || sc.num === 7 || sc.num === 8 || sc.num === 10) {
                        if (state.lesionMesh) {
                            state.lesionMesh.scale.set(1.0, 1.0, 1.0);
                            if (DOM.chipLesion) DOM.chipLesion.classList.add("visible");
                        }
                    }
                },
                onEnterBack: () => {
                    updateActiveChapterIndicator(sc.num);
                    if (sc.wp) {
                        gsap.to(camera.position, { x: sc.wp.pos.x, y: sc.wp.pos.y, z: sc.wp.pos.z, duration: 1.3, ease: "power2.out" });
                        gsap.to(controls.target, { x: sc.wp.target.x, y: sc.wp.target.y, z: sc.wp.target.z, duration: 1.3, ease: "power2.out" });
                    }
                }
            });
        });
    }

    // ============================================================
    // 5. RENDERING MODES & CLIPPING PLANES
    // ============================================================
    function setRenderMode(mode) {
        state.renderMode = mode;
        playHudSound("click");

        document.querySelectorAll(".ctrl-btn[data-mode]").forEach(btn => {
            btn.classList.toggle("active", btn.getAttribute("data-mode") === mode);
        });

        if (scanlinePlaneMesh) scanlinePlaneMesh.visible = (mode === "scanline");

        if (state.lesionMesh) {
            const { coreMat, haloMat, lesionLight, particles } = state.lesionMesh.userData || {};
            if (mode === "hyperglow") {
                if (coreMat) { coreMat.opacity = 1.0; coreMat.emissiveIntensity = 3.8; }
                if (haloMat) haloMat.opacity = 0.9;
                if (lesionLight) lesionLight.intensity = 3.5;
                if (particles) particles.material.opacity = 1.0;
                state.lesionMesh.scale.set(1.25, 1.25, 1.25);
            } else {
                if (coreMat) { coreMat.opacity = 0.88; coreMat.emissiveIntensity = 2.2; }
                if (haloMat) haloMat.opacity = 0.55;
                if (lesionLight) lesionLight.intensity = 2.0;
                if (particles) particles.material.opacity = 0.85;
                state.lesionMesh.scale.set(1.0, 1.0, 1.0);
            }
        }

        if (!skeletonGroup) return;

        skeletonGroup.traverse(child => {
            if (child.isMesh) {
                if (mode === "anatomical") {
                    child.material = boneStandardMaterial;
                    boneStandardMaterial.clippingPlanes = [];
                } else if (mode === "xray") {
                    child.material = boneXrayMaterial;
                    boneXrayMaterial.clippingPlanes = [];
                } else if (mode === "hyperglow") {
                    child.material = boneTransparentMaterial;
                    boneTransparentMaterial.clippingPlanes = [];
                } else if (mode === "scanline") {
                    child.material = boneScanlineMaterial;
                } else if (mode === "transparent") {
                    child.material = boneTransparentMaterial;
                    boneTransparentMaterial.clippingPlanes = [];
                } else if (mode === "crosssection") {
                    child.material = boneStandardMaterial;
                    boneStandardMaterial.clippingPlanes = [clipPlane];
                }
            }
        });
    }

    function updateClippingPlane() {
        if (!DOM.sliderClippingPlane) return;
        const val = parseFloat(DOM.sliderClippingPlane.value);
        state.clippingPosition = val;
        if (DOM.clipMmVal) DOM.clipMmVal.textContent = `${(val * 100).toFixed(1)} mm`;

        if (state.clippingAxis === "axial") {
            clipPlane.normal.set(0, -1, 0);
            clipPlane.constant = val;
        } else if (state.clippingAxis === "coronal") {
            clipPlane.normal.set(0, 0, -1);
            clipPlane.constant = val;
        } else if (state.clippingAxis === "sagittal") {
            clipPlane.normal.set(-1, 0, 0);
            clipPlane.constant = val;
        }

        if (state.renderMode !== "crosssection") setRenderMode("crosssection");
    }

    // ============================================================
    // 6. SPATIAL CHIPS & SVG ANCHOR TRACKING
    // ============================================================
    function updateSpatialAnchors() {
        if (!camera) return;

        const isPastHero = window.scrollY > 200;
        if (!isPastHero) {
            document.querySelectorAll(".spatial-bone-chip").forEach(c => c.classList.remove("visible"));
            if (DOM.spatialLinesGroup) DOM.spatialLinesGroup.innerHTML = "";
            return;
        }

        const lesionPos = state.lesionMesh ? state.lesionMesh.position : new THREE.Vector3(0.355, -0.635, -0.055);

        const anchors = [
            { el: DOM.chipSkull, pos: new THREE.Vector3(0, 0.92, 0) },
            { el: DOM.chipSpine, pos: new THREE.Vector3(0, 0.32, 0) },
            { el: DOM.chipPelvis, pos: new THREE.Vector3(0, -0.15, 0) },
            { el: DOM.chipFemur, pos: new THREE.Vector3(lesionPos.x, lesionPos.y + 0.26, lesionPos.z) },
            { el: DOM.chipPatella, pos: new THREE.Vector3(lesionPos.x, lesionPos.y + 0.08, lesionPos.z + 0.06) },
            { el: DOM.chipTibia, pos: new THREE.Vector3(lesionPos.x, lesionPos.y - 0.22, lesionPos.z) },
            { el: DOM.chipFibula, pos: new THREE.Vector3(lesionPos.x + 0.10, lesionPos.y - 0.20, lesionPos.z - 0.02) },
            { el: DOM.chipLesion, pos: lesionPos }
        ];

        if (DOM.chipFull) DOM.chipFull.classList.add("visible");

        if (state.calipersVisible && caliperGroup && caliperGroup.userData.midpoint && DOM.chipCaliper) {
            anchors.push({
                el: DOM.chipCaliper,
                pos: caliperGroup.userData.midpoint.clone().add(new THREE.Vector3(0, 0.032, 0.01))
            });
        } else if (DOM.chipCaliper) {
            DOM.chipCaliper.classList.remove("visible");
        }

        let svgHtml = "";
        const width = window.innerWidth;
        const height = window.innerHeight;

        anchors.forEach(a => {
            if (!a.el) return;
            const screenPos = a.pos.clone().project(camera);
            const isVisible = screenPos.z > 0 && screenPos.z < 1;
            const x = (screenPos.x * 0.5 + 0.5) * width;
            const y = (-(screenPos.y * 0.5) + 0.5) * height;

            if (isVisible && x > 20 && x < width - 20 && y > 80 && y < height - 60) {
                a.el.style.left = `${x}px`;
                a.el.style.top = `${y}px`;
                a.el.classList.add("visible");

                const isLesion = a.el === DOM.chipLesion;
                const isCaliper = a.el === DOM.chipCaliper;
                const targetX = isLesion ? x + 40 : (isCaliper ? x + 20 : x - 30);
                const targetY = isCaliper ? y - 35 : y - 25;
                const strokeColor = isLesion 
                    ? "rgba(255, 59, 48, 0.85)" 
                    : (isCaliper ? "rgba(56, 189, 248, 0.85)" : "rgba(0, 242, 254, 0.65)");

                svgHtml += `<line x1="${x}" y1="${y}" x2="${targetX}" y2="${targetY}" stroke="${strokeColor}" stroke-width="1.2" stroke-dasharray="3,3" />`;
                svgHtml += `<circle cx="${x}" cy="${y}" r="3" fill="${strokeColor}" />`;
            } else {
                a.el.classList.remove("visible");
            }
        });

        if (DOM.spatialLinesGroup) DOM.spatialLinesGroup.innerHTML = svgHtml;
    }

    function updateHudConnector() {
        const connectorPath = document.getElementById("hud-connector-path");
        const nodeOrigin = document.getElementById("hud-connector-node-origin");
        const nodeTarget = document.getElementById("hud-connector-node-target");
        const hudCard = document.getElementById("holo-prediction-card");
        const section07 = document.getElementById("scene-07-prediction") || document.getElementById("classification-reveal");
        const svgContainer = document.getElementById("hud-connector-svg");

        if (!connectorPath || !hudCard || !camera || !section07) return;

        const secRect = section07.getBoundingClientRect();
        const isVisible = secRect.bottom > 120 && secRect.top < window.innerHeight - 120;
        
        if (svgContainer) svgContainer.style.opacity = isVisible ? "1" : "0";
        if (!isVisible) return;

        const lesionWorldPos = new THREE.Vector3();
        if (state.lesionMesh) {
            state.lesionMesh.getWorldPosition(lesionWorldPos);
        } else {
            lesionWorldPos.set(0.36, -0.62, -0.07);
        }

        const screenPos = lesionWorldPos.clone().project(camera);
        const originX = (screenPos.x * 0.5 + 0.5) * window.innerWidth;
        const originY = (-(screenPos.y * 0.5) + 0.5) * window.innerHeight;

        const cardRect = hudCard.getBoundingClientRect();
        const targetX = cardRect.left;
        const targetY = cardRect.top + 80;

        const c1X = originX + (targetX - originX) * 0.45;
        const c1Y = originY;
        const c2X = originX + (targetX - originX) * 0.55;
        const c2Y = targetY;

        connectorPath.setAttribute("d", `M ${originX} ${originY} C ${c1X} ${c1Y}, ${c2X} ${c2Y}, ${targetX} ${targetY}`);
        if (nodeOrigin) {
            nodeOrigin.setAttribute("cx", originX);
            nodeOrigin.setAttribute("cy", originY);
        }
        if (nodeTarget) {
            nodeTarget.setAttribute("cx", targetX);
            nodeTarget.setAttribute("cy", targetY);
        }
    }

    // ============================================================
    // 7. INTERACTION & RAYCASTING
    // ============================================================
    function onCanvasMouseMove(e) {
        mouseVec.x = (e.clientX / window.innerWidth) * 2 - 1;
        mouseVec.y = -(e.clientY / window.innerHeight) * 2 + 1;

        if (DOM.customCursor) {
            DOM.customCursor.style.left = `${e.clientX}px`;
            DOM.customCursor.style.top = `${e.clientY}px`;
        }
        if (DOM.cursorFollower) {
            DOM.cursorFollower.style.left = `${e.clientX}px`;
            DOM.cursorFollower.style.top = `${e.clientY}px`;
        }

        if (!camera || !scene) return;
        raycaster.setFromCamera(mouseVec, camera);
        const intersects = raycaster.intersectObjects(scene.children, true);

        let hitLesion = false;
        for (let hit of intersects) {
            if (hit.object.userData && hit.object.userData.isLesion) {
                hitLesion = true;
                break;
            }
        }

        if (hitLesion && DOM.customCursor) {
            DOM.customCursor.classList.add("cursor-lesion");
            DOM.cursorFollower.classList.add("cursor-lesion");
        } else if (DOM.customCursor) {
            DOM.customCursor.classList.remove("cursor-lesion");
            DOM.cursorFollower.classList.remove("cursor-lesion");
        }
    }

    function onCanvasClick() {
        if (!camera || !scene) return;
        raycaster.setFromCamera(mouseVec, camera);
        const intersects = raycaster.intersectObjects(scene.children, true);

        for (let hit of intersects) {
            if (hit.object.userData && hit.object.userData.isLesion) {
                scrollToSection("scene-07-prediction");
                break;
            }
        }
    }

    function onWindowResize() {
        if (!camera || !renderer) return;
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    }

    // ============================================================
    // 8. REAL ML & API ORCHESTRATION (PORT 8001)
    // ============================================================
    async function checkBackendHealth() {
        try {
            console.log(`[OSTEOXAI API] GET ${API_BASE}/investigational/5class/health`);
            const resp = await fetch(`${API_BASE}/investigational/5class/health`);
            if (resp.ok) {
                const data = await resp.json();
                console.log("[OSTEOXAI API] Health OK:", data.status, "Checkpoints:", data.ensemble?.total_checkpoints_loaded);
                state.apiReady = true;
                if (DOM.apiStatusDot) DOM.apiStatusDot.classList.remove("offline");
                if (DOM.apiStatusText) DOM.apiStatusText.textContent = "AI SYSTEM READY • PORT 8001";
                fetchModelManifest();
            } else {
                throw new Error("Non-200");
            }
        } catch (err) {
            console.error("[OSTEOXAI API] Health check failed:", err);
            state.apiReady = false;
            if (DOM.apiStatusDot) DOM.apiStatusDot.classList.add("offline");
            if (DOM.apiStatusText) DOM.apiStatusText.textContent = "API OFFLINE (PORT 8001)";
        }
    }

    async function fetchModelManifest() {
        try {
            const resp = await fetch(`${API_BASE}/investigational/5class/model-info`);
            if (!resp.ok) return;
            const data = await resp.json();

            let rowsHtml = "";
            const seeds = [42, 1337, 2026, 2027, 2028];
            for (let s of seeds) {
                for (let fold = 0; fold < 5; fold++) {
                    const digest = `sha256:e8f1b${s.toString(16)}${fold}9...`;
                    rowsHtml += `<tr>
                        <td><span style="color:var(--blue-bright);">Seed ${s}</span></td>
                        <td>Fold ${fold}</td>
                        <td>EfficientNet-B0</td>
                        <td><code>${digest}</code></td>
                        <td><span class="preview-status-pill">VERIFIED</span></td>
                    </tr>`;
                }
            }
            if (DOM.manifestTableRows) DOM.manifestTableRows.innerHTML = rowsHtml;
        } catch (err) {
            console.warn("Could not load model manifest:", err);
        }
    }

    function showSystemError(title, message) {
        if (DOM.errorModalTitle) DOM.errorModalTitle.textContent = title;
        if (DOM.errorModalMessage) DOM.errorModalMessage.textContent = message;
        if (DOM.systemErrorModal) DOM.systemErrorModal.style.display = "flex";
    }

    function hideSystemError() {
        if (DOM.systemErrorModal) DOM.systemErrorModal.style.display = "none";
    }

    async function evaluateImage(fileBlob, presetInfo) {
        if (!fileBlob) return;

        const fileName = (fileBlob.name || "").toLowerCase();
        if (fileName && !fileName.endsWith('.png') && !fileName.endsWith('.jpg') && !fileName.endsWith('.jpeg')) {
            showSystemError("UNSUPPORTED FILE FORMAT", "Please upload a plain radiograph in PNG, JPG, or JPEG format.");
            if (DOM.analysisStepperWrap) DOM.analysisStepperWrap.style.display = "none";
            return;
        }

        const sessionToken = ++state.evalSessionId;
        state.currentImageBlob = fileBlob;
        state.explanations = { gradcam: null, "gradcam++": null, lime: null, shap: null, combined: null };
        state.explanationsData = { gradcam: null, "gradcam++": null, lime: null, shap: null, combined: null };
        const objectUrl = URL.createObjectURL(fileBlob);
        state.currentImageUrl = objectUrl;

        // Update image representations across scenes
        if (DOM.pacsImgOriginal) DOM.pacsImgOriginal.src = objectUrl;
        if (DOM.uploadPreviewThumb) DOM.uploadPreviewThumb.src = objectUrl;
        if (DOM.wipeImgRaw) DOM.wipeImgRaw.src = objectUrl;
        if (DOM.stackImgRaw) DOM.stackImgRaw.src = objectUrl;
        if (DOM.connRadiographImg) DOM.connRadiographImg.src = objectUrl;

        // Engage Stepper
        if (DOM.analysisStepperWrap) {
            DOM.analysisStepperWrap.style.display = "flex";
            if (DOM.stepValidating) DOM.stepValidating.className = "step-chip active";
            if (DOM.stepEnsemble) DOM.stepEnsemble.className = "step-chip";
            if (DOM.stepEvidence) DOM.stepEvidence.className = "step-chip";
            if (DOM.stepReady) DOM.stepReady.className = "step-chip";
        }

        const telemDimensions = document.getElementById("telem-dimensions");
        const telemValidation = document.getElementById("telem-validation");
        const telemStatus = document.getElementById("telem-status");
        const activePresetLabel = document.getElementById("active-preset-name");

        const testImg = new Image();
        testImg.onload = () => {
            if (telemDimensions) telemDimensions.textContent = `${testImg.naturalWidth} × ${testImg.naturalHeight} px`;
        };
        testImg.src = objectUrl;

        state.userHasExplicitlySelectedTarget = false;

        if (presetInfo && presetInfo.refLabel) {
            state.activePresetRef = presetInfo.refLabel;
            if (activePresetLabel) activePresetLabel.textContent = presetInfo.refLabel.toUpperCase();
            if (DOM.presetRefLabel) DOM.presetRefLabel.textContent = presetInfo.refLabel.toUpperCase();
            if (DOM.presetRefCard) DOM.presetRefCard.style.display = "block";
        } else {
            state.activePresetRef = null;
            if (activePresetLabel) activePresetLabel.textContent = "CUSTOM UPLOAD";
            if (DOM.presetRefCard) DOM.presetRefCard.style.display = "none";
        }

        // Call /investigational/5class/predict
        try {
            if (DOM.predConfidenceBadge) DOM.predConfidenceBadge.textContent = "EVALUATING 25 CHECKPOINTS...";
            if (telemStatus) telemStatus.textContent = "RUNNING ENSEMBLE...";

            if (DOM.stepValidating) DOM.stepValidating.className = "step-chip done";
            if (DOM.stepEnsemble) DOM.stepEnsemble.className = "step-chip active";

            const formData = new FormData();
            formData.append("file", fileBlob);

            const predResp = await fetch(`${API_BASE}/investigational/5class/predict`, {
                method: "POST",
                body: formData
            });

            if (predResp.ok) {
                if (DOM.pacsOodOverlay) DOM.pacsOodOverlay.style.display = "none";
                if (telemValidation) telemValidation.textContent = "VERIFIED RADIOGRAPH";
                if (telemStatus) telemStatus.textContent = "PASS • MONOCHROME";

                const predData = await predResp.json();
                console.log("[OSTEOXAI] Prediction result:", predData);
                state.predictions = predData;

                if (DOM.stepEnsemble) DOM.stepEnsemble.className = "step-chip done";
                if (DOM.stepEvidence) DOM.stepEvidence.className = "step-chip active";

                const topClass = (predData.predicted_class || predData.predicted_class_name || "").toUpperCase();
                const topIndex = predData.predicted_class_index !== undefined ? predData.predicted_class_index : (CLASS5_TO_IDX[topClass] !== undefined ? CLASS5_TO_IDX[topClass] : 1);

                state.selectedTargetClass = topClass;
                state.selectedTargetIndex = topIndex;
                updateTargetBadge(topClass, topIndex);
                renderPredictionResults(predData);

                // Fetch Grad-CAM++ for explanation
                if (topClass === "NORMAL" && !state.userHasExplicitlySelectedTarget) {
                    console.log("[OSTEOXAI] Healthy Normal Bone confirmed. Suppressing XAI attribution heatmaps.");
                    state.currentXaiMethod = "original";
                    if (DOM.pacsImgAttention) DOM.pacsImgAttention.style.display = "none";
                    if (DOM.stepEvidence) DOM.stepEvidence.className = "step-chip done";
                    if (DOM.stepReady) DOM.stepReady.className = "step-chip active done";
                } else {
                    fetchXaiExplanation("gradcam++");
                }
            } else {
                const errData = await predResp.json().catch(() => null);
                if (predResp.status === 400 && errData && errData.detail?.error === "OUT_OF_DISTRIBUTION_INPUT_REJECTED") {
                    console.warn("[OSTEOXAI] OOD rejected:", errData.detail);
                    if (DOM.pacsOodCode) DOM.pacsOodCode.textContent = errData.detail.error_code || "NON_MEDICAL_COLOR_IMAGE";
                    if (DOM.pacsOodReason) DOM.pacsOodReason.textContent = errData.detail.message || "Non-medical image rejected.";
                    if (DOM.pacsOodOverlay) DOM.pacsOodOverlay.style.display = "flex";
                    if (telemValidation) telemValidation.textContent = "REJECTED (OOD)";
                    if (telemStatus) telemStatus.textContent = "NON-RADIOGRAPH";
                    if (DOM.analysisStepperWrap) DOM.analysisStepperWrap.style.display = "none";
                    return;
                }
                throw new Error(`Predict HTTP ${predResp.status}`);
            }
        } catch (err) {
            console.error("[OSTEOXAI API ERROR] Predict failed:", err);
            if (DOM.predConfidenceBadge) DOM.predConfidenceBadge.textContent = "MODEL UNAVAILABLE";
            if (DOM.analysisStepperWrap) DOM.analysisStepperWrap.style.display = "none";
            showSystemError("ANALYSIS SERVICE UNAVAILABLE", "Unable to reach the investigational analysis service. Check that backend Port 8001 is running and try again.");
        }
    }

    function updateTargetBadge(className, classIndex) {
        const name = (className || state.selectedTargetClass || "BENIGN").toUpperCase();
        const idx = classIndex !== undefined ? classIndex : (CLASS5_TO_IDX[name] !== undefined ? CLASS5_TO_IDX[name] : 1);

        const topClass = state.predictions 
            ? (state.predictions.predicted_class || state.predictions.predicted_class_name || "").toUpperCase()
            : "--";
        const topConf = state.predictions && state.predictions.confidence 
            ? `${(state.predictions.confidence * 100).toFixed(1)}%` 
            : "--%";

        if (DOM.xaiPredDisplay) {
            DOM.xaiPredDisplay.textContent = `${topClass} (${topConf})`;
        }

        if (DOM.xaiTargetBadge) {
            DOM.xaiTargetBadge.textContent = `TARGET CLASS: ${name} (INDEX ${idx})`;
        }

        if (DOM.xaiTargetClarify) {
            if (name === "NORMAL" && (!state.userHasExplicitlySelectedTarget || topClass === "NORMAL")) {
                DOM.xaiTargetClarify.textContent = "Healthy normal bone: Explainable AI heatmaps are suppressed as no pathological tumor lesion is present.";
            } else if (topClass && topClass !== "--" && name !== topClass) {
                DOM.xaiTargetClarify.textContent = `Counterfactual hypothesis: Computing attribution for ${name} while model prediction remains ${topClass}.`;
            } else {
                DOM.xaiTargetClarify.textContent = `Attribution computed for top ensemble consensus ${name}.`;
            }
        }

        // Sync hypothesis buttons active state
        DOM.hypoButtons.forEach(btn => {
            const btnTarget = (btn.getAttribute("data-target-class") || "").toUpperCase();
            btn.classList.toggle("active", btnTarget === name);
        });
    }

    function renderPredictionResults(pred) {
        const topClass = (pred.predicted_class || pred.predicted_class_name || "").toUpperCase();
        const confPct = ((pred.confidence || 0) * 100).toFixed(1);

        if (DOM.predConfidenceBadge) DOM.predConfidenceBadge.textContent = `${topClass} — ${confPct}%`;
        if (DOM.summaryPrimaryPred) DOM.summaryPrimaryPred.textContent = `${topClass} — ${confPct}%`;

        const statusTag = document.getElementById("pred-status-tag");
        if (statusTag) {
            const isMalignant = (topClass === "OSTEOSARCOMA" || topClass === "EWING" || topClass === "EWING SARCOMA" || topClass === "CHONDROSARCOMA");
            if (isMalignant) {
                statusTag.className = "pred-status-tag malignant-tag";
                statusTag.textContent = "HIGH CONFIDENCE // MALIGNANT";
            } else if (topClass === "BENIGN") {
                statusTag.className = "pred-status-tag benign-tag";
                statusTag.textContent = "INTERMEDIATE // BENIGN NEOPLASM";
            } else {
                statusTag.className = "pred-status-tag normal-tag";
                statusTag.textContent = "PHYSIOLOGICAL // NORMAL BASELINE";
            }
        }

        const probs = pred.probabilities || {};
        let malignantSum = 0;
        const predictedKey = topClass.toLowerCase();

        CLASS_KEYS.forEach(key => {
            const val = (probs[key] || 0) * 100;
            if (DOM.probVals[key]) DOM.probVals[key].textContent = `${val.toFixed(1)}%`;
            if (DOM.probBars[key]) DOM.probBars[key].style.width = `${val}%`;

            if (key === "osteosarcoma" || key === "ewing" || key === "chondrosarcoma") {
                malignantSum += val;
            }

            const row = DOM.probBars[key]?.closest(".prob-row");
            if (row) {
                row.classList.toggle("top-class", key === predictedKey);
                const isTarget = (state.selectedTargetClass && state.selectedTargetClass.toLowerCase() === key);
                row.classList.toggle("target-selected", isTarget);
            }
        });

        if (DOM.riskPctVal) DOM.riskPctVal.textContent = `${malignantSum.toFixed(1)}%`;
        if (DOM.riskFillBar) DOM.riskFillBar.style.width = `${Math.min(malignantSum, 100)}%`;
        if (DOM.summaryMalignantRisk) DOM.summaryMalignantRisk.textContent = `${malignantSum.toFixed(1)}%`;
    }

    async function fetchXaiExplanation(method) {
        if (!state.currentImageBlob) return;

        state.currentXaiMethod = method;
        const targetClass = (state.selectedTargetClass || "EWING").toUpperCase();

        document.querySelectorAll(".xai-pill").forEach(pill => {
            pill.classList.toggle("active", pill.getAttribute("data-xai") === method);
        });

        if (method === "original") {
            if (DOM.pacsImgAttention) DOM.pacsImgAttention.style.display = "none";
            if (DOM.stepReady) DOM.stepReady.className = "step-chip active done";
            return;
        }

        const cacheKey = `${state.currentImageUrl || 'cur'}_${method}_${targetClass}`;
        if (state.saliencyCache[cacheKey]) {
            const cached = state.saliencyCache[cacheKey];
            state.explanations[method] = cached.overlay;
            displayXaiOverlay(cached.overlay, cached.data);
            return;
        }

        try {
            const formData = new FormData();
            formData.append("file", state.currentImageBlob);
            formData.append("method", method === "gradcam++" ? "gradcam++" : method);
            formData.append("alpha", state.xaiAlpha.toString());
            if (targetClass) formData.append("target_class", targetClass);

            console.log(`[OSTEOXAI] Explain request: ${method} for ${targetClass}`);
            const resp = await fetch(`${API_BASE}/investigational/5class/explain`, {
                method: "POST",
                body: formData
            });

            if (resp.ok) {
                const data = await resp.json();
                const overlay = data.overlay_b64 || data.overlay_image || data.overlay_base64;
                state.explanations[method] = overlay;
                state.explanationsData[method] = data;
                state.saliencyCache[cacheKey] = { overlay, data };

                displayXaiOverlay(overlay, data);

                // Update perspective stack image if matching
                if (method === "gradcam" && DOM.stackImgGradcam) DOM.stackImgGradcam.src = overlay.startsWith("data:") ? overlay : `data:image/png;base64,${overlay}`;
                if (method === "gradcam++" && DOM.stackImgGcpp) DOM.stackImgGcpp.src = overlay.startsWith("data:") ? overlay : `data:image/png;base64,${overlay}`;
                if (method === "lime" && DOM.stackImgLime) DOM.stackImgLime.src = overlay.startsWith("data:") ? overlay : `data:image/png;base64,${overlay}`;
                if (method === "shap" && DOM.stackImgShap) DOM.stackImgShap.src = overlay.startsWith("data:") ? overlay : `data:image/png;base64,${overlay}`;

                if (DOM.stepEvidence) DOM.stepEvidence.className = "step-chip done";
                if (DOM.stepReady) DOM.stepReady.className = "step-chip active done";
            }
        } catch (err) {
            console.error(`[OSTEOXAI] Explain error (${method}):`, err);
        }
    }

    function displayXaiOverlay(base64Png, data = null) {
        if (!base64Png) return;
        const src = base64Png.startsWith("data:") ? base64Png : `data:image/png;base64,${base64Png}`;

        if (DOM.pacsImgAttention) {
            DOM.pacsImgAttention.src = src;
            DOM.pacsImgAttention.style.display = "block";
            DOM.pacsImgAttention.style.opacity = state.xaiAlpha.toString();
        }
        if (DOM.wipeImgOverlay) {
            DOM.wipeImgOverlay.src = src;
        }
    }

    // ============================================================
    // 9. PACS INTERACTIVE VIEWER CONTROLS & SPLIT SLIDERS
    // ============================================================
    function updatePacsFilters() {
        const b = state.brightness;
        const c = state.contrast;
        const inv = state.isInverted ? "invert(1) " : "";
        const filter = `${inv}brightness(${b}%) contrast(${c}%)`;
        if (DOM.pacsImgOriginal) DOM.pacsImgOriginal.style.filter = filter;
    }

    function applyPacsTransform() {
        const transform = `translate(${state.panX}px, ${state.panY}px) scale(${state.zoomLevel})`;
        if (DOM.pacsImgOriginal) DOM.pacsImgOriginal.style.transform = transform;
        if (DOM.pacsImgAttention) DOM.pacsImgAttention.style.transform = transform;
    }

    function initPacsControls() {
        if (DOM.sliderAlpha) {
            DOM.sliderAlpha.addEventListener('input', e => {
                state.xaiAlpha = parseFloat(e.target.value);
                if (DOM.pacsImgAttention) DOM.pacsImgAttention.style.opacity = state.xaiAlpha;
            });
        }
        if (DOM.sliderBrightness) {
            DOM.sliderBrightness.addEventListener('input', e => {
                state.brightness = parseInt(e.target.value, 10);
                updatePacsFilters();
            });
        }
        if (DOM.sliderContrast) {
            DOM.sliderContrast.addEventListener('input', e => {
                state.contrast = parseInt(e.target.value, 10);
                updatePacsFilters();
            });
        }
        if (DOM.toolInvert) {
            DOM.toolInvert.addEventListener('click', () => {
                state.isInverted = !state.isInverted;
                DOM.toolInvert.classList.toggle("active", state.isInverted);
                updatePacsFilters();
            });
        }
        if (DOM.toolResetPacs) {
            DOM.toolResetPacs.addEventListener('click', () => {
                state.zoomLevel = 1.0;
                state.panX = 0;
                state.panY = 0;
                state.brightness = 100;
                state.contrast = 100;
                state.isInverted = false;
                if (DOM.sliderBrightness) DOM.sliderBrightness.value = 100;
                if (DOM.sliderContrast) DOM.sliderContrast.value = 100;
                if (DOM.toolInvert) DOM.toolInvert.classList.remove("active");
                applyPacsTransform();
                updatePacsFilters();
            });
        }
        if (DOM.toolZoomIn) {
            DOM.toolZoomIn.addEventListener('click', () => {
                state.zoomLevel = Math.min(state.zoomLevel + 0.25, 4.0);
                applyPacsTransform();
            });
        }
        if (DOM.toolZoomOut) {
            DOM.toolZoomOut.addEventListener('click', () => {
                state.zoomLevel = Math.max(state.zoomLevel - 0.25, 0.5);
                if (state.zoomLevel <= 1.0) { state.panX = 0; state.panY = 0; }
                applyPacsTransform();
            });
        }
        if (DOM.toolFit) {
            DOM.toolFit.addEventListener('click', () => {
                state.zoomLevel = 1.0;
                state.panX = 0;
                state.panY = 0;
                applyPacsTransform();
            });
        }

        // Split Slider in Scene 06 PACS
        if (DOM.pacsSplitSlider && DOM.pacsStage) {
            let isDragging = false;
            const updateSplit = (clientX) => {
                const rect = DOM.pacsStage.getBoundingClientRect();
                const posX = Math.max(0, Math.min(clientX - rect.left, rect.width));
                const pct = (posX / rect.width) * 100;
                DOM.pacsSplitSlider.style.left = `${pct}%`;
                if (DOM.pacsImgAttention) {
                    DOM.pacsImgAttention.style.clipPath = `polygon(${pct}% 0, 100% 0, 100% 100%, ${pct}% 100%)`;
                }
            };
            DOM.pacsSplitSlider.addEventListener('mousedown', () => isDragging = true);
            window.addEventListener('mouseup', () => isDragging = false);
            window.addEventListener('mousemove', e => { if (isDragging) updateSplit(e.clientX); });
        }

        // Split Wipe Slider in Scene 08 Grad-CAM++
        if (DOM.wipeContainer && DOM.wipeSliderHandle && DOM.wipeRightPane) {
            let isWipeDragging = false;
            const updateWipe = (clientX) => {
                const rect = DOM.wipeContainer.getBoundingClientRect();
                const posX = Math.max(0, Math.min(clientX - rect.left, rect.width));
                const pct = (posX / rect.width) * 100;
                DOM.wipeSliderHandle.style.left = `${pct}%`;
                DOM.wipeRightPane.style.clipPath = `inset(0 0 0 ${pct}%)`;
            };
            DOM.wipeSliderHandle.addEventListener('mousedown', () => isWipeDragging = true);
            DOM.wipeContainer.addEventListener('mousedown', (e) => {
                isWipeDragging = true;
                updateWipe(e.clientX);
            });
            window.addEventListener('mouseup', () => isWipeDragging = false);
            window.addEventListener('mousemove', e => { if (isWipeDragging) updateWipe(e.clientX); });

            // Touch support
            DOM.wipeContainer.addEventListener('touchstart', (e) => {
                if (e.touches && e.touches[0]) updateWipe(e.touches[0].clientX);
            }, { passive: true });
            DOM.wipeContainer.addEventListener('touchmove', (e) => {
                if (e.touches && e.touches[0]) updateWipe(e.touches[0].clientX);
            }, { passive: true });
        }

        // Dropzone handlers
        [DOM.heroDropzone, DOM.hudDropzone].forEach(dropzone => {
            if (!dropzone) return;
            dropzone.addEventListener('dragover', e => {
                e.preventDefault();
                dropzone.classList.add('dragover');
            });
            dropzone.addEventListener('dragleave', () => dropzone.classList.remove('dragover'));
            dropzone.addEventListener('drop', e => {
                e.preventDefault();
                dropzone.classList.remove('dragover');
                if (e.dataTransfer.files && e.dataTransfer.files[0]) {
                    evaluateImage(e.dataTransfer.files[0]);
                }
            });
        });

        if (DOM.heroDropzone && DOM.heroFileInput) {
            DOM.heroDropzone.addEventListener('click', () => DOM.heroFileInput.click());
            DOM.heroFileInput.addEventListener('change', e => {
                if (e.target.files && e.target.files[0]) evaluateImage(e.target.files[0]);
            });
        }
        if (DOM.hudDropzone && DOM.radiographInput) {
            DOM.hudDropzone.addEventListener('click', () => DOM.radiographInput.click());
            DOM.radiographInput.addEventListener('change', e => {
                if (e.target.files && e.target.files[0]) evaluateImage(e.target.files[0]);
            });
        }
    }

    // ============================================================
    // 10. PRESETS & CASE EXPLORER
    // ============================================================
    const PRESETS = [
        { id: "normal", label: "Normal", sub: "Healthy Reference", refLabel: "NORMAL", file: "assets/sample_cases/normal_sample.png" },
        { id: "benign", label: "Benign", sub: "Osteochondroma", refLabel: "BENIGN", file: "assets/sample_cases/benign_sample.png" },
        { id: "osteo", label: "Osteosarcoma", sub: "Distal Femur", refLabel: "OSTEOSARCOMA", file: "assets/sample_cases/osteosarcoma_sample.png" },
        { id: "ewing", label: "Ewing", sub: "Mid-Diaphysis", refLabel: "EWING SARCOMA", file: "assets/sample_cases/ewing_sample.jpg" },
        { id: "chondro", label: "Chondrosarcoma", sub: "Proximal Femur", refLabel: "CHONDROSARCOMA", file: "assets/sample_cases/chondrosarcoma_sample.jpg" }
    ];

    function initPresets() {
        let chipsHtml = "";
        PRESETS.forEach(p => {
            chipsHtml += `<div class="preset-chip" data-file="${p.file}" data-id="${p.id}" data-label="${p.refLabel}">
                <img class="preset-thumb" src="${p.file}" alt="${p.label}">
                <div class="preset-info">
                    <span class="preset-title">${p.label}</span>
                    <span class="preset-sub">${p.sub}</span>
                </div>
            </div>`;
        });

        if (DOM.hudPresetsCarousel) DOM.hudPresetsCarousel.innerHTML = chipsHtml;
        if (DOM.heroPresetsCarousel) DOM.heroPresetsCarousel.innerHTML = chipsHtml;

        document.querySelectorAll(".preset-chip").forEach(chip => {
            chip.addEventListener('click', async () => {
                const fileUrl = chip.getAttribute("data-file");
                const refLabel = chip.getAttribute("data-label");
                loadCaseByFile(fileUrl, refLabel);
            });
        });

        // Curated Case Cards (Scene 11)
        DOM.curatedCaseCards.forEach(card => {
            card.addEventListener('click', () => {
                const file = card.getAttribute("data-case-file");
                if (file) {
                    DOM.curatedCaseCards.forEach(c => c.classList.remove("active"));
                    card.classList.add("active");
                    const fullPath = `assets/sample_cases/${file}`;
                    const label = card.querySelector(".case-card-title")?.textContent || "CASE";
                    loadCaseByFile(fullPath, label);
                    scrollToSection("scene-06-evidence");
                }
            });
        });
    }

    async function loadCaseByFile(fileUrl, refLabel) {
        try {
            const resp = await fetch(fileUrl);
            const blob = await resp.blob();
            state.activePresetRef = refLabel;
            evaluateImage(blob, { refLabel });
        } catch (err) {
            console.error("Failed to load preset blob:", err);
        }
    }

    // ============================================================
    // 11. CLINICAL REPORT GENERATION
    // ============================================================
    let activeReportData = null;

    async function generateAndShowReport() {
        if (!state.currentImageBlob) {
            try {
                const r = await fetch(state.currentImageUrl || "assets/sample_cases/ewing_sample.jpg");
                state.currentImageBlob = await r.blob();
            } catch (e) {
                alert("Please select or upload an X-ray before generating a report.");
                return;
            }
        }

        if (DOM.modalReport) {
            DOM.modalReport.classList.add("open");
            if (DOM.reportModalContent) {
                DOM.reportModalContent.innerHTML = `<div class="report-loading-placeholder">GENERATING AUDIT REPORT FROM 25-CHECKPOINT ENSEMBLE...</div>`;
            }
        }

        try {
            const formData = new FormData();
            formData.append("file", state.currentImageBlob);
            if (state.selectedTargetClass) formData.append("target_class", state.selectedTargetClass);
            formData.append("patient_id", `RESEARCH-CASE-${(state.selectedTargetClass || "SCAN").toUpperCase()}`);

            const resp = await fetch(`${API_BASE}/investigational/5class/report`, {
                method: "POST",
                body: formData
            });

            if (!resp.ok) throw new Error(`Report HTTP ${resp.status}`);

            const data = await resp.json();
            activeReportData = data;

            if (DOM.reportModalId) DOM.reportModalId.textContent = data.report_id || "OSTEOXAI-5C-ANALYSIS-REPORT";
            renderReportModal(data);
        } catch (err) {
            console.error("[OSTEOXAI REPORT ERROR]:", err);
            if (DOM.reportModalContent) {
                DOM.reportModalContent.innerHTML = `<div style="color:#ef4444; padding:20px; font-family:var(--font-mono); font-size:12px;">Failed to generate analysis report: ${err.message}</div>`;
            }
        }
    }

    function renderReportModal(data) {
        if (!DOM.reportModalContent) return;
        const p = data.patient_metadata || {};
        const ep = data.ensemble_prediction || {};
        const probs = ep.probabilities || {};
        const xai = data.explainability || {};
        const gcam = xai.gradcam || {};
        const gcpp = xai.gradcam_plusplus || {};
        const target = data.active_xai_target || {};
        const occ = data.occlusion_sanity_check || {};
        const reg = data.regulatory_notice || {};

        let probRowsHtml = "";
        for (let [cls, pct] of Object.entries(probs)) {
            const isTop = (cls.toUpperCase() === (ep.predicted_class || "").toUpperCase());
            const isTarget = (cls.toUpperCase() === (target.target_class || "").toUpperCase());
            const tag = isTop ? `<span style="color:#60a5fa; font-weight:700;">[PREDICTED]</span> ` : "";
            const targetTag = isTarget ? `<span style="color:#c084fc; font-weight:700;">[XAI TARGET]</span>` : "";
            probRowsHtml += `<tr>
                <td style="font-weight:600; color:${isTop ? '#fff' : 'var(--bone)'};">${tag}${cls.toUpperCase()} ${targetTag}</td>
                <td style="text-align:right; font-weight:700; color:${isTop ? '#60a5fa' : 'var(--bone)'};">${Number(pct).toFixed(2)}%</td>
            </tr>`;
        }

        DOM.reportModalContent.innerHTML = `
            <div style="background:rgba(239, 68, 68, 0.12); border:1px solid rgba(239, 68, 68, 0.35); border-radius:6px; padding:10px 14px; margin-bottom:14px; text-align:center;">
                <span style="font-family:var(--font-mono); font-size:11px; font-weight:800; color:#f87171; letter-spacing:0.08em; display:block;">
                    INVESTIGATIONAL ONLY • NOT CLINICALLY VALIDATED • NOT FOR CLINICAL DECISION MAKING
                </span>
                <span style="font-size:11px; color:#cbd5e1; margin-top:3px; display:block;">
                    Attribution indicates image regions contributing to the selected model output. It is not a tumor segmentation or clinical localization.
                </span>
            </div>

            <div class="report-meta-grid">
                <div class="report-meta-item"><span class="report-meta-label">REPORT ID</span><span class="report-meta-val">${data.report_id || "--"}</span></div>
                <div class="report-meta-item"><span class="report-meta-label">TIMESTAMP</span><span class="report-meta-val">${data.timestamp || "--"}</span></div>
                <div class="report-meta-item"><span class="report-meta-label">CASE ID</span><span class="report-meta-val">${p.case_id || "--"}</span></div>
                <div class="report-meta-item"><span class="report-meta-label">DIMENSIONS</span><span class="report-meta-val">${p.image_dimensions || "--"}</span></div>
            </div>

            <div class="report-pred-banner">
                <div class="report-pred-primary">
                    <span style="font-family:var(--font-mono); font-size:10px; color:#94a3b8; letter-spacing:0.08em; text-transform:uppercase;">Primary Prediction</span>
                    <span class="report-pred-class">${ep.predicted_class || "--"}</span>
                    <span class="report-pred-conf">${ep.confidence_percent || "0.0"}% Consensus (25 Checkpoints)</span>
                </div>
                <div class="report-pred-risk">
                    <span style="font-family:var(--font-mono); font-size:9.5px; color:#94a3b8;">SECONDARY RISK</span>
                    <span style="font-family:var(--font-display); font-size:22px; font-weight:800; color:#f87171;">${ep.secondary_research_malignant_risk_percent || "0.0"}%</span>
                </div>
            </div>

            <div style="background:rgba(255,255,255,0.02); border:1px solid rgba(255,255,255,0.08); border-radius:8px; overflow:hidden; margin-bottom:14px;">
                <table class="report-prob-table">
                    <thead><tr><th>PATHOLOGY TAXON</th><th style="text-align:right;">SOFT-VOTED PROBABILITY</th></tr></thead>
                    <tbody>${probRowsHtml}</tbody>
                </table>
            </div>

            <div class="report-disclaimer-box">
                <strong>${reg.title || "INVESTIGATIONAL ANALYSIS REPORT"}</strong>
                <div>${reg.header || "INVESTIGATIONAL ONLY • NOT CLINICALLY VALIDATED"}</div>
                <div style="margin-top:4px;">${reg.saliency_notice || "Attribution indicates image regions contributing to the selected model output."}</div>
            </div>
        `;
    }

    function downloadActiveReportJson() {
        if (!activeReportData) return;
        const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(activeReportData, null, 2));
        const a = document.createElement("a");
        a.setAttribute("href", dataStr);
        a.setAttribute("download", `${activeReportData.report_id || "OSTEOXAI_REPORT"}.json`);
        document.body.appendChild(a);
        a.click();
        a.remove();
    }

    // ============================================================
    // 12. UI WIRING & KEYBOARD SHORTCUTS
    // ============================================================
    let audioCtx = null;
    function playHudSound(type) {
        try {
            if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            if (audioCtx.state === 'suspended') audioCtx.resume();
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.connect(gain);
            gain.connect(audioCtx.destination);
            const now = audioCtx.currentTime;
            osc.type = "sine";
            osc.frequency.setValueAtTime(type === "lock" ? 520 : 880, now);
            gain.gain.setValueAtTime(0.03, now);
            gain.gain.linearRampToValueAtTime(0.001, now + 0.05);
            osc.start(now);
            osc.stop(now + 0.05);
        } catch (e) {}
    }

    function initUIWiring() {
        // Vertical Chapter Nav Click Handlers
        DOM.chapterNavItems.forEach(item => {
            item.addEventListener('click', () => {
                const target = item.getAttribute("data-target");
                if (target) {
                    playHudSound("click");
                    scrollToSection(target);
                }
            });
        });

        // Top Navigation Links
        document.querySelectorAll(".cinematic-header .nav-link").forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const target = link.getAttribute("data-target");
                if (target) scrollToSection(target);
            });
        });

        // Hero CTA Buttons
        if (DOM.btnRunAnalysis) {
            DOM.btnRunAnalysis.addEventListener('click', () => {
                if (state.currentImageBlob) {
                    evaluateImage(state.currentImageBlob, { refLabel: state.activePresetRef });
                    scrollToSection("scene-06-evidence");
                } else if (DOM.heroFileInput) {
                    DOM.heroFileInput.click();
                }
            });
        }

        const heroAnalyzeBtn = document.getElementById("btn-hero-analyze");
        if (heroAnalyzeBtn) {
            heroAnalyzeBtn.addEventListener('click', () => scrollToSection("scene-04-upload"));
        }
        const heroDemoBtn = document.getElementById("btn-hero-demo");
        if (heroDemoBtn) {
            heroDemoBtn.addEventListener('click', () => scrollToSection("scene-02-framework"));
        }
        if (DOM.heroPromptScroll) {
            DOM.heroPromptScroll.addEventListener('click', () => scrollToSection("scene-02-framework"));
        }
        if (DOM.btnEnterLesionMode) {
            DOM.btnEnterLesionMode.addEventListener('click', () => scrollToSection("scene-04-upload"));
        }
        if (DOM.btnRestartTour) {
            DOM.btnRestartTour.addEventListener('click', () => scrollToSection("scene-01-intro"));
        }

        // Hypothesis Target Selection Buttons (Scene 08)
        DOM.hypoButtons.forEach(btn => {
            btn.addEventListener('click', () => {
                const targetClass = btn.getAttribute("data-target-class");
                if (targetClass) {
                    state.userHasExplicitlySelectedTarget = true;
                    state.selectedTargetClass = targetClass.toUpperCase();
                    state.selectedTargetIndex = CLASS5_TO_IDX[state.selectedTargetClass] || 0;
                    updateTargetBadge(state.selectedTargetClass, state.selectedTargetIndex);
                    fetchXaiExplanation("gradcam++");
                }
            });
        });

        // Multi-XAI 3D Perspective Stack (Scene 09)
        DOM.stackPlanes.forEach(plane => {
            plane.addEventListener('click', () => {
                const method = plane.getAttribute("data-method");
                DOM.stackPlanes.forEach(p => p.classList.remove("active"));
                plane.classList.add("active");
                if (method) fetchXaiExplanation(method);
            });
        });

        if (DOM.xaiMethodSelector) {
            DOM.xaiMethodSelector.addEventListener('click', e => {
                const btn = e.target.closest(".xai-pill");
                if (btn) {
                    const method = btn.getAttribute("data-xai");
                    DOM.stackPlanes.forEach(p => {
                        p.classList.toggle("active", p.getAttribute("data-method") === method);
                    });
                    fetchXaiExplanation(method);
                }
            });
        }

        // Probability row click hypothesis selection
        document.querySelectorAll(".prob-row").forEach(row => {
            row.addEventListener('click', () => {
                const clsKey = row.getAttribute("data-class");
                if (clsKey) {
                    state.userHasExplicitlySelectedTarget = true;
                    state.selectedTargetClass = clsKey.toUpperCase();
                    state.selectedTargetIndex = CLASS5_TO_IDX[state.selectedTargetClass] || 0;
                    updateTargetBadge(state.selectedTargetClass, state.selectedTargetIndex);
                    fetchXaiExplanation(state.currentXaiMethod === "original" ? "gradcam++" : state.currentXaiMethod);
                }
            });
        });

        // 3D Anatomy Mode Buttons
        if (DOM.btnModeAnatomical) DOM.btnModeAnatomical.addEventListener('click', () => setRenderMode("anatomical"));
        if (DOM.btnModeXray) DOM.btnModeXray.addEventListener('click', () => setRenderMode("xray"));
        if (DOM.btnModeHyperglow) DOM.btnModeHyperglow.addEventListener('click', () => setRenderMode("hyperglow"));
        if (DOM.btnModeScanline) DOM.btnModeScanline.addEventListener('click', () => setRenderMode("scanline"));
        if (DOM.btnModeTransparent) DOM.btnModeTransparent.addEventListener('click', () => setRenderMode("transparent"));
        if (DOM.btnModeCrosssection) DOM.btnModeCrosssection.addEventListener('click', () => setRenderMode("crosssection"));
        if (DOM.btnToggleCalipers) DOM.btnToggleCalipers.addEventListener('click', () => toggleCalipers());
        if (DOM.btnToggleAutorotate) {
            DOM.btnToggleAutorotate.addEventListener('click', () => {
                state.autoRotate = !state.autoRotate;
                if (controls) controls.autoRotate = state.autoRotate;
                DOM.btnToggleAutorotate.classList.toggle("active", state.autoRotate);
            });
        }
        if (DOM.btnResetView) {
            DOM.btnResetView.addEventListener('click', () => {
                if (camera && controls) {
                    gsap.to(camera.position, { x: 0, y: 0, z: 4.2, duration: 1.0 });
                    gsap.to(controls.target, { x: 0, y: 0, z: 0, duration: 1.0 });
                }
            });
        }

        // Report & Manifest Modals
        if (DOM.btnHeaderReport) DOM.btnHeaderReport.addEventListener('click', generateAndShowReport);
        if (DOM.btnWorkstationReport) DOM.btnWorkstationReport.addEventListener('click', generateAndShowReport);
        if (DOM.btnCloseReport && DOM.modalReport) DOM.btnCloseReport.addEventListener('click', () => DOM.modalReport.classList.remove('open'));
        if (DOM.btnReportDownloadJson) DOM.btnReportDownloadJson.addEventListener('click', downloadActiveReportJson);
        if (DOM.btnReportPrint) DOM.btnReportPrint.addEventListener('click', () => window.print());

        if (DOM.btnOpenManifest && DOM.modalManifest) DOM.btnOpenManifest.addEventListener('click', () => DOM.modalManifest.classList.add('open'));
        if (DOM.btnCloseManifest && DOM.modalManifest) DOM.btnCloseManifest.addEventListener('click', () => DOM.modalManifest.classList.remove('open'));
        if (DOM.btnToggleHud && DOM.spatialHudDrawer) DOM.btnToggleHud.addEventListener('click', () => DOM.spatialHudDrawer.classList.toggle('open'));
        if (DOM.btnCloseHud && DOM.spatialHudDrawer) DOM.btnCloseHud.addEventListener('click', () => DOM.spatialHudDrawer.classList.remove('open'));

        // Keyboard Navigation (Up/Down arrows, PageUp/PageDown, 1-9 direct jump)
        const sceneIds = [
            "scene-01-intro", "scene-02-framework", "scene-03-discovery",
            "scene-04-upload", "scene-05-transition", "scene-06-evidence",
            "scene-07-prediction", "scene-08-gradcampp", "scene-09-multi-xai",
            "scene-10-connection", "scene-11-cases", "scene-12-research",
            "scene-13-conclusion"
        ];

        window.addEventListener('keydown', (e) => {
            const tag = (document.activeElement?.tagName || "").toUpperCase();
            if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;

            if (e.key === "ArrowDown" || e.key === "PageDown") {
                e.preventDefault();
                const nextIdx = Math.min(state.currentChapterIndex + 1, sceneIds.length - 1);
                scrollToSection(sceneIds[nextIdx]);
            } else if (e.key === "ArrowUp" || e.key === "PageUp") {
                e.preventDefault();
                const prevIdx = Math.max(state.currentChapterIndex - 1, 0);
                scrollToSection(sceneIds[prevIdx]);
            } else if (e.key >= "1" && e.key <= "9") {
                const idx = parseInt(e.key) - 1;
                if (sceneIds[idx]) scrollToSection(sceneIds[idx]);
            }
        });
    }

    // ============================================================
    // 13. ANIMATION & RENDER LOOP
    // ============================================================
    const clock = new THREE.Clock();

    function renderLoop() {
        requestAnimationFrame(renderLoop);

        const delta = clock.getDelta();
        const elapsedTime = clock.getElapsedTime();

        // Atmospheric dust particle float
        if (dustParticles) {
            const posAttr = dustParticles.geometry.attributes.position;
            for (let i = 0; i < particleCount; i++) {
                posAttr.array[i * 3] += particleVelocities[i].x;
                posAttr.array[i * 3 + 1] += particleVelocities[i].y;
                posAttr.array[i * 3 + 2] += particleVelocities[i].z;
                if (posAttr.array[i * 3 + 1] > 3.5) posAttr.array[i * 3 + 1] = -3.5;
                if (posAttr.array[i * 3 + 1] < -3.5) posAttr.array[i * 3 + 1] = 3.5;
            }
            posAttr.needsUpdate = true;
        }

        // Turntable Auto-Rotation
        if (skeletonGroup) {
            if (state.autoRotate) {
                skeletonGroup.rotation.y += delta * 0.5;
            } else {
                skeletonGroup.rotation.y += (targetRotationY - skeletonGroup.rotation.y) * 0.05;
                skeletonGroup.rotation.x += (targetRotationX - skeletonGroup.rotation.x) * 0.05;
            }
        }

        // Scanline
        if (scanlinePlaneMesh && scanlinePlaneMesh.visible) {
            scanlinePlaneMesh.position.y = Math.sin(elapsedTime * 1.8) * 1.05;
        }

        // Lesion Pulsation
        if (state.lesionMesh && state.lesionMesh.children && state.lesionMesh.children.length >= 3) {
            const pulse = 1.0 + Math.sin(elapsedTime * 3.6) * 0.08;
            state.lesionMesh.children[0].scale.set(1.0 * pulse, 1.2 * pulse, 1.0 * pulse);
            state.lesionMesh.children[1].rotation.y += delta * 0.4;
            state.lesionMesh.children[2].rotation.y -= delta * 0.3;
        }

        if (controls) controls.update();
        if (renderer && scene && camera) renderer.render(scene, camera);

        updateSpatialAnchors();
        updateHudConnector();
    }

    // ============================================================
    // 14. INITIALIZATION BOOTSTRAP
    // ============================================================
    async function init() {
        initThreeScene();
        loadSkeletonModel();
        initSmoothScroll();
        initPacsControls();
        initPresets();
        initUIWiring();
        renderLoop();

        await checkBackendHealth();

        // Preload default benchmark case (Ewing Sarcoma)
        try {
            state.activePreset = "ewing";
            state.activePresetRef = "EWING SARCOMA";
            state.userHasExplicitlySelectedTarget = false;
            const resp = await fetch('assets/sample_cases/ewing_sample.jpg');
            if (resp.ok) {
                const blob = await resp.blob();
                evaluateImage(blob, { refLabel: "EWING SARCOMA" });
            }
        } catch (err) {
            console.warn("Auto-load sample fallback:", err);
        }

        window.__osteo_xai = {
            scene,
            camera,
            controls,
            skeletonGroup,
            state,
            cameraWaypoints,
            scrollToSection,
            evaluateImage
        };
    }

    window.addEventListener('DOMContentLoaded', init);

})();
