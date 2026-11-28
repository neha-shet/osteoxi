# OsteoXAI Phase 40 & 40.1: Multi-XAI PACS Integration & Scientific Consistency Audit Report

**Date:** September 20, 2026  
**System Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Phase 40 Completion Token:** `PHASE40_MULTI_XAI_PACS_INTEGRATION_COMPLETE`  
**Phase 40.1 Completion Token:** `PHASE40_1_SCIENTIFIC_CONSISTENCY_AUDIT_COMPLETE`  

---

## 1. Executive Summary

Phase 40 successfully integrated the multi-method explainability suite into the OsteoXAI PACS-style investigational workstation. Clinicians and researchers can now dynamically evaluate and contrast model visual explanations across three scientifically validated explainability methods:
1. **Standard Grad-CAM:** Gradient-weighted class activation mapping targeting the final convolutional layer (`model.features[8]`).
2. **Image LIME:** Local interpretable model-agnostic explanations utilizing SLIC superpixel segmentation and linear ridge surrogate regression.
3. **Sampled KernelSHAP:** Cooperative game-theoretic attribution using Sampled KernelSHAP-style superpixel attribution via weighted linear coalition regression over SLIC superpixel segments with a blurred radiograph baseline reference and post-hoc efficiency adjustment, strictly tagged with `exact_enumeration: false`.

All three methods are integrated through a unified backend service layer (`backend/investigational_5class/xai_multi.py`), consumed via FastAPI endpoints (`/investigational/5class/explain` and `/investigational/5class/compare`), and rendered interactively within the dark-themed diagnostic PACS interface (`frontend/investigational_5class/`).

Following integration, **Phase 40.1 conducted a forensic scientific consistency audit**, reconciling all SHAP configuration details, model scopes, and evaluation metrics with the authoritative Phase 39.1 mathematical audit.

---

## 2. Multi-XAI Architecture & Backend Orchestration

### 2.1 Model Scope Distinction
A rigorous distinction is maintained between diagnostic prediction inference and explainability generation:
- **Prediction Model Scope:** **25-Checkpoint Soft-Vote Ensemble** (5 Seeds: 42, 1337, 2026, 2027, 2028 $\times$ 5 Folds: 0..4).
- **Explanation Model Scope:**
  - **Grad-CAM Mode A (seed42):** Canonical single checkpoint (`Seed 42 Fold 0`).
  - **Grad-CAM Mode B (ensemble):** 5-seed Fold 0 spatial average (`Seeds: 42, 1337, 2026, 2027, 2028`).
  - **Image LIME:** Canonical single checkpoint (`Seed 42 Fold 0`).
  - **Sampled KernelSHAP:** Canonical single checkpoint (`Seed 42 Fold 0`).

### 2.2 Unified Engine (`xai_multi.py`)
- **Target Resolution:** If no target class is specified, attributions default to the model's top predicted class. Callers can explicitly target any of the 5 classes ($0 = \text{NORMAL}$, $1 = \text{BENIGN}$, $2 = \text{OSTEOSARCOMA}$, $3 = \text{EWING}$, $4 = \text{CHONDROSARCOMA}$) to explore counterfactual attention.
- **Normalization & Colormap:** Attribution heatmaps are clamped to non-negative positive values, min-max normalized to $[0.0, 1.0]$, and blended with the input radiograph using `cv2.applyColorMap` at an opacity coefficient of $\alpha = 0.45$.
- **Backward Compatibility:** All existing response fields expected by Phase 36 and Phase 37 test harnesses (`overlay_image`, `overlay_base64_png`, `heatmap`, `mode`, `seed_count`, `mode_details`, `cam_statistics`) are strictly preserved.

