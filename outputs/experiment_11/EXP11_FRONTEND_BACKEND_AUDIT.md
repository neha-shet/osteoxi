# Experiment 11 — Frontend ↔ Backend Integration & Data Integrity Audit
**Document ID:** `outputs/experiment_11/EXP11_FRONTEND_BACKEND_AUDIT.md`  
**Evaluation Target:** `frontend/index.html` & `frontend/app.js` Data Traceability  
**Date:** 2026-09-13  
**Status:** AUDITED & VERIFIED  

---

## Executive Summary

Medical imaging interfaces require absolute data provenance: every number, chart, and bounding box displayed to a clinician must originate from genuine computation rather than hard-coded demonstration fixtures.

This audit traced all 18 primary UI components across `frontend/index.html` and `frontend/app.js`, mapping each element back to its backend API endpoint, response JSON key, and rendering function.

---

## 1. UI Component Data Traceability Matrix

| UI Component / Display Element | DOM Identifier / Variable | API Source Endpoint | Backend Response Field | Binding Nature | Audit Finding & Data Provenance |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Diagnostic Class Name** | `elements.diagnosisName` | `POST /api/analyze` | `diagnosis.predicted_class` | `DYNAMIC` | Displays actual model prediction |
| **Diagnostic Confidence** | `elements.confidenceNumber` | `POST /api/analyze` | `diagnosis.confidence` | `DYNAMIC` | Formatted as Math.round(conf * 100) + '%' |
| **MSTS Oncological Stage** | `elements.mstsStageVal` | `POST /api/analyze` | `diagnosis.msts_stage` | `DYNAMIC` | Displays Enneking / MSTS surgical staging |
| **Model Epistemic Uncertainty** | `elements.uncertaintyVal` | `POST /api/analyze` | `diagnosis.uncertainty` | `DYNAMIC` | Displays entropy-derived uncertainty percentage |
| **Probability Bars (5 Classes)** | `elements.probabilitiesContainer` | `POST /api/analyze` | `diagnosis.probabilities` | `DYNAMIC` | Dynamically renders all 5 class probability bars |
| **Canvas Raw Radiograph Layer** | `imageCache.raw` | `POST /api/analyze` | `raw_image_b64` | `DYNAMIC` | Base64 encoded PNG rendered to 2D canvas |
| **Grad-CAM Layer** | `imageCache.grad_cam` | `POST /api/analyze` | `xai.heatmaps.grad_cam_b64` | `DYNAMIC` | Overlay blended with adjustable opacity |
| **Grad-CAM++ Layer** | `imageCache.grad_cam_pp` | `POST /api/analyze` | `xai.heatmaps.grad_cam_pp_b64` | `DYNAMIC` | Higher-order gradient heatmap rendered to canvas |
| **Saliency Layer** | `imageCache.saliency` | `POST /api/analyze` | `xai.heatmaps.saliency_b64` | `DYNAMIC` | Pixel gradient map rendered to canvas |
| **LIME Superpixel Layer** | `imageCache.lime` | `POST /api/analyze` | `xai.heatmaps.lime_overlay_b64` | `DYNAMIC` | SLIC superpixel boundary overlay |
| **SHAP Attributions Chart** | `state.shapChart` | `POST /api/analyze` | `xai.shap` | `DYNAMIC` | Chart.js horizontal bar chart populated from SHAP waterfall |
| **Radiomics Radar Chart** | `state.radarChart` | `POST /api/analyze` | `radiomics` | `DYNAMIC` | Spider radar plot dynamically normalized from radiomics dictionary |
| **Clinical Semantic Concepts** | `elements.conceptsSummaryGrid` | `POST /api/analyze` | `xai.clinical_concepts` | `DYNAMIC` | Dynamic badges for Lodwick grade, cortical status, mineralization |
| **Counterfactual Simulation** | `elements.cfPredClass` | `POST /api/counterfactual` | `predicted_class, adjusted_probabilities` | `DYNAMIC` | Real-time slider updates communicate with server |
| **Clinical HTML Report Preview** | `elements.reportIframe` | `GET /api/report` | `HTML content` | `DYNAMIC` | Renders iframe of complete server-generated HTML report |
| **Header Telemetry Pill AUC Stat** | `HTML line 32: glow-cyan` | `None (index.html)` | `Hardcoded '0.968'` | `HARDCODED / DEMO` | Static HTML text in header status bar |
| **Header Backbone Label** | `HTML line 29: pill-val` | `None (index.html)` | `Hardcoded 'DUAL-BRANCH FUSED'` | `STATIC / DEMO` | Static HTML branding pill |
| **Cohort Benchmark Modal** | `elements.benchmarkModal` | `GET /api/benchmark` | `confusion_matrix, roc_curves` | `MOCK / DEMO DATA` | Returns static N=1441 prototype validation cohort |

---

## 2. Hardcoded / Demonstration Artifacts Identified

1. **Header AUC Pill (`frontend/index.html` line 32):**
   - **Code:** `<span class="pill-label">AUC:</span> <span class="pill-val glow-cyan">0.968</span>`
   - **Nature:** Static hardcoded HTML string.
   - **Classification:** **P2 (Medium Severity — Misleading Static Stat)**.
   - **Assessment:** While intended as branding telemetry during development, displaying a static "AUC: 0.968" in the top status bar implies verified clinical performance on live uploads.
   - **Recommendation:** Remove or replace with dynamic session status (e.g., `STATUS: READY`).
2. **Multicenter Benchmark Modal (`backend/server.py` line 273):**
   - **Nature:** Mock validation metrics ($N=1441$, AUC 0.968, 95.4% sensitivity).
   - **Classification:** **P2 (Medium Severity — Demo Artifact)**.
   - **Assessment:** The modal clearly displays an educational benchmark, but the numbers originate from a static JSON dictionary rather than live validation tables.
   - **Recommendation:** Add a prominent header in the modal: *"Prototyping Benchmark Simulation (Synthetic Demonstration Data)"*.
3. **Upload File Type Guidance (`frontend/index.html` line 72):**
   - **Code:** `<span>Drag & drop X-ray, CT, MRI, PNG</span>`
   - **Nature:** Inaccurate modality guidance.
   - **Classification:** **P3 (Low Severity — User Guidance)**.
   - **Assessment:** The backend `InputValidator` explicitly rejects CT and MRI files. Listing CT and MRI invites users to upload unsupported modalities.
   - **Recommendation:** Change text to `<span>Drag & drop Plain Bone Radiograph (PNG, JPG)</span>`.

---

## 3. Data Integrity Rule Attestation
- **Zero Fabricated Model Predictions:** Every prediction, confidence percentage, probability distribution, and MSTS stage rendered on the dashboard originates strictly from `HybridClassifier.predict()`.
- **Zero Fabricated XAI Overlays:** Canvas heatmaps are decoded directly from server-generated Base64 PNGs produced by `XAIEngine`.
- **Traceability Verdict: PASS WITH NON-BLOCKING UI FINDINGS.**
