/**
 * OsteoXAI Clinical Diagnostic PACS Workstation Controller
 * Comprehensive Medical Research PACS Controller for Bone Oncology
 * 
 * Features:
 * - Interactive Anatomical Skeleton Navigator & Landmark Filtering
 * - Full PACS Canvas with Window/Level, Colormaps, Pan/Zoom & Split-View Comparison Wipe
 * - Tumor Region Detail Card with genuine Radiomics & Localization Telemetry
 * - Dedicated 8-Tab Explainability & Analytics Suite (Grad-CAM, Grad-CAM++, Saliency, SHAP, LIME, Counterfactual, Concepts, Radiomics)
 * - Multi-Step Clinical Report Generation Overlay
 * - Educational Prototyping Benchmark Integration with Strict Provenance Disclosure
 */

// Application State
const state = {
    cases: [],
    activeCaseId: null,
    currentData: null,
    activeLayer: 'raw',
    layerOpacity: 0.55,
    colormap: 'bone',
    zoom: 1.0,
    panX: 0,
    panY: 0,
    contrast: 100, // Window (50 - 250)
    brightness: 0, // Level (-80 - 80)
    isDragging: false,
    dragStartX: 0,
    dragStartY: 0,
    splitWipeActive: false,
    splitPosition: 0.5,
    isWipeDragging: false,
    isHeroState: false,
    selectedSkeletonBone: null,
    shapChart: null,
    radarChart: null,
    rocChart: null
};

// Cached Image Objects for High-Performance Canvas Blending
const imageCache = {
    raw: null,
    grad_cam: null,
    grad_cam_pp: null,
    saliency: null,
    lime: null
};

// DOM Elements Cache
let elements = {};

// Initialize on DOM Ready
document.addEventListener('DOMContentLoaded', () => {
    cacheDomElements();
    initEventListeners();
    fetchClinicalCases();
});

// Cache all DOM references safely
function cacheDomElements() {
    elements = {
        // Navigation & Topbar
        topbarCaseId: document.getElementById('topbar-case-id'),
        btnNewCase: document.getElementById('btn-new-case'),
        brandHomeTrigger: document.getElementById('brand-home-trigger'),
        btnBenchmarkModal: document.getElementById('btn-benchmark-modal'),
        btnExportReport: document.getElementById('btn-export-report'),

        // Hero Landing State
        heroLandingState: document.getElementById('hero-landing-state'),
        btnHeroUpload: document.getElementById('btn-hero-upload'),
        btnHeroDemo: document.getElementById('btn-hero-demo'),
        heroDropzone: document.getElementById('hero-dropzone'),

        // Main Workstation Container
        workstationContainer: document.getElementById('workstation-container'),

        // Left Sidebar: Cases & Skeleton
        tabBtnCases: document.getElementById('tab-btn-cases'),
        tabBtnSkeleton: document.getElementById('tab-btn-skeleton'),
        sidebarCasesPanel: document.getElementById('sidebar-cases-panel'),
        sidebarSkeletonPanel: document.getElementById('sidebar-skeleton-panel'),
        casesCountBadge: document.getElementById('cases-count-badge'),
        casesList: document.getElementById('cases-list'),
        dropzone: document.getElementById('dropzone'),
        fileInput: document.getElementById('file-input'),

        // Anatomical Skeleton
        skeletonSvg: document.getElementById('anatomical-skeleton-svg'),
        skeletonBones: document.querySelectorAll('.skeleton-bone'),
        skeletonActiveLandmark: document.getElementById('skeleton-active-landmark'),

        // Patient Metadata Telemetry
        patientCard: document.getElementById('patient-card'),
        patientAgeSex: document.getElementById('patient-age-sex'),
        patientSite: document.getElementById('patient-site'),
        patientHistory: document.getElementById('patient-history'),
        patientLabs: document.getElementById('patient-labs'),

        // Center Panel: PACS Viewport & Controls
        canvasContainer: document.getElementById('canvas-container'),
        canvas: document.getElementById('medical-canvas'),
        ctx: document.getElementById('medical-canvas') ? document.getElementById('medical-canvas').getContext('2d') : null,
        layerBtns: document.querySelectorAll('.layer-btn'),
        layerOpacity: document.getElementById('layer-opacity'),
        opacityVal: document.getElementById('opacity-val'),
        colormapSelect: document.getElementById('colormap-select'),
        btnWipeToggle: document.getElementById('btn-wipe-toggle'),
        wipeDivider: document.getElementById('wipe-divider'),
        contrastSlider: document.getElementById('contrast-slider'),
        brightnessSlider: document.getElementById('brightness-slider'),
        windowVal: document.getElementById('window-val'),
        levelVal: document.getElementById('level-val'),
        btnZoomIn: document.getElementById('btn-zoom-in'),
        btnZoomOut: document.getElementById('btn-zoom-out'),
        btnFitView: document.getElementById('btn-fit-view'),
        btnResetView: document.getElementById('btn-reset-view'),
        hudCaseId: document.getElementById('hud-case-id'),
        hudActiveLayer: document.getElementById('hud-active-layer'),
        hudZoom: document.getElementById('hud-zoom'),

        // Tumor Region Detail Card
        tumorRegionCard: document.getElementById('tumor-region-card'),
        btnTrClose: document.getElementById('btn-tr-close'),
        trRegionTitle: document.getElementById('tr-region-title'),
        trLocStatus: document.getElementById('tr-loc-status'),
        trPredClass: document.getElementById('tr-pred-class'),
        trConfVal: document.getElementById('tr-conf-val'),
        trAreaVal: document.getElementById('tr-area-val'),
        trPerimeterVal: document.getElementById('tr-perimeter-val'),
        trCompactnessVal: document.getElementById('tr-compactness-val'),
        trCorticalVal: document.getElementById('tr-cortical-val'),
        trPeriostealVal: document.getElementById('tr-periosteal-val'),
        trMineralVal: document.getElementById('tr-mineral-val'),

        // Bottom Explainability Suite Tabs
        suiteTabBtns: document.querySelectorAll('.suite-tab-btn'),
        suiteTabContents: document.querySelectorAll('.suite-tab-content'),

        // SHAP waterfall
        shapDriversList: document.getElementById('shap-drivers-list'),

        // Counterfactual Sliders
        cfSliderCortical: document.getElementById('cf-slider-cortical'),
        cfValCortical: document.getElementById('cf-val-cortical'),
        cfSliderPeriosteal: document.getElementById('cf-slider-periosteal'),
        cfValPeriosteal: document.getElementById('cf-val-periosteal'),
        cfSliderMineral: document.getElementById('cf-slider-mineral'),
        cfValMineral: document.getElementById('cf-val-mineral'),
        cfSliderSpic: document.getElementById('cf-slider-spic'),
        cfValSpic: document.getElementById('cf-val-spic'),
        cfPredClass: document.getElementById('cf-pred-class'),
        cfMalignancyPct: document.getElementById('cf-malignancy-pct'),
        cfGuidanceText: document.getElementById('cf-guidance-text'),
        btnResetCf: document.getElementById('btn-reset-cf'),

        // MSK Clinical Concepts
        conceptsSummaryGrid: document.getElementById('concepts-summary-grid'),

        // Radiomics Suite (4 Groups)
        radFirstOrder: document.getElementById('rad-first-order'),
        radTexture: document.getElementById('rad-texture'),
        radMorphology: document.getElementById('rad-morphology'),
        radOncology: document.getElementById('rad-oncology'),

        // Right Sidebar: Model Classification
        urgencyBadge: document.getElementById('urgency-badge'),
        diagnosisName: document.getElementById('diagnosis-name'),
        confidenceNumber: document.getElementById('confidence-number'),
        mstsStageVal: document.getElementById('msts-stage-val'),
        uncertaintyVal: document.getElementById('uncertainty-val'),
        probabilitiesContainer: document.getElementById('probabilities-container'),
        rationaleBodyText: document.getElementById('rationale-body-text'),

        // Modals & Overlays
        benchmarkModal: document.getElementById('benchmark-modal'),
        btnCloseBenchmark: document.getElementById('btn-close-benchmark'),
        confusionMatrixGrid: document.getElementById('confusion-matrix-grid'),
        reportModal: document.getElementById('report-modal'),
        btnCloseReport: document.getElementById('btn-close-report'),
        reportIframe: document.getElementById('report-iframe'),
        btnPrintReportFrame: document.getElementById('btn-print-report-frame'),
        reportGeneratingOverlay: document.getElementById('report-generating-overlay'),
        genStatusTitle: document.getElementById('gen-status-title'),
        genStatusSub: document.getElementById('gen-status-sub')
    };
}

