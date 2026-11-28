# -*- coding: utf-8 -*-
import os

NEW_CSS = """/* ============================================================
   PHASE 07: EVIDENCE CONVERGENCE (REAL LIVE DATA-DRIVEN STAGE)
   Matches Master Reference page_10_img_1
   ============================================================ */
body.phase-07-active #canvas-stage,
body.phase-08-active #canvas-stage,
body.phase-09-active #canvas-stage,
body.phase-10-active #canvas-stage {
    opacity: 0.25;
    filter: blur(4px) brightness(0.5);
    transition: opacity 0.8s ease, filter 0.8s ease;
    pointer-events: none;
}

.section-phase07-convergence {
    position: relative;
    width: 100vw;
    height: 100vh;
    min-height: 100vh;
    background: radial-gradient(circle at 50% 50%, rgba(12, 14, 18, 0.95) 0%, #030406 100%);
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 20;
}

.p07-live-stage {
    position: relative;
    width: 100%;
    height: 100%;
    max-width: 1720px;
    max-height: 940px;
    margin: auto;
    display: grid;
    grid-template-columns: 360px 1fr 420px;
    gap: 32px;
    padding: 36px 48px;
    box-sizing: border-box;
    align-items: center;
    z-index: 10;
}

/* Left Column: 4 Real Interactive Perspective XAI Evidence Cards */
.p07-xai-column {
    display: flex;
    flex-direction: column;
    gap: 12px;
    height: 100%;
    justify-content: center;
}

.p07-xai-card {
    position: relative;
    background: rgba(18, 20, 26, 0.75);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 10px 14px;
    backdrop-filter: blur(12px);
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    box-shadow: 0 6px 20px rgba(0,0,0,0.5);
}

.p07-xai-card:hover,
.p07-xai-card.active {
    border-color: rgba(229, 43, 56, 0.6);
    background: rgba(22, 26, 36, 0.85);
    box-shadow: 0 10px 28px rgba(229, 43, 56, 0.25);
    transform: translateX(6px);
}

.p07-card-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 8px;
}

.p07-card-icon {
    font-size: 16px;
}

.p07-card-title-group {
    flex: 1;
}

.p07-card-title {
    font-size: 13px;
    font-weight: 600;
    color: #f1f5f9;
    margin: 0;
}

.p07-card-desc {
    font-size: 10px;
    color: #94a3b8;
    margin: 0;
}

.p07-card-img-wrap {
    position: relative;
    width: 100%;
    height: 88px;
    border-radius: 6px;
    overflow: hidden;
    background: #000;
    border: 1px solid rgba(255,255,255,0.06);
}

.p07-card-img {
    width: 100%;
    height: 100%;
    object-fit: contain;
    display: block;
}

.p07-card-scale {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 2px 6px;
    background: rgba(0,0,0,0.75);
    font-size: 8px;
    color: #cbd5e1;
}

.p07-scale-bar {
    height: 3px;
    flex: 1;
    margin: 0 6px;
    border-radius: 2px;
}

.rainbow-scale {
    background: linear-gradient(90deg, #0000ff, #00ffff, #00ff00, #ffff00, #ff0000);
}

.heat-scale {
    background: linear-gradient(90deg, #110000, #880000, #ff3300, #ffff00);
}

.shap-scale {
    background: linear-gradient(90deg, #0066ff, #ffffff, #ff0033);
}

.lime-scale {
    background: linear-gradient(90deg, #112211, #00ff66);
}

/* Center Column: Primary Radiograph Evidence & Lesion Anchor */
.p07-center-column {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    position: relative;
    height: 100%;
}

.p07-center-meta {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
    font-size: 11px;
    letter-spacing: 0.08em;
    color: #94a3b8;
}

.p07-center-bone {
    font-size: 15px;
    font-weight: 600;
    color: #f8fafc;
}

.p07-radiograph-card {
    position: relative;
    width: 440px;
    height: 580px;
    max-height: 70vh;
    background: #000;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 16px 48px rgba(0,0,0,0.8), inset 0 0 40px rgba(0,0,0,0.6);
    display: flex;
    align-items: center;
    justify-content: center;
}

.p07-radiograph-img {
    width: 100%;
    height: 100%;
    object-fit: contain;
    display: block;
}

.p07-contour-canvas {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
}

.p07-scale-vertical {
    position: absolute;
    left: 12px;
    top: 20px;
    bottom: 20px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    font-size: 9px;
    color: rgba(255,255,255,0.4);
    pointer-events: none;
}

.p07-scale-ruler {
    width: 2px;
    flex: 1;
    background: repeating-linear-gradient(to bottom, rgba(255,255,255,0.5) 0, rgba(255,255,255,0.5) 2px, transparent 2px, transparent 8px);
    margin: 6px 0;
}

.p07-marker-r {
    position: absolute;
    right: 16px;
    top: 16px;
    font-size: 18px;
    font-weight: 700;
    color: rgba(255,255,255,0.6);
    pointer-events: none;
}

.p07-focal-anchor {
    position: absolute;
    left: 52%;
    top: 48%;
    transform: translate(-50%, -50%);
    width: 34px;
    height: 34px;
    pointer-events: auto;
    cursor: crosshair;
    z-index: 15;
}

.p07-focal-ring {
    position: absolute;
    inset: 0;
    border: 2px solid #e52b38;
    border-radius: 50%;
    animation: p07LesionPulse 2.2s infinite cubic-bezier(0.16, 1, 0.3, 1);
}

.p07-focal-dot {
    position: absolute;
    left: 50%;
    top: 50%;
    transform: translate(-50%, -50%);
    width: 8px;
    height: 8px;
    background: #ff3b4e;
    border-radius: 50%;
    box-shadow: 0 0 10px #ff3b4e;
}

.p07-convergence-svg {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 8;
}

/* Right Column: Interactive AI-Assisted Interpretation Dossier */
.p07-dossier-column {
    display: flex;
    flex-direction: column;
    height: 100%;
    justify-content: center;
    background: rgba(14, 16, 22, 0.75);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 24px;
    box-sizing: border-box;
    backdrop-filter: blur(14px);
    box-shadow: 0 12px 36px rgba(0,0,0,0.55);
}

.p07-dossier-header-kicker {
    font-size: 10px;
    letter-spacing: 0.12em;
    color: #94a3b8;
    margin-bottom: 14px;
}

.p07-dossier-stats-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
    margin-bottom: 16px;
}

.p07-dossier-stat-label {
    font-size: 10px;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    display: block;
    margin-bottom: 4px;
}

.p07-dossier-stat-title {
    font-size: 22px;
    font-weight: 700;
    margin: 0;
    line-height: 1.2;
}

.p07-dossier-stat-sub {
    font-size: 11px;
    color: #94a3b8;
}

.p07-dossier-rule {
    height: 1px;
    background: rgba(255,255,255,0.06);
    margin: 8px 0 14px;
}

.p07-dossier-section-title {
    font-size: 10px;
    letter-spacing: 0.1em;
    color: #94a3b8;
    margin-bottom: 10px;
}

.p07-evidence-accordions {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.p07-evidence-item {
    background: rgba(22, 26, 34, 0.6);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 8px;
    padding: 10px 12px;
    cursor: pointer;
    transition: all 0.2s ease;
}

.p07-evidence-item:hover,
.p07-evidence-item.active {
    background: rgba(229, 43, 56, 0.08);
    border-color: rgba(229, 43, 56, 0.3);
}

.p07-ev-header {
    display: flex;
    align-items: center;
    gap: 10px;
}

.p07-ev-icon-wrap {
    width: 28px;
    height: 28px;
    border-radius: 6px;
    background: rgba(229, 43, 56, 0.12);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.p07-ev-meta {
    flex: 1;
}

.p07-ev-title {
    font-size: 12px;
    font-weight: 600;
    color: #f1f5f9;
    margin: 0 0 2px;
}

.p07-ev-desc {
    font-size: 11px;
    color: #94a3b8;
    margin: 0;
    line-height: 1.35;
}

.p07-ev-chevron {
    font-size: 16px;
    color: #64748b;
}

.p07-dossier-interpretation-box {
    margin-top: 16px;
    background: rgba(229, 43, 56, 0.08);
    border: 1px solid rgba(229, 43, 56, 0.25);
    border-radius: 8px;
    padding: 12px 14px;
}

.p07-interp-kicker {
    font-size: 9px;
    letter-spacing: 0.12em;
    color: #ff3b4e;
    margin-bottom: 6px;
}

.p07-interp-body-row {
    display: flex;
    gap: 10px;
    align-items: flex-start;
}

.p07-interp-copy {
    font-size: 11px;
    color: #cbd5e1;
    line-height: 1.45;
    margin: 0;
}

/* ============================================================
   PHASE 08: 3D ANATOMICAL ANALYSIS & INSPECTION VIEWPORT
   Matches Master Reference page_12_img_1
   ============================================================ */
.section-phase08-lesion3d {
    position: relative;
    width: 100vw;
    height: 100vh;
    min-height: 100vh;
    background: #000000;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    z-index: 20;
}

.p08-live-stage {
    position: relative;
    width: 100%;
    height: 100%;
    max-width: 1720px;
    max-height: 940px;
    margin: auto;
    display: flex;
    flex-direction: column;
    padding: 24px 44px;
    box-sizing: border-box;
    z-index: 10;
}

.p08-stage-header {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    margin-bottom: 16px;
    border-bottom: 1px solid rgba(255,255,255,0.06);
    padding-bottom: 14px;
}

.p08-kicker {
    font-size: 10px;
    letter-spacing: 0.12em;
    color: #94a3b8;
    display: flex;
    align-items: center;
    gap: 8px;
}

.p08-kicker-bar {
    width: 14px;
    height: 2px;
    background: #e52b38;
}

.p08-title {
    font-size: 26px;
    font-weight: 700;
    color: #fff;
    margin: 4px 0 2px;
}

.p08-subtitle {
    font-size: 12px;
    color: #94a3b8;
    margin: 0;
}

.p08-header-nav {
    display: flex;
    gap: 18px;
    font-size: 11px;
    letter-spacing: 0.08em;
}

.p08-nav-item {
    color: #64748b;
    cursor: pointer;
    transition: color 0.2s;
}

.p08-nav-item.active {
    color: #e52b38;
    border-bottom: 2px solid #e52b38;
    padding-bottom: 2px;
}

.p08-stage-body {
    flex: 1;
    display: grid;
    grid-template-columns: 280px 1fr 340px;
    gap: 24px;
    min-height: 0;
}

/* Left Controls: 6 Mode Buttons & Multi-Planar Views */
.p08-left-controls {
    display: flex;
    flex-direction: column;
    gap: 16px;
    justify-content: space-between;
}

.p08-mode-buttons-container {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.p08-mode-btn {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 14px;
    background: rgba(18, 20, 26, 0.7);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 8px;
    color: #cbd5e1;
    cursor: pointer;
    transition: all 0.2s ease;
    text-align: left;
}

.p08-mode-btn:hover {
    background: rgba(229, 43, 56, 0.1);
    border-color: rgba(229, 43, 56, 0.4);
    color: #fff;
}

.p08-mode-btn.active {
    background: rgba(229, 43, 56, 0.18);
    border-color: #e52b38;
    color: #fff;
    box-shadow: 0 0 16px rgba(229, 43, 56, 0.25);
}

.p08-mode-icon {
    font-size: 14px;
    color: #e52b38;
}

.p08-mode-label {
    font-size: 11px;
    letter-spacing: 0.06em;
    font-weight: 600;
}

.p08-planar-views-box {
    background: rgba(14, 16, 22, 0.75);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px;
    padding: 14px;
}

.p08-box-kicker {
    font-size: 9px;
    letter-spacing: 0.1em;
    color: #94a3b8;
    margin-bottom: 10px;
}

.p08-planar-btns-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
}

.p08-planar-btn {
    position: relative;
    aspect-ratio: 1;
    border-radius: 6px;
    overflow: hidden;
    border: 1px solid rgba(255,255,255,0.08);
    background: #000;
    cursor: pointer;
    padding: 0;
}

.p08-planar-btn img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    opacity: 0.7;
    transition: opacity 0.2s;
}

.p08-planar-btn:hover img,
.p08-planar-btn.active img {
    opacity: 1;
}

.p08-planar-btn.active {
    border-color: #e52b38;
    box-shadow: 0 0 12px rgba(229, 43, 56, 0.4);
}

.p08-plane-label {
    position: absolute;
    bottom: 3px;
    left: 0;
    right: 0;
    font-size: 8px;
    text-align: center;
    color: #fff;
    background: rgba(0,0,0,0.7);
}

/* Center Viewport: Interactive 3D Anatomy Focus & Callout */
.p08-center-viewport {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    height: 100%;
    border-radius: 12px;
    overflow: hidden;
    background: radial-gradient(circle at 50% 50%, #0d1117 0%, #020305 100%);
    border: 1px solid rgba(255,255,255,0.08);
    box-shadow: inset 0 0 60px rgba(0,0,0,0.8);
}

.p08-viewport-interactive-wrap {
    position: relative;
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.p08-anatomy-stage {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
}

.p08-anatomy-art {
    max-width: 90%;
    max-height: 90%;
    object-fit: contain;
    filter: contrast(1.1) brightness(0.95);
}

.p08-callout-beacon {
    position: absolute;
    left: 58%;
    top: 32%;
    display: flex;
    align-items: center;
    gap: 10px;
    cursor: pointer;
    z-index: 10;
}

.p08-beacon-dot {
    width: 14px;
    height: 14px;
    background: #e52b38;
    border-radius: 50%;
    box-shadow: 0 0 14px #e52b38;
    animation: p08PingPulse 2s infinite;
}

.p08-beacon-card {
    background: rgba(14, 16, 22, 0.85);
    border: 1px solid rgba(229, 43, 56, 0.4);
    border-radius: 6px;
    padding: 6px 10px;
    display: flex;
    align-items: center;
    gap: 8px;
    backdrop-filter: blur(8px);
    box-shadow: 0 4px 16px rgba(0,0,0,0.6);
}

.p08-beacon-k {
    font-size: 9px;
    color: #94a3b8;
    display: block;
}

.p08-beacon-v {
    font-size: 11px;
    color: #fff;
    font-weight: 600;
    display: block;
}

/* Right Column: Anatomical Context & Radiological Views */
.p08-right-column {
    display: flex;
    flex-direction: column;
    gap: 14px;
    justify-content: space-between;
}

.p08-context-card {
    background: rgba(14, 16, 22, 0.75);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px;
    padding: 14px;
    backdrop-filter: blur(10px);
}

.p08-card-kicker {
    font-size: 9px;
    letter-spacing: 0.1em;
    color: #94a3b8;
    margin-bottom: 10px;
}

.p08-context-table {
    display: flex;
    flex-direction: column;
    gap: 6px;
}

.p08-context-row {
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    color: #94a3b8;
    border-bottom: 1px solid rgba(255,255,255,0.04);
    padding-bottom: 4px;
}

.p08-context-row strong {
    color: #f1f5f9;
    font-weight: 600;
}

.p08-radio-views-card {
    flex: 1;
    background: rgba(14, 16, 22, 0.75);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px;
    padding: 14px;
    display: flex;
    flex-direction: column;
    min-height: 0;
}

.p08-radio-views-stack {
    display: flex;
    flex-direction: column;
    gap: 8px;
    overflow-y: auto;
    flex: 1;
}

.p08-radio-view-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 10px;
    background: rgba(22, 26, 34, 0.6);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 6px;
    cursor: pointer;
    text-align: left;
    color: #cbd5e1;
    transition: all 0.2s ease;
}

.p08-radio-view-item:hover {
    border-color: rgba(229, 43, 56, 0.3);
    background: rgba(229, 43, 56, 0.06);
}

.p08-radio-view-item.active {
    border-color: #e52b38;
    background: rgba(229, 43, 56, 0.14);
}

.p08-radio-thumb {
    width: 36px;
    height: 36px;
    border-radius: 4px;
    overflow: hidden;
    background: #000;
    flex-shrink: 0;
}

.p08-radio-thumb img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.p08-radio-meta strong {
    display: block;
    font-size: 11px;
    color: #fff;
}

.p08-radio-meta p {
    margin: 2px 0 0;
    font-size: 10px;
    color: #94a3b8;
}

/* ============================================================
   PHASE 09: DYNAMIC CLINICAL DECISION SUPPORT
   Matches Master Reference page_14_img_1
   ============================================================ */
.section-phase09-decision {
    position: relative;
    width: 100vw;
    height: 100vh;
    min-height: 100vh;
    background: radial-gradient(circle at 60% 40%, rgba(14, 16, 22, 0.95) 0%, #030406 100%);
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 20;
}

.p09-live-stage {
    position: relative;
    width: 100%;
    height: 100%;
    max-width: 1680px;
    max-height: 940px;
    margin: auto;
    display: grid;
    grid-template-columns: 440px 1fr;
    gap: 48px;
    padding: 36px 54px;
    box-sizing: border-box;
    align-items: center;
    z-index: 10;
}

.p09-left-column {
    display: flex;
    flex-direction: column;
    height: 100%;
    justify-content: center;
}

.p09-header-brand {
    display: flex;
    flex-direction: column;
    margin-bottom: 20px;
}

.p09-brand-logo {
    font-size: 18px;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: #fff;
}

.p09-brand-sub {
    font-size: 10px;
    letter-spacing: 0.14em;
    color: #94a3b8;
    margin-top: 2px;
}

.p09-anatomy-view {
    position: relative;
    width: 100%;
    height: 560px;
    max-height: 68vh;
    border-radius: 14px;
    overflow: hidden;
    background: #000;
    border: 1px solid rgba(255,255,255,0.08);
    box-shadow: 0 16px 48px rgba(0,0,0,0.7);
    display: flex;
    align-items: center;
    justify-content: center;
}

.p09-anatomy-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    filter: brightness(0.9) contrast(1.15);
}

.p09-right-column {
    display: flex;
    flex-direction: column;
    height: 100%;
    justify-content: center;
    gap: 16px;
}

.p09-decision-header {
    margin-bottom: 2px;
}

.p09-decision-kicker {
    font-size: 10px;
    letter-spacing: 0.14em;
    color: #94a3b8;
    display: block;
    margin-bottom: 6px;
}

.p09-title-row {
    display: flex;
    align-items: center;
    gap: 14px;
}

.p09-pred-title {
    font-size: 32px;
    font-weight: 700;
    margin: 0;
    line-height: 1.1;
}

.p09-conf-badge {
    font-size: 10px;
    letter-spacing: 0.08em;
    background: rgba(229, 43, 56, 0.18);
    border: 1px solid #e52b38;
    color: #ff3b4e;
    padding: 4px 10px;
    border-radius: 20px;
}

.p09-pred-desc {
    font-size: 13px;
    color: #94a3b8;
    margin: 6px 0 0;
}

.p09-timeline-steps-container {
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.p09-step-card {
    position: relative;
    display: grid;
    grid-template-columns: 20px 36px 1fr 220px 20px;
    gap: 14px;
    align-items: center;
    background: rgba(18, 20, 26, 0.7);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 10px;
    padding: 12px 16px;
    backdrop-filter: blur(10px);
    cursor: pointer;
    transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
}

.p09-step-card:hover {
    border-color: rgba(229, 43, 56, 0.4);
    background: rgba(229, 43, 56, 0.06);
    transform: translateX(4px);
}

.p09-step-card.active {
    border-color: #e52b38;
    background: rgba(229, 43, 56, 0.12);
    box-shadow: 0 4px 20px rgba(229, 43, 56, 0.2);
}

.p09-step-timeline-rail {
    display: flex;
    flex-direction: column;
    align-items: center;
    height: 100%;
}

.p09-rail-node {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #e52b38;
    box-shadow: 0 0 8px #e52b38;
    margin-top: 6px;
}

.p09-rail-line {
    width: 2px;
    flex: 1;
    background: rgba(255,255,255,0.1);
    margin-top: 4px;
}

.p09-step-icon-wrap {
    width: 36px;
    height: 36px;
    border-radius: 8px;
    background: rgba(229, 43, 56, 0.14);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.p09-step-title {
    font-size: 11px;
    letter-spacing: 0.08em;
    color: #f1f5f9;
    margin: 0 0 3px;
}

.p09-step-text {
    font-size: 12px;
    color: #cbd5e1;
    margin: 0;
    line-height: 1.35;
}

.p09-step-list {
    margin: 0;
    padding-left: 16px;
    font-size: 11px;
    color: #cbd5e1;
    line-height: 1.3;
}

.p09-step-purpose {
    background: rgba(0,0,0,0.3);
    border-radius: 6px;
    padding: 6px 10px;
    border-left: 2px solid #e52b38;
}

.p09-purpose-label {
    font-size: 9px;
    letter-spacing: 0.1em;
    color: #94a3b8;
    display: block;
}

.p09-purpose-text {
    font-size: 11px;
    color: #cbd5e1;
    margin: 2px 0 0;
    line-height: 1.25;
}

.p09-step-chevron {
    font-size: 18px;
    color: #64748b;
}

.p09-disclaimer-bar {
    display: flex;
    align-items: center;
    gap: 12px;
    background: rgba(229, 43, 56, 0.06);
    border: 1px solid rgba(229, 43, 56, 0.2);
    border-radius: 8px;
    padding: 10px 14px;
    font-size: 11px;
    color: #94a3b8;
}

.p09-disclaimer-icon {
    font-size: 16px;
}

.p09-disclaimer-content strong {
    color: #f1f5f9;
    display: block;
    margin-bottom: 2px;
    font-size: 10px;
    letter-spacing: 0.06em;
}

/* ============================================================
   PHASE 10: CASE REPORT DOSSIER / EXPORT
   Matches Master Reference page_16_img_1
   ============================================================ */
.section-phase10-report {
    position: relative;
    width: 100vw;
    height: 100vh;
    min-height: 100vh;
    background: radial-gradient(circle at 50% 50%, rgba(12, 14, 18, 0.96) 0%, #030406 100%);
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 20;
}

.p10-live-stage {
    position: relative;
    width: 100%;
    height: 100%;
    max-width: 1680px;
    max-height: 940px;
    margin: auto;
    display: grid;
    grid-template-columns: 320px 1fr 340px;
    gap: 40px;
    padding: 36px 48px 48px;
    box-sizing: border-box;
    align-items: center;
    z-index: 10;
}

.p10-left-column {
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.p10-brand-kicker {
    font-size: 12px;
    letter-spacing: 0.16em;
    color: #e52b38;
    margin-bottom: 4px;
}

.p10-kicker {
    font-size: 10px;
    letter-spacing: 0.12em;
    color: #94a3b8;
    margin-bottom: 12px;
}

.p10-hero-title {
    font-size: 38px;
    font-weight: 700;
    color: #fff;
    margin: 0 0 14px;
    line-height: 1.1;
}

.p10-hero-subtitle {
    font-size: 13px;
    color: #94a3b8;
    line-height: 1.5;
    margin: 0;
}

/* Center Column: Physical Layered Case Dossier Card */
.p10-center-column {
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100%;
}

.p10-dossier-stack {
    position: relative;
    width: 440px;
    height: 600px;
    max-height: 70vh;
    cursor: pointer;
    transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}

.p10-dossier-stack:hover {
    transform: translateY(-6px) scale(1.01);
}

.p10-stack-shadow-2 {
    position: absolute;
    inset: 0;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 14px;
    transform: rotate(2.5deg) translate(8px, 6px);
}

.p10-stack-shadow-1 {
    position: absolute;
    inset: 0;
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px;
    transform: rotate(-1.5deg) translate(-4px, 3px);
}

.p10-paper-sheet {
    position: relative;
    width: 100%;
    height: 100%;
    background: #0c0e14;
    border: 1px solid rgba(255,255,255,0.14);
    border-radius: 14px;
    padding: 24px;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 20px 60px rgba(0,0,0,0.85);
}

.p10-doc-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid rgba(255,255,255,0.08);
    padding-bottom: 12px;
}

.p10-doc-brand {
    font-size: 14px;
    letter-spacing: 0.1em;
    color: #fff;
    margin: 0;
}

.p10-doc-title {
    font-size: 10px;
    letter-spacing: 0.12em;
    color: #94a3b8;
}

.p10-doc-radiograph-box {
    position: relative;
    width: 100%;
    height: 240px;
    max-height: 32vh;
    background: #000;
    border-radius: 8px;
    overflow: hidden;
    border: 1px solid rgba(255,255,255,0.08);
    margin: 12px 0;
    display: flex;
    align-items: center;
    justify-content: center;
}

.p10-doc-radiograph-img {
    width: 100%;
    height: 100%;
    object-fit: contain;
}

.p10-doc-lesion-reticle {
    position: absolute;
    width: 30px;
    height: 30px;
    border: 2px dashed #e52b38;
    border-radius: 50%;
    left: 52%;
    top: 48%;
    transform: translate(-50%, -50%);
}

.p10-doc-meta-section {
    display: flex;
    flex-direction: column;
    gap: 8px;
    border-top: 1px solid rgba(255,255,255,0.08);
    padding-top: 12px;
}

.p10-doc-field {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 11px;
}

.p10-doc-label {
    color: #64748b;
    font-size: 9px;
    letter-spacing: 0.08em;
}

.p10-doc-val {
    color: #f1f5f9;
    font-size: 11px;
}

.p10-right-column {
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.p10-report-card {
    background: rgba(14, 16, 22, 0.8);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 24px;
    backdrop-filter: blur(12px);
    box-shadow: 0 12px 36px rgba(0,0,0,0.6);
}

.p10-report-card-header {
    border-bottom: 1px solid rgba(255,255,255,0.08);
    padding-bottom: 12px;
    margin-bottom: 16px;
}

.p10-ready-title {
    font-size: 14px;
    letter-spacing: 0.12em;
    color: #fff;
    margin: 0;
}

.p10-ready-sub {
    font-size: 11px;
    color: #94a3b8;
    margin: 4px 0 0;
}

.p10-checklist {
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin-bottom: 22px;
    font-size: 11px;
}

.p10-check-item {
    display: flex;
    align-items: center;
    gap: 8px;
    color: #cbd5e1;
}

.p10-check-item.ready .p10-dot {
    color: #22c55e;
}

.p10-check-item.muted {
    color: #64748b;
}

.gray-dot {
    color: #64748b;
}

.p10-actions-group {
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.btn-p10-pdf {
    width: 100%;
    padding: 14px;
    background: #e52b38;
    border: none;
    border-radius: 6px;
    color: #fff;
    font-size: 12px;
    letter-spacing: 0.1em;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s ease;
    box-shadow: 0 4px 20px rgba(229, 43, 56, 0.4);
}

.btn-p10-pdf:hover {
    background: #ff3b4e;
    transform: translateY(-2px);
    box-shadow: 0 6px 24px rgba(229, 43, 56, 0.6);
}

.p10-bottom-timeline {
    position: absolute;
    bottom: 20px;
    left: 48px;
    right: 48px;
    display: flex;
    gap: 24px;
    font-size: 10px;
    letter-spacing: 0.1em;
    z-index: 10;
}

.p10-timeline-step {
    background: transparent;
    border: none;
    color: #64748b;
    cursor: pointer;
    transition: color 0.2s;
}

.p10-timeline-step:hover {
    color: #cbd5e1;
}

.p10-timeline-step.active {
    color: #e52b38;
    font-weight: 700;
}
"""

with open('frontend/styles.css', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Line 9705 is index 9704, line 10325 is index 10324
start_idx = 9704
end_idx = 10325  # slice [start_idx:end_idx] will replace through line 10325

print(f"Replacing lines {start_idx+1} to {end_idx}:")
print("First line to replace:", repr(lines[start_idx]))
print("Last line to replace:", repr(lines[end_idx-1]))
print("Line after replacement:", repr(lines[end_idx]))

new_lines = lines[:start_idx] + [NEW_CSS] + lines[end_idx:]

with open('frontend/styles.css', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("Successfully replaced CSS in frontend/styles.css")