### 2.3 Synchronized Multi-XAI Comparison (`/compare`)
The `/investigational/5class/compare` endpoint executes all three explainers in sequence on a single submitted radiograph for a designated target class:
```json
{
  "comparison_notice": "Method comparison for research investigation. No ranking or best-method determination is implied.",
  "prediction_model_scope": "25-Checkpoint Soft-Vote Ensemble (5 Seeds x 5 Folds)",
  "target_class_index": 2,
  "target_class_label": "OSTEOSARCOMA",
  "predicted_class_index": 2,
  "predicted_class_label": "OSTEOSARCOMA",
  "target_probability": 0.824,
  "total_runtime_ms": 8046.6,
  "methods": {
    "gradcam": { "explanation_model_scope": "Seed 42 Fold 0 (Single Checkpoint)", "runtime_ms": 142.1 },
    "lime": { "explanation_model_scope": "Seed 42 Fold 0 (Single Canonical Checkpoint)", "surrogate_r2": 0.314, "superpixel_algorithm": "SLIC", "superpixel_count": 32, "runtime_ms": 3892.4 },
    "shap": { "explanation_model_scope": "Seed 42 Fold 0 (Single Canonical Checkpoint)", "exact_enumeration": false, "efficiency_residual_post_hoc": 2.98e-8, "superpixel_algorithm": "SLIC", "baseline_type": "Blurred radiograph baseline (Gaussian blur, sigma=6.0)", "runtime_ms": 4012.1 }
  },
  "regulatory_status": "INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY"
}
```

---

## 3. PACS Interface Layout & User Experience

The OsteoXAI workstation layout maintains diagnostic density and strict separation of concerns:

```
+-----------------------------------------------------------------------------------------------------------------------+
|  OSTEOXAI RESEARCH PACS  |  [ Standard Grad-CAM ]  [ Image LIME ]  [ Sampled KernelSHAP ]  |  [ Compare XAI ]         |
+------------------------------------+----------------------------------+-----------------------------------------------+
| QUADRANT 1: ORIGINAL DICOM         | QUADRANT 2: ATTENTION ANALYSIS   | QUADRANT 3: METRICS & HUD                     |
| - High-bit depth viewport          | - Dual Overlay / Split Slider    | - Peak Attribution / Spatial Density          |
| - Preset radiograph selector       | - Predicted vs Target Banner     | - Method Property & Dynamic Labels            |
| - Window/Level & Invert controls   | - Reset Target Action Button     | - Scope: Expl (Seed42 Fold0) vs Pred (25-Fold)|
+------------------------------------+----------------------------------+-----------------------------------------------+
| QUADRANT 4: 25-FOLD SOFT-VOTING ENSEMBLE CLASSIFICATION                                                              |
| - Interactive class rows (Click to target explainers)                                                                |
| - 5-class probability spectrum & secondary malignancy risk indicator                                                  |
+-----------------------------------------------------------------------------------------------------------------------+
```

### Key UI Features & Disclosures:
1. **Method Tabs:** Dedicated segmented controls allow immediate switching between Grad-CAM, LIME, and KernelSHAP.
2. **Predicted vs Target Banner:** Clear visual separation prevents confusion between what the model predicted and which class attribution is being rendered.
3. **Interactive Target Re-routing:** Clicking any row in the classification table immediately recomputes the active explanation for that specific class. A "RESET TO PREDICTED" action restores default alignment.
4. **Model Scope Card:** Explicitly displays:
   `Model Scope: Explanation: Seed 42 Fold 0 (Single Checkpoint) | Prediction: 25-Fold Ensemble`
5. **Method Details Card:**
   - **For LIME:** Displays Local Surrogate $R^2$ fidelity, superpixel segment count ($M \approx 36$ via SLIC), and perturbation sample size ($N = 120$). Discloses: *"Image LIME is an investigational local perturbation-based model explanation. Results may vary with perturbation sampling."*
   - **For Sampled KernelSHAP:** Displays Efficiency Residual (post-hoc adjusted), coalition count ($N = 120$), Baseline: *"Blurred radiograph baseline"*, and explicitly tags `exact_enumeration: false`. Discloses: *"Attribution depends on superpixel segmentation and baseline configuration."*
