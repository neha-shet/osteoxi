/**
 * OsteoXAI Clinical Diagnostic PACS Workstation Controller
 * Manages DICOM/Medical imaging canvas, XAI layer blending, SHAP charts,
 * live Counterfactual simulator, and clinical report generation.
 */

// State Management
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
    contrast: 100, // Window
    brightness: 0, // Level
    isDragging: false,
    dragStartX: 0,
    dragStartY: 0,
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

// DOM Elements
const elements = {
    casesList: document.getElementById('cases-list'),
    dropzone: document.getElementById('dropzone'),
    fileInput: document.getElementById('file-input'),
    canvas: document.getElementById('medical-canvas'),
    ctx: document.getElementById('medical-canvas').getContext('2d'),
    layerBtns: document.querySelectorAll('.layer-btn'),
    layerOpacity: document.getElementById('layer-opacity'),
    opacityVal: document.getElementById('opacity-val'),
    colormapSelect: document.getElementById('colormap-select'),
    contrastSlider: document.getElementById('contrast-slider'),
    brightnessSlider: document.getElementById('brightness-slider'),
    windowVal: document.getElementById('window-val'),
    levelVal: document.getElementById('level-val'),
    btnZoomIn: document.getElementById('btn-zoom-in'),
    btnZoomOut: document.getElementById('btn-zoom-out'),
    btnResetView: document.getElementById('btn-reset-view'),
    hudCaseId: document.getElementById('hud-case-id'),
    hudActiveLayer: document.getElementById('hud-active-layer'),
    hudZoom: document.getElementById('hud-zoom'),
    // Patient Telemetry
    patientAgeSex: document.getElementById('patient-age-sex'),
    patientSite: document.getElementById('patient-site'),
    patientHistory: document.getElementById('patient-history'),
    patientLabs: document.getElementById('patient-labs'),
    // Diagnosis & Staging
    diagnosisName: document.getElementById('diagnosis-name'),
    confidenceNumber: document.getElementById('confidence-number'),
    mstsStageVal: document.getElementById('msts-stage-val'),
    uncertaintyVal: document.getElementById('uncertainty-val'),
    urgencyBadge: document.getElementById('urgency-badge'),
    probabilitiesContainer: document.getElementById('probabilities-container'),
    shapDriversList: document.getElementById('shap-drivers-list'),
    // Bottom Suite
    suiteTabBtns: document.querySelectorAll('.suite-tab-btn'),
    suiteTabContents: document.querySelectorAll('.suite-tab-content'),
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
    conceptsSummaryGrid: document.getElementById('concepts-summary-grid'),
    // Modals
    btnBenchmarkModal: document.getElementById('btn-benchmark-modal'),
    benchmarkModal: document.getElementById('benchmark-modal'),
    btnCloseBenchmark: document.getElementById('btn-close-benchmark'),
    btnExportReport: document.getElementById('btn-export-report'),
    reportModal: document.getElementById('report-modal'),
    btnCloseReport: document.getElementById('btn-close-report'),
    reportIframe: document.getElementById('report-iframe'),
    btnPrintReportFrame: document.getElementById('btn-print-report-frame'),
    confusionMatrixGrid: document.getElementById('confusion-matrix-grid')
};

// Initialize Application
document.addEventListener('DOMContentLoaded', () => {
    initEventListeners();
    fetchClinicalCases();
});