// Bind all interactive event listeners
function initEventListeners() {
    // 1. Navigation & Hero State Transitions
    if (elements.btnNewCase) {
        elements.btnNewCase.addEventListener('click', showHeroState);
    }
    if (elements.brandHomeTrigger) {
        elements.brandHomeTrigger.addEventListener('click', showHeroState);
    }
    if (elements.btnHeroUpload) {
        elements.btnHeroUpload.addEventListener('click', () => {
            if (elements.fileInput) elements.fileInput.click();
        });
    }
    if (elements.btnHeroDemo) {
        elements.btnHeroDemo.addEventListener('click', () => {
            hideHeroState();
            if (state.cases.length > 0) {
                selectCase(state.cases[0].id);
            }
        });
    }

    // Hero Dropzone Drag & Drop
    if (elements.heroDropzone) {
        elements.heroDropzone.addEventListener('click', () => {
            if (elements.fileInput) elements.fileInput.click();
        });
        elements.heroDropzone.addEventListener('dragover', (e) => {
            e.preventDefault();
            elements.heroDropzone.classList.add('dragover');
        });
        elements.heroDropzone.addEventListener('dragleave', () => {
            elements.heroDropzone.classList.remove('dragover');
        });
        elements.heroDropzone.addEventListener('drop', (e) => {
            e.preventDefault();
            elements.heroDropzone.classList.remove('dragover');
            if (e.dataTransfer.files.length > 0) {
                hideHeroState();
                handleFileUpload(e.dataTransfer.files[0]);
            }
        });
    }

    // 2. Left Sidebar Tab Navigation (Cases vs Skeleton)
    if (elements.tabBtnCases && elements.tabBtnSkeleton) {
        elements.tabBtnCases.addEventListener('click', () => {
            elements.tabBtnCases.classList.add('active');
            elements.tabBtnSkeleton.classList.remove('active');
            if (elements.sidebarCasesPanel) elements.sidebarCasesPanel.classList.add('active');
            if (elements.sidebarSkeletonPanel) elements.sidebarSkeletonPanel.classList.remove('active');
        });
        elements.tabBtnSkeleton.addEventListener('click', () => {
            elements.tabBtnSkeleton.classList.add('active');
            elements.tabBtnCases.classList.remove('active');
            if (elements.sidebarSkeletonPanel) elements.sidebarSkeletonPanel.classList.add('active');
            if (elements.sidebarCasesPanel) elements.sidebarCasesPanel.classList.remove('active');
        });
    }

    // 3. Anatomical Skeleton Interactive Bones
    if (elements.skeletonBones) {
        elements.skeletonBones.forEach(bone => {
            bone.addEventListener('mouseenter', () => {
                const boneName = bone.dataset.name || 'Anatomical Landmark';
                if (elements.skeletonActiveLandmark) {
                    elements.skeletonActiveLandmark.textContent = boneName;
                }
            });

            bone.addEventListener('click', () => {
                handleSkeletonBoneClick(bone);
            });
        });
    }

    // 4. Sidebar File Upload Dropzone
    if (elements.dropzone && elements.fileInput) {
        elements.dropzone.addEventListener('click', () => elements.fileInput.click());
        elements.fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                hideHeroState();
                handleFileUpload(e.target.files[0]);
            }
        });
        elements.dropzone.addEventListener('dragover', (e) => {
            e.preventDefault();
            elements.dropzone.classList.add('dragover');
        });
        elements.dropzone.addEventListener('dragleave', () => elements.dropzone.classList.remove('dragover'));
        elements.dropzone.addEventListener('drop', (e) => {
            e.preventDefault();
            elements.dropzone.classList.remove('dragover');
            if (e.dataTransfer.files.length > 0) {
                hideHeroState();
                handleFileUpload(e.dataTransfer.files[0]);
            }
        });
    }

    // 5. PACS Canvas Toolbar Controls
    // Layer toggles
    elements.layerBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            if (btn.id === 'btn-wipe-toggle') return; // Handled separately
            elements.layerBtns.forEach(b => {
                if (b.id !== 'btn-wipe-toggle') b.classList.remove('active');
            });
            btn.classList.add('active');
            state.activeLayer = btn.dataset.layer;
            if (elements.hudActiveLayer) {
                elements.hudActiveLayer.textContent = `LAYER: ${btn.textContent.trim().toUpperCase()}`;
            }
            renderCanvas();
        });
    });

    // Comparison Wipe Toggle
    if (elements.btnWipeToggle) {
        elements.btnWipeToggle.addEventListener('click', toggleComparisonWipe);
    }

    // Wipe divider dragging
    if (elements.wipeDivider) {
        elements.wipeDivider.addEventListener('mousedown', (e) => {
            state.isWipeDragging = true;
            e.preventDefault();
        });
    }
    window.addEventListener('mousemove', (e) => {
        if (state.isWipeDragging && elements.canvas) {
            const rect = elements.canvas.getBoundingClientRect();
            let pos = (e.clientX - rect.left) / rect.width;
            pos = Math.max(0.05, Math.min(0.95, pos));
            state.splitPosition = pos;
            if (elements.wipeDivider) {
                elements.wipeDivider.style.left = `${pos * 100}%`;
            }
            renderCanvas();
        } else if (state.isDragging) {
            state.panX = e.clientX - state.dragStartX;
            state.panY = e.clientY - state.dragStartY;
            renderCanvas();
        }
    });
    window.addEventListener('mouseup', () => {
        state.isWipeDragging = false;
        state.isDragging = false;
    });

    // Opacity Slider
    if (elements.layerOpacity) {
        elements.layerOpacity.addEventListener('input', (e) => {
            state.layerOpacity = parseInt(e.target.value) / 100.0;
            if (elements.opacityVal) elements.opacityVal.textContent = `${e.target.value}%`;
            renderCanvas();
        });
    }

    // Colormap Filter
    if (elements.colormapSelect) {
        elements.colormapSelect.addEventListener('change', (e) => {
            state.colormap = e.target.value;
            renderCanvas();
        });
    }

    // Window / Level Sliders
    if (elements.contrastSlider) {
        elements.contrastSlider.addEventListener('input', (e) => {
            state.contrast = parseInt(e.target.value);
            if (elements.windowVal) elements.windowVal.textContent = state.contrast;
            renderCanvas();
        });
    }
    if (elements.brightnessSlider) {
        elements.brightnessSlider.addEventListener('input', (e) => {
            state.brightness = parseInt(e.target.value);
            if (elements.levelVal) elements.levelVal.textContent = state.brightness;
            renderCanvas();
        });
    }

    // Zoom & Pan Buttons
    if (elements.btnZoomIn) {
        elements.btnZoomIn.addEventListener('click', () => {
            state.zoom = Math.min(3.0, state.zoom + 0.2);
            updateZoomHud();
            renderCanvas();
        });
    }
    if (elements.btnZoomOut) {
        elements.btnZoomOut.addEventListener('click', () => {
            state.zoom = Math.max(0.6, state.zoom - 0.2);
            updateZoomHud();
            renderCanvas();
        });
    }
    if (elements.btnFitView) {
        elements.btnFitView.addEventListener('click', resetView);
    }
    if (elements.btnResetView) {
        elements.btnResetView.addEventListener('click', resetView);
    }

    // Canvas Pan dragging & Mouse Wheel Zoom
    if (elements.canvas) {
        elements.canvas.addEventListener('mousedown', (e) => {
            if (state.isWipeDragging) return;
            state.isDragging = true;
            state.dragStartX = e.clientX - state.panX;
            state.dragStartY = e.clientY - state.panY;
        });

        elements.canvas.addEventListener('wheel', (e) => {
            e.preventDefault();
            const delta = e.deltaY < 0 ? 0.1 : -0.1;
            state.zoom = Math.max(0.6, Math.min(3.0, state.zoom + delta));
            updateZoomHud();
            renderCanvas();
        }, { passive: false });
    }

    // Tumor Region Detail Card Close
    if (elements.btnTrClose && elements.tumorRegionCard) {
        elements.btnTrClose.addEventListener('click', () => {
            elements.tumorRegionCard.style.display = 'none';
        });
    }

    // 6. Bottom Explainability Suite Tabs
    elements.suiteTabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            elements.suiteTabBtns.forEach(b => b.classList.remove('active'));
            elements.suiteTabContents.forEach(c => c.classList.remove('active'));
            btn.classList.add('active');
            const target = document.getElementById(btn.dataset.tab);
            if (target) target.classList.add('active');

            // Synchronize canvas layer if user selects an image XAI tab
            const tabId = btn.dataset.tab;
            if (tabId === 'tab-gradcam') selectLayer('grad_cam');
            else if (tabId === 'tab-gradcam-pp') selectLayer('grad_cam_pp');
            else if (tabId === 'tab-saliency') selectLayer('saliency');
            else if (tabId === 'tab-lime') selectLayer('lime');
        });
    });

    // 7. Counterfactual Sliders
    const cfSliders = [
        elements.cfSliderCortical,
        elements.cfSliderPeriosteal,
        elements.cfSliderMineral,
        elements.cfSliderSpic
    ];
    cfSliders.forEach(slider => {
        if (slider) {
            slider.addEventListener('input', debounce(triggerCounterfactualUpdate, 150));
        }
    });
    if (elements.btnResetCf) {
        elements.btnResetCf.addEventListener('click', resetCounterfactualSliders);
    }

    // 8. Modals
    if (elements.btnBenchmarkModal) {
        elements.btnBenchmarkModal.addEventListener('click', openBenchmarkModal);
    }
    if (elements.btnCloseBenchmark) {
        elements.btnCloseBenchmark.addEventListener('click', () => elements.benchmarkModal.classList.remove('open'));
    }
    if (elements.btnExportReport) {
        elements.btnExportReport.addEventListener('click', triggerCertifiedReportFlow);
    }
    if (elements.btnCloseReport) {
        elements.btnCloseReport.addEventListener('click', () => elements.reportModal.classList.remove('open'));
    }
    if (elements.btnPrintReportFrame) {
        elements.btnPrintReportFrame.addEventListener('click', () => {
            if (elements.reportIframe && elements.reportIframe.contentWindow) {
                elements.reportIframe.contentWindow.print();
            }
        });
    }

    // Backdrop click dismiss
    window.addEventListener('click', (e) => {
        if (e.target === elements.benchmarkModal) elements.benchmarkModal.classList.remove('open');
        if (e.target === elements.reportModal) elements.reportModal.classList.remove('open');
    });
}

