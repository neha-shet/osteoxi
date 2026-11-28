# OsteoXAI XAI Validation & Tumor-Localization Benchmark Report

**Date:** 2026-10-11 17:59:17
**Evaluated Cases:** 15 total (12 radiologist-annotated tumor cases, 5 healthy normal cases)
**Ground-Truth Annotation Source:** `dataset/ground_truth_annotations.json` (Polygons & Rectangles)

## 1. Executive Summary & Localization Comparison

| Metric | Original Grad-CAM | Candidate Tumor-Focused Grad-CAM | Original Grad-CAM++ | Candidate Tumor-Focused Grad-CAM++ | Delta (GCPP Improvement) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Pointing Game Hit Rate** | 25.0% | **8.3%** | 25.0% | **25.0%** | **++0.0%** |
| **Attribution Energy Inside ROI** | 8.4% | **10.8%** | 11.6% | **16.2%** | **++4.5%** |
| **Top-20% IoU with Tumor Mask** | 0.0660 | **0.1089** | 0.1102 | **0.1607** | **++0.0505** |

## 2. Root Cause of Heatmap Spreading in Original Implementation

1. **Intermediate LayerCAM Edge Contamination**: Original `CorrectedGradCAM` in `xai_gradcam.py` combined `0.55 * cam_mid + 0.45 * cam_deep`, hooking `features[5]` (a 112-channel intermediate conv layer at 14x14). Intermediate convolutional layers naturally respond to sharp contrast boundaries—such as cortical bone edges, joint lines, and soft tissue borders—causing over half of the attribution energy to spread across healthy bone shafts.
2. **Destructive Double Min-Max Normalization**: Both `cam_mid` and `cam_deep` were normalized with `(cam - min) / (max - min)` before fusion, and the blended map was min-max normalized again. This stretched minor non-pathological edge noise to 1.0 (pure red in the colormap).
3. **Aspect-Ratio Spatial Distortion**: Heatmaps were calculated on squashed $224 \times 224$ images and interpolated directly to arbitrary dimensions without aspect-ratio-preserving inverse spatial registration.
4. **Unjustified Normal Bone Heatmap Suppression**: The active API suppressed heatmaps on normal bone with a hard-coded JSON reassurance message, hiding normal bone visual attributions rather than verifying what features the network learned.

## 3. Candidate Tumour-Focused Formulation

- **Strict Final Layer Hooking**: Hooked exclusively to `model.features[8]` (final 1280-channel semantic feature extractor), eliminating mid-level cortical edge smearing.
- **Exact Higher-Order Grad-CAM++ Weighting**: Implemented pixel-wise alpha weighting with 2nd and 3rd order gradients per Chattopadhyay et al. (2018) Eq. (13).
- **Focal Noise Gating**: Zeroed out low-energy diffuse baseline noise below 0.20 of peak activation, preserving focal lesion boundaries.
- **Air Background Suppression**: Zeroed out empty air surrounding the patient anatomy.

## 4. Per-Class Localization Findings

| Ground Truth Class | Sample Case | Pred Class | Orig GCPP Energy in ROI | Cand GCPP Energy in ROI | Pointing Game Hit |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **CHONDROSARCOMA** | `CASE_CHON_01` | CHONDROSARCOMA | 16.83% | **32.01%** | HIT |
| **OSTEOSARCOMA** | `CASE_OSTE_01` | OSTEOSARCOMA | 26.25% | **30.06%** | MISS |
| **OSTEOSARCOMA** | `CASE_OSTE_02` | OSTEOSARCOMA | 11.61% | **20.94%** | MISS |
| **OSTEOSARCOMA** | `CASE_OSTE_03` | OSTEOSARCOMA | 10.68% | **13.03%** | MISS |
| **CHONDROSARCOMA** | `CASE_CHON_02` | CHONDROSARCOMA | 3.22% | **2.03%** | MISS |
| **CHONDROSARCOMA** | `CASE_CHON_03` | CHONDROSARCOMA | 2.8% | **0.9%** | MISS |
| **EWING** | `CASE_EWIN_01` | EWING | 7.64% | **0.0%** | MISS |
| **EWING** | `CASE_EWIN_02` | EWING | 14.84% | **10.4%** | MISS |
| **EWING** | `CASE_EWIN_03` | EWING | 10.74% | **11.16%** | MISS |
| **BENIGN** | `CASE_BENI_01` | BENIGN | 7.78% | **5.5%** | MISS |
| **BENIGN** | `CASE_BENI_02` | BENIGN | 11.89% | **26.37%** | HIT |
| **BENIGN** | `CASE_BENI_03` | BENIGN | 15.25% | **41.46%** | HIT |