// Event Listeners Setup
function initEventListeners() {
    // Layer Toggles
    elements.layerBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            elements.layerBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            state.activeLayer = btn.dataset.layer;
            elements.hudActiveLayer.textContent = `LAYER: ${btn.textContent.trim().toUpperCase()}`;
            renderCanvas();
        });
    });

    // Opacity Slider
    elements.layerOpacity.addEventListener('input', (e) => {
        state.layerOpacity = parseInt(e.target.value) / 100.0;
        elements.opacityVal.textContent = `${e.target.value}%`;
        renderCanvas();
    });

    // Colormap Filter
    elements.colormapSelect.addEventListener('change', (e) => {
        state.colormap = e.target.value;
        renderCanvas();
    });

    // Window / Level Sliders
    elements.contrastSlider.addEventListener('input', (e) => {
        state.contrast = parseInt(e.target.value);
        elements.windowVal.textContent = state.contrast;
        renderCanvas();
    });
    elements.brightnessSlider.addEventListener('input', (e) => {
        state.brightness = parseInt(e.target.value);
        elements.levelVal.textContent = state.brightness;
        renderCanvas();
    });

    // Zoom & Pan
    elements.btnZoomIn.addEventListener('click', () => {
        state.zoom = Math.min(3.0, state.zoom + 0.2);
        updateZoomHud();
        renderCanvas();
    });
    elements.btnZoomOut.addEventListener('click', () => {
        state.zoom = Math.max(0.6, state.zoom - 0.2);
        updateZoomHud();
        renderCanvas();
    });
    elements.btnResetView.addEventListener('click', () => {
        state.zoom = 1.0;
        state.panX = 0;
        state.panY = 0;
        state.contrast = 100;
        state.brightness = 0;
        elements.contrastSlider.value = 100;
        elements.brightnessSlider.value = 0;
        elements.windowVal.textContent = '100';
        elements.levelVal.textContent = '0';
        updateZoomHud();
        renderCanvas();
    });

    // Canvas Pan dragging
    elements.canvas.addEventListener('mousedown', (e) => {
        state.isDragging = true;
        state.dragStartX = e.clientX - state.panX;
        state.dragStartY = e.clientY - state.panY;
    });
    window.addEventListener('mousemove', (e) => {
        if (!state.isDragging) return;
        state.panX = e.clientX - state.dragStartX;
        state.panY = e.clientY - state.dragStartY;
        renderCanvas();
    });
    window.addEventListener('mouseup', () => { state.isDragging = false; });

    // Drag & Drop Upload
    elements.dropzone.addEventListener('click', () => elements.fileInput.click());
    elements.fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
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
            handleFileUpload(e.dataTransfer.files[0]);
        }
    });

    // Suite Tabs
    elements.suiteTabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            elements.suiteTabBtns.forEach(b => b.classList.remove('active'));
            elements.suiteTabContents.forEach(c => c.classList.remove('active'));
            btn.classList.add('active');
            const target = document.getElementById(btn.dataset.tab);
            if (target) target.classList.add('active');
        });
    });

    // Counterfactual Slider Real-Time Events
    const cfSliders = [
        elements.cfSliderCortical,
        elements.cfSliderPeriosteal,
        elements.cfSliderMineral,
        elements.cfSliderSpic
    ];
    cfSliders.forEach(slider => {
        slider.addEventListener('input', debounce(triggerCounterfactualUpdate, 150));
    });
    elements.btnResetCf.addEventListener('click', resetCounterfactualSliders);

    // Modals
    elements.btnBenchmarkModal.addEventListener('click', openBenchmarkModal);
    elements.btnCloseBenchmark.addEventListener('click', () => elements.benchmarkModal.classList.remove('open'));
    elements.btnExportReport.addEventListener('click', openReportModal);
    elements.btnCloseReport.addEventListener('click', () => elements.reportModal.classList.remove('open'));
    elements.btnPrintReportFrame.addEventListener('click', () => {
        elements.reportIframe.contentWindow.print();
    });

    window.addEventListener('click', (e) => {
        if (e.target === elements.benchmarkModal) elements.benchmarkModal.classList.remove('open');
        if (e.target === elements.reportModal) elements.reportModal.classList.remove('open');
    });
}

function updateZoomHud() {
    elements.hudZoom.textContent = `ZOOM: ${Math.round(state.zoom * 100)}%`;
}

// Fetch Cases List from API
async function fetchClinicalCases() {
    try {
        const res = await fetch('/api/cases');
        const data = await res.json();
        state.cases = data.cases;
        renderCasesList();
        if (state.cases.length > 0) {
            selectCase(state.cases[0].id);
        }
    } catch (err) {
        console.error('Error fetching clinical cases:', err);
        elements.casesList.innerHTML = `<div class="loading-state">Failed to connect to OsteoXAI backend.</div>`;
    }
}