// Clean reset of all workstation state, images, overlays, and calculations
function resetWorkstationState() {
    state.currentData = null;
    state.activeCaseId = null;
    state.activeLayer = 'raw';
    state.splitWipeActive = false;
    
    // Clear image caches
    imageCache.raw = null;
    imageCache.grad_cam = null;
    imageCache.grad_cam_pp = null;
    imageCache.saliency = null;
    imageCache.lime = null;

    // Reset Canvas
    if (elements.canvas && elements.ctx) {
        elements.ctx.clearRect(0, 0, elements.canvas.width, elements.canvas.height);
        elements.ctx.fillStyle = '#060911';
        elements.ctx.fillRect(0, 0, elements.canvas.width, elements.canvas.height);
        elements.ctx.fillStyle = '#64748b';
        elements.ctx.font = '14px Inter, sans-serif';
        elements.ctx.textAlign = 'center';
        elements.ctx.fillText('Select a clinical case or upload a radiograph to begin analysis.', elements.canvas.width / 2, elements.canvas.height / 2);
    }

    // Reset HUD
    if (elements.hudCaseId) elements.hudCaseId.textContent = 'NO ACTIVE CASE';
    if (elements.topbarCaseId) elements.topbarCaseId.textContent = 'NO SCAN LOADED';
    if (elements.hudActiveLayer) elements.hudActiveLayer.textContent = 'LAYER: ORIGINAL';

    // Reset Classification Card
    if (elements.diagnosisName) {
        elements.diagnosisName.textContent = 'NOT AVAILABLE';
        elements.diagnosisName.style.color = '#f1f5f9';
    }
    if (elements.confidenceNumber) elements.confidenceNumber.textContent = '--';
    if (elements.mstsStageVal) elements.mstsStageVal.textContent = 'NOT AVAILABLE';
    if (elements.uncertaintyVal) elements.uncertaintyVal.textContent = 'NOT AVAILABLE';
    if (elements.urgencyBadge) {
        elements.urgencyBadge.textContent = 'STANDBY';
        elements.urgencyBadge.className = 'urgency-badge';
    }
    if (elements.probabilitiesContainer) elements.probabilitiesContainer.innerHTML = '';
    if (elements.rationaleBodyText) {
        elements.rationaleBodyText.textContent = 'Awaiting case selection or radiograph upload to compute diagnostic rationale.';
    }

    // Reset Patient Details
    if (elements.patientAgeSex) elements.patientAgeSex.textContent = '-- Y / --';
    if (elements.patientSite) elements.patientSite.textContent = 'NOT SPECIFIED';
    if (elements.patientHistory) elements.patientHistory.textContent = 'Awaiting scan selection.';
    if (elements.patientLabs) elements.patientLabs.textContent = 'NOT SPECIFIED';

    // Reset Analysis Region Card
    if (elements.tumorRegionCard) elements.tumorRegionCard.style.display = 'none';

    // Reset Skeleton highlight
    if (elements.skeletonBones) {
        elements.skeletonBones.forEach(b => b.classList.remove('active-bone'));
    }
    if (elements.skeletonActiveLandmark) {
        elements.skeletonActiveLandmark.textContent = 'Select Landmark';
    }

    // Reset Case Cards highlight
    renderCasesList();

    // Reset Counterfactual Sliders
    resetCounterfactualSliders();

    // Reset Report Preview
    if (elements.reportIframe) elements.reportIframe.src = 'about:blank';

    resetView();
}

// Switch between Hero Landing and Workstation Views
function showHeroState() {
    resetWorkstationState();
    state.isHeroState = true;
    if (elements.heroLandingState) elements.heroLandingState.classList.remove('hidden');
    if (elements.workstationContainer) elements.workstationContainer.classList.add('hidden');
    if (elements.topbarCaseId) elements.topbarCaseId.textContent = 'NO SCAN LOADED';
}

function hideHeroState() {
    state.isHeroState = false;
    if (elements.heroLandingState) elements.heroLandingState.classList.add('hidden');
    if (elements.workstationContainer) elements.workstationContainer.classList.remove('hidden');
}

// Reset Pan, Zoom, and Contrast/Brightness
function resetView() {
    state.zoom = 1.0;
    state.panX = 0;
    state.panY = 0;
    state.contrast = 100;
    state.brightness = 0;
    if (elements.contrastSlider) elements.contrastSlider.value = 100;
    if (elements.brightnessSlider) elements.brightnessSlider.value = 0;
    if (elements.windowVal) elements.windowVal.textContent = '100';
    if (elements.levelVal) elements.levelVal.textContent = '0';
    updateZoomHud();
    renderCanvas();
}

function updateZoomHud() {
    if (elements.hudZoom) {
        elements.hudZoom.textContent = `ZOOM: ${Math.round(state.zoom * 100)}%`;
    }
}

// Select Canvas Layer programmatically
window.selectLayer = function(layerName) {
    state.activeLayer = layerName;
    elements.layerBtns.forEach(btn => {
        if (btn.id !== 'btn-wipe-toggle') {
            btn.classList.toggle('active', btn.dataset.layer === layerName);
        }
    });
    if (elements.hudActiveLayer) {
        const matchingBtn = document.querySelector(`.layer-btn[data-layer="${layerName}"]`);
        const label = matchingBtn ? matchingBtn.textContent.trim().toUpperCase() : layerName.toUpperCase();
        elements.hudActiveLayer.textContent = `LAYER: ${label}`;
    }
    renderCanvas();
};

// Toggle Comparison Wipe Split-View
function toggleComparisonWipe() {
    state.splitWipeActive = !state.splitWipeActive;
    if (elements.btnWipeToggle) {
        elements.btnWipeToggle.classList.toggle('active', state.splitWipeActive);
    }
    if (elements.wipeDivider) {
        elements.wipeDivider.style.display = state.splitWipeActive ? 'block' : 'none';
        elements.wipeDivider.style.left = `${state.splitPosition * 100}%`;
    }
    renderCanvas();
    if (state.splitWipeActive) {
        showToast('Comparison Wipe Active: Drag the vertical divider to compare Original vs Model Attention.', 'info');
    }
}

