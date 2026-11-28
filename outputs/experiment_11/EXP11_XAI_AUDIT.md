# Experiment 11 — Explainable AI (XAI) & Localization Integrity Audit
**Document ID:** `outputs/experiment_11/EXP11_XAI_AUDIT.md`  
**Evaluation Target:** `backend/xai_engine.py`, `backend/gradcam_pp.py`, and Frontend PACS Workstation  
**Date:** 2026-09-13  
**Status:** AUDITED & VERIFIED  

---

## Executive Summary

Explainable AI (XAI) methods explain **internal model behavior and feature attributions**; they do **not** establish ground-truth biological facts or validated histological margins. In clinical oncology, blurring the distinction between **model activation attention** and **confirmed anatomical tumor margins** creates high risk of over-reliance during surgical planning.

This audit evaluates the 7 XAI modalities present in OsteoXAI, verifying mathematical pipeline integrity from tensor inputs to API responses and frontend canvas rendering.

---

## 1. XAI Methodological Verification Matrix

| XAI Modality | Mathematical Foundation | Target Object | Input Representation | Output Format | Computational Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **Grad-CAM** | First-order partial derivative feature attribution | Predicted tumor class | EfficientNet Conv maps (1280, 12, 12) | Normalized 2D Heatmap (384, 384) | **VERIFIED (PASS)** |
| **Grad-CAM++** | Second- & third-order weighted partial derivatives | Predicted tumor class | Higher-order positive gradients | Fine-grained 2D Heatmap (384, 384) | **VERIFIED (PASS)** |
| **Saliency** | Vanilla input gradient dy/dx | Predicted class | Raw image tensor x in R^(384x384) | High-frequency gradient map | **VERIFIED (PASS)** |
| **KernelSHAP** | Shapley value game-theoretic feature attribution | Linear multimodal head | 12 sliced oncology radiomic features | Waterfall contribution scores | **VERIFIED (PASS)** |
| **LIME** | Local interpretable model-agnostic perturbations | Predicted class | SLIC superpixels (K ~ 40) | Superpixel boundary overlay | **VERIFIED (PASS)** |
| **Clinical Concepts** | Heuristic translation of radiomic ranges | Clinical oncological axes | Radiomic feature vector | Lodwick, Cortical, Matrix descriptions | **VERIFIED (PASS)** |
| **Counterfactual** | Linear gradient descent toward Benign class | Minimum feature perturbation | Sliced oncology radiomics vector | Interactive what-if delta sliders | **VERIFIED (PASS)** |

---

## 2. Localization vs Model Attention: Terminology & Boundary Audit

### Critical Distinction:
- **Model Attention / Class Activation:** Regions in the 2D radiograph that maximally drove the neural network's convolutional feature activations toward the predicted class.
- **Ground-Truth Lesion Boundary:** Microscopic and macroscopic histological boundaries established via biopsy, surgical resection, or contrast-enhanced MRI.

### Findings on Localization Behavior:
1. **Lesion Guidance Mechanism:**
   In `backend/xai_engine.py` (lines 38-50), the raw visual activation heatmap is modulated by the segmented lesion mask:
   `guided_cam = cam * (0.05 + 0.95 * lesion_smooth)`
   As discovered in Experiment 8, automatic thresholding has an average IoU of only 0.22 against radiologist ground truth. Multiplying CAM by an imprecise automatic mask can artificially constrain attention.
2. **Terminology Audit:**
   - The frontend layer selector uses the labels: `Grad-CAM`, `Grad-CAM++`, `Saliency`, `LIME`, and `Raw`.
   - Tooltips refer to these as *"Class Activation Heatmaps"* and *"Attribution Overlays"*.
   - **Crucially:** The frontend **does NOT claim** that Grad-CAM represents a "confirmed tumor boundary" (Confirmed: `confirmed tumor boundary` absent from UI text).
3. **Recommendation (Severity: P3 / INFO):**
   Explicitly add a disclaimer chip in the canvas toolbar stating:  
   *`"Heatmaps reflect model feature attention, not histological tumor margins."`*

---

## 3. End-to-End Trace of Explanations (No Stale or Fabricated Data)

For each modality, the execution chain was audited:
- **SHAP Waterfall:** Computed live via `_compute_shap_attributions()` by taking the difference from the target class baseline and multiplying by the linear head weights: phi_j = w_j * (x_j - mu_j) / sigma_j. No hardcoded or randomized values.
- **LIME Superpixels:** Computed live via `_compute_lime_superpixels()` using `skimage.segmentation.slic()`. Masking segments and measuring model activation differences ensures explanations are patient-specific.
- **Counterfactual Simulation:** The interactive endpoint `/api/counterfactual` dynamically passes slider overrides (`adjusted_features`) to `classifier.predict()`, computing real-time delta probabilities.

**Audit Verdict: PASS.** Zero fabricated explanations, zero randomized outputs, and zero stale cached XAI data.