6. **Synchronized 3-Panel Comparison Modal:**
   - Clicking `[ Compare XAI ]` queries `/investigational/5class/compare`.
   - Side-by-side comparison modal displays all three attributions for the identical target class without ranking, scoring, or claiming any "winner" or "best" method.
   - Header banner explicitly states: *"All methods evaluated on the identical input radiograph and target class. No ranking or best-method determination is implied."*

---

## 4. Comprehensive Validation & Verification Results

### 4.1 Automated Test Suites
| Suite | Script | Tests | Passed | Failed | Status |
|---|---|---|---|---|---|
| **Multi-XAI API Suite** | `outputs/phase40/scripts/test_multi_xai_api.py` | 20 | 20 | 0 | **PASS** |
| **Phase 39 LIME/SHAP Suite** | `outputs/phase39/scripts/test_lime_shap.py` | 15 | 15 | 0 | **PASS** |
| **Phase 37 PACS Frontend Suite** | `outputs/phase37/scripts/test_pacs_frontend.py` | 10 | 10 | 0 | **PASS** |
| **Phase 31 System Integrity Suite**| `outputs/phase31/scripts/verify_phase31_integrity.py` | 5 | 5 | 0 | **PASS** |
| **Playwright Browser Visual QA** | `outputs/phase40/scripts/run_multi_xai_browser_qa.py` | 21 | 21 | 0 | **PASS** |

### 4.2 Browser Visual QA Verification (Playwright)
- **Desktop (1920x1080):** Full 4-quadrant layout, zero clipping, complete interactive switching verified.
- **Laptop (1366x768):** Grid flexbox gracefully adapts, canvas scaling intact.
- **Tablet (768x1024):** Responsive single-column reflow verified with zero element collisions.
- **Browser Errors:** Exactly 0 page errors or unhandled console exceptions.

---

## 5. Method Runtime & Operational Characteristics (Integration Suite)

The table below reflects operational runtime characteristics of the service layer under CPU inference:

| Operational Metric | Standard Grad-CAM | Image LIME | Sampled KernelSHAP |
|---|---|---|---|
| **Algorithmic Basis** | Final Conv Layer Gradients | Local Linear Surrogate (`Ridge`) | Shapley Coalition Regression (`Ridge`) |
| **Feature Granularity** | Feature Map Grids ($7 \times 7$) | SLIC Superpixels ($M \approx 36$) | SLIC Superpixels ($M \approx 30\text{–}36$) |
| **Interactive Latency** | **140 – 220 ms** | **3.8 – 4.5 s** | **3.9 – 4.6 s** |
| **Baseline Reference** | N/A (Activation-based) | Gaussian blur background | Blurred radiograph baseline ($\sigma=6.0$) |
| **Exact Enumeration** | N/A | N/A | **FALSE** ($N = 120 \ll 2^{30}$) |
| **Efficiency Property** | N/A | N/A | Numerically enforced via post-hoc redistribution |
| **Explanation Scope** | Seed 42 Fold 0 (or 5-Seed Mean) | Seed 42 Fold 0 | Seed 42 Fold 0 |
| **Prediction Scope** | 25-Fold Ensemble | 25-Fold Ensemble | 25-Fold Ensemble |

*Note: The operational metrics above reflect service integration latencies. The authoritative scientific benchmark comparing explainability fidelity is documented below in Table 5.2.*

### Table 5.2: Authoritative Standardized Benchmark (Validated in Phase 39.1)
Evaluated across 10 representative audit cases under identical Gaussian blur occlusion protocol ($0\%, 10\%, 20\%, 30\%, 40\%, 50\%$ occlusion):