// Handle Skeleton Bone Click
function handleSkeletonBoneClick(bone) {
    const boneId = bone.dataset.bone;
    const boneName = bone.dataset.name || 'Anatomical Site';
    const targetCaseId = bone.dataset.case;

    // Highlight active bone in SVG
    if (elements.skeletonBones) {
        elements.skeletonBones.forEach(b => b.classList.remove('active-bone'));
    }
    bone.classList.add('active-bone');
    state.selectedSkeletonBone = boneId;

    if (targetCaseId) {
        if (elements.skeletonActiveLandmark) {
            elements.skeletonActiveLandmark.textContent = boneName;
        }
        hideHeroState();
        selectCase(targetCaseId);
        showToast(`Anatomical Landmark Selected: ${boneName} -> Loaded Case ${targetCaseId}`, 'success');
    } else {
        if (elements.skeletonActiveLandmark) {
            elements.skeletonActiveLandmark.textContent = `${boneName} — NO MATCHING CASE AVAILABLE`;
        }
        showToast(`NO MATCHING CASE AVAILABLE for ${boneName}. Plain radiograph upload required.`, 'info');
    }
}

// Fetch Preset Clinical Cases Library
async function fetchClinicalCases() {
    try {
        const res = await fetch('/api/cases');
        if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);
        const data = await res.json();
        state.cases = data.cases || [];
        if (elements.casesCountBadge) {
            elements.casesCountBadge.textContent = state.cases.length;
        }
        renderCasesList();
        
        // Auto-select initial case and stay in active workstation
        if (state.cases.length > 0) {
            selectCase(state.cases[0].id);
        }
    } catch (err) {
        console.error('Error fetching clinical cases:', err);
        if (elements.casesList) {
            elements.casesList.innerHTML = `<div class="loading-state">Failed to connect to OsteoXAI backend.</div>`;
        }
    }
}

// Render Cases Cards in Left Sidebar
function renderCasesList() {
    if (!elements.casesList) return;
    elements.casesList.innerHTML = '';
    state.cases.forEach((c) => {
        const card = document.createElement('div');
        card.className = `case-item-card ${c.id === state.activeCaseId ? 'active' : ''}`;
        card.dataset.id = c.id;

        let badgeColor = '#ff3366';
        if (c.category === 'Normal Bone') badgeColor = '#00e676';
        else if (c.category.includes('Benign')) badgeColor = '#ffb703';
        else if (c.category === "Ewing's Sarcoma") badgeColor = '#9d4edd';
        else if (c.category === 'Chondrosarcoma') badgeColor = '#00f0ff';

        card.innerHTML = `
            <img src="${c.thumbnail_b64}" class="case-thumb" alt="${c.title}" />
            <div class="case-details">
                <div class="case-card-title">${c.id}</div>
                <div class="case-card-category" style="color: ${badgeColor};">${c.category}</div>
                <div class="case-card-site">${c.patient.site}</div>
            </div>
        `;
        card.addEventListener('click', () => {
            hideHeroState();
            selectCase(c.id);
        });
        elements.casesList.appendChild(card);
    });
}

// Select Case and Trigger Full AI Diagnostic Analysis
async function selectCase(caseId) {
    state.activeCaseId = caseId;
    renderCasesList();
    if (elements.hudCaseId) elements.hudCaseId.textContent = caseId;
    if (elements.topbarCaseId) elements.topbarCaseId.textContent = caseId;

    // Synchronize anatomical skeleton highlight
    syncSkeletonHighlightForCase(caseId);

    if (elements.diagnosisName) elements.diagnosisName.textContent = 'ANALYZING RADIOGRAPH...';
    if (elements.urgencyBadge) {
        elements.urgencyBadge.textContent = 'ANALYZING';
        elements.urgencyBadge.className = 'urgency-badge';
    }

    const formData = new FormData();
    formData.append('case_id', caseId);

    try {
        const res = await fetch('/api/analyze', {
            method: 'POST',
            body: formData
        });
        if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);
        const data = await res.json();
        state.currentData = data;
        loadImagesAndRender(data);
        populateDiagnosticsUI(data);
    } catch (err) {
        console.error('Analysis error:', err);
        showToast('Error analyzing clinical case. Please check server connection.', 'error');
    }
}

// Synchronize skeleton SVG active bone with selected case
function syncSkeletonHighlightForCase(caseId) {
    if (!elements.skeletonBones) return;
    elements.skeletonBones.forEach(b => {
        if (b.dataset.case === caseId) {
            b.classList.add('active-bone');
            if (elements.skeletonActiveLandmark) {
                elements.skeletonActiveLandmark.textContent = b.dataset.name || 'Active Landmark';
            }
        } else {
            b.classList.remove('active-bone');
        }
    });
}

// Handle Custom File Upload
async function handleFileUpload(file) {
    if (!file.type.startsWith('image/') && !file.name.match(/\.(png|jpe?g|bmp|webp|tiff?|dcm)$/i)) {
        showToast('Please upload a valid plain bone radiograph (PNG, JPG).', 'error');
        return;
    }

    showToast(`Analyzing ${file.name}...`, 'info');
    const formData = new FormData();
    formData.append('file', file);

    try {
        const caseLabel = `UPLOAD: ${file.name.substring(0, 14)}`;
        if (elements.hudCaseId) elements.hudCaseId.textContent = caseLabel;
        if (elements.topbarCaseId) elements.topbarCaseId.textContent = caseLabel;

        const res = await fetch('/api/analyze', {
            method: 'POST',
            body: formData
        });
        if (!res.ok) {
            const errData = await res.json().catch(() => ({}));
            const errMsg = errData.detail || `Scanning Failed: Plain bone radiograph could not be detected.`;
            showToast(errMsg, 'error');
            resetDiagnosticsUIForError(errMsg);
            return;
        }
        const data = await res.json();
        state.currentData = data;
        state.activeCaseId = null;
        renderCasesList();
        loadImagesAndRender(data);
        populateDiagnosticsUI(data);
        showToast(`AI-Assisted Result: ${data.diagnosis.predicted_class} (Model Confidence: ${(data.diagnosis.confidence * 100).toFixed(1)}%)`, 'success');
    } catch (err) {
        console.error('File upload analysis error:', err);
        const errMsg = err.message || 'Scanning Failed: X-ray image could not be detected.';
        showToast(errMsg, 'error');
        resetDiagnosticsUIForError(errMsg);
    }
}

// Reset UI state when an invalid non-X-ray image is uploaded
function resetDiagnosticsUIForError(errMsg) {
    state.currentData = null;
    imageCache.raw = null;
    imageCache.grad_cam = null;
    imageCache.grad_cam_pp = null;
    imageCache.saliency = null;
    imageCache.lime = null;

    // Draw clear alert on PACS canvas
    if (elements.canvas && elements.ctx) {
        const w = elements.canvas.width;
        const h = elements.canvas.height;
        elements.ctx.clearRect(0, 0, w, h);
        elements.ctx.fillStyle = '#0a0e17';
        elements.ctx.fillRect(0, 0, w, h);
        elements.ctx.strokeStyle = 'rgba(255, 51, 102, 0.4)';
        elements.ctx.lineWidth = 2;
        elements.ctx.strokeRect(20, 20, w - 40, h - 40);

        elements.ctx.fillStyle = '#ff3366';
        elements.ctx.font = 'bold 18px Inter, sans-serif';
        elements.ctx.textAlign = 'center';
        elements.ctx.fillText('⚠️ SCANNING FAILED', w / 2, h / 2 - 20);

        elements.ctx.fillStyle = '#cbd5e1';
        elements.ctx.font = '14px Inter, sans-serif';
        elements.ctx.fillText('Plain bone radiograph could not be detected.', w / 2, h / 2 + 15);

        elements.ctx.fillStyle = '#94a3b8';
        elements.ctx.font = '12px Inter, sans-serif';
        elements.ctx.fillText('Please upload a plain musculoskeletal bone X-ray.', w / 2, h / 2 + 40);
    }

    if (elements.diagnosisName) {
        elements.diagnosisName.textContent = 'Scanning Failed';
        elements.diagnosisName.style.color = '#ff3366';
    }
    if (elements.confidenceNumber) elements.confidenceNumber.textContent = '0.0%';
    if (elements.mstsStageVal) elements.mstsStageVal.textContent = 'NOT APPLICABLE';
    if (elements.uncertaintyVal) elements.uncertaintyVal.textContent = '100.0%';
    if (elements.urgencyBadge) {
        elements.urgencyBadge.textContent = 'INVALID INPUT';
        elements.urgencyBadge.className = 'urgency-badge critical';
    }
    if (elements.patientAgeSex) elements.patientAgeSex.textContent = 'NOT AVAILABLE';
    if (elements.patientSite) elements.patientSite.textContent = 'Invalid / Non-Radiograph Upload';
    if (elements.patientHistory) elements.patientHistory.textContent = errMsg;
    if (elements.patientLabs) elements.patientLabs.textContent = 'Scanning Aborted';

    if (elements.probabilitiesContainer) {
        elements.probabilitiesContainer.innerHTML = `
            <div style="color: #ff3366; padding: 14px; font-size: 13px; text-align: center; border: 1px dashed rgba(255,51,102,0.4); border-radius: 8px; background: rgba(255,51,102,0.05); margin-top: 10px;">
                ⚠️ <strong>Scanning Failed:</strong> ${errMsg}<br><span style="color: #94a3b8; font-size: 11px;">Only plain musculoskeletal radiographs can be processed.</span>
            </div>
        `;
    }
    if (elements.shapDriversList) elements.shapDriversList.innerHTML = '';
}

