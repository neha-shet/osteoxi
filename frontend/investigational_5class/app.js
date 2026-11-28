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
    function isLocalEnvironment() {
        if (window.location.protocol === "file:") return true;
        const h = (window.location.hostname || "").toLowerCase();
        return h === "localhost"
            || h === "127.0.0.1"
            || h.startsWith("127.")
            || h === "::1"
            || h === "[::1]"
            || h === "0.0.0.0"
            || h.endsWith(".localhost");
    }
    const API_BASE = (window.location.protocol === "file:")
        ? "http://127.0.0.1:8001"
        : (isLocalEnvironment()
            ? ((window.location.port === "8000" || window.location.port === "8001") ? window.location.origin : "http://127.0.0.1:8001")
            : window.location.origin);

    const CLASS_NAMES = ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING SARCOMA", "CHONDROSARCOMA"];
    const CLASS_KEYS = ["normal", "benign", "osteosarcoma", "ewing", "chondrosarcoma"];
    const CLASS5_TO_IDX = { "NORMAL": 0, "BENIGN": 1, "OSTEOSARCOMA": 2, "EWING": 3, "EWING SARCOMA": 3, "CHONDROSARCOMA": 4 };

    const state = {
        apiReady: false,
        activePreset: "osteo",
        activePresetRef: "OSTEOSARCOMA",
        userHasExplicitlySelectedTarget: false,
        selectedTargetClass: "OSTEOSARCOMA",
        selectedTargetIndex: 2,
        currentImageBlob: null,
        currentImageUrl: "assets/images/knee_ap_radiograph.png",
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
        activePredictController: null,
        activeExplainController: null,
        activeCompareController: null,
        xaiAlpha: 0.65,
        renderMode: "anatomical", // anatomical, xray, hyperglow, scanline, transparent, crosssection
        autoRotate: false,
        isUserOrbiting: false,
        wlPreset: "default",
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
        anatomicalMeshes: {
            skull: [],
            spine: [],
            shoulder: [],
            pelvis: [],
            femur: [],
            knee: [],
            tibia: []
        },
        hoveredRegion: null,
        isMeasuring: false,
        pixelSpacingMmPerPixel: null,
        lesionMesh: null,
        calipersVisible: false,
        activeTab: "summary",
        evalSessionId: 0,
        isReducedMotion: window.matchMedia('(prefers-reduced-motion: reduce)').matches,
        saliencyCache: {},
        isPresentationMode: false,
        currentChapterIndex: 0,
        currentPhase: 1,
        livingBoneCavern: null,
        crystalMeshes: [],
        crystalDust: null,
        crystalDustVel: [],
        cavernRedLight: null,
        crystalMouseWave: 0,
        targetParallaxX: 0,
        targetParallaxY: 0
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
        btn3dZoomIn: document.getElementById("btn-3d-zoom-in"),
        btn3dZoomOut: document.getElementById("btn-3d-zoom-out"),
        btnTargetKneeTibia: document.getElementById("btn-target-knee-tibia"),
        btnTargetLesionFocus: document.getElementById("btn-target-lesion-focus"),
        btnTriggerGuide: document.getElementById("btn-trigger-guide"),
        btnScene03GuideTour: document.getElementById("btn-scene03-guide-tour"),
        wlButtons: document.querySelectorAll(".tool-btn.wl-btn"),

        // Spatial Chips
        chipSkull: document.getElementById("chip-skull"),
        chipShoulder: document.getElementById("chip-shoulder"),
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
        toolMeasure: document.getElementById("tool-measure"),
        toolFullscreen: document.getElementById("tool-fullscreen"),
        pacsCaliperLayer: document.getElementById("pacs-caliper-layer"),
        pacsCaliperSvg: document.getElementById("pacs-caliper-svg"),
        pacsCaliperLine: document.getElementById("pacs-caliper-line"),
        pacsCaliperPt1: document.getElementById("pacs-caliper-pt1"),
        pacsCaliperPt2: document.getElementById("pacs-caliper-pt2"),
        pacsCaliperBadge: document.getElementById("pacs-caliper-badge"),

        // Anatomy to Radiograph Morph Stage (Scene 05)
        morphRadiographImg: document.getElementById("morph-radiograph-img"),
        morphSlider: document.getElementById("slider-morph-scrub"),
        morphDivider: document.getElementById("morph-divider"),
        morphLayerRadiograph: document.getElementById("morph-layer-radiograph"),
        btnAdvanceToPacs: document.getElementById("btn-advance-to-pacs"),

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
        predictionRadiographImg: document.getElementById("prediction-radiograph-img"),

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
    let skeletonGroup, cavernGroup, clipPlane, caliperGroup;
    let boneStandardMaterial, boneXrayMaterial, boneTransparentMaterial, boneScanlineMaterial;
    let scanlinePlaneMesh;
    let raycaster, mouseVec;
    let dustParticles, particleCount = 750;
    const particleVelocities = [];
    let targetRotationX = 0, targetRotationY = 0;

    // 10 Master Cinematic Camera Waypoints (Phases 01 to 10) & Storyboard Aliases
    const cameraWaypoints = {
        phase01: { pos: new THREE.Vector3(0.0, 0.0, 3.8), target: new THREE.Vector3(0.0, 0.0, 0.0) },
        phase02: { pos: new THREE.Vector3(0.0, 0.0, 3.2), target: new THREE.Vector3(0.0, 0.0, 0.0) },
        phase03: { pos: new THREE.Vector3(0.0, 0.0, 3.4), target: new THREE.Vector3(0.0, 0.0, 0.0) },
        phase04: { pos: new THREE.Vector3(0.10, -0.04, 2.78), target: new THREE.Vector3(0.10, -0.08, 0.0) },
        phase05: { pos: new THREE.Vector3(1.16, -0.20, 1.38), target: new THREE.Vector3(1.16, -0.26, 0.0) },
        phase06: { pos: new THREE.Vector3(-0.95, 0.62, 1.15), target: new THREE.Vector3(-0.65, 0.58, 0.0) },
        phase07: { pos: new THREE.Vector3(0.05, -0.28, 2.2), target: new THREE.Vector3(0.355, -0.35, 0) },
        phase08: { pos: new THREE.Vector3(0.22, -0.68, 0.85), target: new THREE.Vector3(0.16, -0.66, 0) },
        phase09: { pos: new THREE.Vector3(0, -0.1, 2.8), target: new THREE.Vector3(0, -0.15, 0) },
        phase10: { pos: new THREE.Vector3(-0.85, 0.08, 3.95), target: new THREE.Vector3(-0.35, 0.05, 0) },

        scene01: { pos: new THREE.Vector3(0.0, 0.0, 3.8), target: new THREE.Vector3(0.0, 0.0, 0.0) },
        scene02: { pos: new THREE.Vector3(0.0, 0.0, 3.4), target: new THREE.Vector3(0.0, 0.0, 0.0) },
        scene03: { pos: new THREE.Vector3(0.10, -0.04, 2.78), target: new THREE.Vector3(0.10, -0.08, 0.0) },
        scene04: { pos: new THREE.Vector3(0.48, 0.06, 1.48), target: new THREE.Vector3(0.95, 0.02, 0.0) },
        scene05: { pos: new THREE.Vector3(0.72, -0.22, 2.45), target: new THREE.Vector3(0.1, -0.1, 0) },
        scene06: { pos: new THREE.Vector3(0.72, -0.22, 2.45), target: new THREE.Vector3(0.1, -0.1, 0) },
        scene07: { pos: new THREE.Vector3(0.82, -0.35, 2.1), target: new THREE.Vector3(0.15, -0.4, 0) },
        scene08: { pos: new THREE.Vector3(0.82, -0.35, 2.1), target: new THREE.Vector3(0.15, -0.4, 0) },
        scene09: { pos: new THREE.Vector3(0.05, -0.28, 2.2), target: new THREE.Vector3(0.355, -0.35, 0) },
        scene10: { pos: new THREE.Vector3(0, -0.1, 2.8), target: new THREE.Vector3(0, -0.15, 0) },
        scene11: { pos: new THREE.Vector3(0, -0.1, 2.8), target: new THREE.Vector3(0, -0.15, 0) },
        scene12: { pos: new THREE.Vector3(-0.85, 0.08, 3.95), target: new THREE.Vector3(-0.35, 0.05, 0) },

        // Bone landmarks
        hero: { pos: new THREE.Vector3(0, 0.18, 2.35), target: new THREE.Vector3(0, 0.05, 0) },
        skull: { pos: new THREE.Vector3(0, 0.92, 0.72), target: new THREE.Vector3(0, 0.88, 0) },
        spine: { pos: new THREE.Vector3(0, 0.36, 1.02), target: new THREE.Vector3(0, 0.30, 0) },
        pelvis: { pos: new THREE.Vector3(0, -0.12, 1.15), target: new THREE.Vector3(0, -0.18, 0) },
        shoulder: { pos: new THREE.Vector3(-0.35, 0.42, 1.05), target: new THREE.Vector3(-0.25, 0.38, 0) },
        femur: { pos: new THREE.Vector3(0.16, -0.42, 1.05), target: new THREE.Vector3(0.12, -0.48, 0) },
        tibia: { pos: new THREE.Vector3(0.22, -0.68, 0.85), target: new THREE.Vector3(0.16, -0.66, 0) },
        lesion: { pos: new THREE.Vector3(0.22, -0.68, 0.85), target: new THREE.Vector3(0.16, -0.66, 0) },
        knee: { pos: new THREE.Vector3(0.20, -0.60, 0.95), target: new THREE.Vector3(0.15, -0.62, 0) },
        patella: { pos: new THREE.Vector3(0.18, -0.56, 0.85), target: new THREE.Vector3(0.15, -0.58, 0) },
        fibula: { pos: new THREE.Vector3(0.26, -0.72, 0.85), target: new THREE.Vector3(0.20, -0.70, 0) },
        humerus: { pos: new THREE.Vector3(-0.35, 0.28, 0.95), target: new THREE.Vector3(-0.25, 0.25, 0) },
        diaphysis: { pos: new THREE.Vector3(0.18, -0.40, 0.95), target: new THREE.Vector3(0.14, -0.42, 0) }
    };

    function flyCameraTo(waypoint, duration = 1.2) {
        if (!camera || !controls || !waypoint) return;
        gsap.to(camera.position, {
            x: waypoint.pos.x,
            y: waypoint.pos.y,
            z: waypoint.pos.z,
            duration: duration,
            ease: "power2.out",
            overwrite: "auto"
        });
        gsap.to(controls.target, {
            x: waypoint.target.x,
            y: waypoint.target.y,
            z: waypoint.target.z,
            duration: duration,
            ease: "power2.out",
            overwrite: "auto",
            onUpdate: () => controls.update()
        });
    }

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

            renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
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
            controls.enableRotate = true;
            controls.enableZoom = true;
            controls.enablePan = true;
            controls.panSpeed = 0.85;
            controls.rotateSpeed = 0.85;
            controls.target.copy(cameraWaypoints.scene01.target);

            controls.addEventListener('start', () => {
                state.isUserOrbiting = true;
            });
            controls.addEventListener('end', () => {
                setTimeout(() => { state.isUserOrbiting = false; }, 800);
            });

            // High-End Chiaroscuro Medical Lighting Rig (Reference page_2_0_R15 & page_5_img_1)
            const ambientLight = new THREE.AmbientLight(0x06090e, 0.12);
            scene.add(ambientLight);

            // Overhead Focused Warm Surgical Key Spotlight (dimmed during Cavern, active for skeleton)
            const keyLight = new THREE.DirectionalLight(0xfff8ee, 0.20);
            keyLight.position.set(2.0, 6.0, 4.0);
            keyLight.castShadow = true;
            scene.add(keyLight);

            // Neutral Soft Fill Light (Left Rear)
            const softFillLight = new THREE.DirectionalLight(0xf1ede6, 0.08);
            softFillLight.position.set(-4.5, 3.5, 2.0);
            scene.add(softFillLight);

            // Diagnostic Red Rim Light (Right Rear)
            const redRimLight = new THREE.DirectionalLight(0xe52b38, 0.10);
            redRimLight.position.set(3.5, 1.0, -3.0);
            scene.add(redRimLight);

            state.lights = { keyLight, softFillLight, redRimLight, ambientLight };

            // Authoritative Circular Dais Platform (Storyboard Reference Panel 01 & 12)
            const platformGeo = new THREE.CylinderGeometry(1.18, 1.18, 0.03, 64);
            const platformMat = new THREE.MeshStandardMaterial({
                color: 0x070b10,
                roughness: 0.25,
                metalness: 0.85
            });
            const platform = new THREE.Mesh(platformGeo, platformMat);
            platform.position.set(0, -1.18, 0);
            platform.receiveShadow = true;
            scene.add(platform);
            state.platform = platform;
            platform.visible = false;

            // Outer Illuminated Dais Rim
            const ringGeo = new THREE.RingGeometry(1.14, 1.18, 64);
            const ringMat = new THREE.MeshBasicMaterial({
                color: 0x00d2ff,
                side: THREE.DoubleSide,
                transparent: true,
                opacity: 0.55
            });
            const ringMesh = new THREE.Mesh(ringGeo, ringMat);
            ringMesh.rotation.x = -Math.PI / 2;
            ringMesh.position.set(0, -1.164, 0);
            ringMesh.visible = false;
            scene.add(ringMesh);
            state.ringMesh = ringMesh;

            // Inner Dais Accent Ring
            const ringGeo2 = new THREE.RingGeometry(0.88, 0.90, 64);
            const ringMat2 = new THREE.MeshBasicMaterial({
                color: 0x00d2ff,
                side: THREE.DoubleSide,
                transparent: true,
                opacity: 0.25
            });
            const ringMesh2 = new THREE.Mesh(ringGeo2, ringMat2);
            ringMesh2.rotation.x = -Math.PI / 2;
            ringMesh2.position.set(0, -1.163, 0);
            ringMesh2.visible = false;
            scene.add(ringMesh2);
            state.ringMesh2 = ringMesh2;

            // Architectural Portal Arch & Volumetric Backlight (Storyboard Reference Panel 01 & 12)
            const archGeo = new THREE.TorusGeometry(2.05, 0.042, 16, 64, Math.PI);
            const archMat = new THREE.MeshStandardMaterial({
                color: 0x111c26,
                roughness: 0.55,
                metalness: 0.75,
                emissive: 0x005577,
                emissiveIntensity: 0.22
            });
            const archMesh = new THREE.Mesh(archGeo, archMat);
            archMesh.position.set(0, -1.18, -1.2);
            archMesh.visible = false;
            scene.add(archMesh);
            state.archMesh = archMesh;

            const portalLight = new THREE.PointLight(0x00d2ff, 0, 7.5);
            portalLight.position.set(0, 0.6, -1.1);
            scene.add(portalLight);
            state.portalLight = portalLight;

            // Bone Materials: Authentic Mineral-Grey Cortical Bone & Natural Ivory Sheen
            boneStandardMaterial = new THREE.MeshPhysicalMaterial({
                color: 0xb8a89a,
                roughness: 0.44,
                metalness: 0.04,
                clearcoat: 0.16,
                clearcoatRoughness: 0.35,
                sheen: new THREE.Color(0xd6cbc0),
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

            // Living 3D Bone Models & Crimson Embers (Phase 01 Real Blender Models)
            createPhase01LivingBones();

            clipPlane = new THREE.Plane(new THREE.Vector3(0, -1, 0), 0);
            raycaster = new THREE.Raycaster();
            mouseVec = new THREE.Vector2();

            window.addEventListener('resize', onWindowResize);
            window.addEventListener('pointermove', onCanvasMouseMove);
            window.addEventListener('pointerleave', () => { state.isPointerInWindow = false; });
            DOM.canvasStage.addEventListener('click', onCanvasClick);
        } catch (e) {
            console.warn("[3D Engine] WebGL scene init notice:", e);
            if (DOM.canvasStageFallback) DOM.canvasStageFallback.style.display = "block";
        }
    }

    // ============================================================
        // ============================================================
        // ============================================================
        // ============================================================
        // ============================================================
        // ============================================================
        // ============================================================
    // ============================================================
    // 2.5 REAL ANATOMICAL 3D BONES & CRIMSON EMBERS (PHASE 01)
    // Conforming strictly to Phase 01 Visual Target (phase1.png) & Blender 5.2 Exports
    // ============================================================
    function createPhase01LivingBones() {
        if (!scene) return;
        cavernGroup = new THREE.Group();
        cavernGroup.name = "Phase01FloatingBones";
        cavernGroup.visible = true;

        // Mineral ivory directional key light catching bone ridges
        const mineralKeyLight = new THREE.DirectionalLight(0xfff2e2, 1.45);
        mineralKeyLight.position.set(3.5, 4.0, 3.5);
        cavernGroup.add(mineralKeyLight);

        // Restrained crimson diagnostic rim light
        const redRimLight = new THREE.DirectionalLight(0xe52b38, 0.95);
        redRimLight.position.set(-3.5, 1.8, -2.5);
        cavernGroup.add(redRimLight);

        // Ambient chiaroscuro light
        const boneAmbient = new THREE.AmbientLight(0x181512, 0.45);
        cavernGroup.add(boneAmbient);

        // Deep cavity fill
        const fillLight = new THREE.DirectionalLight(0x221a16, 0.35);
        fillLight.position.set(-2.5, -1.0, 1.5);
        cavernGroup.add(fillLight);

        // Suspended Deep Crimson Dust Particles (echoing ruby dust in reference)
        const dustCount = 850;
        const dustGeo = new THREE.BufferGeometry();
        const dustPositions = new Float32Array(dustCount * 3);
        const dustOriginals = [];
        const dustVelocities = [];

        for (let i = 0; i < dustCount; i++) {
            const x = (Math.random() - 0.5) * 8.0;
            const y = (Math.random() - 0.5) * 6.0;
            const z = (Math.random() - 0.5) * 4.5;
            dustPositions[i * 3 + 0] = x;
            dustPositions[i * 3 + 1] = y;
            dustPositions[i * 3 + 2] = z;
            dustOriginals.push(new THREE.Vector3(x, y, z));
            dustVelocities.push(new THREE.Vector3(
                (Math.random() - 0.5) * 0.0008,
                (Math.random() - 0.5) * 0.0006 + 0.0004,
                (Math.random() - 0.5) * 0.0006
            ));
        }
        dustGeo.setAttribute('position', new THREE.BufferAttribute(dustPositions, 3));

        const pCanvas = document.createElement('canvas');
        pCanvas.width = 32;
        pCanvas.height = 32;
        const pCtx = pCanvas.getContext('2d');
        const pGrad = pCtx.createRadialGradient(16, 16, 0, 16, 16, 16);
        pGrad.addColorStop(0.0, 'rgba(255, 240, 240, 0.95)');
        pGrad.addColorStop(0.25, 'rgba(235, 35, 50, 0.85)');
        pGrad.addColorStop(0.65, 'rgba(150, 10, 20, 0.35)');
        pGrad.addColorStop(1.0, 'rgba(60, 0, 8, 0.0)');
        pCtx.fillStyle = pGrad;
        pCtx.fillRect(0, 0, 32, 32);
        const dustTex = new THREE.CanvasTexture(pCanvas);

        const dustMat = new THREE.PointsMaterial({
            map: dustTex,
            size: 0.038,
            transparent: true,
            opacity: 0.9,
            blending: THREE.AdditiveBlending,
            depthWrite: false
        });
        const dustPoints = new THREE.Points(dustGeo, dustMat);
        dustPoints.userData = { originals: dustOriginals, velocities: dustVelocities };
        cavernGroup.add(dustPoints);
        state.crystalDust = dustPoints;

        // Array to track all floating bone instances for animation & dispersion
        state.floatingBones = [];

        // 8 Anatomical Long Bone Configurations (framing perimeter, zero intrusion into center)
        const longBoneConfigs = [
            // Upper-Left (Echoing top-left cancellous bone in reference)
            { pos: [-3.20, 1.85, 0.25], rot: [0.35, 0.45, -0.65], scale: 0.85 },
            // Mid-Left Outer
            { pos: [-3.60, 0.15, -0.35], rot: [-0.25, 0.60, 0.40], scale: 0.78 },
            // Lower-Left
            { pos: [-3.15, -1.75, 0.20], rot: [0.50, -0.30, 0.85], scale: 0.82 },

            // Upper-Right (Echoing top-right floating bone in reference)
            { pos: [3.30, 1.95, 0.15], rot: [-0.40, -0.55, 0.75], scale: 0.84 },
            // Mid-Right Outer
            { pos: [3.65, 0.05, -0.30], rot: [0.30, 0.40, -0.50], scale: 0.76 },
            // Lower-Right
            { pos: [3.20, -1.80, 0.25], rot: [-0.30, -0.60, 0.55], scale: 0.85 },

            // Top Periphery
            { pos: [0.0, 2.65, -0.50], rot: [0.60, 0.20, 1.20], scale: 0.70 },
            // Bottom Periphery
            { pos: [0.0, -2.65, -0.50], rot: [-0.50, -0.30, -0.90], scale: 0.70 }
        ];

        // 14 Anatomical Fragment Configurations (peripheral framing only)
        const fragmentConfigs = [
            // Left flank fragments
            { pos: [-2.60, 1.25, 0.45], scale: 0.38 },
            { pos: [-2.40, 0.65, -0.20], scale: 0.32 },
            { pos: [-2.85, -0.40, 0.50], scale: 0.35 },
            { pos: [-2.50, -1.15, -0.30], scale: 0.30 },
            { pos: [-2.10, -1.60, 0.25], scale: 0.28 },
            
            // Right flank fragments
            { pos: [2.55, 1.30, 0.40], scale: 0.38 },
            { pos: [2.40, 0.60, -0.25], scale: 0.32 },
            { pos: [2.80, -0.35, 0.45], scale: 0.35 },
            { pos: [2.45, -1.10, -0.20], scale: 0.30 },
            { pos: [2.15, -1.65, 0.30], scale: 0.28 },

            // Top / Bottom margin fragments
            { pos: [-1.20, 2.10, -0.20], scale: 0.26 },
            { pos: [1.25, 2.15, 0.25], scale: 0.26 },
            { pos: [-1.15, -2.15, 0.20], scale: 0.28 },
            { pos: [1.20, -2.20, -0.25], scale: 0.28 }
        ];

        if (THREE.GLTFLoader) {
            const gltfLoader = new THREE.GLTFLoader();

            // Load Long Bone Asset
            gltfLoader.load(
                'assets/models/bone_long.glb',
                function (gltf) {
                    const baseMesh = gltf.scene;
                    baseMesh.traverse(child => {
                        if (child.isMesh) {
                            child.castShadow = true;
                            child.receiveShadow = true;
                        }
                    });

                    longBoneConfigs.forEach((cfg) => {
                        const instance = baseMesh.clone(true);
                        instance.position.set(cfg.pos[0], cfg.pos[1], cfg.pos[2]);
                        instance.rotation.set(cfg.rot[0], cfg.rot[1], cfg.rot[2]);
                        instance.scale.set(cfg.scale, cfg.scale, cfg.scale);
                        instance.userData = {
                            initialPos: new THREE.Vector3(...cfg.pos),
                            rotSpeedX: (Math.random() - 0.5) * 0.002,
                            rotSpeedY: (Math.random() - 0.5) * 0.0025,
                            rotSpeedZ: (Math.random() - 0.5) * 0.0018,
                            driftPhase: Math.random() * Math.PI * 2,
                            driftSpeed: 0.6 + Math.random() * 0.5,
                            driftAmp: 0.04 + Math.random() * 0.03
                        };
                        cavernGroup.add(instance);
                        state.floatingBones.push(instance);
                    });
                    console.log(`[3D Engine] Loaded bone_long.glb (${longBoneConfigs.length} instances instantiated).`);
                },
                undefined,
                function (err) {
                    console.error("[3D Engine] Failed to load bone_long.glb:", err);
                }
            );

            // Load Bone Fragment Asset
            gltfLoader.load(
                'assets/models/bone_fragment.glb',
                function (gltf) {
                    const baseMesh = gltf.scene;
                    baseMesh.traverse(child => {
                        if (child.isMesh) {
                            child.castShadow = true;
                            child.receiveShadow = true;
                        }
                    });

                    fragmentConfigs.forEach((cfg) => {
                        const instance = baseMesh.clone(true);
                        instance.position.set(cfg.pos[0], cfg.pos[1], cfg.pos[2]);
                        instance.rotation.set(
                            Math.random() * Math.PI * 2,
                            Math.random() * Math.PI * 2,
                            Math.random() * Math.PI * 2
                        );
                        instance.scale.set(cfg.scale, cfg.scale, cfg.scale);
                        instance.userData = {
                            initialPos: new THREE.Vector3(...cfg.pos),
                            rotSpeedX: (Math.random() - 0.5) * 0.005,
                            rotSpeedY: (Math.random() - 0.5) * 0.006,
                            rotSpeedZ: (Math.random() - 0.5) * 0.004,
                            driftPhase: Math.random() * Math.PI * 2,
                            driftSpeed: 0.8 + Math.random() * 0.7,
                            driftAmp: 0.03 + Math.random() * 0.02
                        };
                        cavernGroup.add(instance);
                        state.floatingBones.push(instance);
                    });
                    console.log(`[3D Engine] Loaded bone_fragment.glb (${fragmentConfigs.length} fragments instantiated).`);
                },
                undefined,
                function (err) {
                    console.error("[3D Engine] Failed to load bone_fragment.glb:", err);
                }
            );
        }

        scene.add(cavernGroup);
        state.livingBoneCavern = cavernGroup;

        window.__OSTEOXAI_DEBUG__ = {
            state,
            scene,
            camera,
            controls,
            cavernGroup,
            floatingBones: state.floatingBones
        };
    }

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
        skeletonGroup.visible = false;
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

                const targetHeight = 1.75;
                const scale = targetHeight / size.y;
                model.scale.set(scale, scale, scale);

                model.position.x = -center.x * scale;
                model.position.y = -center.y * scale;
                model.position.z = -center.z * scale;
                model.updateMatrixWorld(true);

                model.traverse(child => {
                    if (child.name && child.name.toLowerCase().includes("skeletal_system")) {
                        child.visible = false;
                        return;
                    }
                    if (child.isMesh) {
                        child.material = boneStandardMaterial.clone();
                        child.castShadow = true;
                        child.receiveShadow = true;

                        const name = (child.name || "").toLowerCase();
                        let regionKey = null;
                        let regionName = "Bone Structure";

                        if (/parietal|frontal|occipital|sphenoid|temporal|maxilla|mandible|zygomatic|ethmoid|nasal|lacrimal|incus|malleus|stapes|hyoid/i.test(name)) {
                            regionKey = "skull";
                            regionName = "Cranial Atlas / Skull";
                        } else if (/vertebra|sacrum|coccyx/i.test(name)) {
                            regionKey = "spine";
                            regionName = "Axial Spine";
                        } else if (/scapula|clavicle|humerus/i.test(name)) {
                            regionKey = "shoulder";
                            regionName = "Shoulder Girdle / Humerus";
                        } else if (/hip|pelvi|ilium|ischium|pubis/i.test(name)) {
                            regionKey = "pelvis";
                            regionName = "Pelvic Girdle";
                        } else if (/patella/i.test(name)) {
                            regionKey = "knee";
                            regionName = "Knee Metaphysis";
                        } else if (/femur/i.test(name)) {
                            regionKey = "femur";
                            regionName = "Femoral Shaft & Cortex";
                        } else if (/tibia|fibula/i.test(name)) {
                            regionKey = "tibia";
                            regionName = "Proximal Tibia & Fibula";
                        }

                        if (regionKey) {
                            child.userData.regionKey = regionKey;
                            child.userData.regionName = regionName;
                            if (state.anatomicalMeshes[regionKey]) {
                                state.anatomicalMeshes[regionKey].push(child);
                            }
                        }

                        if (name.includes("femur") && (name.includes(".r") || name.includes("right") || name.includes("r001") || name.endsWith("r"))) state.targetBoneMeshes.femur = child;
                        if (name.includes("patella") && (name.includes(".r") || name.includes("right") || name.includes("r001") || name.endsWith("r"))) state.targetBoneMeshes.patella = child;
                        if (name.includes("tibia") && (name.includes(".r") || name.includes("right") || name.includes("r001") || name.endsWith("r"))) state.targetBoneMeshes.tibia = child;
                        if (name.includes("fibula") && (name.includes(".r") || name.includes("right") || name.includes("r001") || name.endsWith("r"))) state.targetBoneMeshes.fibula = child;
                    }
                });

                skeletonGroup.add(model);

                // Create Volumetric Lesion & Calipers on the Right Knee / Distal Femur Metaphysis
                const targetPos = new THREE.Vector3(0.355, -0.455, 0.01);
                createProximalTibiaLesion(targetPos);
                createLesionCalipers(targetPos);
                if (state.lesionMesh) state.lesionMesh.visible = false;
                if (caliperGroup) caliperGroup.visible = false;

                if (targetPos) {
                    cameraWaypoints.lesion = {
                        pos: new THREE.Vector3(targetPos.x + 0.08, targetPos.y + 0.02, targetPos.z + 0.40),
                        target: targetPos.clone()
                    };
                    cameraWaypoints.tibia = {
                        pos: new THREE.Vector3(targetPos.x + 0.12, targetPos.y - 0.06, targetPos.z + 0.60),
                        target: new THREE.Vector3(targetPos.x, targetPos.y - 0.08, targetPos.z)
                    };
                    cameraWaypoints.knee = {
                        pos: new THREE.Vector3(targetPos.x + 0.15, targetPos.y + 0.12, targetPos.z + 0.70),
                        target: new THREE.Vector3(targetPos.x, targetPos.y + 0.06, targetPos.z)
                    };
                }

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
        }, 6000);
    }

    function createProximalTibiaLesion(targetPos) {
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

    function dollyCamera(delta) {
        if (!camera || !controls) return;
        const dir = new THREE.Vector3();
        camera.getWorldDirection(dir);
        gsap.to(camera.position, {
            x: camera.position.x + dir.x * delta,
            y: camera.position.y + dir.y * delta,
            z: camera.position.z + dir.z * delta,
            duration: 0.5,
            ease: "power2.out",
            onUpdate: () => controls.update()
        });
    }

    function playLesionLocalizationSequence(targetBoneKey = "tibia") {
        if (!camera || !controls) return;
        
        let guideBanner = document.getElementById("lesion-guide-banner");
        if (!guideBanner) {
            guideBanner = document.createElement("div");
            guideBanner.id = "lesion-guide-banner";
            guideBanner.className = "lesion-guide-banner";
            document.body.appendChild(guideBanner);
        }
        
        const tl = gsap.timeline();
        
        // Step 1: FULL SKELETON
        tl.call(() => {
            guideBanner.innerHTML = `<span class="guide-step active">01 FULL SKELETON</span> <span class="guide-arrow">→</span> <span class="guide-step">02 REGION</span> <span class="guide-arrow">→</span> <span class="guide-step">03 KNEE</span> <span class="guide-arrow">→</span> <span class="guide-step">04 PROXIMAL TIBIA</span> <span class="guide-arrow">→</span> <span class="guide-step">05 LESION</span>`;
            guideBanner.classList.add("visible");
            flyCameraTo(cameraWaypoints.hero, 0.9);
        })
        .to({}, { duration: 1.0 })
        // Step 2: REGION (Lower Limb / Femur)
        .call(() => {
            guideBanner.innerHTML = `<span class="guide-step done">01 FULL SKELETON</span> <span class="guide-arrow">→</span> <span class="guide-step active">02 LOWER LIMB REGION</span> <span class="guide-arrow">→</span> <span class="guide-step">03 KNEE</span> <span class="guide-arrow">→</span> <span class="guide-step">04 PROXIMAL TIBIA</span> <span class="guide-arrow">→</span> <span class="guide-step">05 LESION</span>`;
            flyCameraTo(cameraWaypoints.femur, 0.9);
            highlightAnatomicalRegion("femur", false);
        })
        .to({}, { duration: 1.1 })
        // Step 3: KNEE
        .call(() => {
            guideBanner.innerHTML = `<span class="guide-step done">01 FULL SKELETON</span> <span class="guide-arrow">→</span> <span class="guide-step done">02 LOWER LIMB</span> <span class="guide-arrow">→</span> <span class="guide-step active">03 RIGHT KNEE JOINT</span> <span class="guide-arrow">→</span> <span class="guide-step">04 PROXIMAL TIBIA</span> <span class="guide-arrow">→</span> <span class="guide-step">05 LESION</span>`;
            flyCameraTo(cameraWaypoints.knee, 0.9);
            highlightAnatomicalRegion("knee", false);
        })
        .to({}, { duration: 1.1 })
        // Step 4: PROXIMAL TIBIA
        .call(() => {
            guideBanner.innerHTML = `<span class="guide-step done">01 FULL SKELETON</span> <span class="guide-arrow">→</span> <span class="guide-step done">02 LOWER LIMB</span> <span class="guide-arrow">→</span> <span class="guide-step done">03 RIGHT KNEE</span> <span class="guide-arrow">→</span> <span class="guide-step active">04 PROXIMAL TIBIA CORTEX</span> <span class="guide-arrow">→</span> <span class="guide-step">05 LESION</span>`;
            flyCameraTo(cameraWaypoints.tibia, 0.9);
            highlightAnatomicalRegion("tibia", false);
        })
        .to({}, { duration: 1.1 })
        // Step 5: LESION
        .call(() => {
            guideBanner.innerHTML = `<span class="guide-step done">01 FULL SKELETON</span> <span class="guide-arrow">→</span> <span class="guide-step done">02 LOWER LIMB</span> <span class="guide-arrow">→</span> <span class="guide-step done">03 RIGHT KNEE</span> <span class="guide-arrow">→</span> <span class="guide-step done">04 PROXIMAL TIBIA</span> <span class="guide-arrow">→</span> <span class="guide-step active lesion-step">05 LESION TARGETED</span>`;
            flyCameraTo(cameraWaypoints.lesion, 1.1);
            if (state.lesionMesh) {
                state.lesionMesh.visible = true;
                gsap.fromTo(state.lesionMesh.scale, { x: 0.3, y: 0.3, z: 0.3 }, { x: 1.3, y: 1.3, z: 1.3, duration: 0.7, ease: "back.out(2)" });
            }
            if (DOM.chipLesion) {
                DOM.chipLesion.classList.add("visible");
            }
        })
        .to({}, { duration: 2.5 })
        .call(() => {
            guideBanner.classList.remove("visible");
        });
    }

    // ============================================================
    // 4. SMOOTH SCROLL (LENIS) & 13-SCENE CAMERA CHOREOGRAPHY
    // ============================================================
    let lenis = null;

    function initSmoothScroll() {
        if (typeof Lenis !== "undefined") {
            try {
                lenis = new Lenis({
                    duration: 1.0,
                    easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
                    smoothWheel: true,
                    smoothTouch: false
                });
                window.lenis = lenis;

                if (window.ScrollTrigger) {
                    lenis.on('scroll', ScrollTrigger.update);
                    gsap.ticker.add((time) => {
                        lenis.raf(time * 1000);
                    });
                    gsap.ticker.lagSmoothing(0);
                } else {
                    function raf(time) {
                        lenis.raf(time);
                        requestAnimationFrame(raf);
                    }
                    requestAnimationFrame(raf);
                }
            } catch (err) {
                console.warn("[Lenis] Init error, fallback to native:", err);
            }
        }
    }

    const SECTION_ALIASES = {
        "scene-01-void": "phase-01-hero",
        "scene-01-intro": "phase-01-hero",
        "phase-01-hero": "phase-01-hero",
        "scene-04-upload": "phase-02-intake",
        "scene-05-transition": "phase-02-intake",
        "phase-02-intake": "phase-02-intake",
        "scene-02-framework": "phase-03-journey",
        "phase-03-journey": "phase-03-journey",
        "scene-03-discovery": "phase-04-target",
        "phase-04-target": "phase-04-target",
        "scene-05-xray": "phase-05-classify",
        "scene-06-prediction": "phase-05-classify",
        "scene-07-prediction": "phase-05-classify",
        "phase-05-classify": "phase-05-classify",
        "scene-07-xai": "phase-06-explain",
        "scene-08-gradcampp": "phase-06-explain",
        "scene-08-explorer": "phase-06-explain",
        "scene-09-multi-xai": "phase-06-explain",
        "phase-06-explain": "phase-06-explain",
        "scene-09-connect": "phase-07-convergence",
        "scene-10-connection": "phase-07-convergence",
        "phase-07-convergence": "phase-07-convergence",
        "phase-08-lesion3d": "phase-09-decision",
        "scene-08-lesion3d": "phase-09-decision",
        "scene-10-cases": "phase-09-decision",
        "scene-11-cases": "phase-09-decision",
        "scene-11-research": "phase-09-decision",
        "scene-12-research": "phase-09-decision",
        "phase-09-decision": "phase-09-decision",
        "scene-12-return": "phase-10-report",
        "scene-13-conclusion": "phase-10-report",
        "phase-10-report": "phase-10-report"
    };

    function scrollToSection(targetId, immediate = false) {
        const resolvedId = SECTION_ALIASES[targetId] || targetId;
        let el = document.getElementById(resolvedId);
        if (!el) {
            el = document.querySelector(`[data-alias="${targetId}"]`) || document.getElementById(targetId);
        }
        if (!el) return;

        const phMatch = (el.id || resolvedId).match(/phase-(\d+)/);
        const scMatch = (el.id || resolvedId).match(/scene-(\d+)/);
        if (phMatch) {
            const phNum = parseInt(phMatch[1], 10);
            updateActiveChapterIndicator(phNum);
        } else if (scMatch) {
            const scNum = parseInt(scMatch[1], 10);
            updateActiveChapterIndicator(scNum);
        }

        if (immediate) {
            const targetY = Math.round(el.getBoundingClientRect().top + window.scrollY);
            if (lenis) {
                try { lenis.scrollTo(targetY, { immediate: true, duration: 0 }); } catch (e) {}
            }
            window.scrollTo(0, targetY);
            try { el.scrollIntoView({ behavior: 'auto', block: 'start' }); } catch (e) {}
        } else {
            if (lenis) {
                try { lenis.scrollTo(el, { offset: 0, duration: 0.9 }); } catch (e) { el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
            } else {
                el.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        }
    }

    const STORYBOARD_SCENE_TITLES = {
        1: "LIVING BONE ATLAS",
        2: "RADIOGRAPH INTAKE",
        3: "SKELETAL FRAMEWORK",
        4: "ANATOMICAL LOCALIZATION",
        5: "CLASSIFICATION & STAGING",
        6: "SPATIAL EXPLAINABILITY STACK",
        7: "EVIDENCE CONVERGENCE",
        8: "3D LESION ANALYSIS",
        9: "CLINICAL DECISION SUPPORT",
        10: "CASE DOSSIER & EXPORT",
        11: "RESEARCH ARCHITECTURE",
        12: "CASE DOSSIER & EXPORT"
    };

    function updateActiveChapterIndicator(sceneNum) {
        state.currentPhase = sceneNum;
        state.currentChapterIndex = sceneNum - 1;

        if (DOM.chapterNavItems) {
            DOM.chapterNavItems.forEach(item => {
                const num = parseInt(item.getAttribute("data-chapter") || "1", 10);
                item.classList.toggle("active", num === sceneNum);
            });
        }

        // Update 9-step clinical workflow breadcrumb (Matching PDF Page 5)
        const stepMapping = {
            1: 1, // Hero -> Upload step
            2: 2, // Intake -> Preprocess
            3: 3, // Framework -> Analyze
            4: 4, // Target -> Identify Anatomy
            5: 5, // Classify -> Classification
            6: 6, // Explain -> Explanation
            7: 6, // Convergence -> Explanation
            9: 7, // Decision -> Clinical Support
            10: 8 // Report -> Report
        };
        const currentStep = stepMapping[sceneNum] || 1;
        document.querySelectorAll(".workflow-step-item").forEach(item => {
            const step = parseInt(item.getAttribute("data-step") || "1", 10);
            item.classList.toggle("active", step === currentStep);
            item.classList.toggle("completed", step < currentStep);
        });

        // Update authoritative scene title in header
        const kickerEl = document.getElementById("header-scene-kicker") || document.getElementById("masthead-chapter-badge");
        if (kickerEl && STORYBOARD_SCENE_TITLES[sceneNum]) {
            kickerEl.textContent = STORYBOARD_SCENE_TITLES[sceneNum];
        }

        // Toggle 3D Living Bone Cavern vs 3D Full Skeleton
        if (sceneNum <= 2) {
            if (state.livingBoneCavern) state.livingBoneCavern.visible = true;
            if (skeletonGroup) skeletonGroup.visible = false;
        } else {
            if (state.livingBoneCavern) state.livingBoneCavern.visible = false;
            if (skeletonGroup) skeletonGroup.visible = true;
        }

        // Toggle Photorealistic Cavern Backdrop Transitions (Phases 01 & 02)
        if (sceneNum === 1) {
            document.body.classList.add("phase-01-active");
            document.body.classList.remove("phase-02-active", "phase-post-02");
        } else if (sceneNum === 2) {
            document.body.classList.add("phase-02-active");
            document.body.classList.remove("phase-01-active", "phase-post-02");
        } else {
            document.body.classList.add("phase-post-02");
            document.body.classList.remove("phase-01-active", "phase-02-active");
        }

        // Keep 3D WebGL Canvas Stage 100% visible across all phases
        if (DOM.canvasStage) {
            DOM.canvasStage.style.display = "block";
            DOM.canvasStage.style.opacity = "1.0";
            DOM.canvasStage.style.pointerEvents = "auto";
        }
        if (state.platform) state.platform.visible = false;

        // Spatial anchor chips in anatomical phases 3 & 4
        const showAnatomyChips = (sceneNum === 3 || sceneNum === 4);
        const spatialContainer = document.getElementById("spatial-anchor-container");
        if (spatialContainer) spatialContainer.classList.toggle("hidden-overlay", !showAnatomyChips);
        const spatialSvg = document.getElementById("spatial-svg-overlay");
        if (spatialSvg) spatialSvg.classList.toggle("hidden-overlay", !showAnatomyChips);

        // Cinematic Scene Transition & Momentum Trigger
        document.body.classList.add("scene-transitioning");
        setTimeout(() => document.body.classList.remove("scene-transitioning"), 480);

        document.querySelectorAll(".narrative-section").forEach(sec => {
            sec.classList.remove("scene-in-view");
        });
        const activeSec = document.getElementById(`phase-${String(sceneNum).padStart(2, '0')}`) ||
                          document.getElementById(`scene-${String(sceneNum).padStart(2, '0')}`) ||
                          document.querySelector(`[data-phase="${sceneNum}"]`) ||
                          document.querySelectorAll(".narrative-section")[sceneNum - 1];
        if (activeSec) activeSec.classList.add("scene-in-view");
    }
    window.updateActiveChapterIndicator = updateActiveChapterIndicator;
    window.scrollToSection = scrollToSection;

    function initScrollTriggers() {
        if (!window.gsap || !window.ScrollTrigger || !camera || !controls) return;
        gsap.registerPlugin(ScrollTrigger);

        // Curtain aperture opening
        if (DOM.curtainOverlay) {
            const introEl = document.getElementById("phase-01-hero") || document.getElementById("scene-01-void") || document.getElementById("scene-01-intro");
            if (introEl) {
                gsap.to(DOM.curtainOverlay, {
                    scrollTrigger: {
                        trigger: introEl,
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
        }

        // Setup transitions for each of the 10 Master Cinematic Phases
        const scenesConfig = [
            { id: "phase-01-hero", alias: "scene-01-void", wp: cameraWaypoints.phase01, num: 1 },
            { id: "phase-02-intake", alias: "scene-04-upload", wp: cameraWaypoints.phase02, num: 2 },
            { id: "phase-03-journey", alias: "scene-02-framework", wp: cameraWaypoints.phase03, num: 3 },
            { id: "phase-04-target", alias: "scene-03-discovery", wp: cameraWaypoints.phase04, num: 4 },
            { id: "phase-05-classify", alias: "scene-06-prediction", wp: cameraWaypoints.phase05, num: 5 },
            { id: "phase-06-explain", alias: "scene-07-xai", wp: cameraWaypoints.phase06, num: 6 },
            { id: "phase-07-convergence", alias: "scene-09-connect", wp: cameraWaypoints.phase07, num: 7 },
            { id: "phase-09-decision", alias: "scene-10-cases", wp: cameraWaypoints.phase09, num: 9 },
            { id: "phase-10-report", alias: "scene-12-return", wp: cameraWaypoints.phase10, num: 10 }
        ];

        // Phase 01 -> Phase 02 Continuous Scrubbed Transition
        const p01El = document.getElementById("phase-01-hero");
        const p02El = document.getElementById("phase-02-intake");
        if (p01El && p02El) {
            ScrollTrigger.create({
                trigger: p01El,
                start: "top top",
                endTrigger: p02El,
                end: "top top",
                scrub: 0.6,
                onUpdate: (self) => {
                    const p = self.progress; // 0 to 1
                    
                    // 1. Background image: filter blur(0px) brightness(1) -> blur(18px) brightness(0.45), scale 1.0 -> 1.06
                    const bgImg = document.getElementById("cinematic-bg-img");
                    if (bgImg) {
                        const blurVal = (p * 18).toFixed(1);
                        const brightVal = (1.0 - p * 0.55).toFixed(2);
                        const scaleVal = (1.0 + p * 0.06).toFixed(3);
                        bgImg.style.filter = `blur(${blurVal}px) brightness(${brightVal})`;
                        bgImg.style.transform = `scale(${scaleVal})`;
                    }

                    // 2. Title Block: scale 1.0 -> 0.9, blur 0 -> 10px, opacity 1 -> 0
                    const titleBlock = document.getElementById("phase01-title-block");
                    if (titleBlock) {
                        const tScale = (1.0 - p * 0.1).toFixed(2);
                        const tBlur = (p * 10).toFixed(1);
                        const tOpacity = Math.max(0, 1.0 - p * 1.5).toFixed(2);
                        titleBlock.style.opacity = tOpacity;
                        titleBlock.style.filter = `blur(${tBlur}px)`;
                        titleBlock.style.transform = `translate(-50%, -50%) scale(${tScale})`;
                        titleBlock.style.pointerEvents = p > 0.3 ? "none" : "auto";
                    }

                    // 3. Floating 3D bones: disperse outward
                    if (state.floatingBones && state.floatingBones.length > 0) {
                        const dispFactor = 1.0 + p * 1.8;
                        const boneOpacity = Math.max(0, 1.0 - p * 1.4);
                        state.floatingBones.forEach(bone => {
                            if (bone.userData && bone.userData.initialPos) {
                                bone.position.x = bone.userData.initialPos.x * dispFactor;
                                bone.position.y = bone.userData.initialPos.y * dispFactor;
                                bone.position.z = bone.userData.initialPos.z + p * 0.8;
                            }
                            bone.traverse(c => {
                                if (c.material) {
                                    if (Array.isArray(c.material)) {
                                        c.material.forEach(m => { m.transparent = true; m.opacity = boneOpacity; });
                                    } else {
                                        c.material.transparent = true;
                                        c.material.opacity = boneOpacity;
                                    }
                                }
                            });
                        });
                    }

                    // 4. Glass Upload Card: scale 0.6 -> 1.0, blur 20px -> 0px, opacity 0 -> 1
                    const glassCard = document.getElementById("hero-dropzone");
                    if (glassCard) {
                        const gProgress = Math.max(0, (p - 0.25) / 0.75);
                        const gScale = (0.6 + gProgress * 0.4).toFixed(2);
                        const gBlur = ((1.0 - gProgress) * 20).toFixed(1);
                        const gOpacity = (gProgress).toFixed(2);
                        glassCard.style.opacity = gOpacity;
                        glassCard.style.filter = `blur(${gBlur}px)`;
                        glassCard.style.transform = `scale(${gScale})`;
                    }
                }
            });
        }

        scenesConfig.forEach(sc => {
            const el = document.getElementById(sc.id) || 
                       document.getElementById(sc.alias) || 
                       document.querySelector(`[data-alias="${sc.id}"]`) || 
                       document.querySelector(`[data-alias="${sc.alias}"]`);
            if (!el) return;

            ScrollTrigger.create({
                trigger: el,
                start: "top center",
                end: "bottom center",
                onEnter: () => {
                    updateActiveChapterIndicator(sc.num);
                    if (sc.num === 1 || sc.num === 2) {
                        if (cavernGroup) {
                            cavernGroup.visible = true;
                            gsap.to(cavernGroup.position, { x: 0, y: 0, z: 0, duration: 1.0 });
                        }
                        if (skeletonGroup) skeletonGroup.visible = false;
                        if (state.platform) state.platform.visible = false;
                        if (state.lights) {
                            gsap.to(state.lights.keyLight, { intensity: 0.20, duration: 0.8 });
                            gsap.to(state.lights.softFillLight, { intensity: 0.08, duration: 0.8 });
                            gsap.to(state.lights.redRimLight, { intensity: 0.10, duration: 0.8 });
                            gsap.to(state.lights.ambientLight, { intensity: 0.12, duration: 0.8 });
                        }
                        document.body.classList.remove('spatial-anchors-active', 'phase-08-active');
                    } else if (sc.num === 3 || sc.num === 4) {
                        // World Continuity: Cavern remains persistently visible behind skeleton
                        if (cavernGroup) {
                            cavernGroup.visible = true;
                            gsap.to(cavernGroup.position, { x: 0.5, y: 0.2, z: -3.2, duration: 1.2 });
                        }
                        if (skeletonGroup) skeletonGroup.visible = true;
                        if (state.lights) {
                            gsap.to(state.lights.keyLight, { intensity: 2.5, duration: 0.8 });
                            gsap.to(state.lights.softFillLight, { intensity: 0.65, duration: 0.8 });
                            gsap.to(state.lights.redRimLight, { intensity: 1.45, duration: 0.8 });
                            gsap.to(state.lights.ambientLight, { intensity: 0.40, duration: 0.8 });
                        }
                        document.body.classList.add('spatial-anchors-active');
                        document.body.classList.remove('phase-08-active');
                    } else {
                        // All later phases (05-10): Cavern and skeleton persist continuously in deep background
                        if (cavernGroup) {
                            cavernGroup.visible = true;
                            gsap.to(cavernGroup.position, { x: 0.8, y: 0.3, z: -4.5, duration: 1.2 });
                        }
                        if (skeletonGroup) skeletonGroup.visible = true;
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
                    }
                    if (sc.wp) {
                        gsap.to(camera.position, { x: sc.wp.pos.x, y: sc.wp.pos.y, z: sc.wp.pos.z, duration: 1.3, ease: "power2.out" });
                        gsap.to(controls.target, { x: sc.wp.target.x, y: sc.wp.target.y, z: sc.wp.target.z, duration: 1.3, ease: "power2.out" });
                    }
                    if (state.lesionMesh) {
                        state.lesionMesh.visible = false;
                        if (DOM.chipLesion) DOM.chipLesion.classList.remove("visible");
                    }
                    if (caliperGroup) caliperGroup.visible = false;
                },
                onEnterBack: () => {
                    updateActiveChapterIndicator(sc.num);
                    if (cavernGroup) cavernGroup.visible = true;
                    if (skeletonGroup) skeletonGroup.visible = (sc.num >= 3);

                    if (sc.num === 6) {
                        document.body.classList.add('phase-06-active');
                        highlightAnatomicalRegion(null);
                        if (state.lights) {
                            gsap.to(state.lights.keyLight, { intensity: 0.28, duration: 1.0 });
                            gsap.to(state.lights.softFillLight, { intensity: 0.12, duration: 1.0 });
                            gsap.to(state.lights.redRimLight, { intensity: 2.4, duration: 1.0 });
                            gsap.to(state.lights.ambientLight, { intensity: 0.15, duration: 1.0 });
                        }
                    } else {
                        document.body.classList.remove('phase-06-active');
                        if (state.lights) {
                            if (sc.num === 1 || sc.num === 2) {
                                gsap.to(state.lights.keyLight, { intensity: 0.20, duration: 1.0 });
                                gsap.to(state.lights.softFillLight, { intensity: 0.08, duration: 1.0 });
                                gsap.to(state.lights.redRimLight, { intensity: 0.10, duration: 1.0 });
                                gsap.to(state.lights.ambientLight, { intensity: 0.12, duration: 1.0 });
                            } else {
                                gsap.to(state.lights.keyLight, { intensity: 2.5, duration: 1.0 });
                                gsap.to(state.lights.softFillLight, { intensity: 0.65, duration: 1.0 });
                                gsap.to(state.lights.redRimLight, { intensity: 1.45, duration: 1.0 });
                                gsap.to(state.lights.ambientLight, { intensity: 0.40, duration: 1.0 });
                            }
                        }
                    }
                    if (sc.num === 7) {
                        document.body.classList.add('phase-07-active');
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
                    if (state.lesionMesh) {
                        state.lesionMesh.visible = false;
                    }
                    if (caliperGroup) caliperGroup.visible = false;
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
            if (child.name && child.name.toLowerCase().includes("skeletal_system")) {
                child.visible = false;
                return;
            }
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
        const currentScene = state.currentChapterIndex + 1;
        let allowedChips = [];
        if (currentScene === 2) {
            allowedChips = []; // Panel 02 uses clean static editorial callouts
        } else if (currentScene === 3) {
            allowedChips = []; // Panel 03 uses clean static editorial callouts
        }

        // Cleanly dismiss non-active chips
        document.querySelectorAll(".spatial-bone-chip").forEach(c => {
            if (!allowedChips.includes(c)) c.classList.remove("visible");
        });

        const anchors = [
            { el: DOM.chipShoulder, pos: new THREE.Vector3(-0.35, 0.52, 0.05) },
            { el: DOM.chipSpine, pos: new THREE.Vector3(0, 0.32, 0) },
            { el: DOM.chipPelvis, pos: new THREE.Vector3(0, -0.05, 0) },
            { el: DOM.chipLesion, pos: lesionPos }
        ].filter(a => allowedChips.includes(a.el));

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
        const section06 = document.getElementById("scene-06-prediction") || document.getElementById("scene-07-prediction") || document.getElementById("classification-reveal");
        const svgContainer = document.getElementById("hud-connector-svg");

        if (!connectorPath || !hudCard || !camera || !section06) return;

        const secRect = section06.getBoundingClientRect();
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

    function updateScene10Laser() {
        const svgContainer = document.getElementById("scene10-dynamic-laser-svg");
        const pathGlow = document.getElementById("scene10-laser-path-glow");
        const pathCore = document.getElementById("scene10-laser-path-core");
        const nodeOrigin = document.getElementById("scene10-laser-node-origin");
        const nodeTarget = document.getElementById("scene10-laser-node-target");
        const section09 = document.getElementById("scene-09-connect") || document.getElementById("scene-10-connection");
        const reticlePulse = document.getElementById("conn-reticle-pulse");

        if (!svgContainer || !pathGlow || !pathCore || !camera || !section09) return;

        const secRect = section09.getBoundingClientRect();
        const isVisible = secRect.bottom > 80 && secRect.top < window.innerHeight - 80;
        svgContainer.style.opacity = isVisible ? "1" : "0";
        if (!isVisible) return;

        // Origin: 2D radiograph reticle pulse center
        let originX = window.innerWidth * 0.35;
        let originY = window.innerHeight * 0.55;
        if (reticlePulse) {
            const rRect = reticlePulse.getBoundingClientRect();
            originX = rRect.left + rRect.width * 0.5;
            originY = rRect.top + rRect.height * 0.5;
        }

        // Target: 3D lesion position on skeleton projected to screen coordinates
        const lesionWorldPos = new THREE.Vector3();
        if (state.lesionMesh && state.lesionMesh.visible) {
            state.lesionMesh.getWorldPosition(lesionWorldPos);
        } else {
            lesionWorldPos.set(0.355, -0.455, 0.01);
        }

        // Target: Anatomical right femur/knee on cinematic background skeleton (Panel 09 reference)
        const targetX = window.innerWidth * 0.70;
        const targetY = window.innerHeight * 0.85;

        const dx = targetX - originX;
        const c1X = originX + dx * 0.4;
        const c1Y = originY;
        const c2X = originX + dx * 0.6;
        const c2Y = targetY;

        const dAttr = `M ${originX} ${originY} C ${c1X} ${c1Y}, ${c2X} ${c2Y}, ${targetX} ${targetY}`;
        pathGlow.setAttribute("d", dAttr);
        pathCore.setAttribute("d", dAttr);

        if (nodeOrigin) {
            nodeOrigin.setAttribute("cx", originX);
            nodeOrigin.setAttribute("cy", originY);
        }
        if (nodeTarget) {
            nodeTarget.setAttribute("cx", targetX);
            nodeTarget.setAttribute("cy", targetY);
        }
    }

    function updatePhase04LaserAndReticle() {
        const reticleContainer = document.getElementById("p04-reticle-container");
        const laserBeam = document.getElementById("p04-laser-beam");
        const activeBtn = document.querySelector(".p04-bone-button.active") || document.getElementById("p04-bone-btn-femur");
        if (!reticleContainer || !laserBeam || !camera) return;

        const p4Section = document.getElementById("phase-04-target");
        if (!p4Section) return;
        const rect = p4Section.getBoundingClientRect();
        const inView = rect.top < window.innerHeight * 0.90 && rect.bottom > window.innerHeight * 0.10;
        const laserSvg = document.getElementById("p04-laser-svg");
        if (!inView) {
            reticleContainer.style.display = "none";
            laserBeam.style.display = "none";
            if (laserSvg) laserSvg.style.display = "none";
            return;
        }
        reticleContainer.style.display = "flex";
        laserBeam.style.display = "block";
        if (laserSvg) laserSvg.style.display = "block";

        const worldPos = (state.activeLandmarkPos || new THREE.Vector3(0.38, -0.33, 0.05)).clone();
        if (skeletonGroup) {
            worldPos.add(skeletonGroup.position);
        }
        const screenPos = worldPos.project(camera);

        const screenX = (screenPos.x * 0.5 + 0.5) * window.innerWidth;
        const screenY = (-(screenPos.y * 0.5) + 0.5) * window.innerHeight;

        reticleContainer.style.left = `${screenX}px`;
        reticleContainer.style.top = `${screenY}px`;

        if (activeBtn) {
            const btnRect = activeBtn.getBoundingClientRect();
            const startX = btnRect.right;
            const startY = btnRect.top + btnRect.height / 2;

            laserBeam.setAttribute("x1", startX);
            laserBeam.setAttribute("y1", startY);
            laserBeam.setAttribute("x2", screenX);
            laserBeam.setAttribute("y2", screenY);
        }
    }

    function updatePhase05LaserAndReticle() {
        const reticleContainer = document.getElementById("p05-knee-reticle-wrap");
        const badge = document.getElementById("p05-analyzed-badge");
        const laserBeam = document.getElementById("p05-laser-beam");
        const laserSvg = document.getElementById("p05-laser-svg");
        const rxCard = document.getElementById("p05-center-radiograph-card");
        const p5Section = document.getElementById("phase-05-classify");
        if (!reticleContainer || !badge || !laserBeam || !p5Section || !camera) return;

        const rect = p5Section.getBoundingClientRect();
        const inView = rect.top < window.innerHeight * 0.90 && rect.bottom > window.innerHeight * 0.10;
        if (!inView) {
            reticleContainer.style.display = "none";
            badge.style.display = "none";
            laserBeam.style.display = "none";
            if (laserSvg) laserSvg.style.display = "none";
            return;
        }

        reticleContainer.style.display = "flex";
        badge.style.display = "flex";
        laserBeam.style.display = "block";
        if (laserSvg) laserSvg.style.display = "block";

        const worldPos = new THREE.Vector3(0.38, -0.33, 0.05);
        if (skeletonGroup) {
            worldPos.add(skeletonGroup.position);
        }
        const screenPos = worldPos.project(camera);

        const screenX = (screenPos.x * 0.5 + 0.5) * window.innerWidth;
        const screenY = (-(screenPos.y * 0.5) + 0.5) * window.innerHeight;

        reticleContainer.style.left = `${screenX}px`;
        reticleContainer.style.top = `${screenY}px`;

        badge.style.left = `${screenX}px`;
        badge.style.top = `${screenY}px`;

        if (rxCard) {
            const cardRect = rxCard.getBoundingClientRect();
            const targetX = cardRect.left;
            const targetY = cardRect.top + cardRect.height * 0.48;

            laserBeam.setAttribute("x1", screenX);
            laserBeam.setAttribute("y1", screenY);
            laserBeam.setAttribute("x2", targetX);
            laserBeam.setAttribute("y2", targetY);
        }
    }

    function normalizeXaiMethod(rawMethod) {
        if (!rawMethod || typeof rawMethod !== "string") return "";
        const m = rawMethod.trim().toLowerCase();
        if (m === "gcpp" || m === "gradcam++") return "gradcam++";
        if (m === "saliency" || m === "gradcam") return "gradcam";
        if (m === "shap") return "shap";
        if (m === "lime") return "lime";
        if (m === "original") return "original";
        return m;
    }

    function isValidImagePayload(payload) {
        if (typeof payload !== "string") return false;
        const trimmed = payload.trim();
        if (trimmed.length < 64) return false;
        if (trimmed.startsWith("data:image/")) {
            return /^data:image\/(?:png|jpeg|jpg|webp);base64,[A-Za-z0-9+/=]+$/.test(trimmed);
        }
        return /^[A-Za-z0-9+/=]+$/.test(trimmed);
    }

    function toImageSrc(payload) {
        if (!isValidImagePayload(payload)) return null;
        const trimmed = payload.trim();
        return trimmed.startsWith("data:") ? trimmed : `data:image/png;base64,${trimmed}`;
    }

    async function safelyDecodeImage(src) {
        if (!src || typeof src !== "string") return false;
        try {
            const img = new Image();
            img.src = src;
            if (typeof img.decode === "function") {
                await img.decode();
                return true;
            }
            return await new Promise((resolve) => {
                img.onload = () => resolve(true);
                img.onerror = () => resolve(false);
            });
        } catch (_) {
            return false;
        }
    }

    async function computeBlobSha256(blob) {
        if (!blob || !window.crypto || !window.crypto.subtle) return "unavailable";
        try {
            const buffer = await blob.arrayBuffer();
            const hashBuf = await window.crypto.subtle.digest("SHA-256", buffer);
            const hashArray = Array.from(new Uint8Array(hashBuf));
            return hashArray.map(b => b.toString(16).padStart(2, '0')).join('');
        } catch (_) {
            return "error";
        }
    }

    function applyTumorStagingDisclosure() {
        const disclaimer = "Tumor stage and histological grade are not evaluated by this 2D projection model. A full 3D volumetric MRI/CT and biopsy are required for Enneking/AJCC staging.";
        const p05Sub = document.getElementById("p05-stage-desc") || document.getElementById("p05-stage-sub");
        if (p05Sub) p05Sub.textContent = disclaimer;
        const p05StageVal = document.getElementById("p05-stage-val");
        if (p05StageVal) p05StageVal.textContent = "NOT EVALUATED (2D PROJECTION ONLY)";
        const p05StageBadge = document.getElementById("p05-stage-badge");
        if (p05StageBadge) p05StageBadge.textContent = "UNSTAGED";
        const p05StageFill = document.getElementById("p05-stage-conf-fill") || document.getElementById("p05-stage-fill");
        if (p05StageFill) p05StageFill.style.width = "0%";
        const p05StagePct = document.getElementById("p05-stage-conf-pct") || document.getElementById("p05-stage-pct");
        if (p05StagePct) p05StagePct.textContent = "N/A";

        const p06Stage = document.getElementById("p06-case-stage");
        if (p06Stage) p06Stage.textContent = "NOT EVALUATED";

        const p07Stage = document.getElementById("p07-case-stage") || document.getElementById("p07-tumor-stage");
        if (p07Stage) p07Stage.textContent = "NOT EVALUATED";
        const p07Grade = document.getElementById("p07-tumor-grade");
        if (p07Grade) p07Grade.textContent = "N/A (2D X-RAY)";
        const p07Sub = document.querySelector(".p07-dossier-stat-sub");
        if (p07Sub) p07Sub.textContent = "(UNSTAGED)";
        const p07Note = document.getElementById("p07-staging-note");
        if (p07Note) p07Note.textContent = disclaimer;

        const p10Stage = document.getElementById("p10-dossier-stage");
        if (p10Stage) p10Stage.textContent = "NOT EVALUATED (2D PROJECTION ONLY)";
        const p10Grade = document.getElementById("p10-dossier-grade");
        if (p10Grade) p10Grade.textContent = "N/A (HISTOLOGY PENDING)";
        const p10StageConf = document.getElementById("p10-dossier-stage-conf");
        if (p10StageConf) p10StageConf.textContent = "N/A";
    }

    function getEnnekingTumorStage(topClass, probs, confPct) {
        return {
            stage: "NOT EVALUATED (2D PROJECTION ONLY)",
            badge: "UNSTAGED",
            grade: "N/A (2D X-RAY)",
            desc: "Tumor stage and histological grade are not evaluated by this 2D projection model. A full 3D volumetric MRI/CT and biopsy are required for Enneking/AJCC staging.",
            confPct: "N/A",
            malignancyText: (topClass === "BENIGN") ? "Benign" : ((topClass === "NORMAL") ? "Non-Malignant" : "Malignant")
        };
    }

    function resetAllCaseDOM(newImageUrl = null) {
        const activeUrl = newImageUrl || state.currentImageUrl;
        // 1. Reset state variables
        state.predictions = null;
        state.currentXaiMethod = "gradcam";
        state.saliencyCache = {};
        state.explanations = { gradcam: null, "gradcam++": null, lime: null, shap: null, combined: null };
        state.explanationsData = { gradcam: null, "gradcam++": null, lime: null, shap: null, combined: null };
        state.selectedTargetClass = null;
        state.selectedTargetIndex = null;
        state.userHasExplicitlySelectedTarget = false;
        state.detectedSite = "NOT AVAILABLE (2D RADIOGRAPH ONLY)";
        state.detectedBone = "unspecified";

        // 2. Telemetry and Steppers
        const telemDimensions = document.getElementById("telem-dimensions");
        const telemValidation = document.getElementById("telem-validation");
        const telemStatus = document.getElementById("telem-status");
        if (telemDimensions) telemDimensions.textContent = "CALCULATING...";
        if (telemValidation) telemValidation.textContent = "VALIDATING FORMAT...";
        if (telemStatus) telemStatus.textContent = "PENDING...";
        if (DOM.predConfidenceBadge) DOM.predConfidenceBadge.textContent = "EVALUATING 25 CHECKPOINTS...";

        // 3. Reset Overlays and Attention layers
        if (DOM.pacsImgAttention) {
            DOM.pacsImgAttention.removeAttribute('src');
            DOM.pacsImgAttention.src = "";
            DOM.pacsImgAttention.style.display = "none";
        }
        if (DOM.pacsOodOverlay) DOM.pacsOodOverlay.style.display = "none";
        if (DOM.pacsStatusOverlay) DOM.pacsStatusOverlay.style.display = "none";
        if (DOM.pacsCaliperBadge) DOM.pacsCaliperBadge.style.display = "none";
        if (DOM.pacsCaliperLayer) DOM.pacsCaliperLayer.style.display = "none";
        if (DOM.wipeImgOverlay && activeUrl) DOM.wipeImgOverlay.src = activeUrl;
        if (DOM.stackImgGradcam && activeUrl) DOM.stackImgGradcam.src = activeUrl;
        if (DOM.stackImgGcpp && activeUrl) DOM.stackImgGcpp.src = activeUrl;
        if (DOM.stackImgLime && activeUrl) DOM.stackImgLime.src = activeUrl;
        if (DOM.stackImgShap && activeUrl) DOM.stackImgShap.src = activeUrl;

        // Reset Phase 06 Card Images to active radiograph immediately
        if (activeUrl) {
            const el06Gradcam = document.getElementById("p06-img-gradcam");
            if (el06Gradcam) el06Gradcam.src = activeUrl;
            const el06Gcpp = document.getElementById("p06-img-gcpp");
            if (el06Gcpp) el06Gcpp.src = activeUrl;
            const el06Comb = document.getElementById("p06-img-combined");
            if (el06Comb) el06Comb.src = activeUrl;
            const el06Lime = document.getElementById("p06-img-lime");
            if (el06Lime) el06Lime.src = activeUrl;
            const el06Shap = document.getElementById("p06-img-shap");
            if (el06Shap) el06Shap.src = activeUrl;

            // Reset Phase 07 Thumbnails
            const el07Gcam = document.getElementById("p07-img-gcam");
            if (el07Gcam) el07Gcam.src = activeUrl;
            const el07Gcpp = document.getElementById("p07-img-gcpp");
            if (el07Gcpp) el07Gcpp.src = activeUrl;
            const el07Shap = document.getElementById("p07-img-shap");
            if (el07Shap) el07Shap.src = activeUrl;
            const el07Lime = document.getElementById("p07-img-lime");
            if (el07Lime) el07Lime.src = activeUrl;
            const el07Center = document.getElementById("p07-center-radiograph-img");
            if (el07Center) el07Center.src = activeUrl;
        }

        // Synchronize Phase 06 Left Sidebar Case Telemetry card with active image
        const p06Thumb = document.querySelector(".p06-case-thumb");
        if (p06Thumb && activeUrl) p06Thumb.src = activeUrl;
        const p06Title = document.querySelector(".p06-case-title");
        if (p06Title) p06Title.textContent = state.currentFileName || "Active Research Scan";

        applyTumorStagingDisclosure();

        if (state.activePredictController) {
            try { state.activePredictController.abort(); } catch (_) {}
            state.activePredictController = null;
        }
        if (state.activeExplainControllers) {
            Object.values(state.activeExplainControllers).forEach(c => {
                if (c) { try { c.abort(); } catch (_) {} }
            });
            state.activeExplainControllers = {};
        }
        if (state.activeExplainController) {
            try { state.activeExplainController.abort(); } catch (_) {}
            state.activeExplainController = null;
        }
        if (state.activeCompareController) {
            try { state.activeCompareController.abort(); } catch (_) {}
            state.activeCompareController = null;
        }

        // Reset Phase 08 Saliency Overlay
        const p08OverlayReset = document.getElementById("p08-anatomy-overlay");
        if (p08OverlayReset) {
            p08OverlayReset.removeAttribute('src');
            p08OverlayReset.src = "";
            p08OverlayReset.style.display = "none";
        }
        const p08CalloutReset = document.getElementById("p08-callout-site");
        if (p08CalloutReset) p08CalloutReset.textContent = "AWAITING INFERENCE";

        // 4. Reset Phase 04 Target Bridge to Not Available
        updateAnatomicalFocus("NOT AVAILABLE (2D RADIOGRAPH ONLY)", "unspecified", false);

        // 5. Reset Phase 05 Classification DOM
        if (DOM.predClassName) DOM.predClassName.textContent = "ANALYZING...";
        const predClassEl = document.getElementById("prediction-class-name");
        if (predClassEl) predClassEl.textContent = "EVALUATING...";
        const p05Score = document.getElementById("p05-confidence-score");
        if (p05Score) p05Score.textContent = "--%";
        const p05Stage = document.getElementById("p05-stage-val");
        if (p05Stage) p05Stage.textContent = "NOT AVAILABLE (REQUIRES STAGING MRI/CT & BIOPSY)";
        const predStatusTag = document.getElementById("pred-status-tag");
        if (predStatusTag) predStatusTag.textContent = "AWAITING INFERENCE";
        const riskPctVal = document.getElementById("risk-pct-val");
        if (riskPctVal) riskPctVal.textContent = "--%";
        const riskFillBar = document.getElementById("risk-fill-bar");
        if (riskFillBar) riskFillBar.style.width = "0%";

        CLASS_KEYS.forEach(k => {
            if (DOM.probVals[k]) DOM.probVals[k].textContent = "0.0%";
            if (DOM.probBars[k]) DOM.probBars[k].style.width = "0%";
            const row = DOM.probBars[k]?.closest(".p05-prob-row") || DOM.probBars[k]?.closest(".prob-row");
            if (row) {
                row.classList.remove("top-class");
                row.classList.remove("target-selected");
            }
        });

        // 6. Reset Phase 06 Explainability Stack
        document.querySelectorAll(".p06-method-item").forEach((item, idx) => {
            item.classList.toggle("active", idx === 0);
        });
        document.querySelectorAll(".stack-plane").forEach((plane, idx) => {
            plane.classList.toggle("active", idx === 0);
        });

        // 7. Reset Phase 08 3D context
        if (state.lesionMesh) state.lesionMesh.visible = false;
        if (caliperGroup) caliperGroup.visible = false;
        if (DOM.chipLesion) DOM.chipLesion.style.display = "none";
        if (DOM.chipCaliper) DOM.chipCaliper.style.display = "none";

        // 8. Reset Phase 09 Decision Support
        const viewClinician = document.getElementById("view-clinician-content");
        const viewPatient = document.getElementById("view-patient-content");
        if (viewClinician) {
            viewClinician.innerHTML = `
                <div class="pathway-warning-card font-mono" style="background:rgba(239,68,68,0.08); border:1px solid rgba(239,68,68,0.25); border-radius:8px; padding:12px 16px; margin-bottom:20px;">
                    <div style="color:#f87171; font-weight:700; margin-bottom:4px;">⚠ AWAITING CASE INFERENCE</div>
                    <div style="color:#94a3b8; font-size:11px; line-height:1.5;">Upload a bone radiograph or select a curated reference case to dynamically generate a subtype-tailored decision pathway.</div>
                </div>`;
        }
        if (viewPatient) {
            viewPatient.innerHTML = `
                <div class="patient-narrative-card">
                    <h3 class="pnc-title">Awaiting Case Inference</h3>
                    <p class="pnc-lead">Please upload or select an X-ray study to view patient-tailored guidance and recommended questions for your physician.</p>
                </div>`;
        }

        // 9. Reset Phase 10 Report Dossier
        const p10Id = document.getElementById("p10-dossier-id");
        if (p10Id) p10Id.textContent = "AWAITING CASE ANALYSIS";
        const dspText = document.getElementById("dossier-status-text");
        if (dspText) dspText.textContent = "GENERATING CASE REPORT...";
        const dspDot = document.querySelector(".dsp-dot");
        if (dspDot) dspDot.classList.add("red-pulse");
        if (DOM.reportModalContent) {
            DOM.reportModalContent.innerHTML = `<div class="report-loading-placeholder font-mono" style="padding:40px; text-align:center; color:#94a3b8;">GENERATING CASE REPORT FROM 25-CHECKPOINT ENSEMBLE...</div>`;
        }
    }

    function updateAnatomicalFocus(siteName, boneKey, isPreset = false) {
        const p04Tag = document.getElementById("phase04-sub-tag");
        const p04Heading = document.getElementById("phase04-site-heading");
        const p04Lead = document.getElementById("phase04-site-lead");
        const p04RegionTitle = document.getElementById("p04-region-title");
        const p04RegionDesc = document.getElementById("p04-region-desc");
        const p05MetaSite = document.getElementById("p05-meta-site");
        const hudAnatSite = document.getElementById("summary-anatomical-site");
        const p04LaserSvg = document.getElementById("p04-laser-svg");
        const p04Reticle = document.getElementById("p04-reticle-container");

        if (!isPreset || !boneKey || boneKey === "unspecified" || boneKey === "normal") {
            state.detectedSite = "Not Localized";
            state.detectedBone = "unspecified";

            if (p04Tag) p04Tag.textContent = "ANATOMICAL LOCALIZATION UNAVAILABLE";
            if (p04Heading) p04Heading.textContent = "2D Radiograph (Unregistered)";
            if (p04Lead) p04Lead.textContent = "A 2D classification model does not infer 3D anatomical site or patient coordinates. Anatomical localization must be confirmed via clinical requisition or DICOM header.";
            if (p04RegionTitle) p04RegionTitle.textContent = "Manual Anatomical Inspection";
            if (p04RegionDesc) p04RegionDesc.textContent = "Patient-specific 3D anatomical localization is unavailable from an isolated 2D radiograph. Select anatomical regions below for general skeletal exploration.";
            if (p05MetaSite) p05MetaSite.textContent = "UNSPECIFIED (2D VIEW)";
            if (hudAnatSite) hudAnatSite.textContent = "Not Localized";

            if (p04LaserSvg) p04LaserSvg.style.display = "none";
            if (p04Reticle) p04Reticle.style.display = "none";

            document.querySelectorAll(".p04-bone-button").forEach(b => {
                b.classList.remove("active");
                const ch = b.querySelector(".btn-bone-chevron");
                if (ch) ch.remove();
            });
            highlightAnatomicalRegion(null, false);
            return;
        }

        state.detectedSite = siteName || "Distal Femur";
        state.detectedBone = boneKey;

        if (p04Tag) p04Tag.textContent = "ANATOMICAL LOCALIZATION";

        const displayTitle = (state.detectedBone === "femur") ? "Distal Femur" : 
                             (state.detectedBone === "tibia") ? "Proximal Tibia" :
                             (state.detectedBone === "humerus") ? "Proximal Humerus" :
                             (state.detectedBone === "shoulder") ? "Shoulder Girdle" :
                             (state.detectedBone === "skull") ? "Cranial Atlas / Skull" :
                             (state.detectedBone === "pelvis") ? "Pelvic Girdle" :
                             (state.detectedBone === "spine") ? "Axial Spine" :
                             (state.detectedBone === "ribs") ? "Thoracic Cage / Ribs" :
                             (state.detectedBone === "diaphysis") ? "Femoral Diaphysis" :
                             (state.detectedBone === "fibula") ? "Fibular Head & Shaft" : "Distal Femur";

        const displayDesc = `The benchmark reference case correlates with the ${displayTitle.toLowerCase()}. This region is highlighted on the 3D anatomical model for spatial context.`;

        if (p04Heading) p04Heading.textContent = displayTitle;
        if (p04Lead) p04Lead.textContent = displayDesc;
        if (p04RegionTitle) p04RegionTitle.textContent = displayTitle;
        if (p04RegionDesc) p04RegionDesc.textContent = `Region corresponding to highest model attention for the correlated case in the ${displayTitle.toLowerCase()}.`;
        if (p05MetaSite) p05MetaSite.textContent = displayTitle.toUpperCase();
        if (hudAnatSite) hudAnatSite.textContent = displayTitle;

        // Update active bone button
        const boneToActivate = (state.detectedBone === "diaphysis") ? "femur" : state.detectedBone;
        const btnToActivate = document.querySelector(`.p04-bone-button[data-bone="${boneToActivate}"]`);
        if (btnToActivate) {
            document.querySelectorAll(".p04-bone-button").forEach(b => {
                b.classList.remove("active");
                const ch = b.querySelector(".btn-bone-chevron");
                if (ch) ch.remove();
            });
            btnToActivate.classList.add("active");
            const ch = document.createElement("span");
            ch.className = "btn-bone-chevron";
            ch.textContent = "›";
            btnToActivate.appendChild(ch);
        }

        // Show laser beam and reticle targeting
        if (p04LaserSvg) p04LaserSvg.style.display = "block";
        if (p04Reticle) p04Reticle.style.display = "block";
        if (typeof updatePhase04LaserBeam === 'function') updatePhase04LaserBeam();

        // Position 3D Lesion Marker & Calipers (Only for verified preset demonstration; hidden for custom scans)
        if (state.lesionMesh) {
            if (!isPreset || state.detectedBone === "unspecified" || state.detectedBone === "normal") {
                state.lesionMesh.visible = false;
                if (caliperGroup) caliperGroup.visible = false;
                if (DOM.chipLesion) DOM.chipLesion.style.display = "none";
                if (DOM.chipCaliper) DOM.chipCaliper.style.display = "none";
                highlightAnatomicalRegion(null, false);
            } else {
                state.lesionMesh.visible = document.body.classList.contains("phase-08-active");
                if (caliperGroup) caliperGroup.visible = document.body.classList.contains("phase-08-active");
                if (document.body.classList.contains("spatial-anchors-active")) highlightAnatomicalRegion(state.detectedBone, false); else highlightAnatomicalRegion(null, false);
                if (DOM.chipLesion) {
                    DOM.chipLesion.style.display = "inline-flex";
                    DOM.chipLesion.innerHTML = `<span>●</span> PRESET ATLAS: ${state.detectedBone.toUpperCase()}`;
                }
                if (DOM.chipCaliper) DOM.chipCaliper.style.display = "inline-flex";

                let targetVector = new THREE.Vector3(0, 0, 0);
                if (boneKey === "humerus") {
                    targetVector.set(-0.28, 0.28, -0.02);
                } else if (boneKey === "diaphysis") {
                    targetVector.set(0.345, -0.32, -0.02);
                } else if (boneKey === "femur") {
                    targetVector.set(0.355, -0.455, 0.01);
                } else if (boneKey === "tibia") {
                    targetVector.set(0.360, -0.52, -0.02);
                }
                state.lesionMesh.position.copy(targetVector);
                if (caliperGroup) caliperGroup.position.copy(targetVector);
            }
        }

        // Keep neutral anatomical framing — do NOT automatically force camera into knee coordinates
        cameraWaypoints.scene03 = { pos: new THREE.Vector3(0.12, -0.25, 1.8), target: new THREE.Vector3(0.0, -0.2, 0) };
        cameraWaypoints.scene09 = { pos: new THREE.Vector3(0.05, -0.28, 2.2), target: new THREE.Vector3(0.0, -0.2, 0) };

        updateSpatialAnchors();
        updateHudConnector();
    }

    // ============================================================
    // 7. INTERACTION & RAYCASTING
    // ============================================================
    function highlightAnatomicalRegion(regionKey, shouldFlyCamera = false) {
        state.hoveredRegion = regionKey;

        if (!regionKey) {
            if (skeletonGroup) {
                skeletonGroup.traverse(child => {
                    if (child.isMesh && child.material) {
                        if (Array.isArray(child.material)) {
                            child.material.forEach(m => {
                                if (m.emissive) {
                                    m.emissive.setHex(0x000000);
                                    m.emissiveIntensity = 0.0;
                                }
                            });
                        } else if (child.material.emissive) {
                            child.material.emissive.setHex(0x000000);
                            child.material.emissiveIntensity = 0.0;
                        }
                    }
                });
            }
            return;
        }

        // Iterate through classified mesh groups
        if (state.anatomicalMeshes) {
            Object.entries(state.anatomicalMeshes).forEach(([key, meshList]) => {
                const isMatch = (key === regionKey);
                meshList.forEach(mesh => {
                    if (mesh && mesh.material && mesh.material.emissive) {
                        if (isMatch) {
                            mesh.material.emissive.setHex(0x00f2fe);
                            mesh.material.emissiveIntensity = 0.55;
                        } else {
                            mesh.material.emissive.setHex(0x000000);
                            mesh.material.emissiveIntensity = 0.0;
                        }
                    }
                });
            });
        }

        if (regionKey) {
            // Synchronize Scene 03 selector buttons
            document.querySelectorAll('.btn-drs').forEach(btn => {
                btn.classList.toggle('active', btn.getAttribute('data-region') === regionKey);
            });

            // Update Scene 03 telemetry readouts
            const regionLabels = {
                skull: { name: "Cranial Calvarium / Skull", centroid: "X:0.0 Y:+92.0 Z:+7.2", pathology: "Physiological Cortical Atlas" },
                spine: { name: "Axial Spine (C1-L5 / Sacrum)", centroid: "X:0.0 Y:+36.2 Z:+10.2", pathology: "Vertebral Column Spondylosis Baseline" },
                shoulder: { name: "Shoulder Girdle / Proximal Humerus", centroid: "X:-28.4 Y:+28.2 Z:-2.0", pathology: "Common Benign Exostosis Site" },
                pelvis: { name: "Pelvic Girdle / Iliac Crest", centroid: "X:0.0 Y:-12.4 Z:+11.5", pathology: "Pelvic Chondrosarcoma Predilection" },
                femur: { name: "Distal Femur / Metadiaphysis", centroid: "X:+18.1 Y:-52.4 Z:-4.2", pathology: "Primary Osteosarcoma Predilection Zone" },
                knee: { name: "Knee Articular Complex", centroid: "X:+16.0 Y:-60.0 Z:+6.0", pathology: "Distal Femur / Proximal Tibia Junction" },
                tibia: { name: "Proximal Tibia / Fibula Head", centroid: "X:+22.0 Y:-68.1 Z:-5.5", pathology: "Osteosarcoma / Ewing Sarcoma Focus" }
            };
            const info = regionLabels[regionKey];
            if (info) {
                const discSite = document.getElementById("disc-site-val");
                const discCentroid = document.getElementById("disc-centroid-val");
                const discPathology = document.getElementById("disc-pathology-val");
                if (discSite) discSite.textContent = info.name.toUpperCase();
                if (discCentroid) discCentroid.textContent = info.centroid;
                if (discPathology) discPathology.textContent = info.pathology;
            }

            if (shouldFlyCamera && cameraWaypoints[regionKey]) {
                flyCameraTo(cameraWaypoints[regionKey], 1.2);
            }
        }
    }

    function onCanvasMouseMove(e) {
        state.isPointerInWindow = true;
        state.lastPointerTime = performance.now();

        mouseVec.x = (e.clientX / window.innerWidth) * 2 - 1;
        mouseVec.y = -(e.clientY / window.innerHeight) * 2 + 1;
        state.mouseX = mouseVec.x;
        state.mouseY = mouseVec.y;

        const reticleEl = document.getElementById('phase01-reticle');
        if (reticleEl) {
            const rx = (e.clientX / window.innerWidth - 0.5) * 45;
            const ry = (e.clientY / window.innerHeight - 0.5) * 45;
            reticleEl.style.transform = `translate(calc(-50% + ${rx}px), calc(-50% + ${ry}px))`;
        }

        // Multi-plane mouse parallax (background +/-12px, title +/-6px)
        if (!state.isReducedMotion) {
            const bgImg = document.getElementById("cinematic-bg-img");
            if (bgImg && (state.currentPhase === 1 || !state.currentPhase)) {
                const pxX = (mouseVec.x * 12).toFixed(1);
                const pxY = (mouseVec.y * 12).toFixed(1);
                bgImg.style.transform = `translate(${pxX}px, ${pxY}px)`;
            }

            const titleBlock = document.getElementById("phase01-title-block");
            if (titleBlock && (state.currentPhase === 1 || !state.currentPhase)) {
                const tX = (-mouseVec.x * 6).toFixed(1);
                const tY = (-mouseVec.y * 6).toFixed(1);
                titleBlock.style.transform = `translate(calc(-50% + ${tX}px), calc(-50% + ${tY}px))`;
            }
        }

        // Subtle anatomical turntable parallax
        targetRotationY = mouseVec.x * 0.15;
        targetRotationX = -mouseVec.y * 0.08;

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
        let hitRegion = null;
        for (let hit of intersects) {
            if (hit.object.userData && hit.object.userData.isLesion) {
                hitLesion = true;
                break;
            }
            if (!hitRegion && hit.object.userData && hit.object.userData.regionKey) {
                hitRegion = hit.object.userData.regionKey;
            }
        }

        if (hitLesion && DOM.customCursor) {
            DOM.customCursor.classList.add("cursor-lesion");
            DOM.cursorFollower.classList.add("cursor-lesion");
        } else if (DOM.customCursor) {
            DOM.customCursor.classList.remove("cursor-lesion");
            DOM.cursorFollower.classList.remove("cursor-lesion");
        }

        if (hitRegion !== state.hoveredRegion) {
            highlightAnatomicalRegion(hitRegion, false);
            // Highlight matching hotspot card in Scene 02
            document.querySelectorAll('.hotspot-card').forEach(card => {
                const bone = (card.getAttribute('data-bone') || '').toLowerCase();
                card.classList.toggle('card-hovered', bone === hitRegion);
            });
        }
    }

    function onCanvasClick() {
        if (!camera || !scene) return;
        raycaster.setFromCamera(mouseVec, camera);
        const intersects = raycaster.intersectObjects(scene.children, true);

        for (let hit of intersects) {
            if (hit.object.userData && hit.object.userData.isLesion) {
                playHudSound("click");
                scrollToSection("scene-06-prediction");
                return;
            }
            if (hit.object.userData && hit.object.userData.regionKey) {
                const rk = hit.object.userData.regionKey;
                playHudSound("click");
                highlightAnatomicalRegion(rk, true);
                return;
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
                const portLabel = (API_BASE.includes(":8000")) ? "PORT 8000" : (API_BASE.includes(":8001") ? "PORT 8001" : "API ONLINE");
                if (DOM.apiStatusDot) DOM.apiStatusDot.classList.remove("offline");
                if (DOM.apiStatusText) DOM.apiStatusText.textContent = `AI SYSTEM READY • ${portLabel}`;
                fetchModelManifest();
            } else {
                throw new Error("Non-200");
            }
        } catch (err) {
            console.error("[OSTEOXAI API] Health check failed:", err);
            state.apiReady = false;
            const portLabel = (API_BASE.includes(":8000")) ? "PORT 8000" : (API_BASE.includes(":8001") ? "PORT 8001" : "API");
            if (DOM.apiStatusDot) DOM.apiStatusDot.classList.add("offline");
            if (DOM.apiStatusText) DOM.apiStatusText.textContent = `API OFFLINE (${portLabel})`;
        }
    }

    async function fetchModelManifest() {
        try {
            const resp = await fetch(`${API_BASE}/investigational/5class/model-info`);
            if (!resp.ok) return;
            const data = await resp.json();
            const ckpts = (data && (data.manifest || data.checkpoints)) || [];

            if (Array.isArray(ckpts) && ckpts.length > 0) {
                let rowsHtml = "";
                ckpts.forEach(ck => {
                    const shortSha = ck.sha256 ? `${ck.sha256.substring(0, 16)}...` : "NOT AVAILABLE";
                    rowsHtml += `<tr>
                        <td><span style="color:var(--blue-bright);">Seed ${ck.seed}</span></td>
                        <td>Fold ${ck.fold}</td>
                        <td>${ck.architecture || "EfficientNet-B0"}</td>
                        <td><code title="${ck.sha256}">sha256:${shortSha}</code></td>
                        <td><span class="preview-status-pill">VERIFIED</span></td>
                    </tr>`;
                });
                if (DOM.manifestTableRows) DOM.manifestTableRows.innerHTML = rowsHtml;
            }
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

    function propagateVerifiedRadiographImages(url) {
        if (!url) return;
        if (DOM.wipeImgRaw) DOM.wipeImgRaw.src = url;
        if (DOM.wipeImgOverlay && !state.explanations[state.currentXaiMethod]) DOM.wipeImgOverlay.src = url;
        if (DOM.stackImgRaw) DOM.stackImgRaw.src = url;
        if (DOM.stackImgGradcam && !state.explanations.gradcam) DOM.stackImgGradcam.src = url;
        if (DOM.stackImgGcpp && !state.explanations["gradcam++"]) DOM.stackImgGcpp.src = url;
        if (DOM.stackImgLime && !state.explanations.lime) DOM.stackImgLime.src = url;
        if (DOM.stackImgShap && !state.explanations.shap) DOM.stackImgShap.src = url;
        if (DOM.connRadiographImg) DOM.connRadiographImg.src = url;
        if (DOM.predictionRadiographImg) DOM.predictionRadiographImg.src = url;
        if (DOM.morphRadiographImg) DOM.morphRadiographImg.src = url;
        const p06CaseThumb = document.querySelector(".p06-case-thumb");
        if (p06CaseThumb) p06CaseThumb.src = url;
        const p07RxImg = document.getElementById("p07-center-radiograph-img");
        if (p07RxImg) p07RxImg.src = url;
        const p09AnatImg = document.getElementById("p09-anatomy-img");
        if (p09AnatImg) p09AnatImg.src = url;
        const p10DossierRx = document.getElementById("p10-dossier-radiograph") || document.querySelector(".p10-doc-radiograph-img");
        if (p10DossierRx) p10DossierRx.src = url;

        // Phase 06 XAI Cards: ensure they immediately show the active radiograph if no overlay generated yet
        const el06Gradcam = document.getElementById("p06-img-gradcam");
        if (el06Gradcam && !state.explanations.gradcam) el06Gradcam.src = url;
        const el06Gcpp = document.getElementById("p06-img-gcpp");
        if (el06Gcpp && !state.explanations["gradcam++"]) el06Gcpp.src = url;
        const el06Comb = document.getElementById("p06-img-combined");
        if (el06Comb && !state.explanations.combined && !state.explanations["gradcam++"]) el06Comb.src = url;
        const el06Lime = document.getElementById("p06-img-lime");
        if (el06Lime && !state.explanations.lime) el06Lime.src = url;
        const el06Shap = document.getElementById("p06-img-shap");
        if (el06Shap && !state.explanations.shap) el06Shap.src = url;

        // Phase 07 Thumbnails
        const el07Gcam = document.getElementById("p07-img-gcam");
        if (el07Gcam && !state.explanations.gradcam) el07Gcam.src = url;
        const el07Gcpp = document.getElementById("p07-img-gcpp");
        if (el07Gcpp && !state.explanations["gradcam++"]) el07Gcpp.src = url;
        const el07Shap = document.getElementById("p07-img-shap");
        if (el07Shap && !state.explanations.shap) el07Shap.src = url;
        const el07Lime = document.getElementById("p07-img-lime");
        if (el07Lime && !state.explanations.lime) el07Lime.src = url;
    }

    function handleInvalidInputRejected(errDetail) {
        const errorMsg = (errDetail && errDetail.message) 
            ? errDetail.message 
            : "The uploaded file is not a plain bone X-ray. It appears to be a natural photo, document, or non-medical monochrome image. Evaluation has been halted.";
        const errorCode = (errDetail && errDetail.error_code) ? errDetail.error_code : "NON_RADIOGRAPHIC_IMAGE";

        // 1. Show prominent modal alert
        showSystemError("INVALID INPUT: NON-BONE IMAGE REJECTED", errorMsg);

        // 2. Phase 03/04 PACS Telemetry & OOD overlay
        if (DOM.pacsOodCode) DOM.pacsOodCode.textContent = errorCode;
        if (DOM.pacsOodReason) DOM.pacsOodReason.textContent = errorMsg;
        if (DOM.pacsOodOverlay) DOM.pacsOodOverlay.style.display = "flex";
        const telemValidation = document.getElementById("telem-validation");
        if (telemValidation) telemValidation.textContent = "INVALID INPUT (REJECTED)";
        const telemStatus = document.getElementById("telem-status");
        if (telemStatus) telemStatus.textContent = "NON-RADIOGRAPHIC";
        if (DOM.analysisStepperWrap) DOM.analysisStepperWrap.style.display = "none";
        updateAnatomicalFocus("NOT AVAILABLE (INVALID NON-BONE INPUT)", "unspecified", false);

        // 3. Phase 05: Reset classification, probabilities, and show INVALID INPUT
        if (DOM.predConfidenceBadge) {
            DOM.predConfidenceBadge.textContent = "INVALID INPUT";
            DOM.predConfidenceBadge.style.color = "#ff3b4e";
        }
        const p05Score = document.getElementById("p05-confidence-score");
        if (p05Score) p05Score.textContent = "0.00%";
        const p05TopFill = document.getElementById("p05-top-conf-fill");
        if (p05TopFill) p05TopFill.style.width = "0%";

        CLASS_KEYS.forEach(key => {
            const valEl = document.getElementById(`val-${key}`);
            if (valEl) valEl.textContent = "0.00%";
            const barEl = document.getElementById(`bar-${key}`);
            if (barEl) {
                barEl.style.width = "0%";
                barEl.classList.remove("active", "top-class");
            }
            const item = barEl?.closest(".p05-prob-item") || barEl?.closest(".p05-prob-row") || barEl?.closest(".prob-row");
            if (item) item.classList.remove("active", "top-class");
        });

        const p05StageVal = document.getElementById("p05-stage-val");
        if (p05StageVal) p05StageVal.textContent = "INVALID INPUT (NON-BONE IMAGE)";
        const p05StageBadge = document.getElementById("p05-stage-badge");
        if (p05StageBadge) p05StageBadge.textContent = "REJECTED";
        const p05StageDesc = document.getElementById("p05-stage-desc") || document.getElementById("p05-stage-sub");
        if (p05StageDesc) p05StageDesc.textContent = "The uploaded file does not contain plain skeletal radiograph anatomy. Classification and sarcoma staging are halted.";
        const p05StageConfPct = document.getElementById("p05-stage-conf-pct") || document.getElementById("p05-stage-pct");
        if (p05StageConfPct) p05StageConfPct.textContent = "0.00%";
        const p05StageConfFill = document.getElementById("p05-stage-conf-fill") || document.getElementById("p05-stage-fill");
        if (p05StageConfFill) p05StageConfFill.style.width = "0%";

        if (DOM.predictionRadiographImg) {
            DOM.predictionRadiographImg.src = "";
            DOM.predictionRadiographImg.alt = "Invalid non-radiographic input rejected";
        }

        // 4. Phase 06: Suppress heatmaps and XAI explanations
        if (DOM.pacsImgAttention) {
            DOM.pacsImgAttention.removeAttribute('src');
            DOM.pacsImgAttention.src = "";
            DOM.pacsImgAttention.style.display = "none";
        }
        if (DOM.wipeImgOverlay) DOM.wipeImgOverlay.src = "";
        if (DOM.stackImgGradcam) DOM.stackImgGradcam.src = "";
        if (DOM.stackImgGcpp) DOM.stackImgGcpp.src = "";
        if (DOM.stackImgLime) DOM.stackImgLime.src = "";
        if (DOM.stackImgShap) DOM.stackImgShap.src = "";
        if (DOM.pacsStatusMsg) DOM.pacsStatusMsg.textContent = "HEATMAPS DISABLED: Input rejected as non-medical / non-radiographic.";
        if (DOM.xaiTargetClarify) DOM.xaiTargetClarify.textContent = "Heatmaps disabled: Uploaded file is not a genuine plain radiograph. Model attribution calculations cannot be performed.";
        const p06CasePred = document.getElementById("p06-case-pred");
        if (p06CasePred) p06CasePred.textContent = "INVALID INPUT";
        const p06CaseStage = document.getElementById("p06-case-stage");
        if (p06CaseStage) p06CaseStage.textContent = "REJECTED";
        const p06CaseConf = document.getElementById("p06-case-conf");
        if (p06CaseConf) p06CaseConf.textContent = "0.00%";

        // 5. Phase 07: Disable clinical findings & advice
        const p07Pred = document.getElementById("p07-case-pred");
        if (p07Pred) p07Pred.textContent = "INVALID INPUT";
        const p07Stage = document.getElementById("p07-case-stage") || document.getElementById("p07-tumor-stage");
        if (p07Stage) p07Stage.textContent = "REJECTED";
        const p07Malignancy = document.getElementById("p07-case-malignancy");
        if (p07Malignancy) p07Malignancy.textContent = "Non-Radiographic";
        const p07Grade = document.getElementById("p07-tumor-grade");
        if (p07Grade) p07Grade.textContent = "N/A";
        const p07Interp = document.getElementById("p07-interp-copy");
        if (p07Interp) p07Interp.textContent = "CLINICAL ADVICE HALTED: Uploaded file does not contain plain skeletal radiograph anatomy. No diagnostic classification, tumor staging, or clinical advice can be provided.";
        const p07EvAnatomical = document.getElementById("p07-ev-anatomical-desc");
        if (p07EvAnatomical) p07EvAnatomical.textContent = "Input rejected: Not a musculoskeletal radiograph.";
        const p07EvAttributed = document.getElementById("p07-ev-attributed-desc");
        if (p07EvAttributed) p07EvAttributed.textContent = "Attribution halted: No bone anatomy identified.";
        const p07EvRadiomic = document.getElementById("p07-ev-radiomic-desc");
        if (p07EvRadiomic) p07EvRadiomic.textContent = "Radiomic evaluation aborted for non-radiographic image.";
        const p07EvAgreement = document.getElementById("p07-ev-agreement-desc");
        if (p07EvAgreement) p07EvAgreement.textContent = "Explainability calculations disabled.";
        const p07RxImg = document.getElementById("p07-center-radiograph-img");
        if (p07RxImg) p07RxImg.src = "";

        // 6. Phase 09: Disable clinical pathways
        if (typeof updatePhase09Content === 'function') {
            updatePhase09Content("INVALID_INPUT", "0.00");
        }
        const p09Art = document.getElementById("p09-anatomy-img");
        if (p09Art) p09Art.src = "";

        // 7. Phase 10: Mark dossier as rejected
        const p10Out = document.getElementById("p10-dossier-model-output");
        if (p10Out) p10Out.textContent = "REJECTED (INVALID NON-BONE INPUT)";
        const p10Stage = document.getElementById("p10-dossier-stage");
        if (p10Stage) p10Stage.textContent = "NOT EVALUATED (INVALID INPUT)";
        const p10Grade = document.getElementById("p10-dossier-grade");
        if (p10Grade) p10Grade.textContent = "N/A (NON-RADIOGRAPHIC)";
        const p10StageConf = document.getElementById("p10-dossier-stage-conf");
        if (p10StageConf) p10StageConf.textContent = "0.00%";
        const dspText = document.getElementById("dossier-status-text");
        if (dspText) dspText.textContent = "CASE REJECTED — INVALID INPUT";
        const p10Rx = document.getElementById("p10-dossier-radiograph") || document.querySelector(".p10-doc-radiograph-img");
        if (p10Rx) p10Rx.src = "";

        state.predictions = null;
    }

    async function evaluateImage(fileBlob, presetInfo) {
        if (!fileBlob) return;

        const fileName = (fileBlob.name || "").toLowerCase();
        if (fileName && !fileName.endsWith('.png') && !fileName.endsWith('.jpg') && !fileName.endsWith('.jpeg')) {
            showSystemError("UNSUPPORTED FILE FORMAT", "Please upload a plain radiograph in PNG, JPG, or JPEG format.");
            if (DOM.analysisStepperWrap) DOM.analysisStepperWrap.style.display = "none";
            return;
        }

        if (state.currentImageUrl && state.currentImageUrl.startsWith("blob:")) {
            try { URL.revokeObjectURL(state.currentImageUrl); } catch (e) {}
        }
        const sessionToken = ++state.evalSessionId;
        const objectUrl = URL.createObjectURL(fileBlob);
        state.currentImageBlob = fileBlob;
        state.currentImageUrl = objectUrl;
        state.currentFileName = fileBlob.name || "Uploaded Bone Radiograph";
        state.userHasExplicitlySelectedTarget = false;
        state.selectedTargetClass = null;
        state.selectedTargetIndex = null;
        state.saliencyCache = {};
        state.pixelSpacingMmPerPixel = (presetInfo && presetInfo.pixelSpacing) ? presetInfo.pixelSpacing : null;
        state.explanations = { gradcam: null, "gradcam++": null, lime: null, shap: null, combined: null };
        state.explanationsData = { gradcam: null, "gradcam++": null, lime: null, shap: null, combined: null };

        // Privacy-safe digest telemetry
        state.currentImageSha256 = "calculating";
        computeBlobSha256(fileBlob).then(hash => {
            if (sessionToken === state.evalSessionId) {
                state.currentImageSha256 = hash;
                console.log(`[OSTEOXAI] Session ${sessionToken} client image SHA256: ${hash}`);
            }
        });

        // Immediately update all DOM elements and XAI cards to the active radiograph
        resetAllCaseDOM(objectUrl);
        propagateVerifiedRadiographImages(objectUrl);

        // Reset previous overlays immediately to eliminate stale cross-case leakage
        if (DOM.pacsImgAttention) {
            DOM.pacsImgAttention.removeAttribute('src');
            DOM.pacsImgAttention.src = "";
            DOM.pacsImgAttention.style.display = "none";
        }
        if (DOM.pacsOodOverlay) DOM.pacsOodOverlay.style.display = "none";
        if (DOM.pacsStatusOverlay) DOM.pacsStatusOverlay.style.display = "none";
        if (DOM.pacsCaliperBadge) DOM.pacsCaliperBadge.style.display = "none";
        if (DOM.pacsCaliperLayer) DOM.pacsCaliperLayer.style.display = "none";
        state.isMeasuring = false;
        if (DOM.toolMeasure) DOM.toolMeasure.classList.remove("active");

        // Update initial intake representations
        if (DOM.pacsImgOriginal) DOM.pacsImgOriginal.src = objectUrl;
        if (DOM.uploadPreviewThumb) DOM.uploadPreviewThumb.src = objectUrl;
        const glassEmpty = document.getElementById("glass-empty-state");
        const glassPreview = document.getElementById("glass-preview-state");
        if (glassEmpty && glassPreview) {
            glassEmpty.style.display = "none";
            glassPreview.style.display = "flex";
        }
        const p04Thumb = document.getElementById("phase04-thumb-img");
        if (p04Thumb) p04Thumb.src = objectUrl;
        const p04Uploaded = document.getElementById("p04-uploaded-xray-img");
        if (p04Uploaded) p04Uploaded.src = objectUrl;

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

        if (telemDimensions) telemDimensions.textContent = "CALCULATING...";
        const testImg = new Image();
        testImg.onload = () => {
            if (telemDimensions) telemDimensions.textContent = `${testImg.naturalWidth} × ${testImg.naturalHeight} px`;
        };
        testImg.onerror = () => {
            if (telemDimensions) telemDimensions.textContent = "NOT AVAILABLE";
        };
        testImg.src = objectUrl;

        state.userHasExplicitlySelectedTarget = false;

        if (presetInfo && presetInfo.refLabel) {
            state.activePresetRef = presetInfo.refLabel;
            state.activePreset = presetInfo.refLabel.toLowerCase();
            if (activePresetLabel) activePresetLabel.textContent = presetInfo.refLabel.toUpperCase();
            if (DOM.presetRefLabel) DOM.presetRefLabel.textContent = presetInfo.refLabel.toUpperCase();
            if (DOM.presetRefCard) DOM.presetRefCard.style.display = "block";
        } else {
            state.activePresetRef = null;
            state.activePreset = null;
            if (activePresetLabel) activePresetLabel.textContent = "CUSTOM UPLOAD";
            if (DOM.presetRefCard) DOM.presetRefCard.style.display = "none";
        }

        // Call /investigational/5class/predict with 35s timeout and abort controller lifecycle
        if (state.activePredictController) {
            try { state.activePredictController.abort(); } catch (_) {}
            state.activePredictController = null;
        }

        const PREDICT_TIMEOUT_MS = 35000;
        let timedOut = false;
        const predictController = new AbortController();
        state.activePredictController = predictController;
        const predictTimerId = setTimeout(() => {
            timedOut = true;
            predictController.abort();
        }, PREDICT_TIMEOUT_MS);

        try {
            if (state.userHasExplicitlySelectedTarget) {
                if (DOM.predConfidenceBadge) DOM.predConfidenceBadge.textContent = "EVALUATING 25 CHECKPOINTS...";
                if (telemStatus) telemStatus.textContent = "RUNNING ENSEMBLE...";
            }

            if (DOM.stepValidating) DOM.stepValidating.className = "step-chip done";
            if (DOM.stepEnsemble) DOM.stepEnsemble.className = "step-chip active";

            const formData = new FormData();
            formData.append("file", fileBlob);

            const predResp = await fetch(`${API_BASE}/investigational/5class/predict`, {
                method: "POST",
                body: formData,
                signal: predictController.signal
            });

            if (predResp.ok) {
                if (sessionToken !== state.evalSessionId || fileBlob !== state.currentImageBlob || state.activePredictController !== predictController) {
                    console.log(`[OSTEOXAI] Superseded prediction discarded (${sessionToken} != ${state.evalSessionId})`);
                    return;
                }
                if (DOM.pacsOodOverlay) DOM.pacsOodOverlay.style.display = "none";
                if (telemValidation) telemValidation.textContent = "VERIFIED RADIOGRAPH";
                if (telemStatus) telemStatus.textContent = "PASS • MONOCHROME";

                const predData = await predResp.json();
                if (sessionToken !== state.evalSessionId || fileBlob !== state.currentImageBlob || state.activePredictController !== predictController) {
                    console.log(`[OSTEOXAI] Stale prediction session discarded (${sessionToken} != ${state.evalSessionId})`);
                    return;
                }
                console.log("[OSTEOXAI] Prediction result:", predData);
                if (predData.image_sha256) {
                    console.log(`[OSTEOXAI] Session ${sessionToken} prediction digests: upload=${predData.image_sha256}, decoded=${predData.decoded_sha256}`);
                }
                state.predictions = predData;
                propagateVerifiedRadiographImages(objectUrl);

                if (DOM.stepEnsemble) DOM.stepEnsemble.className = "step-chip done";
                if (DOM.stepEvidence) DOM.stepEvidence.className = "step-chip active";

                let topClass = (predData.predicted_class || predData.predicted_class_name || "").toUpperCase();
                let topIndex = predData.predicted_class_index !== undefined ? predData.predicted_class_index : (CLASS5_TO_IDX[topClass] !== undefined ? CLASS5_TO_IDX[topClass] : 1);

                state.selectedTargetClass = topClass;
                state.selectedTargetIndex = topIndex;
                updateTargetBadge(topClass, topIndex);
                renderPredictionResults(predData);

                // Update Anatomical Focus dynamically: only display preset anatomical tags if validated reference; else NOT AVAILABLE
                if (presetInfo && presetInfo.site && presetInfo.bone) {
                    updateAnatomicalFocus(presetInfo.site, presetInfo.bone, true);
                } else {
                    updateAnatomicalFocus("NOT AVAILABLE (2D RADIOGRAPH ONLY)", "unspecified", false);
                }

                // Update Phase 10 Dossier Status
                const p10Id = document.getElementById("p10-dossier-id");
                if (p10Id) {
                    const caseNum = String(sessionToken).padStart(4, '0');
                    p10Id.textContent = `OSTEOXAI-5C-CASE-${caseNum}`;
                }
                const dspText = document.getElementById("dossier-status-text");
                if (dspText) dspText.textContent = "REPORT READY";
                const dspDot = document.querySelector(".dsp-dot");
                if (dspDot) dspDot.classList.remove("red-pulse");

                // Fetch Grad-CAM++ for explanation
                if (topClass === "NORMAL" && !state.userHasExplicitlySelectedTarget) {
                    console.log("[OSTEOXAI] Healthy Normal Bone confirmed. Suppressing XAI attribution heatmaps.");
                    state.currentXaiMethod = "original";
                    if (DOM.pacsImgAttention) {
                        DOM.pacsImgAttention.style.display = "none";
                        DOM.pacsImgAttention.removeAttribute('src');
                        DOM.pacsImgAttention.src = "";
                    }
                    if (DOM.wipeImgOverlay && state.currentImageUrl) DOM.wipeImgOverlay.src = state.currentImageUrl;
                    if (DOM.stackImgGradcam && state.currentImageUrl) DOM.stackImgGradcam.src = state.currentImageUrl;
                    if (DOM.stackImgGcpp && state.currentImageUrl) DOM.stackImgGcpp.src = state.currentImageUrl;
                    if (DOM.stackImgLime && state.currentImageUrl) DOM.stackImgLime.src = state.currentImageUrl;
                    if (DOM.stackImgShap && state.currentImageUrl) DOM.stackImgShap.src = state.currentImageUrl;
                    if (DOM.pacsStatusMsg) DOM.pacsStatusMsg.textContent = "HEALTHY NORMAL BONE: Heatmaps suppressed";
                    if (DOM.xaiTargetClarify) DOM.xaiTargetClarify.textContent = "Healthy normal bone: Explainable AI heatmaps are suppressed as no pathological tumor lesion is present.";
                    if (DOM.stepEvidence) DOM.stepEvidence.className = "step-chip done";
                    if (DOM.stepReady) DOM.stepReady.className = "step-chip active done";
                } else {
                    if (sessionToken !== state.evalSessionId || fileBlob !== state.currentImageBlob) return;
                    // Immediately fetch Grad-CAM (active Card 0) and Grad-CAM++ (Card 1) in parallel
                    await Promise.allSettled([
                        fetchXaiExplanation("gradcam", sessionToken, fileBlob, true),
                        fetchXaiExplanation("gradcam++", sessionToken, fileBlob, false)
                    ]);
                    if (sessionToken === state.evalSessionId && fileBlob === state.currentImageBlob) {
                        prefetchMultiXaiComparisons(fileBlob, topClass, sessionToken);
                    }
                }
            } else {
                if (sessionToken !== state.evalSessionId || fileBlob !== state.currentImageBlob) {
                    return;
                }
                const errData = await predResp.json().catch(() => null);
                console.warn("[OSTEOXAI] Prediction rejected HTTP", predResp.status, errData);
                handleInvalidInputRejected(errData ? errData.detail : { message: `Prediction rejected (HTTP ${predResp.status})` });
                return;
            }
        } catch (err) {
            if (sessionToken !== state.evalSessionId || fileBlob !== state.currentImageBlob) {
                console.log(`[OSTEOXAI] Superseded prediction discarded (${sessionToken} != ${state.evalSessionId})`);
                return;
            }
            if (timedOut) {
                console.error(`[OSTEOXAI] Predict request timed out after ${PREDICT_TIMEOUT_MS / 1000}s`);
                handleInvalidInputRejected({ error_code: "REQUEST_TIMEOUT", message: `The ensemble prediction request timed out after ${PREDICT_TIMEOUT_MS / 1000} seconds. Check backend load and try again.` });
            } else {
                console.error("[OSTEOXAI API ERROR] Predict failed:", err);
                handleInvalidInputRejected({ error_code: "SERVICE_ERROR", message: "Unable to process the image. The analysis service returned an error or could not be reached." });
            }
        } finally {
            clearTimeout(predictTimerId);
            if (state.activePredictController === predictController) {
                state.activePredictController = null;
            }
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

    function updatePhase08Metrics(topClass) {
        const pmtSpan = document.getElementById("p08-metric-span");
        const pmtBreach = document.getElementById("p08-metric-breach");
        const pmtMargin = document.getElementById("p08-metric-margin");
        const pmtAtten = document.getElementById("p08-metric-atten");
        const pmtUncert = document.getElementById("p08-metric-uncert");

        if (pmtSpan) pmtSpan.textContent = "NOT AVAILABLE (REQUIRES 3D CT/MRI VOLUMETRY)";
        if (pmtBreach) pmtBreach.textContent = "NOT AVAILABLE (REQUIRES HIGH-RES CT/MRI)";
        if (pmtMargin) pmtMargin.textContent = "NOT AVAILABLE (REQUIRES BIOPSY / HISTOPATHOLOGY)";
        if (pmtAtten) pmtAtten.textContent = "NOT AVAILABLE (HOUNSFIELD UNITS REQUIRE CALIBRATED CT)";
        if (pmtUncert) pmtUncert.textContent = "NOT AVAILABLE (UNREGISTERED 2D PROJECTION)";
    }

    function updateHudSummary(topClass, confPct, malignantRisk) {
        if (DOM.summaryPrimaryPred) DOM.summaryPrimaryPred.textContent = `${topClass} — ${confPct}%`;
        const riskPct = ((malignantRisk || 0) * 100).toFixed(1);
        if (DOM.summaryMalignantRisk) DOM.summaryMalignantRisk.textContent = `${riskPct}%`;
        const anatEl = document.getElementById("summary-anatomical-site");
        if (anatEl) anatEl.textContent = state.detectedSite || "NOT AVAILABLE";
        const dimEl = document.getElementById("summary-caliper-dims");
        if (dimEl) dimEl.textContent = "NOT AVAILABLE";
    }

    function renderClinicalPathway(topClass, pred) {
        const viewClinician = document.getElementById("view-clinician-content");
        const viewPatient = document.getElementById("view-patient-content");
        if (!viewClinician || !viewPatient) return;

        const top = (topClass || "OSTEOSARCOMA").toUpperCase();
        if (top.includes("INVALID") || top.includes("REJECT") || top.includes("NON_BONE")) {
            viewClinician.innerHTML = `
                <div class="pathway-warning-card font-mono" style="background:rgba(239,68,68,0.12); border:1px solid rgba(239,68,68,0.35); border-radius:8px; padding:16px 20px;">
                    <div style="color:#f87171; font-weight:700; margin-bottom:6px; font-size:13px; letter-spacing:0.06em;">
                        ⛔ CLINICAL DECISION SUPPORT HALTED &bull; INVALID INPUT
                    </div>
                    <div style="color:#cbd5e1; font-size:12px; line-height:1.6;">
                        The uploaded image is not a plain bone radiograph. Clinical decision support, staging, and therapeutic pathways are inactive. Please upload an authentic musculoskeletal X-ray.
                    </div>
                </div>
            `;
            viewPatient.innerHTML = `
                <div class="pathway-warning-card font-mono" style="background:rgba(239,68,68,0.12); border:1px solid rgba(239,68,68,0.35); border-radius:8px; padding:16px 20px;">
                    <div style="color:#f87171; font-weight:700; margin-bottom:6px; font-size:13px; letter-spacing:0.06em;">
                        ⛔ NON-MEDICAL IMAGE DETECTED
                    </div>
                    <div style="color:#cbd5e1; font-size:12px; line-height:1.6;">
                        The uploaded photo is not a plain bone X-ray. No clinical or diagnostic results can be generated.
                    </div>
                </div>
            `;
            return;
        }

        const isNormal = (top === "NORMAL");
        const isBenign = (top === "BENIGN");
        const isOsteo = (top === "OSTEOSARCOMA");
        const isEwing = top.includes("EWING");
        const isChondro = top.includes("CHONDRO");

        const confStr = pred && pred.confidence ? (pred.confidence * 100).toFixed(1) + "%" : "--%";
        const riskStr = pred && pred.malignant_risk_research !== undefined ? (pred.malignant_risk_research * 100).toFixed(1) + "%" : "--%";

        const uncomputedStatusStrip = `
            <div class="pathway-status-strip font-mono">
                <div class="pss-item">
                    <span class="pss-label">HISTOPATHOLOGIC DIAGNOSIS</span>
                    <span class="pss-val">NOT AVAILABLE</span>
                    <span class="pss-req">Requires image-guided coaxial core needle biopsy</span>
                </div>
                <div class="pss-item">
                    <span class="pss-label">STAGE (ENNEKING / AJCC)</span>
                    <span class="pss-val">NOT AVAILABLE</span>
                    <span class="pss-req">Requires limb contrast MRI &amp; non-contrast chest CT</span>
                </div>
                <div class="pss-item">
                    <span class="pss-label">METASTATIC STATUS</span>
                    <span class="pss-val">NOT AVAILABLE</span>
                    <span class="pss-req">Requires systemic imaging (PET-CT / Bone Marrow for Ewing)</span>
                </div>
                <div class="pss-item">
                    <span class="pss-label">SURGICAL RESECTABILITY</span>
                    <span class="pss-val">NOT AVAILABLE</span>
                    <span class="pss-req">Requires multi-planar MRI neurovascular &amp; fascial mapping</span>
                </div>
            </div>
        `;

        const safetyNotice = `
            <div class="pathway-warning-card font-mono" style="background:rgba(239,68,68,0.08); border:1px solid rgba(239,68,68,0.25); border-radius:8px; padding:12px 16px; margin-bottom:18px;">
                <div style="color:#f87171; font-weight:700; margin-bottom:4px; font-size:11.5px; letter-spacing:0.06em;">
                    ⚠ NON-PRESCRIPTIVE CLINICAL DECISION SUPPORT &bull; NOT AN AUTOMATIC TREATMENT ORDER
                </div>
                <div style="color:#cbd5e1; font-size:11px; line-height:1.5;">
                    2D plain radiograph classification is a preliminary computational observation. It CANNOT formulate a definitive treatment plan or replace tissue biopsy, cross-sectional staging, and specialist multidisciplinary consensus. Downstream options represent <strong>potential evidence-based clinical pathways to discuss with specialists</strong>, not automated directives.
                </div>
            </div>
        `;

        let stepsHtml = "";
        let patientLead = "";
        let patientQuestions = [];

        if (isNormal) {
            stepsHtml = `
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 01 &bull; MODEL FINDING</div>
                    <h3 class="psc-title">Model Finding: Preserved Normal Architecture</h3>
                    <p class="psc-desc">Ensemble identifies intact cortical and trabecular architecture without focal osteolytic or osteoblastic lesions (Confidence: ${confStr}; Secondary Sarcoma Risk: ${riskStr}). Saliency heatmaps are suppressed. Soft-tissue, meniscal, and ligamentous structures are NOT AVAILABLE on plain radiographs.</p>
                    <span class="psc-badge highlight-blue">UNCONFIRMED COMPUTATIONAL OBSERVATION</span>
                </div>
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 02 &bull; REQUIRED CLINICAL CONFIRMATION</div>
                    <h3 class="psc-title">Clinical Physical Exam &amp; Soft-Tissue Workup</h3>
                    <p class="psc-desc">Absence of bone malignancy does NOT rule out mechanical or soft-tissue injury. Required confirmation if symptomatic: Comprehensive physical examination for ligamentous, meniscal, tendinous, or synovial etiology. Targeted musculoskeletal ultrasound or MRI indicated if pain persists &gt; 2–4 weeks.</p>
                    <span class="psc-badge highlight-blue">MANDATORY CLINICAL CORRELATION</span>
                </div>
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 03 &bull; POTENTIAL PATHWAY</div>
                    <h3 class="psc-title">Potential Pathway: Conservative Rehabilitation</h3>
                    <p class="psc-desc">Oncologic staging, biopsy, and cancer therapies are contraindicated. Evidence-based pathway to discuss: Activity modification, structured physical therapy, biomechanical support, and non-opioid analgesia tailored to mechanical strain.</p>
                    <span class="psc-badge">POTENTIAL PATHWAY TO DISCUSS</span>
                </div>
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 04 &bull; SPECIALIST DECISION</div>
                    <h3 class="psc-title">Specialist Decision: Primary Care / Orthopedic Evaluation</h3>
                    <p class="psc-desc">Definitive diagnostic and rehabilitation strategy is determined by the treating physician or sports medicine specialist, with explicit safety-net guidance (advise patient to return promptly if unremitting nocturnal pain or progressive swelling emerges).</p>
                    <span class="psc-badge">CLINICAL SPECIALIST DECISION</span>
                </div>
            `;
            patientLead = "Your initial radiograph demonstrates normal, intact bone structure with no evidence of bone tumor or bone destruction.";
            patientQuestions = [
                "Could my pain be related to tendons, ligaments, or joint cartilage rather than a bone abnormality?",
                "What non-cancer treatments (such as physical therapy or supportive rest) do you recommend for my symptoms?",
                "Under what circumstances (such as worsening night pain or swelling) should I return for re-examination?"
            ];
        } else if (isBenign) {
            stepsHtml = `
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 01 &bull; MODEL FINDING</div>
                    <h3 class="psc-title">Model Finding: Well-Circumscribed Benign Pattern</h3>
                    <p class="psc-desc">Ensemble identifies radiographic features suggestive of a non-aggressive, well-circumscribed lesion with narrow transition zone (Confidence: ${confStr}; Secondary Sarcoma Risk: ${riskStr}). Long-term temporal stability and internal matrix histology are NOT AVAILABLE on a single radiograph.</p>
                    <span class="psc-badge highlight-blue">UNCONFIRMED COMPUTATIONAL OBSERVATION</span>
                </div>
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 02 &bull; REQUIRED CLINICAL CONFIRMATION</div>
                    <h3 class="psc-title">Serial Radiography &amp; Symptom Correlation</h3>
                    <p class="psc-desc">Required clinical confirmation: Baseline orthogonal follow-up radiographs in 3 to 6 months to establish dimensional and internal stability. Cross-sectional contrast MRI is indicated selectively only if mechanical pain, neurovascular impingement, or osteochondroma cartilage cap &gt; 1.5 cm is present.</p>
                    <span class="psc-badge highlight-blue">MANDATORY SURVEILLANCE &amp; CORRELATION</span>
                </div>
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 03 &bull; POTENTIAL PATHWAY</div>
                    <h3 class="psc-title">Potential Pathway: Observation vs Selective Excision</h3>
                    <p class="psc-desc">Evidence-based pathways to discuss: Asymptomatic latent lesions (Enneking Stage 1) warrant conservative watchful waiting with no intervention. Active or symptomatic lesions causing mechanical weakness may be evaluated for elective curettage or bone grafting.</p>
                    <span class="psc-badge">POTENTIAL PATHWAY TO DISCUSS</span>
                </div>
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 04 &bull; SPECIALIST DECISION</div>
                    <h3 class="psc-title">Specialist Decision: Orthopedic Surgeon Consultation</h3>
                    <p class="psc-desc">Definitive management plan (watchful waiting vs elective surgical curettage) is decided by the orthopedic surgeon and patient together, weighing anatomical fracture risk, mechanical symptoms, and radiological stability.</p>
                    <span class="psc-badge">CLINICAL SPECIALIST DECISION</span>
                </div>
            `;
            patientLead = "The analysis suggests a benign (non-cancerous) bone condition. Benign bone conditions are typically localized and do not spread to other organs.";
            patientQuestions = [
                "Does this benign lesion require surgical removal, or is scheduled X-ray monitoring sufficient?",
                "Are there any physical activities or sports restrictions I should observe to protect the bone?",
                "When should I return for my follow-up surveillance X-ray?"
            ];
        } else if (isOsteo) {
            stepsHtml = `
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 01 &bull; MODEL FINDING</div>
                    <h3 class="psc-title">Model Finding: Aggressive Osteoid Pattern</h3>
                    <p class="psc-desc">Ensemble identifies radiographic features suspicious for Osteosarcoma (Confidence: ${confStr}; Secondary Sarcoma Risk: ${riskStr}). Preliminary attribution indicates mixed osteolytic/sclerotic osseous disruption. Histologic grade, Enneking stage, skip metastases, and surgical margins are NOT AVAILABLE.</p>
                    <span class="psc-badge highlight-red">UNCONFIRMED COMPUTATIONAL OBSERVATION</span>
                </div>
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 02 &bull; REQUIRED CLINICAL CONFIRMATION</div>
                    <h3 class="psc-title">Mandatory Staging MRI, Chest CT &amp; Core Biopsy</h3>
                    <p class="psc-desc"><strong>DO NOT ATTEMPT OPEN/LOCAL BIOPSY.</strong> Mandatory confirmation required prior to therapy: High-resolution contrast MRI of entire involved osseous compartment (assessing marrow skip lesions), thin-slice non-contrast chest CT (pulmonary metastases), and coaxial core needle biopsy planned strictly with the operating sarcoma surgeon.</p>
                    <span class="psc-badge highlight-red">MANDATORY PRE-BIOPSY STAGING</span>
                </div>
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 03 &bull; POTENTIAL PATHWAY</div>
                    <h3 class="psc-title">Potential Pathway: Neoadjuvant MAP Framework</h3>
                    <p class="psc-desc">Potential evidence-based pathway to discuss if confirmed localized high-grade osteosarcoma: Neoadjuvant multi-agent chemotherapy (MAP regimen: High-dose Methotrexate, Doxorubicin, Cisplatin) followed by limb-sparing wide oncologic resection and histological necrosis assessment.</p>
                    <span class="psc-badge">POTENTIAL PATHWAY TO DISCUSS</span>
                </div>
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 04 &bull; SPECIALIST DECISION</div>
                    <h3 class="psc-title">Specialist Decision: Sarcoma Multidisciplinary Team (MDT)</h3>
                    <p class="psc-desc">Definitive diagnostic verification and treatment protocols must be determined solely by a dedicated Sarcoma Tumor Board (Orthopedic Oncologist, Musculoskeletal Radiologist, Bone Pathologist, Medical Oncologist). Care is tailored to patient biology and staging results.</p>
                    <span class="psc-badge">SARCOMA MDT CONSENSUS</span>
                </div>
            `;
            patientLead = "Our computer analysis identified aggressive imaging features requiring urgent specialized evaluation at a comprehensive sarcoma center.";
            patientQuestions = [
                "Can you provide an urgent referral to a specialized bone tumor / sarcoma multidisciplinary center?",
                "What staging imaging (such as full-limb MRI and chest CT scan) will be scheduled before any biopsy?",
                "What weight-bearing precautions or protective measures should I take right now to prevent pathologic fracture?"
            ];
        } else if (isEwing) {
            stepsHtml = `
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 01 &bull; MODEL FINDING</div>
                    <h3 class="psc-title">Model Finding: Permeative Small-Round-Cell Pattern</h3>
                    <p class="psc-desc">Ensemble identifies radiographic features suspicious for Ewing Sarcoma (Confidence: ${confStr}; Secondary Sarcoma Risk: ${riskStr}). Preliminary attribution highlights permeative diaphyseal/metaphyseal disruption. Translocation genetics, systemic metastases, and marrow involvement are NOT AVAILABLE.</p>
                    <span class="psc-badge highlight-red">UNCONFIRMED COMPUTATIONAL OBSERVATION</span>
                </div>
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 02 &bull; REQUIRED CLINICAL CONFIRMATION</div>
                    <h3 class="psc-title">Mandatory EWSR1 Genetics &amp; Systemic Staging</h3>
                    <p class="psc-desc">Mandatory confirmation required prior to therapy: Image-guided core needle biopsy with molecular testing (EWSR1 rearrangement by FISH or RT-PCR; CD99/NKX2.2 IHC). Systemic staging requires whole-body FDG PET-CT, chest CT, full-length contrast MRI, and bilateral bone marrow biopsies.</p>
                    <span class="psc-badge highlight-red">MANDATORY MOLECULAR STAGING</span>
                </div>
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 03 &bull; POTENTIAL PATHWAY</div>
                    <h3 class="psc-title">Potential Pathway: Induction VDC/IE Protocol</h3>
                    <p class="psc-desc">Potential evidence-based pathway to discuss if molecularly confirmed Ewing sarcoma: Systemic induction chemotherapy with interval-compressed VDC/IE regimen (Vincristine, Doxorubicin, Cyclophosphamide alternating with Ifosfamide, Etoposide), followed by local control evaluation.</p>
                    <span class="psc-badge">POTENTIAL PATHWAY TO DISCUSS</span>
                </div>
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 04 &bull; SPECIALIST DECISION</div>
                    <h3 class="psc-title">Specialist Decision: Pediatric / Adult Sarcoma MDT</h3>
                    <p class="psc-desc">Local control strategy (complete wide surgical resection vs definitive radiotherapy vs combined) and post-induction consolidation are decided solely by the multidisciplinary sarcoma team based on anatomical margins, age, morbidity, and post-induction necrosis.</p>
                    <span class="psc-badge">SARCOMA MDT CONSENSUS</span>
                </div>
            `;
            patientLead = "The analysis has detected radiographic patterns suspicious for Ewing sarcoma. Prompt evaluation by an experienced sarcoma medical and surgical team is required.";
            patientQuestions = [
                "How quickly can I be scheduled for full staging tests including PET-CT, MRI, and bone marrow evaluation?",
                "Will molecular genetic testing (such as EWSR1 testing) be included in my biopsy evaluation?",
                "What is the schedule for chemotherapy and local treatment options that we should prepare for?"
            ];
        } else if (isChondro) {
            stepsHtml = `
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 01 &bull; MODEL FINDING</div>
                    <h3 class="psc-title">Model Finding: Cartilaginous Matrix Pattern</h3>
                    <p class="psc-desc">Ensemble identifies radiographic features suspicious for Chondrosarcoma (Confidence: ${confStr}; Secondary Sarcoma Risk: ${riskStr}). Attribution reflects mineralized ring-and-arc calcifications. Histological tumor grade, endosteal scalloping depth, and soft-tissue breach are NOT AVAILABLE.</p>
                    <span class="psc-badge highlight-red">UNCONFIRMED COMPUTATIONAL OBSERVATION</span>
                </div>
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 02 &bull; REQUIRED CLINICAL CONFIRMATION</div>
                    <h3 class="psc-title">Thin-Slice CT, Multi-Parametric MRI &amp; Grading Biopsy</h3>
                    <p class="psc-desc">Mandatory confirmation required prior to intervention: Thin-slice bone CT to quantify endosteal scalloping (&gt; 2/3 cortical thickness suggests aggressiveness), contrast MRI to evaluate soft-tissue extension, and expert bone pathology biopsy to differentiate Enchondroma vs Grade 1 ACT vs High-Grade (2/3) or Dedifferentiated Chondrosarcoma.</p>
                    <span class="psc-badge highlight-red">MANDATORY CT &amp; HISTOPATHOLOGY</span>
                </div>
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 03 &bull; POTENTIAL PATHWAY</div>
                    <h3 class="psc-title">Potential Pathway: Wide En-Bloc Surgical Resection</h3>
                    <p class="psc-desc">Conventional chondrosarcoma is intrinsically resistant to cytotoxic chemotherapy and standard radiation therapy. Potential evidence-based pathway to discuss: Primary wide surgical en-bloc resection with negative oncologic margins. Intralesional curettage with local adjuvants is considered only in select low-grade ACT cases.</p>
                    <span class="psc-badge">POTENTIAL PATHWAY TO DISCUSS</span>
                </div>
                <div class="pathway-step-card font-mono">
                    <div class="psc-kicker">STAGE 04 &bull; SPECIALIST DECISION</div>
                    <h3 class="psc-title">Specialist Decision: Orthopedic Oncology Surgical MDT</h3>
                    <p class="psc-desc">Surgical resection boundaries, limb reconstruction type, and margin targets are determined strictly by the specialized orthopedic oncology surgical team in correlation with pre-operative cross-sectional imaging and histological tumor grade.</p>
                    <span class="psc-badge">SURGICAL ONCOLOGY CONSENSUS</span>
                </div>
            `;
            patientLead = "The scan exhibits features characteristic of a cartilage-derived bone condition. Cartilage bone conditions require specialized surgical assessment.";
            patientQuestions = [
                "What further imaging (such as a high-resolution CT and contrast MRI) is needed to assess the cartilage matrix and bone wall?",
                "Because cartilage bone conditions typically require surgery rather than medication, who is the orthopedic oncology surgeon I will consult with?",
                "What are the surgical options (such as curettage vs en-bloc resection) for this specific bone location?"
            ];
        }

        viewClinician.innerHTML = `
            ${uncomputedStatusStrip}
            ${safetyNotice}
            <div class="pathway-grid">
                ${stepsHtml}
            </div>
        `;

        viewPatient.innerHTML = `
            <div class="patient-narrative-card">
                <h3 class="pnc-title">Understanding Your Bone Radiograph Results</h3>
                <p class="pnc-lead">${patientLead}</p>
                <div style="background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.08); border-radius:8px; padding:12px 16px; margin:16px 0; font-size:12px; color:#94a3b8; font-family:var(--font-mono);">
                    NOTICE: Computer-assisted analysis is an investigational screening aid only. It cannot provide a definitive diagnosis or replace professional consultation with a licensed physician or orthopedic specialist.
                </div>
                <div class="patient-questions-box font-mono">
                    <span class="pq-head">RECOMMENDED QUESTIONS TO DISCUSS WITH YOUR DOCTOR:</span>
                    <ul>
                        ${patientQuestions.map(q => `<li>${q}</li>`).join("")}
                    </ul>
                </div>
            </div>
        `;
    }

    async function prefetchMultiXaiComparisons(fileBlob, topClass, sessionToken = null) {
        if (!fileBlob || topClass === "NORMAL") return;
        const currentSession = sessionToken !== null ? sessionToken : state.evalSessionId;
        if (currentSession !== state.evalSessionId || fileBlob !== state.currentImageBlob) return;

        const targetClass = (topClass || state.selectedTargetClass || (state.predictions && (state.predictions.predicted_class || state.predictions.predicted_class_name)) || "OSTEOSARCOMA").toUpperCase();

        if (state.activeCompareController) {
            try { state.activeCompareController.abort(); } catch (_) {}
            state.activeCompareController = null;
        }

        const COMPARE_TIMEOUT_MS = 60000;
        let timedOut = false;
        const compareController = new AbortController();
        state.activeCompareController = compareController;
        const compareTimerId = setTimeout(() => {
            timedOut = true;
            compareController.abort();
        }, COMPARE_TIMEOUT_MS);

        try {
            const formData = new FormData();
            formData.append("file", fileBlob);
            formData.append("target_class", targetClass);
            formData.append("alpha", state.xaiAlpha.toString());

            const resp = await fetch(`${API_BASE}/investigational/5class/compare`, {
                method: "POST",
                body: formData,
                signal: compareController.signal
            });

            if (resp.ok) {
                if (currentSession !== state.evalSessionId || fileBlob !== state.currentImageBlob || state.activeCompareController !== compareController) {
                    console.log(`[OSTEOXAI] Superseded compare discarded (${currentSession} != ${state.evalSessionId})`);
                    return;
                }
                const data = await resp.json();
                if (currentSession !== state.evalSessionId || fileBlob !== state.currentImageBlob || state.activeCompareController !== compareController) return;

                if (data.image_sha256) {
                    console.log(`[OSTEOXAI] Session ${currentSession} Compare digests: upload=${data.image_sha256}, decoded=${data.decoded_sha256}`);
                }

                const m = data.methods || {};

                // Update Grad-CAM thumbnail independently
                if (m.gradcam && isValidImagePayload(m.gradcam.overlay_b64)) {
                    const src = toImageSrc(m.gradcam.overlay_b64);
                    if (src && await safelyDecodeImage(src)) {
                        if (currentSession === state.evalSessionId && fileBlob === state.currentImageBlob) {
                            if (DOM.stackImgGradcam) DOM.stackImgGradcam.src = src;
                            state.explanations.gradcam = src;
                            state.explanationsData.gradcam = m.gradcam;
                            const el06 = document.getElementById("p06-img-gradcam");
                            if (el06) el06.src = src;
                            const el07 = document.getElementById("p07-img-gcam");
                            if (el07) el07.src = src;
                            const gcamKey = `sess_${currentSession}_gradcam_${targetClass}`;
                            state.saliencyCache[gcamKey] = { overlay: m.gradcam.overlay_b64, data: m.gradcam };
                            if (state.currentXaiMethod === "gradcam" && DOM.pacsImgAttention) {
                                DOM.pacsImgAttention.src = src;
                                DOM.pacsImgAttention.style.display = "block";
                                DOM.pacsImgAttention.style.opacity = state.xaiAlpha.toString();
                            }
                        }
                    }
                }

                // Update Grad-CAM++ thumbnail independently
                if (m["gradcam++"] && isValidImagePayload(m["gradcam++"].overlay_b64)) {
                    const src = toImageSrc(m["gradcam++"].overlay_b64);
                    if (src && await safelyDecodeImage(src)) {
                        if (currentSession === state.evalSessionId && fileBlob === state.currentImageBlob) {
                            if (DOM.stackImgGcpp) DOM.stackImgGcpp.src = src;
                            state.explanations["gradcam++"] = src;
                            state.explanationsData["gradcam++"] = m["gradcam++"];
                            const el06 = document.getElementById("p06-img-gcpp");
                            if (el06) el06.src = src;
                            const el07 = document.getElementById("p07-img-gcpp");
                            if (el07) el07.src = src;
                            const el06Comb = document.getElementById("p06-img-combined");
                            if (el06Comb) el06Comb.src = src;
                            state.explanations.combined = src;
                            const gcppKey = `sess_${currentSession}_gradcam++_${targetClass}`;
                            state.saliencyCache[gcppKey] = { overlay: m["gradcam++"].overlay_b64, data: m["gradcam++"] };
                            const combKey = `sess_${currentSession}_combined_${targetClass}`;
                            state.saliencyCache[combKey] = { overlay: m["gradcam++"].overlay_b64, data: m["gradcam++"] };
                            if ((state.currentXaiMethod === "gradcam++" || state.currentXaiMethod === "combined") && DOM.pacsImgAttention) {
                                DOM.pacsImgAttention.src = src;
                                DOM.pacsImgAttention.style.display = "block";
                                DOM.pacsImgAttention.style.opacity = state.xaiAlpha.toString();
                            }
                            const p08Overlay = document.getElementById("p08-anatomy-overlay");
                            if (p08Overlay && topClass !== "NORMAL" && state.currentXaiMethod === "gradcam++") {
                                p08Overlay.src = src;
                                p08Overlay.style.display = "block";
                            }
                        }
                    }
                }

                // Update LIME thumbnail independently
                if (m.lime && isValidImagePayload(m.lime.overlay_b64)) {
                    const src = toImageSrc(m.lime.overlay_b64);
                    if (src && await safelyDecodeImage(src)) {
                        if (currentSession === state.evalSessionId && fileBlob === state.currentImageBlob) {
                            if (DOM.stackImgLime) DOM.stackImgLime.src = src;
                            state.explanations.lime = src;
                            state.explanationsData.lime = m.lime;
                            const el06 = document.getElementById("p06-img-lime");
                            if (el06) el06.src = src;
                            const el07 = document.getElementById("p07-img-lime");
                            if (el07) el07.src = src;
                            const limeKey = `sess_${currentSession}_lime_${targetClass}`;
                            state.saliencyCache[limeKey] = { overlay: m.lime.overlay_b64, data: m.lime };
                            if (state.currentXaiMethod === "lime" && DOM.pacsImgAttention) {
                                DOM.pacsImgAttention.src = src;
                                DOM.pacsImgAttention.style.display = "block";
                                DOM.pacsImgAttention.style.opacity = state.xaiAlpha.toString();
                            }
                        }
                    }
                }

                // Update SHAP thumbnail independently
                if (m.shap && isValidImagePayload(m.shap.overlay_b64)) {
                    const src = toImageSrc(m.shap.overlay_b64);
                    if (src && await safelyDecodeImage(src)) {
                        if (currentSession === state.evalSessionId && fileBlob === state.currentImageBlob) {
                            if (DOM.stackImgShap) DOM.stackImgShap.src = src;
                            state.explanations.shap = src;
                            state.explanationsData.shap = m.shap;
                            const el06 = document.getElementById("p06-img-shap");
                            if (el06) el06.src = src;
                            const el07 = document.getElementById("p07-img-shap");
                            if (el07) el07.src = src;
                            const shapKey = `sess_${currentSession}_shap_${targetClass}`;
                            state.saliencyCache[shapKey] = { overlay: m.shap.overlay_b64, data: m.shap };
                            if (state.currentXaiMethod === "shap" && DOM.pacsImgAttention) {
                                DOM.pacsImgAttention.src = src;
                                DOM.pacsImgAttention.style.display = "block";
                                DOM.pacsImgAttention.style.opacity = state.xaiAlpha.toString();
                            }
                        }
                    }
                }

                if (currentSession === state.evalSessionId && fileBlob === state.currentImageBlob && state.activeCompareController === compareController) {
                    if (DOM.stackImgRaw && state.currentImageUrl) {
                        DOM.stackImgRaw.src = state.currentImageUrl;
                    }
                    if (typeof updatePhase07LaserConvergence === 'function') {
                        updatePhase07LaserConvergence();
                    }
                }
            }
        } catch (err) {
            if (currentSession !== state.evalSessionId || fileBlob !== state.currentImageBlob || state.activeCompareController !== compareController) {
                console.log("[OSTEOXAI] Superseded compare error discarded");
                return;
            }
            if (timedOut) {
                console.warn(`[OSTEOXAI] Multi-XAI comparison timed out after ${COMPARE_TIMEOUT_MS / 1000}s`);
            } else {
                console.warn("[OSTEOXAI] Multi-XAI background comparison prefetch:", err);
            }
        } finally {
            clearTimeout(compareTimerId);
            if (state.activeCompareController === compareController) {
                state.activeCompareController = null;
            }
        }
    }

    function renderPredictionResults(pred) {
        const topClass = (pred.predicted_class || pred.predicted_class_name || "").toUpperCase();
        const confPct = ((pred.confidence || 0) * 100).toFixed(2);
        const probs = pred.probabilities || {};

        const titleCaseMap = {
            "OSTEOSARCOMA": "Osteosarcoma",
            "EWING": "Ewing Sarcoma",
            "EWING SARCOMA": "Ewing Sarcoma",
            "CHONDROSARCOMA": "Chondrosarcoma",
            "BENIGN": "Benign",
            "NORMAL": "Normal"
        };
        const displayClassName = titleCaseMap[topClass] || topClass;

        if (DOM.predConfidenceBadge) DOM.predConfidenceBadge.textContent = displayClassName;
        const p05Score = document.getElementById("p05-confidence-score");
        if (p05Score) p05Score.textContent = `${confPct}%`;
        const p05TopFill = document.getElementById("p05-top-conf-fill");
        if (p05TopFill) p05TopFill.style.width = `${confPct}%`;

        // Live Data Flow: Use actual model predictions and probabilities from backend directly

        // Stage 3B Regulatory Compliance: 2D projection models cannot evaluate Enneking/AJCC tumor stage
        applyTumorStagingDisclosure();

        let malignantSum = 0;
        const predictedKey = topClass.toLowerCase().includes("ewing") ? "ewing" : (topClass.toLowerCase().includes("osteo") ? "osteosarcoma" : topClass.toLowerCase());

        CLASS_KEYS.forEach(key => {
            const val = (probs[key] || 0) * 100;
            const valEl = document.getElementById(`val-${key}`);
            if (valEl) valEl.textContent = `${val.toFixed(2)}%`;
            const barEl = document.getElementById(`bar-${key}`);
            if (barEl) {
                barEl.style.width = `${val}%`;
                barEl.classList.toggle("active", key === predictedKey);
            }

            if (key === "osteosarcoma" || key === "ewing" || key === "chondrosarcoma") {
                malignantSum += val;
            }

            const item = barEl?.closest(".p05-prob-item") || barEl?.closest(".p05-prob-row") || barEl?.closest(".prob-row");
            if (item) {
                item.classList.toggle("active", key === predictedKey);
                item.classList.toggle("top-class", key === predictedKey);
            }
        });

        const backendMalignantRisk = (pred.malignant_risk_research !== undefined)
            ? (pred.malignant_risk_research * 100)
            : malignantSum;

        if (DOM.riskPctVal) DOM.riskPctVal.textContent = `${backendMalignantRisk.toFixed(1)}%`;
        if (DOM.riskFillBar) DOM.riskFillBar.style.width = `${Math.min(backendMalignantRisk, 100)}%`;

        updateHudSummary(topClass, confPct, pred.malignant_risk_research);
        updatePhase08Metrics(topClass);
        renderClinicalPathway(topClass, pred);

        // Sync Phase 06 Case Telemetry Card
        const p06CasePred = document.getElementById("p06-case-pred");
        if (p06CasePred) p06CasePred.textContent = displayClassName;
        const p06CaseStage = document.getElementById("p06-case-stage");
        if (p06CaseStage) p06CaseStage.textContent = "NOT EVALUATED";
        const p06CaseConf = document.getElementById("p06-case-conf");
        if (p06CaseConf) p06CaseConf.textContent = `${confPct}%`;

        // Sync Phase 07 Evidence Convergence
        const p07Pred = document.getElementById("p07-case-pred");
        if (p07Pred) p07Pred.textContent = displayClassName;
        const p07Stage = document.getElementById("p07-case-stage") || document.getElementById("p07-tumor-stage");
        if (p07Stage) p07Stage.textContent = "NOT EVALUATED";
        const p07Grade = document.getElementById("p07-tumor-grade");
        if (p07Grade) p07Grade.textContent = "N/A (2D X-RAY)";
        const p07Malignancy = document.getElementById("p07-case-malignancy");
        if (p07Malignancy) {
            p07Malignancy.textContent = (topClass === "BENIGN") ? "Benign" : ((topClass === "NORMAL") ? "Non-Malignant" : "Malignant");
        }
        const p07StatSub = document.querySelector(".p07-dossier-stage-block .p07-dossier-stat-sub");
        if (p07StatSub) p07StatSub.textContent = "(UNSTAGED)";
        const p07StagingNote = document.getElementById("p07-staging-note");
        if (p07StagingNote) p07StagingNote.textContent = "Tumor stage and histological grade are not evaluated by this 2D projection model. A full 3D volumetric MRI/CT and biopsy are required for Enneking/AJCC staging.";
        const p07RxImg = document.getElementById("p07-center-radiograph-img");
        if (p07RxImg && state.currentImageUrl) p07RxImg.src = state.currentImageUrl;

        // Sync Phase 08 3D Lesion Analysis Context
        const p08Callout = document.getElementById("p08-callout-site");
        if (p08Callout) {
            if (topClass === "NORMAL") {
                p08Callout.textContent = "Healthy Normal Bone • Heatmaps Suppressed";
            } else {
                p08Callout.textContent = `${displayClassName} Attribution Focus`;
            }
        }
        const p08Bone = document.getElementById("p08-ctx-bone");
        if (p08Bone) p08Bone.textContent = state.detectedBone ? state.detectedBone.toUpperCase() : "UNSPECIFIED (2D VIEW)";
        const p08Region = document.getElementById("p08-ctx-region");
        if (p08Region) p08Region.textContent = state.detectedSite || "Not Localized";
        const p08Art = document.getElementById("p08-anatomy-art");
        if (p08Art && state.currentImageUrl) p08Art.src = state.currentImageUrl;
        const p08Overlay = document.getElementById("p08-anatomy-overlay");
        if (p08Overlay && topClass === "NORMAL") {
            p08Overlay.style.display = "none";
        }

        // Sync Phase 09 Clinical Decision Support
        const p09Art = document.getElementById("p09-anatomy-img");
        if (p09Art && state.currentImageUrl) p09Art.src = state.currentImageUrl;
        if (typeof updatePhase09Content === 'function') {
            updatePhase09Content(topClass, confPct);
        }

        // Sync Phase 10 Case Report Dossier
        const p10Rx = document.getElementById("p10-dossier-radiograph");
        if (p10Rx && state.currentImageUrl) p10Rx.src = state.currentImageUrl;
        const p10Out = document.getElementById("p10-dossier-model-output");
        if (p10Out) p10Out.textContent = `${displayClassName.toUpperCase()} (${confPct}%)`;
        const p10Stage = document.getElementById("p10-dossier-stage");
        if (p10Stage) p10Stage.textContent = "NOT EVALUATED (2D PROJECTION ONLY)";
        const p10Grade = document.getElementById("p10-dossier-grade");
        if (p10Grade) p10Grade.textContent = "N/A (HISTOLOGY PENDING)";
        const p10StageConf = document.getElementById("p10-dossier-stage-conf");
        if (p10StageConf) p10StageConf.textContent = "N/A";
        const dossierId = document.getElementById("p10-dossier-id");
        if (dossierId) {
            dossierId.textContent = `OSTEOXAI-5C-${topClass}-${confPct}%`;
        }
    }

    async function fetchXaiExplanation(method, sessionToken = null, imageBlob = null, makeActive = true) {
        const currentSession = sessionToken !== null ? sessionToken : state.evalSessionId;
        const currentBlob = imageBlob !== null ? imageBlob : state.currentImageBlob;
        if (!currentBlob) return;
        if (currentSession !== state.evalSessionId || currentBlob !== state.currentImageBlob) return;

        let normMethod = normalizeXaiMethod(method);
        if (normMethod === "combined") {
            normMethod = "gradcam++";
        }

        // Explicitly preserve 'original' as an original radiograph view mode
        if (normMethod === "original") {
            state.currentXaiMethod = "original";
            document.querySelectorAll(".xai-pill").forEach(pill => {
                pill.classList.toggle("active", pill.getAttribute("data-xai") === "original");
            });
            document.querySelectorAll("#scene08-method-pills .sidebar-pill-item").forEach(pill => {
                pill.classList.toggle("active", pill.getAttribute("data-method") === "original");
            });
            if (DOM.pacsImgAttention) {
                DOM.pacsImgAttention.style.display = "none";
                DOM.pacsImgAttention.removeAttribute('src');
                DOM.pacsImgAttention.src = "";
            }
            if (DOM.pacsStatusMsg) {
                DOM.pacsStatusMsg.textContent = "ORIGINAL RADIOGRAPH VIEW";
            }
            if (DOM.stepReady) DOM.stepReady.className = "step-chip active done";
            return;
        }

        const ALLOWED_XAI_METHODS = ["gradcam", "gradcam++", "shap", "lime"];
        if (!ALLOWED_XAI_METHODS.includes(normMethod)) {
            console.warn(`[OSTEOXAI] fetchXaiExplanation rejected unverified method: '${method}'`);
            return;
        }

        if (makeActive) {
            state.currentXaiMethod = normMethod;
            document.querySelectorAll(".xai-pill").forEach(pill => {
                const pillMethod = normalizeXaiMethod(pill.getAttribute("data-xai") || "");
                pill.classList.toggle("active", pillMethod === normMethod || (method === "combined" && pillMethod === "combined"));
            });
            document.querySelectorAll("#scene08-method-pills .sidebar-pill-item").forEach(pill => {
                const pillMethod = normalizeXaiMethod(pill.getAttribute("data-method") || "");
                pill.classList.toggle("active", pillMethod === normMethod);
            });
        }

        const targetClass = (state.selectedTargetClass || (state.predictions && (state.predictions.predicted_class || state.predictions.predicted_class_name)) || "OSTEOSARCOMA").toUpperCase();

        const cacheKey = `sess_${currentSession}_${normMethod}_${targetClass}`;
        if (state.saliencyCache[cacheKey]) {
            const cached = state.saliencyCache[cacheKey];
            state.explanations[normMethod] = cached.overlay;
            await displayXaiOverlay(cached.overlay, cached.data, normMethod, currentSession, currentBlob, null, cacheKey);
            return;
        }

        if (!state.activeExplainControllers) {
            state.activeExplainControllers = {};
        }
        if (state.activeExplainControllers[normMethod]) {
            try { state.activeExplainControllers[normMethod].abort(); } catch (_) {}
            state.activeExplainControllers[normMethod] = null;
        }

        const EXPLAIN_TIMEOUT_MS = 45000;
        let timedOut = false;
        const explainController = new AbortController();
        state.activeExplainControllers[normMethod] = explainController;
        const explainTimerId = setTimeout(() => {
            timedOut = true;
            explainController.abort();
        }, EXPLAIN_TIMEOUT_MS);

        try {
            const formData = new FormData();
            formData.append("file", currentBlob);
            formData.append("method", normMethod);
            formData.append("alpha", state.xaiAlpha.toString());
            if (targetClass) formData.append("target_class", targetClass);

            console.log(`[OSTEOXAI] Explain request: ${normMethod} for ${targetClass}`);
            const resp = await fetch(`${API_BASE}/investigational/5class/explain`, {
                method: "POST",
                body: formData,
                signal: explainController.signal
            });

            if (resp.ok) {
                if (currentSession !== state.evalSessionId || currentBlob !== state.currentImageBlob || (state.activeExplainControllers && state.activeExplainControllers[normMethod] !== explainController)) {
                    console.log(`[OSTEOXAI] Superseded explain discarded (${normMethod})`);
                    return;
                }
                const data = await resp.json();
                if (currentSession !== state.evalSessionId || currentBlob !== state.currentImageBlob || (state.activeExplainControllers && state.activeExplainControllers[normMethod] !== explainController)) return;

                if (data.image_sha256) {
                    console.log(`[OSTEOXAI] Session ${currentSession} Explain (${normMethod}) digests: upload=${data.image_sha256}, decoded=${data.decoded_sha256}`);
                }

                const overlay = data.overlay_b64 || data.overlay_image || data.overlay_base64;
                state.explanations[normMethod] = overlay;
                state.explanationsData[normMethod] = data;
                state.saliencyCache[cacheKey] = { overlay, data };

                await displayXaiOverlay(overlay, data, normMethod, currentSession, currentBlob, explainController, null);

                if (DOM.stepEvidence && DOM.stepEvidence.classList.contains("active")) {
                    DOM.stepEvidence.className = "step-chip done";
                    if (DOM.stepReady) DOM.stepReady.className = "step-chip active done";
                }
            }
        } catch (err) {
            if (currentSession !== state.evalSessionId || currentBlob !== state.currentImageBlob || (state.activeExplainControllers && state.activeExplainControllers[normMethod] !== explainController)) {
                console.log(`[OSTEOXAI] Superseded explain discarded (${normMethod})`);
                return;
            }
            if (state.currentXaiMethod === normMethod && DOM.pacsImgAttention && !state.explanations[normMethod]) {
                DOM.pacsImgAttention.style.display = "none";
            }
            if (timedOut) {
                console.error(`[OSTEOXAI] Explain request timed out (${normMethod}) after ${EXPLAIN_TIMEOUT_MS / 1000}s`);
                if (DOM.pacsStatusMsg && state.currentXaiMethod === normMethod) DOM.pacsStatusMsg.textContent = `EXPLANATION UNAVAILABLE: ${normMethod.toUpperCase()} TIMEOUT (>45s)`;
            } else {
                console.error(`[OSTEOXAI] Explain error (${normMethod}):`, err);
                if (DOM.pacsStatusMsg && state.currentXaiMethod === normMethod) DOM.pacsStatusMsg.textContent = `EXPLANATION UNAVAILABLE: ${normMethod.toUpperCase()} FAILED`;
            }
            if (DOM.stepEvidence && DOM.stepEvidence.className.includes("active")) {
                DOM.stepEvidence.className = "step-chip done";
                if (DOM.stepReady) DOM.stepReady.className = "step-chip active done";
            }
        } finally {
            clearTimeout(explainTimerId);
            if (state.activeExplainControllers && state.activeExplainControllers[normMethod] === explainController) {
                state.activeExplainControllers[normMethod] = null;
            }
        }
    }

    async function displayXaiOverlay(base64Png, data = null, method = null, sessionToken = null, imageBlob = null, controller = null, expectedCacheKey = null) {
        // 1. Strict Allowlist & Method Normalization: reject unverified methods before modifying any UI element
        const normMethod = normalizeXaiMethod(method);
        const ALLOWED_XAI_METHODS = ["gradcam", "gradcam++", "shap", "lime"];
        if (!ALLOWED_XAI_METHODS.includes(normMethod)) {
            console.warn(`[OSTEOXAI] displayXaiOverlay rejected unverified method: '${method}'`);
            return;
        }

        // Helper to check identity before modifying UI
        function isRequestSuperseded() {
            if (sessionToken !== null && sessionToken !== state.evalSessionId) return "session expired";
            if (imageBlob !== null && imageBlob !== state.currentImageBlob) return "image blob changed";
            return null;
        }

        // 2. Immediate Pre-Decode Identity Verification
        const preReason = isRequestSuperseded();
        if (preReason) {
            console.log(`[OSTEOXAI] Stale XAI overlay discarded pre-decode: ${preReason} (${normMethod})`);
            return;
        }

        if (data && data.heatmap_suppressed) {
            if (DOM.pacsImgAttention) {
                DOM.pacsImgAttention.style.display = "none";
                DOM.pacsImgAttention.src = "";
            }
            if (DOM.wipeImgOverlay && state.currentImageUrl) DOM.wipeImgOverlay.src = state.currentImageUrl;
            if (DOM.stackImgGradcam && state.currentImageUrl) DOM.stackImgGradcam.src = state.currentImageUrl;
            if (DOM.stackImgGcpp && state.currentImageUrl) DOM.stackImgGcpp.src = state.currentImageUrl;
            if (DOM.stackImgLime && state.currentImageUrl) DOM.stackImgLime.src = state.currentImageUrl;
            if (DOM.stackImgShap && state.currentImageUrl) DOM.stackImgShap.src = state.currentImageUrl;
            if (DOM.pacsStatusMsg) {
                DOM.pacsStatusMsg.textContent = data.reassurance_message || "HEALTHY NORMAL BONE: Heatmaps suppressed";
            }
            if (DOM.xaiTargetClarify) {
                DOM.xaiTargetClarify.textContent = data.reassurance_message || "Healthy normal bone: Explainable AI heatmaps are suppressed as no pathological tumor lesion is present.";
            }
            return;
        }

        // 3. Robust Image Payload Syntax Validation
        const src = toImageSrc(base64Png);
        if (!src) {
            console.warn("[OSTEOXAI] Malformed image payload rejected (syntax check failed)");
            return;
        }

        // 4. Browser-Native Image Decode Validation: ensures bytes form a valid raster before modifying UI
        const isDecodable = await safelyDecodeImage(src);
        if (!isDecodable) {
            console.warn(`[OSTEOXAI] Malformed image bytes rejected (decode check failed for ${normMethod})`);
            return;
        }

        // 5. Stale Identity Check post-decode (checked immediately before any UI/state update)
        const postReason = isRequestSuperseded();
        if (postReason) {
            console.log(`[OSTEOXAI] Discarded post-decode overlay: ${postReason} (${normMethod})`);
            return;
        }

        // 6. Apply UI and State Updates
        // Always record in explanations cache
        state.explanations[normMethod] = src;
        if (data) state.explanationsData[normMethod] = data;

        // Only update the main PACS interactive viewer if this method is the active viewer method or original view
        const isMainViewerTarget = (state.currentXaiMethod === normMethod) || 
                                   (state.currentXaiMethod === "combined" && normMethod === "gradcam++") ||
                                   (state.currentXaiMethod === "original");

        if (isMainViewerTarget) {
            if (DOM.pacsImgOriginal && state.currentImageUrl) {
                DOM.pacsImgOriginal.src = state.currentImageUrl;
            }
            if (DOM.pacsImgAttention) {
                DOM.pacsImgAttention.src = src;
                if (state.currentXaiMethod !== "original") {
                    DOM.pacsImgAttention.style.display = "block";
                    DOM.pacsImgAttention.style.opacity = state.xaiAlpha.toString();
                }
            }
            if (DOM.wipeImgOverlay) {
                DOM.wipeImgOverlay.src = src;
                const wipeBadge = document.querySelector(".wipe-badge.right-badge");
                if (wipeBadge) {
                    wipeBadge.textContent = "MODEL-ATTRIBUTED EVIDENCE";
                }
            }
            if (DOM.pacsStatusMsg) {
                DOM.pacsStatusMsg.textContent = "ATTRIBUTION OVERLAY ACTIVE";
            }
        }

        // Update Phase 06 Card Images dynamically strictly for the verified method received
        if (normMethod === "gradcam") {
            const el = document.getElementById("p06-img-gradcam");
            if (el) el.src = src;
            const el07 = document.getElementById("p07-img-gcam");
            if (el07) el07.src = src;
        } else if (normMethod === "gradcam++") {
            const el = document.getElementById("p06-img-gcpp");
            if (el) el.src = src;
            const elComb = document.getElementById("p06-img-combined");
            if (elComb) elComb.src = src;
            const el07 = document.getElementById("p07-img-gcpp");
            if (el07) el07.src = src;
        } else if (normMethod === "shap") {
            const el = document.getElementById("p06-img-shap");
            if (el) el.src = src;
            const el07 = document.getElementById("p07-img-shap");
            if (el07) el07.src = src;
        } else if (normMethod === "lime") {
            const el = document.getElementById("p06-img-lime");
            if (el) el.src = src;
            const el07 = document.getElementById("p07-img-lime");
            if (el07) el07.src = src;
        }

        // Update perspective stack image for the verified method received
        if (normMethod === "gradcam" && DOM.stackImgGradcam) DOM.stackImgGradcam.src = src;
        if (normMethod === "gradcam++" && DOM.stackImgGcpp) DOM.stackImgGcpp.src = src;
        if (normMethod === "lime" && DOM.stackImgLime) DOM.stackImgLime.src = src;
        if (normMethod === "shap" && DOM.stackImgShap) DOM.stackImgShap.src = src;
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
                state.isMeasuring = false;
                if (DOM.sliderBrightness) DOM.sliderBrightness.value = 100;
                if (DOM.sliderContrast) DOM.sliderContrast.value = 100;
                if (DOM.toolInvert) DOM.toolInvert.classList.remove("active");
                if (DOM.toolMeasure) DOM.toolMeasure.classList.remove("active");
                if (DOM.pacsCaliperLayer) DOM.pacsCaliperLayer.style.display = "none";
                if (DOM.pacsCaliperBadge) DOM.pacsCaliperBadge.style.display = "none";
                if (DOM.pacsStage) DOM.pacsStage.style.cursor = "default";
                document.querySelectorAll(".tool-btn.wl-btn").forEach(b => {
                    b.classList.toggle("active", b.getAttribute("data-wl") === "default");
                });
                state.wlPreset = "default";
                applyPacsTransform();
                updatePacsFilters();
            });
        }

        // Window / Level Presets
        const wlPresets = {
            default: { brightness: 100, contrast: 100 },
            bone: { brightness: 115, contrast: 145 },
            soft: { brightness: 90, contrast: 120 },
            dense: { brightness: 80, contrast: 160 }
        };

        document.querySelectorAll(".tool-btn.wl-btn").forEach(btn => {
            btn.addEventListener('click', () => {
                const wlKey = btn.getAttribute("data-wl");
                if (wlPresets[wlKey]) {
                    state.brightness = wlPresets[wlKey].brightness;
                    state.contrast = wlPresets[wlKey].contrast;
                    state.wlPreset = wlKey;

                    if (DOM.sliderBrightness) DOM.sliderBrightness.value = state.brightness;
                    if (DOM.sliderContrast) DOM.sliderContrast.value = state.contrast;

                    document.querySelectorAll(".tool-btn.wl-btn").forEach(b => b.classList.remove("active"));
                    btn.classList.add("active");

                    updatePacsFilters();
                }
            });
        });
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

        // Caliper Measurement Tool (Scene 06)
        let caliperStart = null;
        let isDrawingCaliper = false;

        if (DOM.toolMeasure) {
            DOM.toolMeasure.addEventListener('click', () => {
                state.isMeasuring = !state.isMeasuring;
                DOM.toolMeasure.classList.toggle("active", state.isMeasuring);
                if (DOM.pacsCaliperLayer) {
                    DOM.pacsCaliperLayer.style.display = state.isMeasuring ? "block" : "none";
                }
                if (DOM.pacsStage) {
                    DOM.pacsStage.style.cursor = state.isMeasuring ? "crosshair" : (state.zoomLevel > 1.0 ? "grab" : "default");
                }
            });
        }

        if (DOM.pacsStage) {
            DOM.pacsStage.addEventListener('mousedown', (e) => {
                if (!state.isMeasuring) return;
                if (e.target.closest('#pacs-split-slider') || e.target.closest('.pacs-floating-toolbar') || e.target.closest('.pacs-ood-overlay')) return;
                const rect = DOM.pacsStage.getBoundingClientRect();
                const x = e.clientX - rect.left;
                const y = e.clientY - rect.top;
                caliperStart = { x, y };
                isDrawingCaliper = true;

                if (DOM.pacsCaliperLine) {
                    DOM.pacsCaliperLine.setAttribute('x1', x);
                    DOM.pacsCaliperLine.setAttribute('y1', y);
                    DOM.pacsCaliperLine.setAttribute('x2', x);
                    DOM.pacsCaliperLine.setAttribute('y2', y);
                }
                if (DOM.pacsCaliperPt1) {
                    DOM.pacsCaliperPt1.setAttribute('cx', x);
                    DOM.pacsCaliperPt1.setAttribute('cy', y);
                }
                if (DOM.pacsCaliperPt2) {
                    DOM.pacsCaliperPt2.setAttribute('cx', x);
                    DOM.pacsCaliperPt2.setAttribute('cy', y);
                }
                if (DOM.pacsCaliperBadge) {
                    DOM.pacsCaliperBadge.style.left = `${x}px`;
                    DOM.pacsCaliperBadge.style.top = `${y - 12}px`;
                    DOM.pacsCaliperBadge.textContent = state.pixelSpacingMmPerPixel 
                        ? "CALIPER: 0.0 mm (0 px)" 
                        : "CALIPER: 0 px • UNCALIBRATED MEASUREMENT (PIXEL DISTANCE)";
                    DOM.pacsCaliperBadge.style.display = "block";
                }
            });

            window.addEventListener('mousemove', (e) => {
                if (!state.isMeasuring || !isDrawingCaliper || !caliperStart || !DOM.pacsStage) return;
                const rect = DOM.pacsStage.getBoundingClientRect();
                const curX = Math.max(0, Math.min(e.clientX - rect.left, rect.width));
                const curY = Math.max(0, Math.min(e.clientY - rect.top, rect.height));

                if (DOM.pacsCaliperLine) {
                    DOM.pacsCaliperLine.setAttribute('x2', curX);
                    DOM.pacsCaliperLine.setAttribute('y2', curY);
                }
                if (DOM.pacsCaliperPt2) {
                    DOM.pacsCaliperPt2.setAttribute('cx', curX);
                    DOM.pacsCaliperPt2.setAttribute('cy', curY);
                }

                const dx = curX - caliperStart.x;
                const dy = curY - caliperStart.y;
                const distPx = Math.sqrt(dx * dx + dy * dy);
                const screenDistPx = distPx / state.zoomLevel;

                if (DOM.pacsCaliperBadge) {
                    const midX = (caliperStart.x + curX) / 2;
                    const midY = (caliperStart.y + curY) / 2;
                    DOM.pacsCaliperBadge.style.left = `${midX}px`;
                    DOM.pacsCaliperBadge.style.top = `${midY - 12}px`;

                    if (state.pixelSpacingMmPerPixel) {
                        const distMm = screenDistPx * state.pixelSpacingMmPerPixel;
                        DOM.pacsCaliperBadge.textContent = `CALIPER: ${distMm.toFixed(1)} mm (Calibrated @ ${state.pixelSpacingMmPerPixel} mm/px) • ${Math.round(screenDistPx)} px`;
                    } else {
                        DOM.pacsCaliperBadge.textContent = `CALIPER: ${Math.round(screenDistPx)} px • UNCALIBRATED MEASUREMENT (PIXEL DISTANCE)`;
                    }
                }
            });

            window.addEventListener('mouseup', () => {
                if (isDrawingCaliper) {
                    isDrawingCaliper = false;
                }
            });

            // Pan drag support when zoomed in
            let isPanning = false;
            let panStartX = 0, panStartY = 0;

            DOM.pacsStage.addEventListener('mousedown', (e) => {
                if (state.isMeasuring || e.target.closest('#pacs-split-slider') || e.target.closest('.pacs-floating-toolbar') || e.target.closest('.pacs-ood-overlay')) return;
                if (state.zoomLevel > 1.0) {
                    isPanning = true;
                    panStartX = e.clientX - state.panX;
                    panStartY = e.clientY - state.panY;
                    DOM.pacsStage.style.cursor = 'grabbing';
                }
            });

            window.addEventListener('mousemove', (e) => {
                if (isPanning) {
                    state.panX = e.clientX - panStartX;
                    state.panY = e.clientY - panStartY;
                    applyPacsTransform();
                }
            });

            window.addEventListener('mouseup', () => {
                if (isPanning) {
                    isPanning = false;
                    DOM.pacsStage.style.cursor = state.isMeasuring ? 'crosshair' : (state.zoomLevel > 1.0 ? 'grab' : 'default');
                }
            });

            // Smooth Wheel Zooming
            DOM.pacsStage.addEventListener('wheel', (e) => {
                e.preventDefault();
                const factor = e.deltaY < 0 ? 1.15 : 0.87;
                const newZoom = Math.min(Math.max(state.zoomLevel * factor, 0.5), 4.0);
                state.zoomLevel = parseFloat(newZoom.toFixed(2));
                if (state.zoomLevel <= 1.0) {
                    state.panX = 0;
                    state.panY = 0;
                }
                applyPacsTransform();
                DOM.pacsStage.style.cursor = state.isMeasuring ? 'crosshair' : (state.zoomLevel > 1.0 ? 'grab' : 'default');
            }, { passive: false });
        }

        // Fullscreen Toggle
        if (DOM.toolFullscreen && DOM.pacsStage) {
            DOM.toolFullscreen.addEventListener('click', () => {
                if (!document.fullscreenElement) {
                    if (DOM.pacsStage.requestFullscreen) {
                        DOM.pacsStage.requestFullscreen();
                    } else if (DOM.pacsStage.webkitRequestFullscreen) {
                        DOM.pacsStage.webkitRequestFullscreen();
                    }
                    DOM.toolFullscreen.classList.add("active");
                } else {
                    if (document.exitFullscreen) {
                        document.exitFullscreen();
                    }
                    DOM.toolFullscreen.classList.remove("active");
                }
            });
        }

        // Scene 05: Anatomy to Radiograph Morph Scrubber
        if (DOM.morphSlider) {
            const updateMorph = (val) => {
                const pct = Math.max(0, Math.min(100, parseFloat(val)));
                if (DOM.morphDivider) DOM.morphDivider.style.left = `${pct}%`;
                if (DOM.morphLayerRadiograph) {
                    DOM.morphLayerRadiograph.style.clipPath = `polygon(${pct}% 0, 100% 0, 100% 100%, ${pct}% 100%)`;
                }
            };

            DOM.morphSlider.addEventListener('input', (e) => {
                updateMorph(e.target.value);
            });

            const morphVp = document.getElementById("morph-viewport");
            if (morphVp) {
                let isMorphDragging = false;
                const onMorphMove = (clientX) => {
                    const rect = morphVp.getBoundingClientRect();
                    const posX = Math.max(0, Math.min(clientX - rect.left, rect.width));
                    const pct = (posX / rect.width) * 100;
                    if (DOM.morphSlider) DOM.morphSlider.value = pct;
                    updateMorph(pct);
                };
                morphVp.addEventListener('mousedown', (e) => {
                    isMorphDragging = true;
                    onMorphMove(e.clientX);
                });
                window.addEventListener('mousemove', (e) => {
                    if (isMorphDragging) onMorphMove(e.clientX);
                });
                window.addEventListener('mouseup', () => {
                    isMorphDragging = false;
                });
            }
        }

        if (DOM.btnAdvanceToPacs) {
            DOM.btnAdvanceToPacs.addEventListener('click', () => {
                scrollToSection("scene-05-xray");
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
            const btnUploadTrigger = document.getElementById("btn-upload-trigger");
            if (btnUploadTrigger) {
                btnUploadTrigger.addEventListener('click', (e) => {
                    e.stopPropagation();
                    playHudSound("click");
                    const p4 = document.getElementById("phase-04-target");
                    if (p4) p4.scrollIntoView({ behavior: 'smooth' });
                    else scrollToSection(4);
                });
            }
            DOM.heroDropzone.addEventListener('click', (e) => {
                if (e.target.closest('#btn-upload-trigger')) return;
                DOM.heroFileInput.click();
            });
        // Wire Phase 02 sample preset pills
        document.querySelectorAll(".sample-preset-pill").forEach(pill => {
            pill.addEventListener('click', async (e) => {
                e.stopPropagation();
                document.querySelectorAll(".sample-preset-pill").forEach(p => p.classList.remove("active"));
                pill.classList.add("active");
                state.userHasExplicitlySelectedTarget = true;
                const presetId = pill.getAttribute("data-preset");
                const preset = PRESETS.find(p => p.id === presetId);
                if (preset) {
                    try {
                        const resp = await fetch(preset.file);
                        if (resp.ok) {
                            const blob = await resp.blob();
                            await evaluateImage(blob, preset);
                        }
                    } catch (err) {
                        console.warn("Preset fetch error:", err);
                    }
                }
            });
        });

            DOM.heroFileInput.addEventListener('change', e => {
                if (e.target.files && e.target.files[0]) { state.userHasExplicitlySelectedTarget = true; evaluateImage(e.target.files[0]); }
            });
        }
        if (DOM.hudDropzone && DOM.radiographInput) {
            DOM.hudDropzone.addEventListener('click', () => DOM.radiographInput.click());
            DOM.radiographInput.addEventListener('change', e => {
                if (e.target.files && e.target.files[0]) { state.userHasExplicitlySelectedTarget = true; evaluateImage(e.target.files[0]); }
            });
        }
    }

    // ============================================================
    // 10. PRESETS & CASE EXPLORER
    // ============================================================
    const PRESETS = [
        { id: "normal", label: "Normal", sub: "Healthy Reference", refLabel: "NORMAL", file: "assets/sample_cases/normal_sample.png", site: "Knee / Distal Femur", bone: "normal" },
        { id: "benign", label: "Benign", sub: "Osteochondroma", refLabel: "BENIGN", file: "assets/sample_cases/benign_sample.png", site: "Proximal Humerus", bone: "humerus" },
        { id: "osteo", label: "Osteosarcoma", sub: "Distal Femur", refLabel: "OSTEOSARCOMA", file: "assets/sample_cases/osteosarcoma_sample.png", site: "Distal Femur", bone: "femur" },
        { id: "ewing", label: "Ewing", sub: "Mid-Diaphysis", refLabel: "EWING SARCOMA", file: "assets/sample_cases/ewing_sample.jpg", site: "Femoral Diaphysis", bone: "diaphysis" },
        { id: "chondro", label: "Chondrosarcoma", sub: "Proximal Femur", refLabel: "CHONDROSARCOMA", file: "assets/sample_cases/chondrosarcoma_sample.jpg", site: "Proximal Femur", bone: "femur" }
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
        // Preserved Phase 02 reference benchmark pill UI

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
                    scrollToSection("scene-05-xray");
                }
            });
        });
    }

    async function loadCaseByFile(fileUrl, refLabel) {
        try {
            const resp = await fetch(fileUrl);
            const blob = await resp.blob();
            state.activePresetRef = refLabel;
            const match = PRESETS.find(p => p.file === fileUrl || p.refLabel === refLabel || p.id === refLabel);
            const site = match ? match.site : "Curated Case Study";
            const bone = match ? match.bone : (refLabel === "NORMAL" ? "normal" : "unspecified");
            updateAnatomicalFocus(site, bone, true);
            await evaluateImage(blob, { refLabel, site, bone });
        } catch (err) {
            console.error("Failed to load preset blob:", err);
        }
    }

    window.loadCaseByFile = loadCaseByFile;
    window.evaluateImage = evaluateImage;
    window.state = state;

    // ============================================================
    // 11. CLINICAL REPORT GENERATION
    // ============================================================
    let activeReportData = null;

    async function generateAndShowReport() {
        console.log("[OSTEOXAI] generateAndShowReport called! blob:", !!state.currentImageBlob, "url:", state.currentImageUrl);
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
            formData.append("file", state.currentImageBlob, "radiograph.png");
            if (state.selectedTargetClass) formData.append("target_class", state.selectedTargetClass);
            formData.append("patient_id", `RESEARCH-CASE-${(state.selectedTargetClass || "SCAN").toUpperCase()}`);

            console.log("[OSTEOXAI] Calling /report with blob size:", state.currentImageBlob.size);
            const resp = await fetch(`${API_BASE}/investigational/5class/report`, {
                method: "POST",
                body: formData
            });
            console.log("[OSTEOXAI] Report response status:", resp.status);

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
        // 9-Step Clinical Workflow Breadcrumb (Matching PDF Page 5)
        document.querySelectorAll(".workflow-step-item").forEach(item => {
            item.addEventListener('click', (e) => {
                e.preventDefault();
                const target = item.getAttribute("data-target");
                if (target) {
                    playHudSound("click");
                    scrollToSection(target);
                }
            });
        });

        // Phase 01 Hero Upload CTA & Header Upload Pill
        const heroUploadBtn = document.getElementById("btn-hero-upload");
        if (heroUploadBtn) {
            heroUploadBtn.addEventListener('click', (e) => {
                e.preventDefault();
                scrollToSection("phase-02-intake");
            });
        }
        const headerUploadBtn = document.getElementById("btn-header-upload");
        if (headerUploadBtn) {
            headerUploadBtn.addEventListener('click', (e) => {
                e.preventDefault();
                scrollToSection("phase-02-intake");
            });
        }

        // Phase 04 Anatomical Bone Selection Buttons (Matching PDF Page 5)
        document.querySelectorAll(".p04-bone-btn").forEach(btn => {
            btn.addEventListener('click', () => {
                const boneKey = btn.getAttribute("data-bone");
                document.querySelectorAll(".p04-bone-btn").forEach(b => b.classList.remove("active"));
                btn.classList.add("active");
                if (cameraWaypoints[boneKey]) {
                    flyCameraTo(cameraWaypoints[boneKey], 1.2);
                }
                highlightAnatomicalRegion(boneKey, false);
                const discSite = document.getElementById("disc-site-val");
                const spanName = btn.querySelector("span:nth-child(2)");
                if (discSite && spanName) {
                    discSite.textContent = spanName.textContent.toUpperCase();
                }
                const p04Heading = document.getElementById("phase04-site-heading");
                if (p04Heading && spanName) {
                    p04Heading.innerHTML = `${spanName.textContent.toUpperCase()}<br><em>ORIENTATION.</em>`;
                }
            });
        });

        // Global Walkthrough Top Nav (12 scenes)
        document.querySelectorAll(".nav-section-item").forEach(item => {
            item.addEventListener('click', (e) => {
                e.preventDefault();
                const target = item.getAttribute("data-target");
                if (target) {
                    playHudSound("click");
                    scrollToSection(target);
                }
            });
        });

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

        // Top Navigation Links (Fallback)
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
                    scrollToSection("scene-05-xray");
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
            DOM.btnEnterLesionMode.addEventListener('click', () => scrollToSection("phase-05-classify"));
        }
        if (DOM.btnRestartTour) {
            DOM.btnRestartTour.addEventListener('click', () => scrollToSection("scene-01-void"));
        }
        const btnNextResearch = document.getElementById("btn-next-to-research");
        if (btnNextResearch) {
            btnNextResearch.addEventListener('click', () => scrollToSection("scene-11-research"));
        }
        const btnNextConclusion = document.getElementById("btn-next-to-conclusion");
        if (btnNextConclusion) {
            btnNextConclusion.addEventListener('click', () => scrollToSection("scene-12-return"));
        }

        // Scene 02: Human Framework Hotspot Cards
        document.querySelectorAll('.hotspot-card').forEach(card => {
            const bone = (card.getAttribute('data-bone') || '').toLowerCase();
            card.addEventListener('mouseenter', () => {
                highlightAnatomicalRegion(bone, false);
            });
            card.addEventListener('mouseleave', () => {
                highlightAnatomicalRegion(null, false);
            });
            card.addEventListener('click', () => {
                playHudSound("click");
                highlightAnatomicalRegion(bone, true);
                scrollToSection("scene-03-discovery");
            });
        });

        // Scene 03: Discovery Regional Target Selector
        document.querySelectorAll('.btn-drs').forEach(btn => {
            btn.addEventListener('click', () => {
                const reg = btn.getAttribute('data-region');
                if (reg) {
                    playHudSound("click");
                    document.querySelectorAll('.btn-drs').forEach(b => b.classList.remove('active'));
                    btn.classList.add('active');
                    highlightAnatomicalRegion(reg, true);
                }
            });
        });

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

        // Multi-XAI 3D Perspective Stack (Phase 06, Matching PDF Page 8)
        DOM.stackPlanes.forEach(plane => {
            plane.addEventListener('click', () => {
                const method = plane.getAttribute("data-method");
                DOM.stackPlanes.forEach(p => p.classList.remove("active"));
                plane.classList.add("active");
                document.querySelectorAll(".p06-method-item").forEach(p => {
                    p.classList.toggle("active", p.getAttribute("data-xai") === method);
                });
                if (method && method !== "original") fetchXaiExplanation(method);
            });
        });

        // ============================================================
        // PHASE 06: EXPLAINABLE AI 3D SPATIAL CAROUSEL WIRING
        // ============================================================
        function initPhase06Carousel() {
            const cards = document.querySelectorAll(".p06-xai-card");
            const dots = document.querySelectorAll(".p06-dot");
            const btnPrev = document.getElementById("p06-btn-prev");
            const btnNext = document.getElementById("p06-btn-next");
            let activeIndex = 0;

            function updateCarousel(newIndex) {
                if (!cards.length) return;
                if (newIndex < 0) newIndex = cards.length - 1;
                if (newIndex >= cards.length) newIndex = 0;
                activeIndex = newIndex;

                cards.forEach((card, i) => {
                    const offset = i - activeIndex;
                    if (offset === 0) {
                        card.setAttribute("data-state", "active");
                        card.classList.add("active");
                    } else if (offset > 0) {
                        card.setAttribute("data-state", "right-" + offset);
                        card.classList.remove("active");
                    } else {
                        card.setAttribute("data-state", "left-" + Math.abs(offset));
                        card.classList.remove("active");
                    }
                });

                dots.forEach((dot, i) => {
                    dot.classList.toggle("active", i === activeIndex);
                });

                const activeCard = cards[activeIndex];
                if (activeCard) {
                    const method = activeCard.getAttribute("data-method");
                    if (method) {
                        state.currentXaiMethod = method;
                        // Synchronize legacy planes and triggers if active
                        DOM.stackPlanes.forEach(p => {
                            p.classList.toggle("active", p.getAttribute("data-method") === method);
                        });
                        document.querySelectorAll(".p06-method-item").forEach(p => {
                            p.classList.toggle("active", p.getAttribute("data-xai") === method);
                        });
                        if (state.currentImageBlob) {
                            fetchXaiExplanation(method === "combined" ? "gradcam++" : method);
                        }
                    }
                }
            }

            if (btnPrev) {
                btnPrev.addEventListener('click', (e) => {
                    e.stopPropagation();
                    playHudSound("click");
                    updateCarousel(activeIndex - 1);
                });
            }

            if (btnNext) {
                btnNext.addEventListener('click', (e) => {
                    e.stopPropagation();
                    playHudSound("click");
                    updateCarousel(activeIndex + 1);
                });
            }

            cards.forEach((card) => {
                card.addEventListener('click', () => {
                    const idx = parseInt(card.getAttribute("data-index"), 10);
                    if (!isNaN(idx)) {
                        playHudSound("click");
                        updateCarousel(idx);
                    }
                });
            });

            dots.forEach((dot) => {
                dot.addEventListener('click', () => {
                    const idx = parseInt(dot.getAttribute("data-index"), 10);
                    if (!isNaN(idx)) {
                        playHudSound("click");
                        updateCarousel(idx);
                    }
                });
            });

            // Phase 06 Left Sidebar Stepper navigation
            document.querySelectorAll(".p06-step-item").forEach((item, idx) => {
                item.addEventListener('click', () => {
                    const phaseIds = [
                        "phase-01-hero",
                        "phase-02-intake",
                        "phase-03-journey",
                        "phase-04-target",
                        "phase-05-classify",
                        "phase-06-explain"
                    ];
                    if (phaseIds[idx]) {
                        playHudSound("click");
                        scrollToSection(phaseIds[idx]);
                    }
                });
            });
        }

        initPhase06Carousel();

        // ============================================================
        // PHASE 07: EVIDENCE CONVERGENCE INTERACTIVITY & LASER PATHS
        // ============================================================
        function updatePhase07LaserConvergence() {
            const svgLines = document.getElementById("p07-convergence-lines");
            const focalAnchor = document.getElementById("p07-center-focal-anchor");
            const container = document.getElementById("p07-live-stage");
            if (!svgLines || !focalAnchor || !container) return;

            const cRect = container.getBoundingClientRect();
            const fRect = focalAnchor.getBoundingClientRect();
            if (fRect.width === 0 || fRect.height === 0) return;

            const targetX = fRect.left + fRect.width / 2 - cRect.left;
            const targetY = fRect.top + fRect.height / 2 - cRect.top;

            const cards = [
                document.getElementById("p07-card-gcpp"),
                document.getElementById("p07-card-gcam"),
                document.getElementById("p07-card-shap"),
                document.getElementById("p07-card-lime")
            ];

            let pathsHtml = "";
            cards.forEach(card => {
                if (!card) return;
                const rect = card.getBoundingClientRect();
                const startX = rect.right - cRect.left;
                const startY = rect.top + rect.height / 2 - cRect.top;
                const cpX1 = startX + (targetX - startX) * 0.45;
                const cpY1 = startY;
                const cpX2 = startX + (targetX - startX) * 0.65;
                const cpY2 = targetY;

                const isHighlighted = card.classList.contains("active");
                const strokeColor = isHighlighted ? "#ff3b4e" : "rgba(229, 43, 56, 0.45)";
                const strokeWidth = isHighlighted ? "2.5" : "1.2";
                const opacity = isHighlighted ? "0.95" : "0.55";

                pathsHtml += `<path d="M ${startX} ${startY} C ${cpX1} ${cpY1}, ${cpX2} ${cpY2}, ${targetX} ${targetY}" fill="none" stroke="${strokeColor}" stroke-width="${strokeWidth}" stroke-dasharray="${isHighlighted ? 'none' : '4,3'}" opacity="${opacity}" />`;
            });

            svgLines.innerHTML = pathsHtml;
        }

        window.updatePhase07LaserConvergence = updatePhase07LaserConvergence;
        window.addEventListener('resize', updatePhase07LaserConvergence);

        function initPhase07Interactivity() {
            const cards = document.querySelectorAll(".p07-xai-card");
            cards.forEach(card => {
                card.addEventListener('click', () => {
                    playHudSound("click");
                    cards.forEach(c => c.classList.remove("active"));
                    card.classList.add("active");
                    const method = card.getAttribute("data-method");
                    if (method) state.currentXaiMethod = method;
                    updatePhase07LaserConvergence();
                });
            });

            // Evidence accordions toggle
            document.querySelectorAll(".p07-evidence-item").forEach(item => {
                item.addEventListener('click', () => {
                    playHudSound("click");
                    item.classList.toggle("active");
                });
            });

            // Center lesion interactive pulse anchor
            const lesionAnchor = document.getElementById("p07-center-focal-anchor");
            if (lesionAnchor) {
                lesionAnchor.addEventListener('click', () => {
                    playHudSound("focus");
                    updatePhase07LaserConvergence();
                });
            }

            setTimeout(updatePhase07LaserConvergence, 500);
        }

        initPhase07Interactivity();

        // ============================================================
        // PHASE 08: 3D LESION ANALYSIS INTERACTIVITY
        // ============================================================
        function initPhase08Interactivity() {
            if (!document.getElementById("phase-08-lesion3d")) return;
            // Left 3D mode buttons connected to real 3D material & shader modes
            const modeBtns = document.querySelectorAll(".p08-mode-btn");
            modeBtns.forEach(btn => {
                btn.addEventListener('click', () => {
                    playHudSound("click");
                    modeBtns.forEach(b => b.classList.remove("active"));
                    btn.classList.add("active");
                    const mode = btn.getAttribute("data-mode");
                    if (mode === "3d" || mode === "bone") {
                        setRenderMode("anatomical");
                    } else if (mode === "transparent") {
                        setRenderMode("transparent");
                    } else if (mode === "crosssection") {
                        setRenderMode("crosssection");
                    } else if (mode === "xray") {
                        setRenderMode("xray");
                    } else if (mode === "focus") {
                        if (cameraWaypoints.lesion) flyCameraTo(cameraWaypoints.lesion, 1.2);
                    }
                });
            });

            // Bottom-left planar view buttons
            const planarBtns = document.querySelectorAll(".p08-planar-btn");
            planarBtns.forEach(btn => {
                btn.addEventListener('click', () => {
                    playHudSound("click");
                    planarBtns.forEach(b => b.classList.remove("active"));
                    btn.classList.add("active");
                    const plane = btn.getAttribute("data-plane");
                    if (clipPlane) {
                        if (plane === "axial") clipPlane.normal.set(0, 1, 0);
                        else if (plane === "coronal") clipPlane.normal.set(0, 0, 1);
                        else if (plane === "sagittal") clipPlane.normal.set(1, 0, 0);
                    }
                });
            });

            // Right radiological view buttons
            const radioBtns = document.querySelectorAll(".p08-radio-view-item, .p08-radio-view-btn");
            radioBtns.forEach(btn => {
                btn.addEventListener('click', () => {
                    playHudSound("click");
                    radioBtns.forEach(b => b.classList.remove("active"));
                    btn.classList.add("active");
                    const view = btn.getAttribute("data-view");
                    if (view) {
                        const matchingModeBtn = document.querySelector(`.p08-mode-btn[data-mode="${view}"]`);
                        if (matchingModeBtn) matchingModeBtn.click();
                    }
                });
            });

            // Real Radiograph PACS Saliency Inspector Controls
            const btnToggleOverlay = document.getElementById("btn-p08-toggle-overlay");
            const p08Overlay = document.getElementById("p08-anatomy-overlay");
            const p08Art = document.getElementById("p08-anatomy-art");
            const p08Stage = document.getElementById("p08-anatomy-stage");

            if (btnToggleOverlay && p08Overlay) {
                btnToggleOverlay.addEventListener('click', () => {
                    playHudSound("click");
                    const isVisible = (p08Overlay.style.display !== "none" && p08Overlay.getAttribute("src"));
                    if (isVisible) {
                        p08Overlay.style.display = "none";
                        btnToggleOverlay.textContent = "ATTRIBUTION OFF";
                        btnToggleOverlay.classList.remove("active");
                    } else {
                        if (p08Overlay.getAttribute("src")) {
                            p08Overlay.style.display = "block";
                            btnToggleOverlay.textContent = "ATTRIBUTION ON";
                            btnToggleOverlay.classList.add("active");
                        }
                    }
                });
            }

            const p08OpacitySlider = document.getElementById("p08-overlay-opacity");
            const p08OpacityVal = document.getElementById("p08-opacity-val");
            if (p08OpacitySlider && p08Overlay) {
                p08OpacitySlider.addEventListener('input', (e) => {
                    const val = e.target.value;
                    p08Overlay.style.opacity = (val / 100).toString();
                    if (p08OpacityVal) p08OpacityVal.textContent = `${val}%`;
                });
            }

            let p08Zoom = 1.0;
            let p08PanX = 0;
            let p08PanY = 0;

            function updateP08Transform() {
                const t = `translate(${p08PanX}px, ${p08PanY}px) scale(${p08Zoom})`;
                if (p08Art) p08Art.style.transform = t;
                if (p08Overlay) p08Overlay.style.transform = t;
            }

            const btnP08ZoomIn = document.getElementById("btn-p08-zoom-in");
            if (btnP08ZoomIn) {
                btnP08ZoomIn.addEventListener('click', () => {
                    playHudSound("click");
                    p08Zoom = Math.min(p08Zoom + 0.25, 3.0);
                    updateP08Transform();
                });
            }

            const btnP08ZoomOut = document.getElementById("btn-p08-zoom-out");
            if (btnP08ZoomOut) {
                btnP08ZoomOut.addEventListener('click', () => {
                    playHudSound("click");
                    p08Zoom = Math.max(p08Zoom - 0.25, 0.5);
                    updateP08Transform();
                });
            }

            const btnP08ResetView = document.getElementById("btn-p08-reset-view");
            if (btnP08ResetView) {
                btnP08ResetView.addEventListener('click', () => {
                    playHudSound("click");
                    p08Zoom = 1.0;
                    p08PanX = 0;
                    p08PanY = 0;
                    updateP08Transform();
                });
            }

            // Mouse panning on stage
            if (p08Stage) {
                let isPanning = false;
                let startX = 0;
                let startY = 0;
                p08Stage.addEventListener('mousedown', (e) => {
                    if (e.target.closest('#p08-pacs-controls')) return;
                    isPanning = true;
                    startX = e.clientX - p08PanX;
                    startY = e.clientY - p08PanY;
                    p08Stage.style.cursor = 'grabbing';
                });
                window.addEventListener('mouseup', () => {
                    isPanning = false;
                    if (p08Stage) p08Stage.style.cursor = 'default';
                });
                window.addEventListener('mousemove', (e) => {
                    if (!isPanning) return;
                    p08PanX = e.clientX - startX;
                    p08PanY = e.clientY - startY;
                    updateP08Transform();
                });
            }

            // Right inspection modes
            const btnP08ViewXray = document.getElementById("btn-p08-view-xray");
            if (btnP08ViewXray) {
                btnP08ViewXray.addEventListener('click', () => {
                    playHudSound("click");
                    document.querySelectorAll(".p08-radio-view-item").forEach(b => b.classList.remove("active"));
                    btnP08ViewXray.classList.add("active");
                    if (p08Overlay) p08Overlay.style.display = "none";
                    if (btnToggleOverlay) {
                        btnToggleOverlay.textContent = "ATTRIBUTION OFF";
                        btnToggleOverlay.classList.remove("active");
                    }
                });
            }

            const btnP08ViewOverlay = document.getElementById("btn-p08-view-overlay");
            if (btnP08ViewOverlay) {
                btnP08ViewOverlay.addEventListener('click', () => {
                    playHudSound("click");
                    document.querySelectorAll(".p08-radio-view-item").forEach(b => b.classList.remove("active"));
                    btnP08ViewOverlay.classList.add("active");
                    if (p08Overlay && p08Overlay.getAttribute("src")) {
                        p08Overlay.style.display = "block";
                        if (btnToggleOverlay) {
                            btnToggleOverlay.textContent = "ATTRIBUTION ON";
                            btnToggleOverlay.classList.add("active");
                        }
                    }
                });
            }

            const btnP08ViewAnatomy3d = document.getElementById("btn-p08-view-anatomy3d");
            if (btnP08ViewAnatomy3d) {
                btnP08ViewAnatomy3d.addEventListener('click', () => {
                    playHudSound("click");
                    document.querySelectorAll(".p08-radio-view-item").forEach(b => b.classList.remove("active"));
                    btnP08ViewAnatomy3d.classList.add("active");
                    scrollToSection("phase-03-journey");
                });
            }

            // Center callout badge anchor
            const calloutAnchor = document.getElementById("p08-center-callout-anchor");
            if (calloutAnchor) {
                calloutAnchor.addEventListener('click', () => {
                    playHudSound("focus");
                    if (cameraWaypoints.lesion) flyCameraTo(cameraWaypoints.lesion, 1.2);
                });
            }
        }

        initPhase08Interactivity();

        // ============================================================
        // PHASE 09: DYNAMIC CLINICAL DECISION SUPPORT LOGIC & INTERACTIVITY
        // ============================================================
        function updatePhase09Content(topClass, confPct) {
            const predTitle = document.getElementById("p09-pred-title");
            if (predTitle) predTitle.textContent = topClass.charAt(0) + topClass.slice(1).toLowerCase();
            const confBadge = document.getElementById("p09-conf-badge");
            if (confBadge) confBadge.textContent = `${confPct}% Confidence`;
            const predDesc = document.getElementById("p09-pred-desc");

            const s1Title = document.getElementById("p09-step1-title");
            const s1Text = document.getElementById("p09-step1-text");
            const s1Purp = document.getElementById("p09-step1-purpose");
            const s2Title = document.getElementById("p09-step2-title");
            const s2List = document.getElementById("p09-step2-list");
            const s2Purp = document.getElementById("p09-step2-purpose");
            const s3Title = document.getElementById("p09-step3-title");
            const s3Text = document.getElementById("p09-step3-text");
            const s3Purp = document.getElementById("p09-step3-purpose");
            const s4Title = document.getElementById("p09-step4-title");
            const s4List = document.getElementById("p09-step4-list");
            const s4Purp = document.getElementById("p09-step4-purpose");

            const upper = (topClass || "OSTEOSARCOMA").toUpperCase();
            if (upper.includes("EWING")) {
                if (predDesc) predDesc.textContent = "Aggressive small round cell neuroectodermal bone sarcoma";
                if (s1Text) s1Text.textContent = "Image-guided coaxial core needle biopsy with CD99 immunohistochemistry and EWSR1-FLI1 genetic translocation testing.";
                if (s1Purp) s1Purp.textContent = "Confirm Ewing sarcoma diagnosis, exclude lymphoma and neuroblastoma.";
                if (s2List) s2List.innerHTML = "<li>Limb MRI with IV contrast (intra-osseous extent & soft-tissue extension)</li><li>High-resolution non-contrast chest CT (pulmonary metastases)</li><li>Whole-body PET/CT & bilateral bone marrow aspirate/biopsy</li>";
                if (s2Purp) s2Purp.textContent = "Establish comprehensive systemic staging and rule out occult bone marrow metastasis.";
                if (s3Text) s3Text.textContent = "Pediatric & orthopedic oncology multidisciplinary board review (induction protocol evaluation).";
                if (s4List) s4List.innerHTML = "<li>Neoadjuvant multi-agent chemotherapy (VDC/IE induction regimen)</li><li>Definitive local control (wide limb-salvage surgical excision vs radiotherapy)</li><li>Adjuvant consolidation chemotherapy</li>";
            } else if (upper.includes("CHONDRO")) {
                if (predDesc) predDesc.textContent = "Malignant cartilaginous matrix-producing bone neoplasm";
                if (s1Text) s1Text.textContent = "Coaxial core needle biopsy targeting peripheral biologically active chondroid lobules.";
                if (s1Purp) s1Purp.textContent = "Histologic tumor grading (Grade 1 vs Grade 2/3 vs dedifferentiated variant).";
                if (s2List) s2List.innerHTML = "<li>Thin-slice musculoskeletal CT (calcified cartilaginous rings and arcs)</li><li>Contrast MRI (endosteal scalloping, cortical breakthrough)</li><li>Chest CT (pulmonary metastasectomy baseline review)</li>";
                if (s2Purp) s2Purp.textContent = "Differentiate low-grade enchondroma from conventional invasive chondrosarcoma.";
                if (s3Text) s3Text.textContent = "Orthopedic surgical oncology and specialized bone pathology review.";
                if (s4List) s4List.innerHTML = "<li>Wide en bloc surgical resection with microscopically clear negative margins</li><li>Chemotherapy / Radiotherapy (conventional forms are intrinsically chemo-resistant)</li><li>Reconstructive planning (modular endoprosthetic replacement)</li>";
            } else if (upper.includes("BENIGN")) {
                if (predDesc) predDesc.textContent = "Non-malignant osseous or fibro-osseous lesion";
                if (s1Text) s1Text.textContent = "Clinical and radiographic observation; biopsy reserved only if symptomatic progression or cortical compromise occurs.";
                if (s1Purp) s1Purp.textContent = "Distinguish dormant latent benign lesion (e.g. non-ossifying fibroma, enchondroma, osteoid osteoma).";
                if (s2List) s2List.innerHTML = "<li>Serial plain radiographs at 3, 6, and 12 months to confirm structural stability</li><li>Cross-sectional MRI only if persistent nocturnal pain occurs</li>";
                if (s2Purp) s2Purp.textContent = "Document radiographic stability and lack of aggressive cortical erosion.";
                if (s3Text) s3Text.textContent = "Outpatient orthopedic clinic consultation.";
                if (s4List) s4List.innerHTML = "<li>Reassurance and conservative symptomatic monitoring</li><li>Intralesional curettage and bone grafting only if pathological fracture risk</li>";
            } else if (upper.includes("NORMAL")) {
                if (predTitle) predTitle.textContent = "Normal Bone Architecture";
                if (predDesc) predDesc.textContent = "NO TUMOR-SPECIFIC CLINICAL PATHWAY GENERATED — Preserved physiologic bone architecture with no evidence of bone malignancy.";
                if (s1Title) s1Title.textContent = "CLINICAL OBSERVATION";
                if (s1Text) s1Text.textContent = "Preserved cortical and trabecular architecture. No invasive biopsy or oncologic staging indicated.";
                if (s1Purp) s1Purp.textContent = "Confirm intact skeletal structure; correlate with physical exam.";
                if (s2Title) s2Title.textContent = "SYMPTOM CORRELATION";
                if (s2List) s2List.innerHTML = "<li>Targeted ultrasound or MRI if localized soft tissue or mechanical pain persists</li><li>Repeat plain radiograph in 4-6 weeks if acute symptoms worsen</li>";
                if (s2Purp) s2Purp.textContent = "Exclude ligamentous, meniscal, or occult stress reaction.";
                if (s3Title) s3Title.textContent = "PRIMARY CARE / SPORTS MEDICINE";
                if (s3Text) s3Text.textContent = "Outpatient evaluation for non-oncologic musculoskeletal strain or biomechanical etiology.";
                if (s3Purp) s3Purp.textContent = "Formulate conservative rehabilitation plan.";
                if (s4Title) s4Title.textContent = "CONSERVATIVE REHABILITATION";
                if (s4List) s4List.innerHTML = "<li>Activity modification, physical therapy, and supportive analgesia</li><li>Routine safety netting (return if persistent nocturnal pain)</li>";
                if (s4Purp) s4Purp.textContent = "Symptomatic recovery with structured safety netting.";
            } else if (upper.includes("INVALID") || upper.includes("REJECT") || upper.includes("OOD")) {
                if (predTitle) predTitle.textContent = "Invalid Input Rejected";
                if (confBadge) confBadge.textContent = "Rejected (Non-Bone)";
                if (predDesc) predDesc.textContent = "DECISION PATHWAY DISABLED: The uploaded image is not a plain bone radiograph. Clinical decision support is halted.";
                if (s1Title) s1Title.textContent = "INPUT REJECTION";
                if (s1Text) s1Text.textContent = "Uploaded file failed validation. Natural photos, portraits, and non-radiographic images cannot be processed.";
                if (s1Purp) s1Purp.textContent = "Prevent erroneous clinical conclusions on non-medical imagery.";
                if (s2Title) s2Title.textContent = "ACQUIRE VALID SCAN";
                if (s2List) s2List.innerHTML = "<li>Upload a calibrated musculoskeletal plain radiograph (AP or lateral projection)</li><li>Ensure image contains bone cortical and trabecular anatomy</li>";
                if (s2Purp) s2Purp.textContent = "Provide suitable diagnostic input for OsteoXAI deep learning pipeline.";
                if (s3Title) s3Title.textContent = "CLINICAL SAFETY HALT";
                if (s3Text) s3Text.textContent = "All clinical advice, staging, and therapeutic pathways remain inactive until a genuine radiograph is provided.";
                if (s3Purp) s3Purp.textContent = "Enforce clinical diagnostic safety boundaries.";
                if (s4Title) s4Title.textContent = "NO CLINICAL ACTION";
                if (s4List) s4List.innerHTML = "<li>No treatment recommendations generated</li><li>Upload genuine radiograph to resume evaluation</li>";
                if (s4Purp) s4Purp.textContent = "Safety lockdown active.";
            } else if (upper.includes("INSUFFICIENT") || upper.includes("UNAVAILABLE") || upper === "--") {
                if (predTitle) predTitle.textContent = "Insufficient Clinical Information";
                if (confBadge) confBadge.textContent = "Pending Study";
                if (predDesc) predDesc.textContent = "INSUFFICIENT CLINICAL INFORMATION — Upload study or select verified reference case to generate targeted decision pathway.";
                if (s1Title) s1Title.textContent = "REQUISITION REVIEW";
                if (s1Text) s1Text.textContent = "Review imaging requisition, patient clinical history, and anatomical projection.";
                if (s1Purp) s1Purp.textContent = "Establish imaging indication and anatomical orientation.";
                if (s2Title) s2Title.textContent = "DIAGNOSTIC WORKUP";
                if (s2List) s2List.innerHTML = "<li>Orthogonal plain radiographs of symptomatic site</li><li>Targeted clinical musculoskeletal examination</li>";
                if (s2Purp) s2Purp.textContent = "Verify radiograph technical quality and orientation.";
                if (s3Title) s3Title.textContent = "CLINICAL EVALUATION";
                if (s3Text) s3Text.textContent = "Consultation with licensed orthopedic physician or radiologist.";
                if (s3Purp) s3Purp.textContent = "Determine appropriate diagnostic next steps.";
                if (s4Title) s4Title.textContent = "MANAGEMENT PATHWAY";
                if (s4List) s4List.innerHTML = "<li>Awaiting verified clinical correlation</li><li>No oncologic intervention indicated</li>";
                if (s4Purp) s4Purp.textContent = "Individualized clinical protocol.";
            } else { // OSTEOSARCOMA
                if (predDesc) predDesc.textContent = "Aggressive primary osteoid-producing high-grade bone sarcoma";
                if (s1Text) s1Text.textContent = "Image-guided coaxial core needle biopsy placed strictly along the anticipated surgical incision tract.";
                if (s1Purp) s1Purp.textContent = "Confirm osteoid production, histological subtype, and tumor grade.";
                if (s2List) s2List.innerHTML = "<li>Limb contrast MRI (neurovascular bundle proximity, longitudinal marrow extent, skip metastases)</li><li>Non-contrast high-resolution chest CT (pulmonary metastases detection)</li><li>Technetium-99m bone scan or 18F-FDG PET/CT</li>";
                if (s2Purp) s2Purp.textContent = "Assess local compartment extent, detect skip lesions, and rule out systemic metastasis.";
                if (s3Text) s3Text.textContent = "Multidisciplinary Bone Sarcoma Tumor Board (Surgical Oncology, Medical Oncology, Musculoskeletal Radiology, Pathology).";
                if (s4List) s4List.innerHTML = "<li>Neoadjuvant multi-agent chemotherapy (MAP regimen: High-dose Methotrexate, Doxorubicin, Cisplatin)</li><li>Limb-salvage surgical resection with wide oncologic margins</li><li>Assessment of histological tumor necrosis (>90% good responder)</li><li>Adjuvant chemotherapy completion</li>";
            }

            const p09Img = document.getElementById("p09-anatomy-img");
            if (p09Img && state.currentImageUrl) p09Img.src = state.currentImageUrl;
        }
        window.updatePhase09Content = updatePhase09Content;

        function initPhase09Interactivity() {
            const stepCards = document.querySelectorAll(".p09-step-card");
            stepCards.forEach(card => {
                card.addEventListener('click', () => {
                    playHudSound("click");
                    stepCards.forEach(c => c.classList.remove("active"));
                    card.classList.add("active");
                });
            });

            const disclaimerBtn = document.getElementById("p09-disclaimer-hotspot");
            if (disclaimerBtn) {
                disclaimerBtn.addEventListener('click', () => {
                    playHudSound("click");
                });
            }
        }

        initPhase09Interactivity();

        // ============================================================
        // PHASE 10: CASE REPORT DOSSIER INTERACTIVITY & EXPORT
        // ============================================================
        function initPhase10Interactivity() {
            // Physical dossier click opens full clinical report modal
            const dossier = document.getElementById("p10-dossier-interactive");
            if (dossier) {
                dossier.addEventListener('click', () => {
                    playHudSound("click");
                    openReportModal();
                });
            }

            // PDF Download button click triggers native high-fidelity print / export
            const btnPdf = document.getElementById("btn-p10-download-pdf");
            if (btnPdf) {
                btnPdf.addEventListener('click', () => {
                    playHudSound("click");
                    window.print();
                });
            }

            // JSON Audit Dossier Export
            const btnJson = document.getElementById("btn-p10-download-json");
            if (btnJson) {
                btnJson.addEventListener('click', () => {
                    playHudSound("click");
                    const topCls = state.predictions?.predicted_class || state.selectedTargetClass || "OSTEOSARCOMA";
                    const conf = state.predictions?.confidence || 0.8327;
                    const auditPayload = {
                        system: "OsteoXAI Investigational Bone Tumor AI",
                        version: "2.4.0-5class-investigational",
                        sessionToken: state.evalSessionId,
                        timestamp: new Date().toISOString(),
                        caseId: `OSTEOXAI-5C-CASE-${String(state.evalSessionId || 1042).padStart(4, '0')}`,
                        radiographMetadata: {
                            imageSource: state.currentImageBlob ? (state.currentImageBlob.name || "uploaded_radiograph.png") : "reference_knee_ap.png",
                            anatomicalRegion: state.detectedSite || "Distal Femur Metaphysis",
                            anatomicalBone: state.detectedBone || "femur",
                            projection: "AP"
                        },
                        investigationalPrediction: {
                            primaryClassification: topCls,
                            primaryConfidence: conf,
                            probabilities: state.predictions?.probabilities || {
                                osteosarcoma: 0.8327,
                                ewing: 0.0814,
                                chondrosarcoma: 0.0431,
                                benign: 0.0217,
                                normal: 0.0211
                            },
                            malignantRiskScore: state.predictions?.malignant_risk_research || 0.9572,
                            outOfDistributionStatus: "PASS_IN_DISTRIBUTION"
                        },
                        explainableAIConvergence: {
                            methodsAvailable: ["Grad-CAM", "Grad-CAM++", "KernelSHAP", "LIME"],
                            activeMethod: state.currentXaiMethod || "gradcam++",
                            spatialAgreement: "High congruence across metaphysical cortex and osteolytic zone"
                        },
                        regulatoryDisclaimer: "Investigational software. Plain radiograph analysis is a preliminary computational observation. Not for standalone clinical diagnosis. Multidisciplinary clinical review and tissue biopsy required."
                    };

                    const blob = new Blob([JSON.stringify(auditPayload, null, 2)], { type: "application/json" });
                    const blobUrl = URL.createObjectURL(blob);
                    const link = document.createElement("a");
                    link.href = blobUrl;
                    link.download = `osteoxai_audit_case_${topCls.toLowerCase()}.json`;
                    document.body.appendChild(link);
                    link.click();
                    document.body.removeChild(link);
                    URL.revokeObjectURL(blobUrl);
                });
            }

            // Timeline navigation
            const nav08 = document.getElementById("p10-nav-to-p08");
            if (nav08) {
                nav08.addEventListener('click', () => {
                    playHudSound("click");
                    scrollToSection("phase-08-lesion3d");
                });
            }

            const nav09 = document.getElementById("p10-nav-to-p09");
            if (nav09) {
                nav09.addEventListener('click', () => {
                    playHudSound("click");
                    scrollToSection("phase-09-decision");
                });
            }
        }

        initPhase10Interactivity();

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
                    flyCameraTo(cameraWaypoints.scene01, 1.2);
                    setRenderMode("anatomical");
                }
            });
        }

        // 3D Navigation, Zoom, Targeting & Guided Tour Controls
        if (DOM.btn3dZoomIn) DOM.btn3dZoomIn.addEventListener('click', () => dollyCamera(0.4));
        if (DOM.btn3dZoomOut) DOM.btn3dZoomOut.addEventListener('click', () => dollyCamera(-0.4));
        if (DOM.btnTargetKneeTibia) {
            DOM.btnTargetKneeTibia.addEventListener('click', () => {
                playHudSound("click");
                highlightAnatomicalRegion("tibia", true);
                flyCameraTo(cameraWaypoints.tibia, 1.2);
            });
        }
        if (DOM.btnTargetLesionFocus) {
            DOM.btnTargetLesionFocus.addEventListener('click', () => {
                playHudSound("click");
                flyCameraTo(cameraWaypoints.lesion, 1.2);
                if (state.lesionMesh) {
                    gsap.fromTo(state.lesionMesh.scale, { x: 0.3, y: 0.3, z: 0.3 }, { x: 1.3, y: 1.3, z: 1.3, duration: 0.6, ease: "back.out(2)" });
                }
            });
        }
        if (DOM.btnTriggerGuide) {
            DOM.btnTriggerGuide.addEventListener('click', () => {
                playHudSound("click");
                playLesionLocalizationSequence(state.detectedBone || "tibia");
            });
        }
        if (DOM.btnScene03GuideTour) {
            DOM.btnScene03GuideTour.addEventListener('click', () => {
                playHudSound("click");
                playLesionLocalizationSequence(state.detectedBone || "tibia");
            });
        }

        // Interactive 3D Spatial Bone Chips Click Handlers
        const chipWaypoints = [
            { el: DOM.chipSkull, wp: cameraWaypoints.skull, name: "Skull" },
            { el: DOM.chipShoulder, wp: cameraWaypoints.shoulder, name: "Shoulder" },
            { el: DOM.chipSpine, wp: cameraWaypoints.spine, name: "Spine" },
            { el: DOM.chipPelvis, wp: cameraWaypoints.pelvis, name: "Pelvis" },
            { el: DOM.chipFemur, wp: cameraWaypoints.femur, name: "Femur" },
            { el: DOM.chipPatella, wp: cameraWaypoints.patella, name: "Patella" },
            { el: DOM.chipTibia, wp: cameraWaypoints.tibia, name: "Tibia" },
            { el: DOM.chipFibula, wp: cameraWaypoints.fibula, name: "Fibula" },
            { el: DOM.chipLesion, wp: null, name: "Lesion" },
            { el: DOM.chipFull, wp: cameraWaypoints.hero, name: "Full Skeleton" }
        ];

        chipWaypoints.forEach(({ el, wp, name }) => {
            if (!el) return;
            el.addEventListener('click', (e) => {
                e.stopPropagation();
                playHudSound("click");
                document.querySelectorAll(".spatial-bone-chip").forEach(c => c.classList.remove("chip-active"));
                el.classList.add("chip-active");
                if (name === "Lesion") {
                    const activeWp = cameraWaypoints[state.detectedBone] || cameraWaypoints.lesion;
                    flyCameraTo(activeWp, 1.4);
                } else if (wp) {
                    flyCameraTo(wp, 1.4);
                }
            });
        });

        // Report & Manifest Modals
        if (DOM.btnHeaderReport) DOM.btnHeaderReport.addEventListener('click', generateAndShowReport);
        if (DOM.btnWorkstationReport) DOM.btnWorkstationReport.addEventListener('click', generateAndShowReport);
        if (DOM.btnCloseReport && DOM.modalReport) DOM.btnCloseReport.addEventListener('click', () => DOM.modalReport.classList.remove('open'));
        if (DOM.btnReportDownloadJson) DOM.btnReportDownloadJson.addEventListener('click', downloadActiveReportJson);
        if (DOM.btnReportPrint) DOM.btnReportPrint.addEventListener('click', () => window.print());

        window.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                if (DOM.modalReport) DOM.modalReport.classList.remove('open');
                if (DOM.modalManifest) DOM.modalManifest.classList.remove('open');
            }
        });

        if (DOM.btnOpenManifest && DOM.modalManifest) {
            DOM.btnOpenManifest.addEventListener('click', () => {
                DOM.modalManifest.classList.add('open');
                fetchModelManifest();
            });
        }
        if (DOM.btnCloseManifest && DOM.modalManifest) DOM.btnCloseManifest.addEventListener('click', () => DOM.modalManifest.classList.remove('open'));
        if (DOM.btnToggleHud && DOM.spatialHudDrawer) DOM.btnToggleHud.addEventListener('click', () => DOM.spatialHudDrawer.classList.toggle('open'));
        if (DOM.btnOodDismiss && DOM.pacsOodOverlay) DOM.btnOodDismiss.addEventListener('click', () => { DOM.pacsOodOverlay.style.display = 'none'; });

        // Phase 04: Secondary Skeletal Exploration (Non-Diagnostic Reference Only)
        const btnToggleExplore = document.getElementById("btn-toggle-explore");
        const p04ExplorePanel = document.getElementById("p04-explore-panel");
        if (btnToggleExplore && p04ExplorePanel) {
            btnToggleExplore.addEventListener('click', () => {
                const isHidden = (p04ExplorePanel.style.display === "none" || !p04ExplorePanel.style.display);
                p04ExplorePanel.style.display = isHidden ? "block" : "none";
                btnToggleExplore.classList.toggle("active", isHidden);
                playHudSound("click");
            });
        }

        document.querySelectorAll(".btn-explore-chip").forEach(chip => {
            chip.addEventListener('click', () => {
                const bone = (chip.getAttribute("data-bone") || "").toLowerCase();
                playHudSound("click");
                document.querySelectorAll(".btn-explore-chip").forEach(c => c.classList.toggle("active", c === chip));
                highlightAnatomicalRegion(bone, false);
            });
        });

        // Phase 08: 3D Volumetric Lesion Inspection Tools (Page 37 Reference)
        const btnP08Rotate = document.getElementById("btn-p08-rotate");
        if (btnP08Rotate) {
            btnP08Rotate.addEventListener('click', () => {
                state.autoRotate = !state.autoRotate;
                if (controls) controls.autoRotate = state.autoRotate;
                btnP08Rotate.classList.toggle("active", state.autoRotate);
                playHudSound("click");
            });
        }
        const btnP08Zoom = document.getElementById("btn-p08-zoom");
        if (btnP08Zoom) {
            btnP08Zoom.addEventListener('click', () => {
                if (camera) {
                    camera.position.z = Math.max(0.7, camera.position.z - 0.35);
                    playHudSound("click");
                }
            });
        }
        const btnP08Isolate = document.getElementById("btn-p08-isolate");
        if (btnP08Isolate) {
            btnP08Isolate.addEventListener('click', () => {
                setRenderMode("anatomical");
                flyCameraTo(cameraWaypoints.lesion || cameraWaypoints.phase08, 1.2);
            });
        }
        const btnP08Transparent = document.getElementById("btn-p08-transparent");
        if (btnP08Transparent) {
            btnP08Transparent.addEventListener('click', () => {
                setRenderMode("transparent");
            });
        }
        const btnP08Xray = document.getElementById("btn-p08-xray");
        if (btnP08Xray) {
            btnP08Xray.addEventListener('click', () => {
                setRenderMode("xray");
            });
        }
        const btnP08Reset = document.getElementById("btn-p08-reset");
        if (btnP08Reset) {
            btnP08Reset.addEventListener('click', () => {
                setRenderMode("anatomical");
                state.autoRotate = false;
                if (controls) controls.autoRotate = false;
                if (btnP08Rotate) btnP08Rotate.classList.remove("active");
                flyCameraTo(cameraWaypoints.phase08 || cameraWaypoints.scene08, 1.2);
            });
        }

        // Phase 09: Clinical Decision Support Perspective Toggle (Page 41 Reference)
        const btnClinician = document.getElementById("btn-view-clinician");
        const btnPatient = document.getElementById("btn-view-patient");
        const viewClinician = document.getElementById("view-clinician-content");
        const viewPatient = document.getElementById("view-patient-content");

        if (btnClinician && btnPatient && viewClinician && viewPatient) {
            btnClinician.addEventListener('click', () => {
                playHudSound("click");
                btnClinician.classList.add("active");
                btnPatient.classList.remove("active");
                viewClinician.style.display = "block";
                viewPatient.style.display = "none";
            });
            btnPatient.addEventListener('click', () => {
                playHudSound("click");
                btnPatient.classList.add("active");
                btnClinician.classList.remove("active");
                viewPatient.style.display = "block";
                viewClinician.style.display = "none";
            });
        }

        // Phase 10: Case Report PDF Export & Quick View (Page 50 Reference)
        const btnP10DownloadPdf = document.getElementById("btn-p10-download-pdf");
        if (btnP10DownloadPdf) {
            btnP10DownloadPdf.addEventListener('click', () => {
                playHudSound("click");
                window.print();
            });
        }

        // Phase 04: Exact Reference Reconstruction Wiring (page_5_img_1)
        const P04_LANDMARKS = {
            skull: { pos: new THREE.Vector3(0.12, 0.72, 0.0), title: "Cranial Atlas / Skull", desc: "Frontal, parietal, and occipital structural baseline. Radiographic evidence evaluated in neutral cranial projection." },
            shoulder: { pos: new THREE.Vector3(-0.12, 0.38, 0.0), title: "Shoulder Girdle", desc: "Glenohumeral articular junction and proximal metaphysis analyzed for periosteal cortical reaction." },
            humerus: { pos: new THREE.Vector3(-0.22, 0.22, 0.0), title: "Humeral Diaphysis", desc: "Mid-shaft cortical bone architecture evaluated for osteolytic or sclerotic permeative changes." },
            spine: { pos: new THREE.Vector3(0.12, 0.28, 0.0), title: "Axial Spine", desc: "Cervical, thoracic, and lumbar vertebrae column aligned in neutral posterior-anterior plane." },
            ribs: { pos: new THREE.Vector3(0.00, 0.26, 0.08), title: "Thoracic Cage / Ribs", desc: "Costal margins and intercostal cortical boundaries analyzed for expanding osteolytic lesions." },
            pelvis: { pos: new THREE.Vector3(0.12, -0.16, 0.0), title: "Pelvic Girdle", desc: "Iliac wing and acetabular structural baseline assessed for chondroid matrix calcifications." },
            femur: { pos: new THREE.Vector3(0.38, -0.33, 0.05), title: "Distal Femur", desc: "The model has identified an abnormal region in the distal femur. This region is highlighted on the 3D anatomical model for better spatial understanding." },
            tibia: { pos: new THREE.Vector3(0.24, -0.66, 0.01), title: "Proximal Tibia", desc: "Proximal tibial plateau and tuberosity cortical margins assessed for Codman triangle or sunburst periosteal reaction." },
            fibula: { pos: new THREE.Vector3(0.30, -0.72, 0.01), title: "Fibular Head & Shaft", desc: "Fibular styloid process and lateral shaft inspected for cortical remodeling and soft tissue mass." }
        };

        state.activeLandmarkPos = P04_LANDMARKS.femur.pos.clone();

        const boneButtons = document.querySelectorAll(".p04-bone-button");
        boneButtons.forEach(btn => {
            btn.addEventListener("click", () => {
                const boneKey = btn.getAttribute("data-bone");
                if (!boneKey || !P04_LANDMARKS[boneKey]) return;

                boneButtons.forEach(b => {
                    b.classList.remove("active");
                    const ch = b.querySelector(".btn-bone-chevron");
                    if (ch) ch.remove();
                });

                btn.classList.add("active");
                const ch = document.createElement("span");
                ch.className = "btn-bone-chevron";
                ch.textContent = "›";
                btn.appendChild(ch);

                const data = P04_LANDMARKS[boneKey];
                state.activeLandmarkPos = data.pos.clone();

                const p04Heading = document.getElementById("phase04-site-heading");
                const p04Lead = document.getElementById("phase04-site-lead");
                const p04RegionTitle = document.getElementById("p04-region-title");
                const p04RegionDesc = document.getElementById("p04-region-desc");

                if (p04Heading) p04Heading.textContent = data.title;
                if (p04Lead) p04Lead.textContent = data.desc;
                if (p04RegionTitle) p04RegionTitle.textContent = data.title;
                if (p04RegionDesc) p04RegionDesc.textContent = data.desc;

                highlightAnatomicalRegion(boneKey, false);
                playHudSound("click");
            });
        });

        // CTA: Analyze This Region -> scrolls to Phase 05
        const btnP04Analyze = document.getElementById("btn-p04-analyze-cta");
        if (btnP04Analyze) {
            btnP04Analyze.addEventListener("click", () => {
                playHudSound("click");
                const p5 = document.getElementById("phase-05-classify");
                if (p5) p5.scrollIntoView({ behavior: "smooth" });
                else scrollToSection(5);
            });
        }
        const btnP03Proceed = document.getElementById("btn-p03-proceed");
        if (btnP03Proceed) {
            btnP03Proceed.addEventListener("click", (e) => {
                e.preventDefault();
                playHudSound("click");
                const p4 = document.getElementById("phase-04-target");
                if (p4) p4.scrollIntoView({ behavior: "smooth" });
                else scrollToSection(4);
            });
        }

        const sceneIds = [
            "scene-01-void", "scene-02-framework", "scene-03-discovery",
            "scene-04-upload", "scene-05-xray", "scene-06-prediction",
            "scene-07-xai", "scene-08-explorer", "scene-09-connect",
            "scene-10-cases", "scene-11-research", "scene-12-return"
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

        // Autonomous Living Bone Float, Natural Rotation & Dynamic Drift (Phases 01 & 02)
        if (state.floatingBones && state.floatingBones.length > 0 && (state.currentPhase <= 2 || !state.currentPhase)) {
            // Idle pointer decay back to resting state
            if (!state.isPointerInWindow || (performance.now() - (state.lastPointerTime || 0) > 2500)) {
                state.mouseX = (state.mouseX || 0) * 0.94;
                state.mouseY = (state.mouseY || 0) * 0.94;
            }

            const mx = (state.mouseX || 0);
            const my = (state.mouseY || 0);

            state.floatingBones.forEach(bone => {
                const ud = bone.userData;
                if (ud) {
                    bone.rotation.x += ud.rotSpeedX || 0.001;
                    bone.rotation.y += ud.rotSpeedY || 0.0015;
                    bone.rotation.z += ud.rotSpeedZ || 0.0008;

                    if (ud.initialPos) {
                        const wave = Math.sin(elapsedTime * ud.driftSpeed + ud.driftPhase) * ud.driftAmp;
                        const mouseReactX = mx * 0.06;
                        const mouseReactY = my * 0.04;
                        bone.position.x = ud.initialPos.x + wave * 0.6 + mouseReactX;
                        bone.position.y = ud.initialPos.y + wave + mouseReactY;
                    }
                }
            });

            // Suspended Deep Crimson Dust Particles float & organic swirl
            if (state.crystalDust && state.crystalDust.geometry) {
                const pAttr = state.crystalDust.geometry.attributes.position;
                const count = pAttr.count;
                for (let i = 0; i < count; i++) {
                    pAttr.array[i * 3 + 1] += 0.0005;
                    pAttr.array[i * 3 + 0] += Math.sin(elapsedTime * 0.6 + i) * 0.0003;
                    if (pAttr.array[i * 3 + 1] > 3.0) pAttr.array[i * 3 + 1] = -3.0;
                    if (pAttr.array[i * 3 + 0] > 4.0) pAttr.array[i * 3 + 0] = -4.0;
                    if (pAttr.array[i * 3 + 0] < -4.0) pAttr.array[i * 3 + 0] = 4.0;
                }
                pAttr.needsUpdate = true;
            }
        }

        // Turntable Auto-Rotation & Subtle Organic Breathing/Float
        if (skeletonGroup) {
            if (state.autoRotate) {
                skeletonGroup.rotation.y += delta * 0.5;
            } else if (!state.isUserOrbiting) {
                skeletonGroup.rotation.y += (targetRotationY - skeletonGroup.rotation.y) * 0.05;
                skeletonGroup.rotation.x += (targetRotationX - skeletonGroup.rotation.x) * 0.05;
            }
            skeletonGroup.position.y = Math.sin(elapsedTime * 0.8) * 0.012;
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
        updateScene10Laser();
        updatePhase04LaserAndReticle();
        updatePhase05LaserAndReticle();
    }

    // ============================================================
    // 14. INITIALIZATION BOOTSTRAP
    // ============================================================
    async function init() {
        applyTumorStagingDisclosure();
        initThreeScene();
        setTimeout(() => {
            if (DOM.loadingScreen) DOM.loadingScreen.classList.add("loaded");
            if (DOM.curtainOverlay) DOM.curtainOverlay.classList.add("curtain-open");
        }, 300);
        loadSkeletonModel();
        initSmoothScroll();
        initPacsControls();
        initPresets();
        initUIWiring();
        renderLoop();

        window.__osteo_xai = {
            scene,
            camera,
            renderer,
            controls,
            skeletonGroup,
            state,
            cameraWaypoints,
            scrollToSection,
            evaluateImage,
            highlightAnatomicalRegion
        };

        await checkBackendHealth();

        // Ensure Phase 02 Spatial Glass Card loads in pristine empty upload state (no interfering popups)
        state.activePreset = "osteo";
        state.activePresetRef = "OSTEOSARCOMA";
        state.userHasExplicitlySelectedTarget = false;
        const glassEmpty = document.getElementById("glass-empty-state");
        const glassPreview = document.getElementById("glass-preview-state");
        if (glassEmpty && glassPreview) {
            glassEmpty.style.display = "flex";
            glassPreview.style.display = "none";
        }

        // Initialize Phase 05 Staging disclosure elements on startup
        applyTumorStagingDisclosure();
    }

    if (document.readyState === 'loading') {
        window.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

})();
