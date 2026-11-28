import os

storyboard_css = """/* ==========================================================================
   AUTHORITATIVE STORYBOARD VISUAL ALIGNMENT (MEDIA_1791050853412 & 1791050853504)
   ========================================================================== */

/* --- GLOBAL STORYBOARD RULES & HEADER --- */
.global-walkthrough-nav {
    display: none !important;
}

.storyboard-header-links {
    display: flex !important;
    align-items: center !important;
    gap: 28px !important;
}

.sb-nav-link {
    font-family: var(--font-sans) !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    letter-spacing: 0.18em !important;
    color: rgba(255, 255, 255, 0.7) !important;
    text-decoration: none !important;
    text-transform: uppercase !important;
    transition: color 0.2s ease !important;
}

.sb-nav-link:hover {
    color: #ffffff !important;
}

.sb-upload-link {
    color: #ef4444 !important;
}

.cinematic-header .header-actions .btn-header,
.cinematic-header .header-actions .research-status-pill,
.cinematic-header .header-actions .status-indicator-pill {
    opacity: 0.4 !important;
    transition: opacity 0.2s ease !important;
}

.cinematic-header .header-actions:hover .btn-header,
.cinematic-header .header-actions:hover .research-status-pill,
.cinematic-header .header-actions:hover .status-indicator-pill {
    opacity: 1 !important;
}

/* Chapter Rail: Vertical Minimal Strip with Red Accent */
.chapter-nav-rail {
    position: fixed !important;
    right: 48px !important;
    top: 50% !important;
    transform: translateY(-50%) !important;
    z-index: 100 !important;
    display: flex !important;
    flex-direction: column !important;
    gap: 16px !important;
    font-family: var(--font-mono) !important;
}

.chapter-nav-item {
    font-size: 12px !important;
    color: rgba(255, 255, 255, 0.3) !important;
    display: flex !important;
    align-items: center !important;
    gap: 6px !important;
}

.chapter-nav-item.active {
    color: #ef4444 !important;
    font-weight: 700 !important;
}

.chapter-nav-item.active .chapter-num::before {
    content: "" !important;
    display: inline-block !important;
    width: 2px !important;
    height: 12px !important;
    background: #ef4444 !important;
    box-shadow: 0 0 8px #ef4444 !important;
    margin-right: 6px !important;
    vertical-align: middle !important;
}

/* --- 1. SCENE 01 (INTRO — THE VOID) --- */
#scene-01-void .hero-cta-group,
#scene-01-void .editorial-lead,
#scene-01-void .stage-kicker,
#scene-01-void .hero-scroll-indicator {
    display: none !important;
}

#scene-01-void .cinematic-hero-monolith {
    max-width: 580px !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
}

#scene-01-void .storyboard-brand-header {
    font-family: var(--font-serif) !important;
    font-size: 26px !important;
    letter-spacing: 0.16em !important;
    color: #ffffff !important;
    margin-bottom: 24px !important;
}

#scene-01-void .storyboard-hero-title {
    border-left: 2px solid #ef4444 !important;
    padding-left: 28px !important;
    font-family: var(--font-serif) !important;
    font-size: 54px !important;
    line-height: 1.05 !important;
    letter-spacing: -0.01em !important;
    color: #ffffff !important;
    margin: 20px 0 28px 0 !important;
}

#scene-01-void .storyboard-hero-sub {
    font-family: var(--font-sans) !important;
    font-size: 18px !important;
    font-weight: 700 !important;
    letter-spacing: 0.2em !important;
    color: #ffffff !important;
    padding-left: 30px !important;
}

#scene-01-void .storyboard-hero-sub .red-word {
    color: #ef4444 !important;
    text-shadow: 0 0 24px rgba(239, 68, 68, 0.6) !important;
}

/* --- 2. SCENE 02 (THE HUMAN FRAMEWORK) --- */
#scene-02-framework .framework-hotspots-grid,
#scene-02-framework .framework-metrics-row,
#scene-02-framework .stage-kicker {
    display: none !important;
}

#scene-02-framework .framework-content-card {
    max-width: 480px !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
}

#scene-02-framework .editorial-title {
    font-family: var(--font-serif) !important;
    font-size: 56px !important;
    line-height: 1.05 !important;
    color: #ffffff !important;
    margin-bottom: 20px !important;
}

#scene-02-framework .editorial-lead {
    font-size: 15px !important;
    line-height: 1.6 !important;
    color: rgba(255, 255, 255, 0.55) !important;
    max-width: 400px !important;
}

/* Spatial Bone Chips in Scene 02 */
.spatial-bone-chip {
    font-family: var(--font-mono) !important;
    font-size: 11px !important;
    letter-spacing: 0.14em !important;
    color: rgba(255, 255, 255, 0.85) !important;
    background: rgba(10, 14, 20, 0.75) !important;
    border: 1px solid rgba(56, 189, 248, 0.35) !important;
    border-radius: 4px !important;
    padding: 4px 10px !important;
    backdrop-filter: blur(12px) !important;
}

/* --- 3. SCENE 03 (ANATOMICAL DISCOVERY) --- */
#scene-03-discovery .discovery-telemetry-box,
#scene-03-discovery .discovery-region-selector,
#scene-03-discovery #btn-scene03-guide-tour,
#scene-03-discovery .discovery-hint,
#scene-03-discovery .stage-kicker {
    display: none !important;
}

#scene-03-discovery .discovery-content-card {
    max-width: 460px !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
}

#scene-03-discovery .editorial-title {
    border-left: 2px solid #ef4444 !important;
    padding-left: 24px !important;
    font-family: var(--font-serif) !important;
    font-size: 52px !important;
    line-height: 1.05 !important;
    color: #ffffff !important;
    margin-bottom: 18px !important;
}

#scene-03-discovery .editorial-lead {
    font-size: 14px !important;
    color: rgba(255, 255, 255, 0.55) !important;
    line-height: 1.5 !important;
    margin-bottom: 24px !important;
    padding-left: 26px !important;
    max-width: 360px !important;
}

#scene-03-discovery .discovery-actions {
    padding-left: 26px !important;
}

#scene-03-discovery #btn-enter-lesion-mode {
    background: rgba(14, 18, 24, 0.7) !important;
    border: 1px solid #ef4444 !important;
    box-shadow: 0 0 20px rgba(239, 68, 68, 0.4) !important;
    border-radius: 6px !important;
    padding: 10px 24px !important;
    color: #ffffff !important;
    font-family: var(--font-sans) !important;
    font-size: 11px !important;
    letter-spacing: 0.16em !important;
    cursor: pointer !important;
}

/* --- 4. SCENE 04 (DEDICATED UPLOAD WORKSTATION INTAKE — MEDIA 1791050853412) --- */
#scene-04-upload {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    min-height: 100vh !important;
    padding: 60px 40px !important;
}

#scene-04-upload .cinematic-workstation-upload-card {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    max-width: 960px !important;
    width: 100% !important;
    margin: 0 auto !important;
}

.storyboard-panel04-topbar {
    display: flex !important;
    flex-direction: column !important;
    margin-bottom: 24px !important;
    margin-left: 54px !important;
}

.panel04-kicker {
    font-family: var(--font-sans) !important;
    font-size: 19px !important;
    font-weight: 500 !important;
    color: #ffffff !important;
    letter-spacing: 0.02em !important;
}

.panel04-brand {
    font-family: var(--font-serif) !important;
    font-size: 22px !important;
    letter-spacing: 0.12em !important;
    color: rgba(255, 255, 255, 0.9) !important;
    margin-top: 4px !important;
}

.panel04-layout-container {
    display: flex !important;
    align-items: center !important;
    gap: 28px !important;
}

.panel04-index-rail {
    display: flex !important;
    flex-direction: column !important;
    gap: 16px !important;
    font-size: 13px !important;
    color: rgba(255, 255, 255, 0.35) !important;
    width: 32px !important;
}

.panel04-index-rail .p04-num.active {
    color: #ef4444 !important;
    font-weight: 700 !important;
    display: flex !important;
    align-items: center !important;
    gap: 6px !important;
}

.p04-active-bar {
    width: 2px !important;
    height: 14px !important;
    background: #ef4444 !important;
    box-shadow: 0 0 8px #ef4444 !important;
    display: inline-block !important;
}

#scene-04-upload .preview-card-header,
#scene-04-upload .preview-telemetry-grid,
#scene-04-upload .benchmark-presets-wrapper,
#scene-04-upload .intake-action-row,
#scene-04-upload .transition-narrative-card,
#scene-04-upload .analysis-stepper-wrap {
    display: none !important;
}

#scene-04-upload .workstation-intake-dual-grid {
    display: grid !important;
    grid-template-columns: 460px 340px !important;
    gap: 28px !important;
    align-items: center !important;
    justify-content: center !important;
}

#scene-04-upload .medical-dropzone {
    background: rgba(14, 18, 24, 0.88) !important;
    backdrop-filter: blur(28px) !important;
    -webkit-backdrop-filter: blur(28px) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 18px !important;
    padding: 28px 32px 32px 32px !important;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.85) !important;
    min-height: 400px !important;
    box-sizing: border-box !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: space-between !important;
}

.dropzone-inner-title {
    font-family: var(--font-sans) !important;
    font-size: 20px !important;
    font-weight: 500 !important;
    color: #ffffff !important;
    margin-bottom: 20px !important;
    text-align: left !important;
}

#scene-04-upload .dropzone-reticle {
    width: 100% !important;
    height: auto !important;
    min-height: 180px !important;
    box-sizing: border-box !important;
    border: 1px dashed rgba(255, 255, 255, 0.22) !important;
    border-radius: 12px !important;
    padding: 30px 20px !important;
    background: rgba(255, 255, 255, 0.02) !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 14px !important;
}

.dropzone-cloud-icon svg {
    stroke: rgba(255, 255, 255, 0.75) !important;
    width: 44px !important;
    height: 44px !important;
}

#scene-04-upload .dropzone-text-group {
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    text-align: center !important;
    white-space: nowrap !important;
}

#scene-04-upload .dropzone-primary-text {
    font-family: var(--font-sans) !important;
    font-size: 14px !important;
    color: rgba(255, 255, 255, 0.85) !important;
    display: block !important;
}

#scene-04-upload .dropzone-sub-text {
    font-family: var(--font-sans) !important;
    font-size: 13px !important;
    color: rgba(255, 255, 255, 0.45) !important;
    display: block !important;
    margin-top: 4px !important;
}

#scene-04-upload .btn-upload-red-glow {
    background: linear-gradient(180deg, #991b1b, #7f1d1d) !important;
    border: 1px solid #ef4444 !important;
    box-shadow: 0 0 25px rgba(239, 68, 68, 0.45) !important;
    border-radius: 8px !important;
    padding: 14px 28px !important;
    font-family: var(--font-sans) !important;
    font-size: 12px !important;
    font-weight: 700 !important;
    letter-spacing: 0.18em !important;
    color: #ffffff !important;
    margin-top: 20px !important;
    cursor: pointer !important;
    width: 100% !important;
    text-transform: uppercase !important;
    transition: all 0.25s ease !important;
}

#scene-04-upload .btn-upload-red-glow:hover {
    box-shadow: 0 0 36px rgba(239, 68, 68, 0.75) !important;
    transform: translateY(-1px) !important;
}

#scene-04-upload .dropzone-format-info {
    font-size: 12px !important;
    color: rgba(255, 255, 255, 0.45) !important;
    margin-top: 14px !important;
    text-align: left !important;
    letter-spacing: 0.04em !important;
}

#scene-04-upload .intake-preview-card {
    background: rgba(14, 18, 24, 0.88) !important;
    backdrop-filter: blur(28px) !important;
    -webkit-backdrop-filter: blur(28px) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 18px !important;
    padding: 10px !important;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.85) !important;
    height: 430px !important;
    box-sizing: border-box !important;
    position: relative !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
}

#scene-04-upload .preview-thumbnail-frame {
    width: 100% !important;
    height: 100% !important;
    border-radius: 12px !important;
    overflow: hidden !important;
    position: relative !important;
}

#scene-04-upload .preview-thumbnail-frame img {
    width: 100% !important;
    height: 100% !important;
    object-fit: cover !important;
}

#scene-04-upload .preview-check-badge {
    position: absolute !important;
    top: 18px !important;
    right: 18px !important;
    width: 32px !important;
    height: 32px !important;
    border-radius: 50% !important;
    background: rgba(14, 18, 24, 0.9) !important;
    border: 1.5px solid rgba(255, 255, 255, 0.45) !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    color: #ffffff !important;
    z-index: 10 !important;
}

/* --- 5. SCENE 05 (X-RAY — THE EVIDENCE) --- */
#scene-05-xray .workstation-presets-strip,
#scene-05-xray .workstation-header-actions,
#scene-05-xray .stage-kicker,
#scene-05-xray #pacs-split-slider {
    display: none !important;
}

#scene-05-xray .workstation-protagonist-card {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
}

#scene-05-xray .editorial-title {
    font-family: var(--font-serif) !important;
    font-size: 52px !important;
    line-height: 1.05 !important;
    color: #ffffff !important;
    margin-bottom: 14px !important;
}

#scene-05-xray .editorial-lead {
    font-size: 15px !important;
    color: rgba(255, 255, 255, 0.55) !important;
    line-height: 1.6 !important;
    max-width: 440px !important;
    margin-bottom: 24px !important;
}

#scene-05-xray .pacs-viewer-stage {
    height: 600px !important;
    border-radius: 12px !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
}

/* --- 6. SCENE 06 (ANALYSIS — MODEL PREDICTION) --- */
#scene-06-prediction .telemetry-chips-row,
#scene-06-prediction .risk-aggregate-box,
#scene-06-prediction .spatial-hud-radar,
#scene-06-prediction #hud-connector-svg,
#scene-06-prediction .dist-action-hint,
#scene-06-prediction .ensemble-meta-tag,
#scene-06-prediction .pred-header-bar,
#scene-06-prediction .preset-ref-card,
#scene-06-prediction .stage-kicker,
#scene-06-prediction .prob-badge {
    display: none !important;
}

#scene-06-prediction .cinematic-telemetry-card {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    max-width: 1260px !important;
    margin: 0 auto !important;
}

#scene-06-prediction .telemetry-grid {
    display: grid !important;
    grid-template-columns: 480px 480px !important;
    gap: 56px !important;
    align-items: center !important;
    justify-content: center !important;
}

#scene-06-prediction .editorial-title {
    font-family: var(--font-serif) !important;
    font-size: 44px !important;
    line-height: 1.1 !important;
    color: #ffffff !important;
    margin-bottom: 16px !important;
}

#scene-06-prediction .prediction-monolith {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    margin-bottom: 24px !important;
}

#scene-06-prediction .pred-confidence-badge {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    font-family: var(--font-serif) !important;
    font-size: 46px !important;
    font-weight: 700 !important;
    color: #ef4444 !important;
    text-shadow: 0 0 28px rgba(239, 68, 68, 0.55) !important;
    display: block !important;
    margin-bottom: 24px !important;
}

#scene-06-prediction .dist-title {
    font-family: var(--font-mono) !important;
    font-size: 11px !important;
    letter-spacing: 0.16em !important;
    color: rgba(255, 255, 255, 0.45) !important;
    display: block !important;
    margin-bottom: 16px !important;
}

#scene-06-prediction .probability-stack {
    display: flex !important;
    flex-direction: column !important;
    gap: 14px !important;
}

#scene-06-prediction .prob-row {
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
    display: flex !important;
    flex-direction: column !important;
    gap: 5px !important;
}

#scene-06-prediction .prob-meta {
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
    width: 100% !important;
}

#scene-06-prediction .prob-name {
    font-family: var(--font-sans) !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    color: rgba(255, 255, 255, 0.85) !important;
    letter-spacing: 0.04em !important;
}

#scene-06-prediction .prob-val {
    font-family: var(--font-mono) !important;
    font-size: 12px !important;
    color: rgba(255, 255, 255, 0.85) !important;
}

#scene-06-prediction .prob-bar-track {
    width: 100% !important;
    height: 6px !important;
    background: rgba(255, 255, 255, 0.08) !important;
    border-radius: 3px !important;
    overflow: hidden !important;
}

#scene-06-prediction .prob-bar-fill {
    height: 100% !important;
    background: rgba(255, 255, 255, 0.25) !important;
    border-radius: 3px !important;
    transition: width 0.6s ease !important;
}

#scene-06-prediction .prob-row[data-class="osteosarcoma"] .prob-bar-fill,
#scene-06-prediction .prob-row[data-class="ewing"] .prob-bar-fill {
    background: #ef4444 !important;
    box-shadow: 0 0 12px rgba(239, 68, 68, 0.7) !important;
}

#scene-06-prediction .spatial-hud-readout {
    margin-top: 16px !important;
    background: rgba(14, 18, 24, 0.75) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 8px !important;
    padding: 10px 16px !important;
}

/* --- 7. SCENE 07 (EXPLAINABILITY — GRAD-CAM++) --- */
#scene-07-xai #xai-target-strip,
#scene-07-xai .xai-hypothesis-selector-row,
#scene-07-xai .hypothesis-selector-row,
#scene-07-xai .disclaimer-micro-note,
#scene-07-xai .stage-kicker {
    display: none !important;
}

#scene-07-xai .cinematic-xai-card {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    max-width: 1300px !important;
    margin: 0 auto !important;
    display: grid !important;
    grid-template-columns: 320px 540px 240px !important;
    gap: 36px !important;
    align-items: center !important;
    justify-content: center !important;
}

#scene-07-xai .editorial-title {
    font-family: var(--font-serif) !important;
    font-size: 48px !important;
    line-height: 1.1 !important;
    color: #ffffff !important;
    margin-bottom: 16px !important;
}

#scene-07-xai .editorial-lead {
    font-size: 14px !important;
    color: rgba(255, 255, 255, 0.55) !important;
    line-height: 1.6 !important;
}

#scene-07-xai .gradcam-wipe-stage {
    height: 560px !important;
    border-radius: 14px !important;
    overflow: hidden !important;
    border: 1px solid rgba(255, 255, 255, 0.14) !important;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.85) !important;
    position: relative !important;
}

#scene-07-xai .sidebar-pill-item {
    background: rgba(14, 18, 24, 0.75) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 8px !important;
    padding: 12px 18px !important;
    margin-bottom: 12px !important;
    display: flex !important;
    align-items: center !important;
    gap: 12px !important;
    font-family: var(--font-mono) !important;
    font-size: 11px !important;
    letter-spacing: 0.12em !important;
    cursor: pointer !important;
}

#scene-07-xai .sidebar-pill-item.active {
    border-color: #ef4444 !important;
    box-shadow: 0 0 16px rgba(239, 68, 68, 0.35) !important;
    color: #ffffff !important;
}

/* --- 8. SCENE 08 (XAI EXPLORER — MULTI-METHOD LENS) --- */
#scene-08-explorer .stage-kicker {
    display: none !important;
}

#scene-08-explorer .cinematic-xai-card {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    max-width: 1360px !important;
    margin: 0 auto !important;
}

#scene-08-explorer .perspective-stack-viewport {
    perspective: 1200px !important;
    transform: perspective(1000px) rotateY(-22deg) rotateX(6deg) !important;
}

#scene-08-explorer .stack-plane {
    width: 220px !important;
    height: 340px !important;
    border-radius: 12px !important;
    backdrop-filter: blur(20px) !important;
    border: 1px solid rgba(255, 255, 255, 0.16) !important;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.8) !important;
}

#scene-08-explorer .editorial-title {
    font-family: var(--font-serif) !important;
    font-size: 46px !important;
    line-height: 1.1 !important;
    color: #ffffff !important;
    margin-bottom: 16px !important;
}

#scene-08-explorer .red-word {
    color: #ef4444 !important;
}

/* --- 9. SCENE 09 (CONNECTION — X-RAY TO ANATOMY) --- */
#scene-09-connect .stage-kicker {
    display: none !important;
}

#scene-09-connect .connection-cinematic-stage {
    max-width: 1560px !important;
    width: 100% !important;
    margin: 0 auto !important;
    padding: 0 !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    backdrop-filter: none !important;
    -webkit-backdrop-filter: none !important;
}

#scene-09-connect .connection-dual-display {
    display: flex !important;
    flex-direction: row !important;
    justify-content: space-between !important;
    align-items: center !important;
    width: 100% !important;
}

#scene-09-connect .conn-radiograph {
    width: 380px !important;
    background: rgba(14, 18, 24, 0.85) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 14px !important;
    padding: 16px !important;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.85) !important;
}

#scene-09-connect .connection-editorial-right {
    width: 380px !important;
    text-align: left !important;
}

#scene-09-connect .uppercase-title {
    font-size: 48px !important;
    line-height: 1.08 !important;
    font-family: var(--font-serif) !important;
    margin-bottom: 16px !important;
    color: #ffffff !important;
}

#scene-09-connect .red-word {
    color: #ef4444 !important;
    text-shadow: 0 0 24px rgba(239, 68, 68, 0.6) !important;
}

/* --- 10. SCENE 10 (CASE EXPLORER) --- */
#scene-10-cases .stage-kicker {
    display: none !important;
}

#scene-10-cases .curated-cases-card {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    max-width: 1440px !important;
    margin: 0 auto !important;
}

#scene-10-cases .curated-cases-grid {
    display: flex !important;
    gap: 16px !important;
    padding: 20px 0 !important;
}

#scene-10-cases .curated-case-card {
    flex: 0 0 195px !important;
    height: 290px !important;
    border-radius: 12px !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    background: rgba(14, 18, 24, 0.8) !important;
    overflow: hidden !important;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.7) !important;
}

#scene-10-cases .curated-case-card.active,
#scene-10-cases .curated-case-card[data-class="osteosarcoma"] {
    border-color: #ef4444 !important;
    box-shadow: 0 0 24px rgba(239, 68, 68, 0.5) !important;
}

#scene-10-cases .curated-case-card .case-tag {
    font-size: 11px !important;
    letter-spacing: 0.05em !important;
    white-space: nowrap !important;
}

/* --- 11. SCENE 11 (RESEARCH ARCHITECTURE) --- */
#scene-11-research .stage-kicker {
    display: none !important;
}

#scene-11-research .research-architecture-card {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    max-width: 1440px !important;
    margin: 0 auto !important;
}

#scene-11-research .pipeline-flow-container {
    perspective: 1200px !important;
    perspective-origin: 30% 50% !important;
    display: flex !important;
    gap: 14px !important;
    align-items: center !important;
    transform: perspective(1000px) rotateY(-16deg) rotateX(4deg) !important;
    transform-style: preserve-3d !important;
}

#scene-11-research .pipeline-stage-card {
    height: 300px !important;
    background: rgba(14, 20, 30, 0.7) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    backdrop-filter: blur(16px) !important;
    border-radius: 12px !important;
    box-shadow: -10px 20px 40px rgba(0, 0, 0, 0.7) !important;
}

/* --- 12. SCENE 12 (CONCLUSION — THE RETURN) --- */
#scene-12-return .stage-kicker {
    display: none !important;
}

#scene-12-return .conclusion-editorial-card {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    max-width: 520px !important;
}

#scene-12-return .editorial-title {
    font-family: var(--font-serif) !important;
    font-size: 52px !important;
    line-height: 1.05 !important;
    color: #ffffff !important;
    margin-bottom: 24px !important;
}

#scene-12-return .red-word {
    color: #ef4444 !important;
    text-shadow: 0 0 28px rgba(239, 68, 68, 0.6) !important;
}

#scene-12-return .storyboard-brand {
    font-family: var(--font-serif) !important;
    font-size: 24px !important;
    letter-spacing: 0.18em !important;
    color: #ffffff !important;
    margin-bottom: 16px !important;
}

#scene-12-return .regulatory-disclaimer-note {
    font-size: 12px !important;
    color: rgba(255, 255, 255, 0.4) !important;
    line-height: 1.5 !important;
    max-width: 320px !important;
}

#scene-12-return .btn-cinematic-primary {
    background: transparent !important;
    border: 1px solid rgba(255, 255, 255, 0.2) !important;
    color: rgba(255, 255, 255, 0.7) !important;
    font-size: 11px !important;
    padding: 10px 20px !important;
    margin-top: 24px !important;
    border-radius: 4px !important;
}

#scene-12-return #btn-restart-tour {
    background: transparent !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    color: rgba(255, 255, 255, 0.5) !important;
    font-size: 10px !important;
    padding: 8px 16px !important;
}
"""

css_file = "frontend/investigational_5class/styles.css"
content = open(css_file, "r", encoding="utf-8").read()

marker = "/* ==========================================================================\n   AUTHORITATIVE STORYBOARD VISUAL ALIGNMENT"
idx = content.find(marker)
if idx != -1:
    new_content = content[:idx] + storyboard_css
    with open(css_file, "w", encoding="utf-8") as f:
        f.write(new_content)
    print(f"Updated {css_file} from marker successfully!")
else:
    print("Marker not found, appending!")
    with open(css_file, "a", encoding="utf-8") as f:
        f.write("\n\n" + storyboard_css)