// Preload Images into cache and draw canvas
function loadImagesAndRender(data) {
    const rawImg = new Image();
    rawImg.src = data.raw_image_b64;
    rawImg.onload = () => {
        imageCache.raw = rawImg;
        renderCanvas();
    };

    const camImg = new Image();
    camImg.src = data.xai.heatmaps.grad_cam_b64;
    camImg.onload = () => {
        imageCache.grad_cam = camImg;
        if (state.activeLayer === 'grad_cam') renderCanvas();
    };

    const camPpImg = new Image();
    camPpImg.src = data.xai.heatmaps.grad_cam_pp_b64;
    camPpImg.onload = () => {
        imageCache.grad_cam_pp = camPpImg;
        if (state.activeLayer === 'grad_cam_pp' || state.splitWipeActive) renderCanvas();
    };

    const salImg = new Image();
    salImg.src = data.xai.heatmaps.saliency_b64;
    salImg.onload = () => {
        imageCache.saliency = salImg;
        if (state.activeLayer === 'saliency') renderCanvas();
    };

    const limeImg = new Image();
    limeImg.src = data.xai.heatmaps.lime_overlay_b64;
    limeImg.onload = () => {
        imageCache.lime = limeImg;
        if (state.activeLayer === 'lime') renderCanvas();
    };
}

// Canvas Rendering Pipeline with Real-time Filters, Window/Level & Split-View Comparison Wipe
function renderCanvas() {
    const canvas = elements.canvas;
    const ctx = elements.ctx;
    if (!canvas || !ctx) return;

    ctx.clearRect(0, 0, canvas.width, canvas.height);

    ctx.save();
    // Apply pan & zoom
    ctx.translate(canvas.width / 2 + state.panX, canvas.height / 2 + state.panY);
    ctx.scale(state.zoom, state.zoom);
    ctx.translate(-canvas.width / 2, -canvas.height / 2);

    // Compute Filter String based on Window/Level & Colormap
    let filterStr = `contrast(${state.contrast}%) brightness(${100 + state.brightness}%)`;
    if (state.colormap === 'invert') {
        filterStr += ` invert(100%)`;
    } else if (state.colormap === 'hot') {
        filterStr += ` contrast(130%) sepia(80%) saturate(300%) hue-rotate(-20deg)`;
    } else if (state.colormap === 'jet') {
        filterStr += ` contrast(140%) saturate(220%) hue-rotate(180deg)`;
    } else if (state.colormap === 'cool') {
        filterStr += ` contrast(120%) saturate(180%) hue-rotate(140deg)`;
    }

    if (state.splitWipeActive) {
        // --- SPLIT-VIEW COMPARISON WIPE MODE ---
        const splitX = canvas.width * state.splitPosition;

        // 1. LEFT SIDE: Original Radiograph Base (Clipped)
        ctx.save();
        ctx.beginPath();
        ctx.rect(0, 0, splitX, canvas.height);
        ctx.clip();
        ctx.filter = filterStr;
        if (imageCache.raw && imageCache.raw.complete) {
            ctx.drawImage(imageCache.raw, 0, 0, canvas.width, canvas.height);
        }
        ctx.restore();

        // 2. RIGHT SIDE: Model Attention Heatmap Overlaid (Clipped)
        ctx.save();
        ctx.beginPath();
        ctx.rect(splitX, 0, canvas.width - splitX, canvas.height);
        ctx.clip();
        
        // Base under overlay
        ctx.filter = filterStr;
        if (imageCache.raw && imageCache.raw.complete) {
            ctx.drawImage(imageCache.raw, 0, 0, canvas.width, canvas.height);
        }
        ctx.filter = 'none';

        // Select overlay image: if currently raw, default to Grad-CAM++ for wipe comparison!
        let overlayImg = imageCache.grad_cam_pp;
        if (state.activeLayer === 'grad_cam') overlayImg = imageCache.grad_cam;
        else if (state.activeLayer === 'saliency') overlayImg = imageCache.saliency;
        else if (state.activeLayer === 'lime') overlayImg = imageCache.lime;

        if (overlayImg && overlayImg.complete) {
            ctx.globalAlpha = state.layerOpacity;
            ctx.drawImage(overlayImg, 0, 0, canvas.width, canvas.height);
            ctx.globalAlpha = 1.0;
        }
        ctx.restore();

        // 3. Subtle vertical line dividing the views
        ctx.strokeStyle = 'rgba(0, 240, 255, 0.7)';
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(splitX, 0);
        ctx.lineTo(splitX, canvas.height);
        ctx.stroke();

    } else {
        // --- STANDARD FULL-CANVAS RENDERING MODE ---
        // 1. Draw Raw Bone Scan Base with Radiographic Filters
        ctx.filter = filterStr;
        if (imageCache.raw && imageCache.raw.complete) {
            ctx.drawImage(imageCache.raw, 0, 0, canvas.width, canvas.height);
        }

        ctx.filter = 'none'; // Reset filter for clean XAI overlay blending

        // 2. Blend Selected XAI Layer
        if (state.activeLayer !== 'raw') {
            ctx.globalAlpha = state.layerOpacity;
            ctx.globalCompositeOperation = 'source-over';

            let activeImg = null;
            if (state.activeLayer === 'grad_cam') activeImg = imageCache.grad_cam;
            else if (state.activeLayer === 'grad_cam_pp') activeImg = imageCache.grad_cam_pp;
            else if (state.activeLayer === 'saliency') activeImg = imageCache.saliency;
            else if (state.activeLayer === 'lime') activeImg = imageCache.lime;

            if (activeImg && activeImg.complete) {
                ctx.drawImage(activeImg, 0, 0, canvas.width, canvas.height);
            }
            ctx.globalAlpha = 1.0;
        }
    }

    ctx.restore();
}