| Method | Standardized Deletion AUC (Lower = Better) | Standardized Insertion AUC (Higher = Better) | Model Randomization Sanity (10 Cases) |
|---|:---:|:---:|:---:|
| **Standard Grad-CAM** | $0.2852$ | $0.3410$ | **PASS** ($r < 0.50$) |
| **Image LIME** | $0.3027$ | $0.3551$ | **PASS** ($r < 0.50$) |
| **Sampled KernelSHAP** | **$0.2757$** | **$0.3764$** | **PASS** ($r = 0.0163$, Spearman $r = -0.0066$) |

---

## 6. Strict Research Guardrails & Firewall Verification

1. **Zero Retraining:** No model checkpoints were trained, fine-tuned, or re-saved.
2. **Production Isolation:**
   - `backend/server.py` and `backend/hybrid_classifier.py` remain **bitwise invariant** (SHA-256 matching reference `46f3eb53...`).
   - Production 3-class endpoint operates without dependency on investigational 5-class code.
3. **Locked Test Set Isolation:**
   - `outputs/splits/test_split_LOCKED.csv` (SHA-256: `b9113953...`) untouched.
   - `outputs/cache/features_test_locked.npz` (SHA-256: `d87e1392...`) untouched.
   - Locked test set access count: **0**.
4. **Language & Ethical Safeguards:**
   - All PACS UI panels and generated reports strictly label visual maps as **"MODEL ATTENTION / MODEL-ASSOCIATED IMAGE REGION"**.
   - Required Grad-CAM Disclaimer: *"Grad-CAM indicates model-associated image regions and does not establish tumor localization, lesion boundaries, segmentation, or clinical diagnosis."*
   - Prominent header and footer disclaimers state: `INVESTIGATIONAL USE ONLY — NOT FOR CLINICAL DIAGNOSTIC USE`.

---

## 7. Authoritative Phase 40 Artifacts Archive

All verification artifacts and screenshots are archived in `outputs/phase40/`:
1. `outputs/phase40/audit/multi_xai_gradcam.png` — Standard Grad-CAM view at 1920x1080.
2. `outputs/phase40/audit/multi_xai_lime.png` — Image LIME view with surrogate $R^2$ card.
3. `outputs/phase40/audit/multi_xai_shap.png` — Sampled KernelSHAP view with efficiency residual card.
4. `outputs/phase40/audit/multi_xai_comparison.png` — Synchronized 3-panel side-by-side comparison modal.
5. `outputs/phase40/audit/viewport_laptop_1366x768.png` — Responsive audit for laptop viewports.
6. `outputs/phase40/audit/viewport_tablet_768x1024.png` — Responsive audit for tablet viewports.
7. `outputs/phase40/audit/multi_xai_api_test_results.json` — 20/20 API test execution log.
8. `outputs/phase40/audit/multi_xai_browser_qa_report.json` — 21/21 Playwright visual test verification log.

---

## 8. Scientific Consistency Corrections — Phase 40.1

This forensic section documents all scientific, mathematical, and terminology reconciliations conducted following the Phase 39.1 audit:

1. **Actual SHAP Configuration:**
   - **Algorithm:** SLIC superpixels (via `skimage.segmentation.slic`), **not** Quickshift.
   - **Superpixels ($M$):** Configured as `num_segments = 30` (practical range $M \in [20, 36]$ after boundary clustering). The earlier claim of $M = 160$ was an accidental documentation error in the draft report narrative and has been rectified.
   - **Coalition Samples ($N$):** $N = 120$ samples with deterministic boundary inclusion (all-ones, all-zeros, leave-one-in, leave-one-out) followed by random binary coalitions.
   - **Baseline:** Blurred radiograph baseline via Gaussian filtering ($\sigma = 6.0$).
   - **Random Seed:** Fixed at seed $42$.
   - **Model Checkpoint:** Single canonical checkpoint (`Seed 42 Fold 0`).