// Render Cases in Sidebar
function renderCasesList() {
    elements.casesList.innerHTML = '';
    state.cases.forEach((c) => {
        const card = document.createElement('div');
        card.className = `case-item-card ${c.id === state.activeCaseId ? 'active' : ''}`;
        card.dataset.id = c.id;
        
        let badgeColor = '#ff3366';
        if (c.category === 'Normal Bone') badgeColor = '#00e676';
        else if (c.category.includes('Benign')) badgeColor = '#ffb703';

        card.innerHTML = `
            <img src="${c.thumbnail_b64}" class="case-thumb" alt="${c.title}" />
            <div class="case-details">
                <div class="case-card-title">${c.id}</div>
                <div class="case-card-category" style="color: ${badgeColor};">${c.category}</div>
                <div class="case-card-site">${c.patient.site}</div>
            </div>
        `;
        card.addEventListener('click', () => selectCase(c.id));
        elements.casesList.appendChild(card);
    });
}

// Select Case and Trigger Full AI Diagnostic Analysis
async function selectCase(caseId) {
    state.activeCaseId = caseId;
    renderCasesList();
    elements.hudCaseId.textContent = caseId;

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
        showToast('Error analyzing clinical case. Please check network connection.', 'error');
    }
}

// Handle Custom Upload
async function handleFileUpload(file) {
    if (!file.type.startsWith('image/') && !file.name.match(/\.(png|jpe?g|bmp|webp|tiff?|dcm)$/i)) {
        showToast('Please upload a valid radiological image (PNG, JPG, DICOM).', 'error');
        return;
    }

    showToast(`Analyzing ${file.name}...`, 'info');
    const formData = new FormData();
    formData.append('file', file);

    try {
        elements.hudCaseId.textContent = file.name.substring(0, 16);
        const res = await fetch('/api/analyze', {
            method: 'POST',
            body: formData
        });
        if (!res.ok) {
            const errData = await res.json().catch(() => ({}));
            const errMsg = errData.detail || `Scanning Failed: X-ray image could not be detected.`;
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
        showToast(`Diagnosis Complete: ${data.diagnosis.predicted_class} (${(data.diagnosis.confidence * 100).toFixed(1)}%)`, 'success');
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
        elements.ctx.fillText('X-ray image could not be detected.', w / 2, h / 2 + 15);

        elements.ctx.fillStyle = '#94a3b8';
        elements.ctx.font = '12px Inter, sans-serif';
        elements.ctx.fillText('Please upload a plain bone X-ray radiograph.', w / 2, h / 2 + 40);
    }

    // Reset Diagnosis & Staging Panels
    elements.diagnosisName.textContent = 'X-ray image could not be detected';
    elements.diagnosisName.style.color = '#ff3366';
    elements.confidenceNumber.textContent = '0.0%';
    elements.mstsStageVal.textContent = 'N/A (Non-Radiological File)';
    elements.uncertaintyVal.textContent = '100.0%';
    elements.urgencyBadge.textContent = 'INVALID INPUT';
    elements.urgencyBadge.style.backgroundColor = 'rgba(255, 51, 102, 0.2)';
    elements.urgencyBadge.style.color = '#ff3366';
    elements.urgencyBadge.style.borderColor = '#ff3366';

    // Reset Patient Information
    elements.patientAgeSex.textContent = 'N/A';
    elements.patientSite.textContent = 'Invalid / Non-X-Ray Upload';
    elements.patientHistory.textContent = 'Scanning aborted. The uploaded file is not a valid plain musculoskeletal bone radiograph.';
    elements.patientLabs.textContent = 'Scanning Aborted';

    // Reset Probability Bars & SHAP Drivers
    elements.probabilitiesContainer.innerHTML = `
        <div style="color: #ff3366; padding: 14px; font-size: 13px; text-align: center; border: 1px dashed rgba(255,51,102,0.4); border-radius: 8px; background: rgba(255,51,102,0.05); margin-top: 10px;">
            ⚠️ <strong>Scanning Failed:</strong> X-ray image could not be detected.<br><span style="color: #94a3b8; font-size: 12px;">Only plain musculoskeletal radiographs can be processed.</span>
        </div>
    `;
    elements.shapDriversList.innerHTML = '';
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
        if (state.activeLayer === 'grad_cam_pp') renderCanvas();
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

// Canvas Rendering Pipeline with Real-time Filters & Layer Blending
function renderCanvas() {
    const canvas = elements.canvas;
    const ctx = elements.ctx;
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    ctx.save();
    // Apply pan & zoom
    ctx.translate(canvas.width / 2 + state.panX, canvas.height / 2 + state.panY);
    ctx.scale(state.zoom, state.zoom);
    ctx.translate(-canvas.width / 2, -canvas.height / 2);

    // Apply Contrast / Brightness & Invert filter
    let filterStr = `contrast(${state.contrast}%) brightness(${100 + state.brightness}%)`;
    if (state.colormap === 'invert') {
        filterStr += ` invert(100%)`;
    }
    ctx.filter = filterStr;

    // 1. Draw Raw Bone Scan Base
    if (imageCache.raw && imageCache.raw.complete) {
        ctx.drawImage(imageCache.raw, 0, 0, canvas.width, canvas.height);
    }

    ctx.filter = 'none'; // Reset filter for overlays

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

    ctx.restore();
}

// Populate Diagnostic Data & Charts
function populateDiagnosticsUI(data) {
    const p = data.case_meta.patient;
    elements.patientAgeSex.textContent = `${p.age} Y / ${p.gender}`;
    elements.patientSite.textContent = p.site;
    elements.patientHistory.textContent = p.history;
    elements.patientLabs.textContent = p.labs || 'Not specified';

    // Diagnostic Card
    const diag = data.diagnosis;
    elements.diagnosisName.textContent = diag.predicted_class;
    elements.confidenceNumber.textContent = `${(diag.confidence * 100).toFixed(1)}%`;
    elements.mstsStageVal.textContent = diag.msts_stage;
    elements.uncertaintyVal.textContent = `${(diag.uncertainty * 100).toFixed(1)}% (Calibrated Entropy)`;

    // Urgency Badge
    if (diag.is_malignant) {
        elements.urgencyBadge.className = 'urgency-badge critical';
        elements.urgencyBadge.textContent = 'CRITICAL ONCOLOGY';
    } else if (diag.predicted_class.includes('Benign')) {
        elements.urgencyBadge.className = 'urgency-badge high';
        elements.urgencyBadge.textContent = 'MODERATE / BENIGN';
    } else {
        elements.urgencyBadge.className = 'urgency-badge routine';
        elements.urgencyBadge.textContent = 'ROUTINE HEALTHY';
    }

    // Probability Bars
    renderProbabilityBars(diag.probabilities);

    // SHAP Waterfall Bar Chart
    renderShapChart(data.xai.shap);

    // SHAP Key Drivers List
    renderShapDriversList(data.xai.shap);

    // Radiomics Radar Profile
    renderRadiomicsRadar(data.radiomics);

    // MSK Concept Rules
    renderConceptRules(data.xai.clinical_concepts);

    // Sync Counterfactual Baseline Sliders
    syncCounterfactualBaseline(data.radiomics, diag);
}

// Render Probability Bars
function renderProbabilityBars(probs) {
    elements.probabilitiesContainer.innerHTML = '';
    for (const [cls, val] of Object.entries(probs)) {
        const pct = (val * 100).toFixed(1);
        let color = '#ff3366';
        if (cls === 'Normal Bone') color = '#00e676';
        else if (cls.includes('Benign')) color = '#ffb703';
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
    const ctx = document.getElementById('shap-bar-chart').getContext('2d');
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
    const ctx = document.getElementById('radiomics-radar-chart').getContext('2d');
    
    // Normalize 6 core features to 0..1 scale for visual comparison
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
    elements.cfSliderCortical.value = rad.cortical_disruption_index;
    elements.cfValCortical.textContent = rad.cortical_disruption_index;

    elements.cfSliderPeriosteal.value = rad.periosteal_reaction_score;
    elements.cfValPeriosteal.textContent = rad.periosteal_reaction_score;

    elements.cfSliderMineral.value = rad.matrix_mineralization_density;
    elements.cfValMineral.textContent = rad.matrix_mineralization_density;

    elements.cfSliderSpic.value = rad.margin_spiculation_index;
    elements.cfValSpic.textContent = rad.margin_spiculation_index;

    elements.cfPredClass.textContent = diag.predicted_class;
    elements.cfMalignancyPct.textContent = `${(diag.malignancy_score * 100).toFixed(1)}%`;
    elements.cfMalignancyPct.className = diag.is_malignant ? 'cf-res-prob glow-red' : 'cf-res-prob glow-green';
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

    elements.cfValCortical.textContent = cd.toFixed(2);
    elements.cfValPeriosteal.textContent = pr.toFixed(2);
    elements.cfValMineral.textContent = mm.toFixed(2);
    elements.cfValSpic.textContent = sp.toFixed(2);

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

        elements.cfPredClass.textContent = pred.predicted_class;
        elements.cfMalignancyPct.textContent = `${(pred.malignancy_score * 100).toFixed(1)}%`;
        elements.cfMalignancyPct.className = pred.is_malignant ? 'cf-res-prob glow-red' : 'cf-res-prob glow-green';

        // Synchronize main diagnostic telemetry
        if (elements.diagnosisName) elements.diagnosisName.textContent = pred.predicted_class;
        if (elements.confidenceNumber) elements.confidenceNumber.textContent = `${(pred.confidence * 100).toFixed(1)}%`;
        if (elements.mstsStageVal) elements.mstsStageVal.textContent = pred.msts_stage;
        if (elements.uncertaintyVal) elements.uncertaintyVal.textContent = `${(pred.uncertainty * 100).toFixed(1)}%`;
        if (elements.urgencyBadge) {
            elements.urgencyBadge.textContent = pred.clinical_urgency;
            elements.urgencyBadge.className = `urgency-badge ${pred.is_malignant ? 'critical' : 'routine'}`;
        }

        if (pred.is_malignant) {
            elements.cfGuidanceText.textContent = `High malignancy probability retained (${pred.predicted_class}). Reducing cortical disruption below 0.30 and smoothing spiculation simulates benign remodeling.`;
        } else {
            elements.cfGuidanceText.textContent = `Diagnostic shift achieved -> Reclassified as ${pred.predicted_class}. Cortical reconstitution and absence of periosteal reaction lower malignancy risk.`;
        }

        renderProbabilityBars(pred.probabilities);
    } catch (err) {
        console.error('Counterfactual error:', err);
    }
}

// Benchmark Modal & ROC Curves
async function openBenchmarkModal() {
    elements.benchmarkModal.classList.add('open');
    try {
        const res = await fetch('/api/benchmark');
        const bench = await res.json();
        renderBenchmarkRoc(bench.roc_curves);
        renderConfusionMatrix(bench.confusion_matrix);
    } catch (err) {
        console.error('Benchmark fetch error:', err);
    }
}

function renderBenchmarkRoc(rocCurves) {
    const ctx = document.getElementById('benchmark-roc-chart').getContext('2d');
    if (state.rocChart) state.rocChart.destroy();

    const datasets = [
        {
            label: 'Osteosarcoma (AUC = 0.981)',
            data: rocCurves.Osteosarcoma.fpr.map((x, i) => ({ x: x, y: rocCurves.Osteosarcoma.tpr[i] })),
            borderColor: '#ff3366',
            borderWidth: 2
        },
        {
            label: "Ewing's Sarcoma (AUC = 0.964)",
            data: rocCurves["Ewing's Sarcoma"].fpr.map((x, i) => ({ x: x, y: rocCurves["Ewing's Sarcoma"].tpr[i] })),
            borderColor: '#9d4edd',
            borderWidth: 2
        },
        {
            label: 'Chondrosarcoma (AUC = 0.958)',
            data: rocCurves.Chondrosarcoma.fpr.map((x, i) => ({ x: x, y: rocCurves.Chondrosarcoma.tpr[i] })),
            borderColor: '#00f0ff',
            borderWidth: 2
        },
        {
            label: 'Benign Lesions (AUC = 0.970)',
            data: rocCurves["Benign Lesion"].fpr.map((x, i) => ({ x: x, y: rocCurves["Benign Lesion"].tpr[i] })),
            borderColor: '#ffb703',
            borderWidth: 2
        },
        {
            label: 'Normal Bone (AUC = 0.989)',
            data: rocCurves["Normal Bone"].fpr.map((x, i) => ({ x: x, y: rocCurves["Normal Bone"].tpr[i] })),
            borderColor: '#00e676',
            borderWidth: 2
        }
    ];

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

// Report Modal
function openReportModal() {
    elements.reportIframe.src = '/api/report';
    elements.reportModal.classList.add('open');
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