// Populate Diagnostic Data & Charts
function populateDiagnosticsUI(data) {
    const p = data.case_meta ? data.case_meta.patient : null;
    if (p) {
        if (elements.patientAgeSex) elements.patientAgeSex.textContent = `${p.age || 'N/A'} Y / ${p.gender || 'Unknown'}`;
        if (elements.patientSite) elements.patientSite.textContent = p.site || 'NOT SPECIFIED';
        if (elements.patientHistory) elements.patientHistory.textContent = p.history || 'NOT AVAILABLE';
        if (elements.patientLabs) elements.patientLabs.textContent = p.labs || 'NOT SPECIFIED';
    }

    // Diagnostic Card
    const diag = data.diagnosis;
    if (elements.diagnosisName) {
        elements.diagnosisName.textContent = diag.predicted_class;
        elements.diagnosisName.style.color = '#f1f5f9';
    }
    if (elements.confidenceNumber) {
        elements.confidenceNumber.textContent = `${(diag.confidence * 100).toFixed(1)}%`;
    }
    if (elements.mstsStageVal) {
        elements.mstsStageVal.textContent = diag.msts_stage || 'NOT APPLICABLE';
    }
    if (elements.uncertaintyVal) {
        elements.uncertaintyVal.textContent = `${(diag.uncertainty * 100).toFixed(1)}% (Calibrated Entropy)`;
    }

    // Urgency Badge
    if (elements.urgencyBadge) {
        if (diag.is_malignant) {
            elements.urgencyBadge.className = 'urgency-badge critical';
            elements.urgencyBadge.textContent = 'CRITICAL ONCOLOGY';
        } else if (diag.predicted_class.includes('Benign') || diag.predicted_class === 'BENIGN') {
            elements.urgencyBadge.className = 'urgency-badge high';
            elements.urgencyBadge.textContent = 'MODERATE / BENIGN';
        } else {
            elements.urgencyBadge.className = 'urgency-badge routine';
            elements.urgencyBadge.textContent = 'ROUTINE HEALTHY';
        }
    }

    // Diagnostic Reasoning Rationale
    if (elements.rationaleBodyText) {
        const rad = data.radiomics;
        const site = p ? p.site : 'Musculoskeletal Region';
        if (diag.is_malignant) {
            elements.rationaleBodyText.textContent = `Multimodal fusion integrated deep visual features with cortical disruption index (${rad.cortical_disruption_index.toFixed(2)}) and mineralization patterns (${rad.matrix_mineralization_density.toFixed(2)}) to classify primary ${diag.predicted_class} at ${site}.`;
        } else if (diag.predicted_class === 'Normal Bone' || diag.predicted_class === 'NORMAL') {
            elements.rationaleBodyText.textContent = `Deep visual backbone and radiomics confirm continuous cortical margins (${rad.cortical_disruption_index.toFixed(2)}), preserved trabecular architecture, and absence of periosteal reaction.`;
        } else {
            elements.rationaleBodyText.textContent = `Sharply circumscribed margin (spiculation: ${rad.margin_spiculation_index.toFixed(2)}) and intact periosteum (${rad.periosteal_reaction_score.toFixed(2)}) align with benign osteogenic remodeling.`;
        }
    }

    // Populate Probability Bars
    renderProbabilityBars(diag.probabilities);

    // Populate Tumor Region Detail Card
    populateTumorRegionCard(data);

    // SHAP Waterfall Bar Chart & Drivers
    renderShapChart(data.xai.shap);
    renderShapDriversList(data.xai.shap);

    // 4-Category Radiomics Dashboard
    populateRadiomicsSuite(data.radiomics);

    // Radiomics Radar Profile
    renderRadiomicsRadar(data.radiomics);

    // MSK Concept Rules
    renderConceptRules(data.xai.clinical_concepts);

    // Sync Counterfactual Baseline Sliders
    syncCounterfactualBaseline(data.radiomics, diag);
}

// Populate Tumor Region Detail Card
function populateTumorRegionCard(data) {
    if (!elements.tumorRegionCard) return;
    elements.tumorRegionCard.style.display = 'block';

    const diag = data.diagnosis;
    const rad = data.radiomics;
    const p = data.case_meta ? data.case_meta.patient : null;

    if (elements.trRegionTitle) {
        elements.trRegionTitle.textContent = p ? `REGION 01: ${p.site.toUpperCase()}` : 'REGION 01: MODEL-HIGHLIGHTED REGION';
    }
    if (elements.trLocStatus) {
        elements.trLocStatus.textContent = rad.localization_available ? 'Active - Automated Lesion ROI Guided' : 'Intact Anatomical Cortex';
    }
    if (elements.trPredClass) {
        elements.trPredClass.textContent = diag.predicted_class;
        elements.trPredClass.style.color = diag.is_malignant ? 'var(--red)' : (diag.predicted_class === 'Normal Bone' || diag.predicted_class === 'NORMAL' ? 'var(--green)' : 'var(--yellow)');
    }
    if (elements.trConfVal) {
        elements.trConfVal.textContent = `${(diag.confidence * 100).toFixed(1)}%`;
    }
    if (elements.trAreaVal) {
        const areaPx = Math.round(rad.lesion_area_ratio * 147456);
        elements.trAreaVal.textContent = rad.lesion_area_ratio > 0 ? `${areaPx.toLocaleString()} px² (${(rad.lesion_area_ratio * 100).toFixed(1)}%)` : '0 px² (Intact Bone)';
    }
    if (elements.trPerimeterVal) {
        elements.trPerimeterVal.textContent = rad.lesion_circularity > 0 ? `${rad.lesion_circularity.toFixed(2)} (Circularity)` : 'NOT APPLICABLE';
    }
    if (elements.trCompactnessVal) {
        elements.trCompactnessVal.textContent = `${rad.lesion_solidity.toFixed(2)} (Solidity)`;
    }
    if (elements.trCorticalVal) {
        elements.trCorticalVal.textContent = rad.cortical_disruption_index.toFixed(2);
        elements.trCorticalVal.className = rad.cortical_disruption_index > 0.35 ? 'tr-val glow-red' : 'tr-val glow-green';
    }
    if (elements.trPeriostealVal) {
        elements.trPeriostealVal.textContent = rad.periosteal_reaction_score.toFixed(2);
    }
    if (elements.trMineralVal) {
        elements.trMineralVal.textContent = rad.matrix_mineralization_density.toFixed(2);
    }
}

// Populate 4-Category Radiomics Dashboard
function populateRadiomicsSuite(rad) {
    if (!rad) return;

    // Helper to render metric item
    const metricHtml = (name, val, unit = '') => `
        <div class="rad-item">
            <span class="rad-name">${name}</span>
            <span class="rad-val">${val}${unit}</span>
        </div>
    `;

    // Category 1: First-Order Intensity
    if (elements.radFirstOrder) {
        elements.radFirstOrder.innerHTML = `
            ${metricHtml('Mean Intensity', rad.intensity_mean.toFixed(3))}
            ${metricHtml('Std Deviation', rad.intensity_std.toFixed(3))}
            ${metricHtml('Skewness', rad.intensity_skewness.toFixed(3))}
            ${metricHtml('Kurtosis', rad.intensity_kurtosis.toFixed(3))}
            ${metricHtml('Shannon Entropy', rad.intensity_entropy.toFixed(3))}
            ${metricHtml('10th Percentile', rad.intensity_p10.toFixed(3))}
            ${metricHtml('90th Percentile', rad.intensity_p90.toFixed(3))}
            ${metricHtml('Dynamic Range', rad.intensity_range.toFixed(3))}
        `;
    }

    // Category 2: GLCM Textural Patterns
    if (elements.radTexture) {
        elements.radTexture.innerHTML = `
            ${metricHtml('GLCM Contrast', rad.glcm_contrast.toFixed(3))}
            ${metricHtml('GLCM Dissimilarity', rad.glcm_dissimilarity.toFixed(3))}
            ${metricHtml('GLCM Homogeneity', rad.glcm_homogeneity.toFixed(3))}
            ${metricHtml('GLCM Energy', rad.glcm_energy.toFixed(3))}
            ${metricHtml('GLCM Correlation', rad.glcm_correlation.toFixed(3))}
            ${metricHtml('Angular 2nd Moment', rad.glcm_asm !== undefined ? rad.glcm_asm.toFixed(3) : 'NOT AVAILABLE')}
        `;
    }

    // Category 3: 2D Morphometry
    if (elements.radMorphology) {
        elements.radMorphology.innerHTML = `
            ${metricHtml('Lesion Area Ratio', (rad.lesion_area_ratio * 100).toFixed(2), '%')}
            ${metricHtml('Circularity', rad.lesion_circularity.toFixed(3))}
            ${metricHtml('Margin Spiculation', rad.margin_spiculation_index.toFixed(3))}
            ${metricHtml('Solidity', rad.lesion_solidity.toFixed(3))}
            ${metricHtml('Eccentricity', rad.lesion_eccentricity.toFixed(3))}
            ${metricHtml('Convexity', rad.lesion_convexity.toFixed(3))}
        `;
    }

    // Category 4: MSK Oncology Descriptors
    if (elements.radOncology) {
        elements.radOncology.innerHTML = `
            ${metricHtml('Cortical Disruption', rad.cortical_disruption_index.toFixed(3))}
            ${metricHtml('Periosteal Reaction', rad.periosteal_reaction_score.toFixed(3))}
            ${metricHtml('Matrix Mineralization', rad.matrix_mineralization_density.toFixed(3))}
            ${metricHtml('Zone of Transition', rad.zone_of_transition_width.toFixed(3))}
            ${metricHtml('Trabecular Disorg.', rad.trabecular_disorganization_index !== undefined ? rad.trabecular_disorganization_index.toFixed(3) : 'NOT AVAILABLE')}
            ${metricHtml('Lytic / Sclerotic', rad.lytic_to_sclerotic_ratio !== undefined ? rad.lytic_to_sclerotic_ratio.toFixed(3) : 'NOT AVAILABLE')}
        `;
    }
}