2. **Actual Model Scope per XAI Method:**
   - Diagnostic Prediction: 25-checkpoint soft-vote ensemble (5 seeds $\times$ 5 folds).
   - Grad-CAM Mode A: `Seed 42 Fold 0` single checkpoint.
   - Grad-CAM Mode B: `5-Seed Fold 0 Mean` spatial average.
   - Image LIME: `Seed 42 Fold 0` single checkpoint.
   - Sampled KernelSHAP: `Seed 42 Fold 0` single checkpoint.
   - UI and API metadata have been updated to explicitly disclose this distinction.

3. **Exact vs. Sampled Terminology:**
   - Authoritative Name: **"Sampled KernelSHAP-style superpixel attribution"**.
   - UI Name: **"Sampled KernelSHAP"**.
   - The terms "exact SHAP", "exact Shapley", "exact attribution", or "exact enumeration" are strictly prohibited. `exact_enumeration: false` is permanently asserted.

4. **Efficiency Property & Post-Hoc Adjustment:**
   - The phrase "Theoretical Guarantee" has been removed from all documentation and UI elements.
   - Documented accurately: The sampled weighted regression is unconstrained; the efficiency property ($\sum \phi_i = f(x) - f(\text{baseline})$) is **numerically enforced via post-hoc additive residual redistribution** ($\phi_{c, i} = \text{raw\_phi}_i + \frac{\Delta f - \sum \text{raw\_phi}}{M}$).

5. **Benchmark Reconciliation:**
   - Historical values from the draft integration table ($0.384, 0.372, 0.362$ and $0.428, 0.441, 0.452$) represented exploratory integration runtimes and have been removed from the authoritative benchmark.
   - Table 5.2 formally reaffirms the Phase 39.1 standardized values (SHAP Del: $0.2757$ / Ins: $0.3764$; Grad-CAM Del: $0.2852$ / Ins: $0.3410$; LIME Del: $0.3027$ / Ins: $0.3551$) as the authoritative scientific standard.

6. **Randomization Sanity Reconciliation:**
   - The values $r \approx 0.05, 0.01, 0.002$ were single-image smoke test sanity values and are documented as an operational smoke check.
   - The Phase 39.1 10-case evaluation (SHAP Mean Pearson $r = 0.0163$, Spearman $r = -0.0066$) remains the authoritative sanity test benchmark.

7. **Superpixel Sensitivity Disclosure:**
   - Added explicit notice: *"Attribution depends on superpixel segmentation and baseline configuration."*
   - Preserves the Phase 39.1 finding that superpixel granularity sensitivity is Partial ($r = 0.5372$ between $M=30$ and $M=45$).

8. **Baseline Disclosure:**
   - Added explicit disclosure: *"Baseline: Blurred radiograph baseline"*.
   - Disclosed that the baseline reference is a numerical construct to measure feature removal, not a clinically meaningful image.

9. **Localization Terminology Correction:**
   - All references to "coarse localization", "tumor localization", or "lesion boundary" have been systematically purged in favor of scientifically neutral terminology: **"model-associated spatial attribution"**, **"model-associated image regions"**, and **"target-class attribution"**.
   - Mandatory Phase 38 Grad-CAM disclaimer is preserved intact.

---

```
============================================================
PHASE40_1_SCIENTIFIC_CONSISTENCY_AUDIT_COMPLETE
============================================================
Decision: B (PASS WITH CORRECTIONS — INTEGRATION VALID BUT REPORT/TERMINOLOGY REQUIRED CORRECTION)
SHAP_CONFIGURATION: PASS
SHAP_TERMINOLOGY: PASS
MODEL_SCOPE_AUDIT: PASS
BENCHMARK_RECONCILIATION: PASS
LIME_DISCLOSURE: PASS
GRADCAM_TERMINOLOGY: PASS
API_REGRESSION: PASS
BROWSER_QA: PASS
PRODUCTION_FIREWALL: PASS
LOCKED_TEST: SEALED
STATUS: INVESTIGATIONAL_ONLY
============================================================
```
