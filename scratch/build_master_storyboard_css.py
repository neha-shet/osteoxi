import os

css_path = 'frontend/investigational_5class/styles.css'

master_css = """
/* ==========================================================================
   OSTEOXAI — FINAL AUTHORITATIVE STORYBOARD PRESENTATION LAYER REBUILD
   Strict 100vw x 100vh Full-Viewport Cinematic Chapters
   100% Faithful to 12-Panel Storyboard & media_1791061329296.jpg Reference
   ========================================================================== */

/* 1. Global Viewport & Frame Reset */
html, body {
    width: 100vw !important;
    height: 100vh !important;
    overflow-x: hidden !important;
    background-color: #030508 !important;
    color: #e2e8f0 !important;
    font-family: 'Inter', -apple-system, sans-serif !important;
    margin: 0 !important;
    padding: 0 !important;
}

.narrative-scroll-wrapper {
    scroll-snap-type: y mandatory !important;
    height: 100vh !important;
    overflow-y: scroll !important;
    overflow-x: hidden !important;
    scroll-behavior: smooth !important;
}

.narrative-section {
    width: 100vw !important;
    height: 100vh !important;
    min-height: 100vh !important;
    max-height: 100vh !important;
    padding: 0 !important;
    margin: 0 !important;
    position: relative !important;
    overflow: hidden !important;
    box-sizing: border-box !important;
    scroll-snap-align: start !important;
    scroll-snap-stop: always !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    pointer-events: auto !important;
}

/* 2. Transparent Master Header (Matching Storyboard 01-12) */
.cinematic-header {
    position: fixed !important;
    top: 0 !important;
    left: 0 !important;
    width: 100vw !important;
    height: 76px !important;
    padding: 24px 64px !important;
    box-sizing: border-box !important;
    display: flex !important;
    align-items: center !important;
    justify-content: space-between !important;
    background: transparent !important;
    border-bottom: none !important;
    backdrop-filter: none !important;
    -webkit-backdrop-filter: none !important;
    z-index: 1000 !important;
    pointer-events: none !important;
}

.cinematic-header > * {
    pointer-events: auto !important;
}

.header-brand-section {
    display: flex !important;
    flex-direction: column !important;
    gap: 3px !important;
}

#header-scene-kicker {
    font-family: 'Inter', sans-serif !important;
    font-size: 11px !important;
    font-weight: 500 !important;
    letter-spacing: 0.16em !important;
    text-transform: uppercase !important;
    color: rgba(255, 255, 255, 0.75) !important;
}

.cinematic-header .brand-title {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 20px !important;
    font-weight: 400 !important;
    letter-spacing: 0.22em !important;
    text-transform: uppercase !important;
    color: #ffffff !important;
}

.brand-accent {
    color: #38bdf8 !important;
}

.header-editorial-nav {
    display: flex !important;
    align-items: center !important;
    gap: 32px !important;
}

.ed-nav-link {
    font-family: 'Inter', sans-serif !important;
    font-size: 11px !important;
    font-weight: 500 !important;
    letter-spacing: 0.16em !important;
    color: rgba(255, 255, 255, 0.65) !important;
    text-decoration: none !important;
    transition: color 0.2s ease !important;
}
.ed-nav-link:hover {
    color: #ffffff !important;
}

.ed-nav-btn {
    font-family: 'Inter', sans-serif !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    letter-spacing: 0.14em !important;
    color: #ffffff !important;
    text-decoration: none !important;
    border: 1px solid rgba(255, 255, 255, 0.28) !important;
    border-radius: 999px !important;
    padding: 8px 18px !important;
    transition: all 0.2s ease !important;
}
.ed-nav-btn:hover {
    border-color: #e11d48 !important;
    background: rgba(225, 29, 72, 0.15) !important;
}

/* Discrete Technical Utility Dock (Positioned at bottom-left corner with low opacity) */
.cinematic-utility-dock {
    position: fixed !important;
    bottom: 12px !important;
    left: 24px !important;
    z-index: 9999 !important;
    display: flex !important;
    align-items: center !important;
    gap: 10px !important;
    opacity: 0.2 !important;
    transition: opacity 0.3s ease !important;
    pointer-events: auto !important;
}
.cinematic-utility-dock:hover {
    opacity: 1 !important;
}
.cinematic-utility-dock .global-walkthrough-nav {
    display: none !important;
}
.cinematic-utility-dock .header-actions {
    display: flex !important;
    align-items: center !important;
    gap: 8px !important;
}

/* 3. Right Vertical Chapter Rail (#vertical-chapter-nav) */
.vertical-chapter-nav {
    position: fixed !important;
    right: 44px !important;
    top: 50% !important;
    transform: translateY(-50%) !important;
    z-index: 1000 !important;
    display: flex !important;
    flex-direction: column !important;
    gap: 12px !important;
    pointer-events: auto !important;
}

.chapter-nav-track {
    display: none !important;
}

.chapter-nav-list {
    list-style: none !important;
    margin: 0 !important;
    padding: 0 !important;
    display: flex !important;
    flex-direction: column !important;
    gap: 12px !important;
}

.chapter-nav-item {
    display: flex !important;
    align-items: center !important;
    gap: 0 !important;
    cursor: pointer !important;
    position: relative !important;
}

.chapter-nav-item .chapter-dot,
.chapter-nav-item .chapter-tooltip {
    display: none !important;
}

.chapter-nav-item .chapter-num {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 12px !important;
    font-weight: 400 !important;
    letter-spacing: 0.08em !important;
    color: rgba(255, 255, 255, 0.32) !important;
    transition: all 0.2s ease !important;
}

.chapter-nav-item.active .chapter-num {
    color: #ffffff !important;
    font-weight: 700 !important;
}

.chapter-nav-item.active::before {
    content: '' !important;
    display: inline-block !important;
    width: 2px !important;
    height: 14px !important;
    background: #e11d48 !important;
    box-shadow: 0 0 10px #e11d48 !important;
    margin-right: 8px !important;
}

/* 4. Scene 01: The Void */
#scene-01-void {
    background: radial-gradient(circle at 50% 50%, rgba(10, 16, 26, 0.45) 0%, rgba(4, 7, 12, 0.95) 100%),
                url('assets/images/cinematic/cinematic_portal_chamber.jpg') center center / cover no-repeat !important;
}

#scene-01-void .cinematic-hero-monolith {
    position: absolute !important;
    left: 8vw !important;
    top: 26vh !important;
    max-width: 500px !important;
    text-align: left !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
}

#scene-01-void .stage-kicker,
#scene-01-void .storyboard-brand-header {
    display: none !important;
}

.storyboard-hero-title {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 54px !important;
    line-height: 1.05 !important;
    font-weight: 400 !important;
    letter-spacing: 0.03em !important;
    color: #ffffff !important;
    text-transform: uppercase !important;
    margin: 0 0 24px 0 !important;
    border-left: 2px solid #e11d48 !important;
    padding-left: 24px !important;
    box-shadow: -15px 0 25px -15px rgba(225, 29, 72, 0.5) !important;
}

.storyboard-hero-sub {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 38px !important;
    line-height: 1.15 !important;
    font-weight: 500 !important;
    letter-spacing: 0.05em !important;
    color: #ffffff !important;
    text-transform: uppercase !important;
    margin: 0 0 24px 0 !important;
    padding-left: 26px !important;
}

.storyboard-hero-sub .cyan-word {
    color: #38bdf8 !important;
}

.storyboard-hero-sub .red-word {
    color: #e11d48 !important;
    font-weight: 700 !important;
    text-shadow: 0 0 20px rgba(225, 29, 72, 0.6) !important;
}

#scene-01-void .editorial-lead,
#scene-01-void .hero-cta-group,
#scene-01-void .hero-scroll-indicator {
    display: none !important;
}

/* 3D controls at bottom */
#viewport-3d-controls {
    position: fixed !important;
    bottom: 16px !important;
    left: 50% !important;
    transform: translateX(-50%) !important;
    height: 38px !important;
    padding: 4px 16px !important;
    background: rgba(8, 12, 18, 0.65) !important;
    backdrop-filter: blur(16px) !important;
    -webkit-backdrop-filter: blur(16px) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 999px !important;
    z-index: 1000 !important;
    display: flex !important;
    align-items: center !important;
    gap: 6px !important;
}

/* 5. Scene 02: The Human Framework */
#scene-02-framework {
    background: radial-gradient(circle at 35% 50%, rgba(4, 7, 12, 0.88) 0%, rgba(4, 7, 12, 0.25) 55%, rgba(4, 7, 12, 0.95) 100%),
                url('assets/images/cinematic/cinematic_framework_plate.jpg') center right / cover no-repeat !important;
}

#scene-02-framework .framework-content-card {
    position: absolute !important;
    left: 8vw !important;
    top: 30vh !important;
    max-width: 440px !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    text-align: left !important;
}

#scene-02-framework .stage-kicker {
    display: none !important;
}

#scene-02-framework .editorial-title {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 58px !important;
    line-height: 1.05 !important;
    font-weight: 300 !important;
    color: #ffffff !important;
    margin: 0 0 16px 0 !important;
}

#scene-02-framework .editorial-title em {
    font-style: italic !important;
}

#scene-02-framework .editorial-lead {
    font-family: 'Inter', sans-serif !important;
    font-size: 15px !important;
    line-height: 1.6 !important;
    color: rgba(255, 255, 255, 0.7) !important;
    margin: 0 !important;
    max-width: 360px !important;
}

#scene-02-framework .framework-hotspots-list,
#scene-02-framework .framework-metrics-row {
    display: none !important;
}

.scene02-spatial-callouts {
    position: absolute !important;
    right: 32vw !important;
    top: 28vh !important;
    display: flex !important;
    flex-direction: column !important;
    gap: 80px !important;
    pointer-events: none !important;
}

.scene02-callout-item {
    display: flex !important;
    align-items: center !important;
    gap: 12px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    letter-spacing: 0.18em !important;
    color: rgba(255, 255, 255, 0.85) !important;
    text-transform: uppercase !important;
}

.scene02-callout-line {
    width: 48px !important;
    height: 1px !important;
    background: rgba(255, 255, 255, 0.4) !important;
}

/* 6. Scene 03: Anatomical Discovery */
#scene-03-discovery {
    background: radial-gradient(circle at 25% 50%, rgba(4, 7, 12, 0.92) 0%, rgba(4, 7, 12, 0.2) 60%, rgba(4, 7, 12, 0.95) 100%),
                url('assets/images/cinematic/cinematic_knee_discovery.jpg') center right / cover no-repeat !important;
}

#scene-03-discovery .discovery-content-card {
    position: absolute !important;
    left: 8vw !important;
    top: 32vh !important;
    max-width: 420px !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    text-align: left !important;
}

#scene-03-discovery .stage-kicker,
#scene-03-discovery .discovery-telemetry-box,
#scene-03-discovery .discovery-region-selector,
#scene-03-discovery #btn-scene03-guide-tour,
#scene-03-discovery .discovery-hint {
    display: none !important;
}

#scene-03-discovery .editorial-title {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 56px !important;
    line-height: 1.05 !important;
    font-weight: 400 !important;
    color: #ffffff !important;
    text-transform: uppercase !important;
    margin: 0 0 16px 0 !important;
    border-left: 2px solid #e11d48 !important;
    padding-left: 20px !important;
}

#scene-03-discovery .editorial-lead {
    font-family: 'Inter', sans-serif !important;
    font-size: 15px !important;
    line-height: 1.6 !important;
    color: rgba(255, 255, 255, 0.72) !important;
    margin: 0 0 28px 0 !important;
    padding-left: 22px !important;
}

#scene-03-discovery #btn-enter-lesion-mode {
    margin-left: 22px !important;
    background: rgba(180, 20, 40, 0.25) !important;
    border: 1px solid #ef4444 !important;
    border-radius: 999px !important;
    padding: 12px 28px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    color: #ffffff !important;
    letter-spacing: 0.15em !important;
    box-shadow: 0 0 25px rgba(239, 68, 68, 0.4) !important;
    cursor: pointer !important;
}

/* 7. Scene 04: Upload Radiograph (media_1791061329296.jpg Reference) */
#scene-04-upload {
    background: radial-gradient(circle at 50% 50%, rgba(6, 9, 15, 0.78) 0%, rgba(4, 7, 12, 0.96) 100%),
                url('assets/images/cinematic/cinematic_lab_empty.jpg') center center / cover no-repeat !important;
}

#scene-04-upload .cinematic-workstation-upload-card {
    width: 100vw !important;
    height: 100vh !important;
    max-width: 100vw !important;
    box-sizing: border-box !important;
    padding: 0 !important;
    margin: 0 !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
    position: relative !important;
}

.storyboard-panel04-topbar {
    position: absolute !important;
    top: 40px !important;
    left: 64px !important;
    display: flex !important;
    flex-direction: column !important;
    gap: 4px !important;
}

.panel04-kicker {
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    color: rgba(255, 255, 255, 0.85) !important;
    letter-spacing: 0.08em !important;
}

.panel04-brand {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 24px !important;
    font-weight: 400 !important;
    color: #ffffff !important;
    letter-spacing: 0.22em !important;
    text-transform: uppercase !important;
}

.panel04-layout-container {
    display: flex !important;
    align-items: center !important;
    gap: 36px !important;
    margin-top: 20px !important;
}

.panel04-index-rail {
    display: flex !important;
    flex-direction: column !important;
    gap: 16px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 13px !important;
    color: rgba(255, 255, 255, 0.35) !important;
}

.panel04-index-rail .p04-num.active {
    color: #ffffff !important;
    font-weight: 700 !important;
    display: flex !important;
    align-items: center !important;
    gap: 6px !important;
}

.panel04-index-rail .p04-active-bar {
    display: inline-block !important;
    width: 2px !important;
    height: 14px !important;
    background: #e11d48 !important;
    box-shadow: 0 0 8px #e11d48 !important;
}

.workstation-intake-dual-grid {
    display: flex !important;
    align-items: center !important;
    gap: 36px !important;
    margin: 0 !important;
}

.medical-dropzone-wrap {
    width: 440px !important;
    display: flex !important;
    flex-direction: column !important;
    gap: 12px !important;
}

.medical-dropzone {
    background: rgba(14, 18, 26, 0.85) !important;
    backdrop-filter: blur(28px) !important;
    -webkit-backdrop-filter: blur(28px) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 16px !important;
    padding: 32px !important;
    box-sizing: border-box !important;
    box-shadow: 0 25px 60px rgba(0, 0, 0, 0.8) !important;
    display: flex !important;
    flex-direction: column !important;
}

.dropzone-inner-title {
    font-family: 'Inter', sans-serif !important;
    font-size: 20px !important;
    font-weight: 500 !important;
    color: #ffffff !important;
    margin: 0 0 20px 0 !important;
    text-align: left !important;
}

.dropzone-reticle {
    width: 100% !important;
    height: 180px !important;
    border: 1px dashed rgba(255, 255, 255, 0.22) !important;
    border-radius: 10px !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 14px !important;
    margin-bottom: 20px !important;
}

.dropzone-cloud-icon svg {
    stroke: #ffffff !important;
    opacity: 0.85 !important;
}

.dropzone-primary-text {
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    font-weight: 400 !important;
    color: rgba(255, 255, 255, 0.75) !important;
    display: block !important;
    text-align: center !important;
}

.dropzone-sub-text {
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
    color: rgba(255, 255, 255, 0.5) !important;
    display: block !important;
    text-align: center !important;
}

.btn-upload-red-glow {
    width: 100% !important;
    height: 48px !important;
    border-radius: 10px !important;
    background: linear-gradient(180deg, #991b1b 0%, #631212 100%) !important;
    border: 1px solid rgba(255, 60, 80, 0.7) !important;
    box-shadow: 0 0 25px rgba(220, 20, 60, 0.45) !important;
    color: #ffffff !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
    font-weight: 700 !important;
    letter-spacing: 0.15em !important;
    cursor: pointer !important;
}

.dropzone-format-info {
    font-family: 'Inter', sans-serif !important;
    font-size: 11px !important;
    letter-spacing: 0.08em !important;
    color: rgba(255, 255, 255, 0.45) !important;
    text-align: left !important;
    padding-left: 4px !important;
}

.intake-preview-card {
    width: 380px !important;
    height: 500px !important;
    border-radius: 16px !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    overflow: hidden !important;
    background: #000000 !important;
    box-shadow: 0 25px 60px rgba(0, 0, 0, 0.85) !important;
    position: relative !important;
    padding: 0 !important;
}

.preview-thumbnail-frame {
    width: 100% !important;
    height: 100% !important;
    position: relative !important;
}

#upload-preview-thumb {
    width: 100% !important;
    height: 100% !important;
    object-fit: cover !important;
    display: block !important;
}

.preview-check-badge {
    position: absolute !important;
    top: 16px !important;
    right: 16px !important;
    width: 32px !important;
    height: 32px !important;
    border-radius: 50% !important;
    background: rgba(18, 24, 32, 0.85) !important;
    border: 1.5px solid rgba(255, 255, 255, 0.45) !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    color: #ffffff !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.6) !important;
}

#scene-04-upload .transition-narrative-card,
#scene-04-upload .benchmark-presets-wrapper,
#scene-04-upload .intake-action-row {
    display: none !important;
}

/* 8. Scene 05: X-Ray — The Evidence */
#scene-05-xray {
    background: radial-gradient(circle at 50% 50%, rgba(6, 9, 15, 0.8) 0%, rgba(4, 7, 12, 0.98) 100%),
                url('assets/images/cinematic/cinematic_lab_empty.jpg') center center / cover no-repeat !important;
}

#scene-05-xray .workstation-protagonist-card {
    width: 100vw !important;
    height: 100vh !important;
    box-sizing: border-box !important;
    padding: 0 !important;
    margin: 0 !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    position: relative !important;
}

#scene-05-xray .workstation-header {
    position: absolute !important;
    left: 8vw !important;
    top: 32vh !important;
    max-width: 400px !important;
    text-align: left !important;
}

#scene-05-xray .stage-kicker-inline,
#scene-05-xray .workstation-header-actions,
#scene-05-xray .workstation-presets-strip {
    display: none !important;
}

#scene-05-xray #workstation-case-title {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 54px !important;
    line-height: 1.05 !important;
    font-weight: 300 !important;
    color: #ffffff !important;
    margin: 0 0 16px 0 !important;
}

#scene-05-xray #workstation-case-title em {
    font-style: italic !important;
}

#scene-05-xray .editorial-lead {
    font-family: 'Inter', sans-serif !important;
    font-size: 15px !important;
    line-height: 1.6 !important;
    color: rgba(255, 255, 255, 0.72) !important;
}

#scene-05-xray .pacs-protagonist-container {
    position: absolute !important;
    right: 14vw !important;
    width: 580px !important;
    height: 680px !important;
}

#pacs-viewer-stage {
    width: 100% !important;
    height: 100% !important;
    background: #000000 !important;
    border-radius: 14px !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    overflow: hidden !important;
    position: relative !important;
    box-shadow: 0 25px 60px rgba(0, 0, 0, 0.85) !important;
}

#pacs-img-original {
    width: 100% !important;
    height: 100% !important;
    object-fit: contain !important;
}

#pacs-meta-hud-box {
    position: absolute !important;
    top: 24px !important;
    right: 24px !important;
    text-align: right !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
    line-height: 1.6 !important;
    color: rgba(255, 255, 255, 0.7) !important;
    pointer-events: none !important;
}

.pacs-floating-toolbar {
    position: absolute !important;
    bottom: 20px !important;
    left: 50% !important;
    transform: translateX(-50%) !important;
    background: rgba(10, 14, 20, 0.8) !important;
    backdrop-filter: blur(16px) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 999px !important;
    padding: 6px 18px !important;
    display: flex !important;
    align-items: center !important;
    gap: 12px !important;
}

/* 9. Scene 06: Analysis — Model Prediction */
#scene-06-prediction {
    background: radial-gradient(circle at 50% 50%, rgba(6, 9, 15, 0.8) 0%, rgba(4, 7, 12, 0.98) 100%),
                url('assets/images/cinematic/cinematic_lab_empty.jpg') center center / cover no-repeat !important;
}

#scene-06-prediction .prediction-cinematic-stage {
    width: 100vw !important;
    height: 100vh !important;
    display: flex !important;
    align-items: center !important;
    justify-content: space-between !important;
    padding: 0 14vw 0 8vw !important;
    box-sizing: border-box !important;
}

#scene-06-prediction #holo-prediction-card {
    width: 520px !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    text-align: left !important;
    order: 1 !important;
}

#scene-06-prediction .card-chamfer-border,
#scene-06-prediction .stage-kicker,
#scene-06-prediction .telemetry-chips-row,
#scene-06-prediction .risk-aggregate-box {
    display: none !important;
}

#scene-06-prediction .editorial-title {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 52px !important;
    line-height: 1.05 !important;
    font-weight: 300 !important;
    color: #ffffff !important;
    margin: 0 0 14px 0 !important;
}

#scene-06-prediction .editorial-title em {
    font-style: italic !important;
}

#pred-confidence-badge {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 46px !important;
    font-weight: 600 !important;
    color: #e11d48 !important;
    letter-spacing: 0.04em !important;
    margin: 0 0 24px 0 !important;
    text-shadow: 0 0 25px rgba(225, 29, 72, 0.6) !important;
}

#scene-06-prediction .telemetry-distribution-col {
    width: 100% !important;
}

#scene-06-prediction .dist-header {
    display: none !important;
}

.prob-row {
    display: flex !important;
    flex-direction: column !important;
    gap: 6px !important;
    margin-bottom: 12px !important;
}

.prob-meta {
    display: flex !important;
    align-items: center !important;
    justify-content: space-between !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
    color: rgba(255, 255, 255, 0.8) !important;
}

.prob-meta .prob-badge {
    display: none !important;
}

.prob-bar-track {
    width: 100% !important;
    height: 6px !important;
    background: rgba(255, 255, 255, 0.1) !important;
    border-radius: 999px !important;
    overflow: hidden !important;
}

.prob-bar-fill {
    height: 100% !important;
    background: rgba(255, 255, 255, 0.4) !important;
    border-radius: 999px !important;
}

.prob-row.active .prob-bar-fill,
.prob-row:has(.osteo-badge) .prob-bar-fill {
    background: #e11d48 !important;
    box-shadow: 0 0 10px #e11d48 !important;
}

#scene-06-prediction #skeleton-spatial-hud {
    width: 440px !important;
    height: 580px !important;
    border-radius: 16px !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    overflow: hidden !important;
    background: #000000 !important;
    box-shadow: 0 25px 60px rgba(0, 0, 0, 0.85) !important;
    position: relative !important;
    order: 2 !important;
}

#prediction-radiograph-img {
    width: 100% !important;
    height: 100% !important;
    object-fit: cover !important;
}

#scene-06-prediction .spatial-hud-crosshairs,
#scene-06-prediction .spatial-hud-radar,
#scene-06-prediction .spatial-hud-readout,
#scene-06-prediction #hud-connector-svg {
    display: none !important;
}

/* 10. Scene 07: Explainability — Grad-CAM++ */
#scene-07-xai {
    background: radial-gradient(circle at 50% 50%, rgba(6, 9, 15, 0.8) 0%, rgba(4, 7, 12, 0.98) 100%),
                url('assets/images/cinematic/cinematic_lab_empty.jpg') center center / cover no-repeat !important;
}

#scene-07-xai .cinematic-xai-card {
    width: 100vw !important;
    height: 100vh !important;
    box-sizing: border-box !important;
    padding: 0 8vw !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    display: flex !important;
    align-items: center !important;
    justify-content: space-between !important;
    position: relative !important;
}

#scene-07-xai .stage-kicker,
#scene-07-xai .xai-meta-summary,
#scene-07-xai .hypothesis-selector-row,
#scene-07-xai #xai-footnote-note {
    display: none !important;
}

#scene-07-xai .editorial-title {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 52px !important;
    line-height: 1.05 !important;
    font-weight: 300 !important;
    color: #ffffff !important;
    margin: 0 0 16px 0 !important;
}

#scene-07-xai .editorial-lead {
    font-family: 'Inter', sans-serif !important;
    font-size: 15px !important;
    line-height: 1.6 !important;
    color: rgba(255, 255, 255, 0.72) !important;
}

.gradcam-stage-with-pills {
    display: flex !important;
    align-items: center !important;
    gap: 40px !important;
}

.gradcam-wipe-stage {
    width: 480px !important;
    height: 600px !important;
    border-radius: 16px !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    overflow: hidden !important;
    background: #000000 !important;
    box-shadow: 0 25px 60px rgba(0, 0, 0, 0.85) !important;
    position: relative !important;
}

.xai-methods-sidebar-pills {
    display: flex !important;
    flex-direction: column !important;
    gap: 12px !important;
    width: 200px !important;
}

.sidebar-pill-item {
    display: flex !important;
    align-items: center !important;
    gap: 12px !important;
    padding: 10px 16px !important;
    border-radius: 999px !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    background: rgba(14, 18, 26, 0.6) !important;
    color: rgba(255, 255, 255, 0.65) !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 12px !important;
    font-weight: 600 !important;
    letter-spacing: 0.12em !important;
    cursor: pointer !important;
    transition: all 0.2s ease !important;
}

.sidebar-pill-item.active {
    border-color: #e11d48 !important;
    color: #ffffff !important;
    background: rgba(225, 29, 72, 0.2) !important;
    box-shadow: 0 0 20px rgba(225, 29, 72, 0.35) !important;
}

/* 11. Scene 08: XAI Explorer — Multi-Method Lens */
#scene-08-explorer {
    background: radial-gradient(circle at 50% 50%, rgba(6, 9, 15, 0.8) 0%, rgba(4, 7, 12, 0.98) 100%),
                url('assets/images/cinematic/cinematic_lab_empty.jpg') center center / cover no-repeat !important;
}

#scene-08-explorer .xai-explorer-triptych-card {
    width: 100vw !important;
    height: 100vh !important;
    box-sizing: border-box !important;
    padding: 0 8vw !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    display: flex !important;
    align-items: center !important;
    justify-content: space-between !important;
}

#scene-08-explorer .stage-kicker,
#scene-08-explorer .stack-controls-strip,
#scene-08-explorer .triptych-action-row {
    display: none !important;
}

.xai-explorer-col-methods {
    width: 240px !important;
    display: flex !important;
    flex-direction: column !important;
    gap: 16px !important;
}

.xai-explorer-col-methods .explorer-method-item {
    display: flex !important;
    align-items: flex-start !important;
    gap: 12px !important;
    cursor: pointer !important;
}

.xai-explorer-col-methods .explorer-method-item.active .emi-num {
    color: #e11d48 !important;
    font-weight: 700 !important;
}

.xai-explorer-col-stack {
    width: 580px !important;
    height: 600px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    position: relative !important;
}

.scene08-cinematic-stack-bg {
    width: 100% !important;
    height: 100% !important;
    object-fit: contain !important;
}

.xai-explorer-col-editorial {
    width: 320px !important;
    text-align: left !important;
}

.xai-explorer-col-editorial .editorial-title {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 46px !important;
    line-height: 1.05 !important;
    font-weight: 400 !important;
    color: #ffffff !important;
    text-transform: uppercase !important;
    margin: 0 0 16px 0 !important;
}

.xai-explorer-col-editorial .editorial-lead {
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    line-height: 1.6 !important;
    color: rgba(255, 255, 255, 0.72) !important;
}

/* 12. Scene 09: Connection — X-Ray to Anatomy */
#scene-09-connect {
    background: radial-gradient(circle at 50% 50%, rgba(6, 9, 15, 0.75) 0%, rgba(4, 7, 12, 0.95) 100%),
                url('assets/images/cinematic/cinematic_connect_plate.jpg') center center / cover no-repeat !important;
}

#scene-09-connect .connection-cinematic-stage {
    width: 100vw !important;
    height: 100vh !important;
    box-sizing: border-box !important;
    padding: 0 8vw !important;
    display: flex !important;
    align-items: center !important;
    justify-content: space-between !important;
    position: relative !important;
}

#scene-09-connect .stage-kicker,
#scene-09-connect .conn-telemetry-cluster,
#scene-09-connect .conn-footer-caption {
    display: none !important;
}

#scene-09-connect .conn-box.conn-radiograph {
    width: 380px !important;
    height: 520px !important;
    border-radius: 16px !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    overflow: hidden !important;
    background: #000000 !important;
    box-shadow: 0 25px 60px rgba(0, 0, 0, 0.85) !important;
    position: relative !important;
}

#scene-09-connect #conn-radiograph-img {
    width: 100% !important;
    height: 100% !important;
    object-fit: cover !important;
}

.scene09-editorial-text-col {
    position: absolute !important;
    right: 8vw !important;
    top: 32vh !important;
    max-width: 360px !important;
    text-align: left !important;
}

.scene09-editorial-text-col .storyboard-uppercase-title {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 50px !important;
    line-height: 1.05 !important;
    font-weight: 400 !important;
    color: #ffffff !important;
    text-transform: uppercase !important;
    margin: 0 0 16px 0 !important;
}

.scene09-editorial-text-col .storyboard-uppercase-title .red-word {
    color: #e11d48 !important;
    text-shadow: 0 0 20px rgba(225, 29, 72, 0.6) !important;
}

.scene09-editorial-text-col .editorial-lead {
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    line-height: 1.6 !important;
    color: rgba(255, 255, 255, 0.7) !important;
}

/* 13. Scene 10: Case Explorer */
#scene-10-cases {
    background: radial-gradient(circle at 50% 50%, rgba(6, 9, 15, 0.85) 0%, rgba(4, 7, 12, 0.98) 100%),
                url('assets/images/cinematic/cinematic_lab_empty.jpg') center center / cover no-repeat !important;
}

#scene-10-cases .cases-cinematic-card {
    width: 100vw !important;
    height: 100vh !important;
    box-sizing: border-box !important;
    padding: 0 6vw !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    display: flex !important;
    align-items: center !important;
    justify-content: space-between !important;
}

#scene-10-cases .stage-kicker,
#scene-10-cases .cases-action-row {
    display: none !important;
}

.case-explorer-intro-col {
    width: 340px !important;
    text-align: left !important;
}

.case-explorer-intro-col .editorial-title {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 54px !important;
    line-height: 1.05 !important;
    font-weight: 300 !important;
    color: #ffffff !important;
    margin: 0 0 16px 0 !important;
}

.case-explorer-intro-col .editorial-title em {
    font-style: italic !important;
}

.case-explorer-intro-col .editorial-lead {
    font-family: 'Inter', sans-serif !important;
    font-size: 15px !important;
    line-height: 1.6 !important;
    color: rgba(255, 255, 255, 0.72) !important;
    margin-bottom: 24px !important;
}

.curated-case-browser-grid {
    display: flex !important;
    align-items: center !important;
    gap: 20px !important;
}

.curated-case-card {
    width: 200px !important;
    height: 320px !important;
    border-radius: 14px !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    background: #000000 !important;
    overflow: hidden !important;
    cursor: pointer !important;
    transition: all 0.25s ease !important;
    display: flex !important;
    flex-direction: column !important;
    padding: 0 !important;
}

.curated-case-card img {
    width: 100% !important;
    height: 240px !important;
    object-fit: cover !important;
}

.curated-case-card.active,
.curated-case-card[data-key="osteosarcoma"] {
    border-color: #e11d48 !important;
    box-shadow: 0 0 25px rgba(225, 29, 72, 0.45) !important;
}

.ccc-content {
    padding: 12px 14px !important;
    background: rgba(14, 18, 26, 0.9) !important;
    text-align: left !important;
}

.ccc-name {
    font-family: 'Inter', sans-serif !important;
    font-size: 12px !important;
    font-weight: 700 !important;
    letter-spacing: 0.12em !important;
    color: #ffffff !important;
    text-transform: uppercase !important;
    display: block !important;
}

.ccc-cases-count {
    font-family: 'Inter', sans-serif !important;
    font-size: 11px !important;
    color: rgba(255, 255, 255, 0.5) !important;
    display: block !important;
    margin-top: 2px !important;
}

/* 14. Scene 11: Research */
#scene-11-research {
    background: radial-gradient(circle at 50% 50%, rgba(6, 9, 15, 0.85) 0%, rgba(4, 7, 12, 0.98) 100%),
                url('assets/images/cinematic/cinematic_lab_empty.jpg') center center / cover no-repeat !important;
}

#scene-11-research .research-cinematic-card {
    width: 100vw !important;
    height: 100vh !important;
    box-sizing: border-box !important;
    padding: 0 8vw !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    display: flex !important;
    align-items: center !important;
    justify-content: space-between !important;
}

#scene-11-research .stage-kicker,
#scene-11-research .research-cta-row {
    display: none !important;
}

.research-intro-col {
    width: 320px !important;
    text-align: left !important;
}

.research-intro-col .editorial-title {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 54px !important;
    line-height: 1.05 !important;
    font-weight: 300 !important;
    color: #ffffff !important;
    margin: 0 0 24px 0 !important;
}

.research-pipeline-visual-col {
    width: 820px !important;
    height: 520px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    position: relative !important;
}

.research-pipeline-plate-img {
    width: 100% !important;
    height: 100% !important;
    object-fit: contain !important;
}

.research-stages-deck {
    display: none !important;
}

/* 15. Scene 12: Conclusion — The Return */
#scene-12-return {
    background: radial-gradient(circle at 50% 50%, rgba(6, 9, 15, 0.6) 0%, rgba(4, 7, 12, 0.95) 100%),
                url('assets/images/cinematic/cinematic_conclusion_plate.jpg') center center / cover no-repeat !important;
}

#scene-12-return .cinematic-conclusion-card {
    position: absolute !important;
    left: 8vw !important;
    top: 28vh !important;
    max-width: 480px !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    text-align: left !important;
}

#scene-12-return .stage-kicker,
#scene-12-return .summary-telemetry-deck,
#scene-12-return .restart-prompt {
    display: none !important;
}

#scene-12-return .storyboard-uppercase-title {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 54px !important;
    line-height: 1.05 !important;
    font-weight: 400 !important;
    color: #ffffff !important;
    text-transform: uppercase !important;
    margin: 0 0 20px 0 !important;
}

#scene-12-return .storyboard-uppercase-title .red-word {
    color: #e11d48 !important;
    text-shadow: 0 0 20px rgba(225, 29, 72, 0.6) !important;
}

.scene12-brand-sub {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 26px !important;
    letter-spacing: 0.22em !important;
    text-transform: uppercase !important;
    color: #ffffff !important;
    margin-bottom: 16px !important;
}

.scene12-disclaimer {
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
    line-height: 1.6 !important;
    color: rgba(255, 255, 255, 0.6) !important;
    margin-bottom: 28px !important;
}

#btn-workstation-report {
    background: rgba(180, 20, 40, 0.25) !important;
    border: 1px solid #ef4444 !important;
    border-radius: 999px !important;
    padding: 14px 32px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    color: #ffffff !important;
    letter-spacing: 0.15em !important;
    box-shadow: 0 0 25px rgba(239, 68, 68, 0.4) !important;
    cursor: pointer !important;
}
"""

with open(css_path, 'a', encoding='utf-8') as f:
    f.write("\n" + master_css)

print("Appended master cinematic storyboard CSS cleanly to styles.css!")