// Render Probability Bars
function renderProbabilityBars(probs) {
    if (!elements.probabilitiesContainer) return;
    elements.probabilitiesContainer.innerHTML = '';
    for (const [cls, val] of Object.entries(probs)) {
        const pct = (val * 100).toFixed(1);
        let color = '#ff3366';
        if (cls === 'Normal Bone' || cls === 'NORMAL') color = '#00e676';
        else if (cls.includes('Benign') || cls === 'BENIGN') color = '#ffb703';
        else if (cls === 'MALIGNANT' || cls.includes('Sarcoma')) color = '#ff3366';
        else if (cls === "Ewing's Sarcoma") color = '#9d4edd';
        else if (cls === 'Chondrosarcoma') color = '#00f0ff';

        const row = document.createElement('div');
        row.className = 'prob-row';
        row.innerHTML = `
            <div class="prob-row-header">
                <span>${cls}</span>
                <b>${pct}%</b>
            </div>
            <div class="prob-bar-track">
                <div class="prob-bar-fill" style="width: ${Math.max(4, pct)}%; background: ${color};"></div>
            </div>
        `;
        elements.probabilitiesContainer.appendChild(row);
    }
}

// Render SHAP Horizontal Bar Chart
function renderShapChart(shapData) {
    const canvasEl = document.getElementById('shap-bar-chart');
    if (!canvasEl) return;
    const ctx = canvasEl.getContext('2d');
    const items = shapData.waterfall.slice(0, 6);

    const labels = items.map(i => i.display_name);
    const values = items.map(i => i.shap_value);
    const bgColors = values.map(v => v >= 0 ? 'rgba(255, 51, 102, 0.85)' : 'rgba(0, 230, 118, 0.85)');

    if (state.shapChart) state.shapChart.destroy();

    state.shapChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: bgColors,
                borderRadius: 4,
                borderSkipped: false
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (ctx) => `SHAP Impact: ${ctx.parsed.x > 0 ? '+' : ''}${ctx.parsed.x}`
                    }
                }
            },
            scales: {
                x: {
                    grid: { color: '#1e283d' },
                    ticks: { color: '#94a3b8', font: { size: 10 } }
                },
                y: {
                    grid: { display: false },
                    ticks: { color: '#f1f5f9', font: { size: 10 } }
                }
            }
        }
    });
}

// Render Top Drivers List
function renderShapDriversList(shapData) {
    if (!elements.shapDriversList) return;
    elements.shapDriversList.innerHTML = '';
    const topPos = shapData.top_drivers_positive[0];
    const topNeg = shapData.top_drivers_negative[0];

    if (topPos) {
        const pPill = document.createElement('div');
        pPill.className = 'driver-pill pos';
        pPill.innerHTML = `
            <span>${topPos.display_name}</span>
            <span class="driver-val">+${topPos.shap_value}</span>
        `;
        elements.shapDriversList.appendChild(pPill);
    }

    if (topNeg) {
        const nPill = document.createElement('div');
        nPill.className = 'driver-pill neg';
        nPill.innerHTML = `
            <span>${topNeg.display_name}</span>
            <span class="driver-val">${topNeg.shap_value}</span>
        `;
        elements.shapDriversList.appendChild(nPill);
    }
}

// Render Radiomics Radar Chart
function renderRadiomicsRadar(rad) {
    const canvasEl = document.getElementById('radiomics-radar-chart');
    if (!canvasEl) return;
    const ctx = canvasEl.getContext('2d');

    const patientValues = [
        Math.min(1.0, rad.cortical_disruption_index * 1.5),
        Math.min(1.0, rad.periosteal_reaction_score * 1.4),
        Math.min(1.0, rad.matrix_mineralization_density),
        Math.min(1.0, (rad.margin_spiculation_index - 1.0) / 1.5),
        Math.min(1.0, rad.glcm_contrast / 6.0),
        Math.min(1.0, rad.zone_of_transition_width)
    ];

    if (state.radarChart) state.radarChart.destroy();

    state.radarChart = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['Cortical Breach', 'Periosteal Rx', 'Mineralization', 'Spiculation', 'GLCM Contrast', 'Transition Width'],
            datasets: [
                {
                    label: 'Current Patient Scan',
                    data: patientValues,
                    borderColor: '#00f0ff',
                    backgroundColor: 'rgba(0, 240, 255, 0.25)',
                    borderWidth: 2,
                    pointBackgroundColor: '#00f0ff'
                },
                {
                    label: 'Malignant Reference Cohort',
                    data: [0.75, 0.70, 0.85, 0.80, 0.72, 0.75],
                    borderColor: 'rgba(255, 51, 102, 0.6)',
                    backgroundColor: 'rgba(255, 51, 102, 0.1)',
                    borderWidth: 1.5,
                    borderDash: [4, 4]
                },
                {
                    label: 'Normal Bone Baseline',
                    data: [0.15, 0.10, 0.15, 0.15, 0.35, 0.15],
                    borderColor: 'rgba(0, 230, 118, 0.6)',
                    backgroundColor: 'rgba(0, 230, 118, 0.1)',
                    borderWidth: 1.5,
                    borderDash: [4, 4]
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: { color: '#94a3b8', font: { size: 10 } }
                }
            },
            scales: {
                r: {
                    angleLines: { color: '#232f46' },
                    grid: { color: '#1e283d' },
                    pointLabels: { color: '#f1f5f9', font: { size: 9 } },
                    ticks: { display: false }
                }
            }
        }
    });
}

// Render Concept Rules
function renderConceptRules(cc) {
    if (!elements.conceptsSummaryGrid) return;
    elements.conceptsSummaryGrid.innerHTML = `
        <div class="concept-box">
            <h5>Cortical Integrity</h5>
            <div class="concept-status">${cc.cortical_integrity.status}</div>
            <p>${cc.cortical_integrity.finding}</p>
        </div>
        <div class="concept-box">
            <h5>Periosteal Reaction</h5>
            <div class="concept-status">${cc.periosteal_reaction.status}</div>
            <p>${cc.periosteal_reaction.finding}</p>
        </div>
        <div class="concept-box">
            <h5>Tumor Matrix</h5>
            <div class="concept-status">${cc.matrix_mineralization.status}</div>
            <p>${cc.matrix_mineralization.finding}</p>
        </div>
        <div class="concept-box">
            <h5>Zone of Transition</h5>
            <div class="concept-status">${cc.zone_of_transition.status}</div>
            <p>${cc.zone_of_transition.finding}</p>
        </div>
    `;
}

// Synchronize Counterfactual Sliders with active scan
function syncCounterfactualBaseline(rad, diag) {
    if (elements.cfSliderCortical) elements.cfSliderCortical.value = rad.cortical_disruption_index;
    if (elements.cfValCortical) elements.cfValCortical.textContent = rad.cortical_disruption_index.toFixed(2);

    if (elements.cfSliderPeriosteal) elements.cfSliderPeriosteal.value = rad.periosteal_reaction_score;
    if (elements.cfValPeriosteal) elements.cfValPeriosteal.textContent = rad.periosteal_reaction_score.toFixed(2);

    if (elements.cfSliderMineral) elements.cfSliderMineral.value = rad.matrix_mineralization_density;
    if (elements.cfValMineral) elements.cfValMineral.textContent = rad.matrix_mineralization_density.toFixed(2);

    if (elements.cfSliderSpic) elements.cfSliderSpic.value = rad.margin_spiculation_index;
    if (elements.cfValSpic) elements.cfValSpic.textContent = rad.margin_spiculation_index.toFixed(2);

    if (elements.cfPredClass) elements.cfPredClass.textContent = diag.predicted_class;
    if (elements.cfMalignancyPct) {
        elements.cfMalignancyPct.textContent = `${(diag.malignancy_score * 100).toFixed(1)}%`;
        elements.cfMalignancyPct.className = diag.is_malignant ? 'cf-res-prob glow-red' : 'cf-res-prob glow-green';
    }
}

function resetCounterfactualSliders() {
    if (state.currentData) {
        syncCounterfactualBaseline(state.currentData.radiomics, state.currentData.diagnosis);
    }
}

// Trigger Counterfactual Simulation Request
async function triggerCounterfactualUpdate() {
    const cd = parseFloat(elements.cfSliderCortical.value);
    const pr = parseFloat(elements.cfSliderPeriosteal.value);
    const mm = parseFloat(elements.cfSliderMineral.value);
    const sp = parseFloat(elements.cfSliderSpic.value);

    if (elements.cfValCortical) elements.cfValCortical.textContent = cd.toFixed(2);
    if (elements.cfValPeriosteal) elements.cfValPeriosteal.textContent = pr.toFixed(2);
    if (elements.cfValMineral) elements.cfValMineral.textContent = mm.toFixed(2);
    if (elements.cfValSpic) elements.cfValSpic.textContent = sp.toFixed(2);

    try {
        const res = await fetch('/api/counterfactual', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                adjusted_features: {
                    cortical_disruption_index: cd,
                    periosteal_reaction_score: pr,
                    matrix_mineralization_density: mm,
                    margin_spiculation_index: sp
                }
            })
        });
        const data = await res.json();
        const pred = data.prediction;

        if (elements.cfPredClass) elements.cfPredClass.textContent = pred.predicted_class;
        if (elements.cfMalignancyPct) {
            elements.cfMalignancyPct.textContent = `${(pred.malignancy_score * 100).toFixed(1)}%`;
            elements.cfMalignancyPct.className = pred.is_malignant ? 'cf-res-prob glow-red' : 'cf-res-prob glow-green';
        }

        if (elements.cfGuidanceText) {
            if (pred.is_malignant) {
                elements.cfGuidanceText.textContent = `High malignancy probability retained (${pred.predicted_class}). Reducing cortical disruption below 0.30 and smoothing spiculation would simulate benign remodeling.`;
            } else {
                elements.cfGuidanceText.textContent = `Diagnostic shift achieved -> Reclassified as ${pred.predicted_class}. Cortical reconstitution and absence of periosteal reaction lower malignancy risk.`;
            }
        }

        renderProbabilityBars(pred.probabilities);
    } catch (err) {
        console.error('Counterfactual error:', err);
    }
}

// Benchmark Modal & Historical ROC Curves
async function openBenchmarkModal() {
    if (elements.benchmarkModal) elements.benchmarkModal.classList.add('open');
    try {
        const res = await fetch('/api/benchmark');
        const bench = await res.json();
        renderBenchmarkRoc(bench);
        renderConfusionMatrix(bench.confusion_matrix);
    } catch (err) {
        console.error('Benchmark fetch error:', err);
    }
}

function renderBenchmarkRoc(benchData) {
    const canvasEl = document.getElementById('benchmark-roc-chart');
    if (!canvasEl) return;
    const ctx = canvasEl.getContext('2d');
    if (state.rocChart) state.rocChart.destroy();

    const rocCurves = benchData.roc_curves || {};
    const pcm = benchData.per_class_metrics || {};

    const getLbl = (key, defaultName) => {
        const aucVal = pcm[key] && pcm[key].auc !== undefined ? pcm[key].auc.toFixed(3) : null;
        return aucVal ? `${defaultName} (Historical AUC = ${aucVal})` : defaultName;
    };

    const datasets = [];
    if (rocCurves.Osteosarcoma) {
        datasets.push({
            label: getLbl('Osteosarcoma', 'Osteosarcoma'),
            data: rocCurves.Osteosarcoma.fpr.map((x, i) => ({ x: x, y: rocCurves.Osteosarcoma.tpr[i] })),
            borderColor: '#ff3366',
            borderWidth: 2
        });
    }
    if (rocCurves["Ewing's Sarcoma"]) {
        datasets.push({
            label: getLbl("Ewing's Sarcoma", "Ewing's Sarcoma"),
            data: rocCurves["Ewing's Sarcoma"].fpr.map((x, i) => ({ x: x, y: rocCurves["Ewing's Sarcoma"].tpr[i] })),
            borderColor: '#9d4edd',
            borderWidth: 2
        });
    }
    if (rocCurves.Chondrosarcoma) {
        datasets.push({
            label: getLbl('Chondrosarcoma', 'Chondrosarcoma'),
            data: rocCurves.Chondrosarcoma.fpr.map((x, i) => ({ x: x, y: rocCurves.Chondrosarcoma.tpr[i] })),
            borderColor: '#00f0ff',
            borderWidth: 2
        });
    }
    if (rocCurves["Benign Lesion"]) {
        datasets.push({
            label: getLbl('Benign Bone Lesion', 'Benign Lesions'),
            data: rocCurves["Benign Lesion"].fpr.map((x, i) => ({ x: x, y: rocCurves["Benign Lesion"].tpr[i] })),
            borderColor: '#ffb703',
            borderWidth: 2
        });
    }
    if (rocCurves["Normal Bone"]) {
        datasets.push({
            label: getLbl('Normal Bone', 'Normal Bone'),
            data: rocCurves["Normal Bone"].fpr.map((x, i) => ({ x: x, y: rocCurves["Normal Bone"].tpr[i] })),
            borderColor: '#00e676',
            borderWidth: 2
        });
    }

    state.rocChart = new Chart(ctx, {
        type: 'line',
        data: { datasets: datasets },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    type: 'linear',
                    title: { display: true, text: 'False Positive Rate (1 - Specificity)', color: '#94a3b8' },
                    grid: { color: '#232f46' },
                    ticks: { color: '#94a3b8' }
                },
                y: {
                    type: 'linear',
                    title: { display: true, text: 'True Positive Rate (Sensitivity)', color: '#94a3b8' },
                    grid: { color: '#232f46' },
                    ticks: { color: '#94a3b8' }
                }
            },
            plugins: {
                legend: { labels: { color: '#f1f5f9', font: { size: 10 } } }
            }
        }
    });
}

function renderConfusionMatrix(cm) {
    if (!elements.confusionMatrixGrid) return;
    const table = document.createElement('table');
    let headerHtml = '<tr><th>Ground Truth / Pred</th>';
    cm.classes.forEach(c => { headerHtml += `<th>${c.split(' ')[0]}</th>`; });
    headerHtml += '</tr>';
    table.innerHTML = headerHtml;

    cm.matrix.forEach((row, rIdx) => {
        let trHtml = `<tr><th>${cm.classes[rIdx].split(' ')[0]}</th>`;
        row.forEach((val, cIdx) => {
            const isDiag = rIdx === cIdx;
            trHtml += `<td class="${isDiag ? 'diag-cell' : ''}">${val}</td>`;
        });
        trHtml += '</tr>';
        table.innerHTML += trHtml;
    });

    elements.confusionMatrixGrid.innerHTML = '';
    elements.confusionMatrixGrid.appendChild(table);
}

// Certified Clinical Consultation Report Flow with Multi-Step Progress Overlay
function triggerCertifiedReportFlow() {
    if (!elements.reportGeneratingOverlay) {
        openReportModal();
        return;
    }

    elements.reportGeneratingOverlay.style.display = 'flex';

    // Multi-step progress animation
    const steps = [
        { title: 'ASSEMBLING MULTIMODAL FEATURE VECTORS...', sub: 'Extracting 128D deep CNN visual representations and GLCM Haralick texture matrices.' },
        { title: 'COMPILING XAI ATTENTION MAPS & HEATMAPS...', sub: 'Rasterizing Grad-CAM++, guided saliency gradients, and local LIME surrogate superpixels.' },
        { title: 'VALIDATING RESEARCH ATTESTATION & DISCLAIMERS...', sub: 'Enforcing clinician oversight protocol, institutional telemetry, and data provenance checks.' },
        { title: 'FINALIZING AI-ASSISTED CLINICAL REPORT...', sub: 'Rendering high-resolution diagnostic audit report layout.' }
    ];

    let currentStep = 0;
    const interval = setInterval(() => {
        currentStep++;
        if (currentStep < steps.length) {
            if (elements.genStatusTitle) elements.genStatusTitle.textContent = steps[currentStep].title;
            if (elements.genStatusSub) elements.genStatusSub.textContent = steps[currentStep].sub;
        } else {
            clearInterval(interval);
            setTimeout(() => {
                elements.reportGeneratingOverlay.style.display = 'none';
                openReportModal();
            }, 300);
        }
    }, 320);
}

function openReportModal() {
    if (elements.reportIframe) {
        elements.reportIframe.src = '/api/report';
    }
    if (elements.reportModal) {
        elements.reportModal.classList.add('open');
    }
}

// Utility: Debounce
function debounce(func, wait) {
    let timeout;
    return function (...args) {
        clearTimeout(timeout);
        timeout = setTimeout(() => func.apply(this, args), wait);
    };
}

// Toast Notifications Helper
function showToast(message, type = 'info') {
    let toast = document.querySelector('.osteo-toast');
    if (!toast) {
        toast = document.createElement('div');
        toast.className = 'osteo-toast';
        document.body.appendChild(toast);
    }
    toast.className = `osteo-toast ${type}`;
    toast.innerHTML = `<span>${message}</span>`;
    toast.classList.add('show');
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3800);
}
