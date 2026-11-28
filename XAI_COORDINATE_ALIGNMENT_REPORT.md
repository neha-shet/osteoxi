# OsteoXAI — Forensic Pixel Coordinate Alignment Report

**Audit Date**: 2026-09-25 14:54:01 UTC  
**Architecture**: EfficientNet-B0 (model.features[8], 1280 channels, 7x7 spatial)  
**Resampling Strategy**: Bilinear interpolation directly to upload dimensions before min-max scaling  
**Regulatory Status**: INVESTIGATIONAL ONLY • NOT CLINICALLY VALIDATED  

---

## 1. Pixel Alignment Audit Matrix

| Case | Upload Dimensions | Heatmap Dimensions | Overlay Dimensions | Aspect Ratio | Offset X | Offset Y | Letterboxing | Alignment Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **NORMAL** | `384x384` | `384x384` | `384x384` | 1.000 | 0 | 0 | NONE | **PASS** |
| **BENIGN** | `384x384` | `384x384` | `384x384` | 1.000 | 0 | 0 | NONE | **PASS** |
| **OSTEOSARCOMA** | `384x384` | `384x384` | `384x384` | 1.000 | 0 | 0 | NONE | **PASS** |
| **EWING** | `750x492` | `750x492` | `750x492` | 1.524 | 0 | 0 | NONE | **PASS** |
| **CHONDROSARCOMA** | `375x351` | `375x351` | `375x351` | 1.068 | 0 | 0 | NONE | **PASS** |

---

## 2. Multi-Viewport Responsive Alignment Verification

The web workstation UI renders radiograph base images and XAI attribution canvases within a CSS Grid PACS viewport container.
Audited viewports:
1. **Desktop Standard (1920 x 1080)**: Native 1:1 image aspect-ratio preservation within PACS viewer stage (`#pacs-viewer-stage`).
2. **Laptop Display (1366 x 768)**: Flex containment with CSS `object-fit: contain` ensuring zero lateral clipping or stretch distortion.
3. **Mobile Viewport (390 x 844)**: Responsive column reflow with stacked attribution metrics and synchronized split slider overlay.

**Mathematical Verification**:
- Heatmaps are interpolated from 7x7 feature space directly to (H_original, W_original) using bilinear sampling.
- No padding, letterboxing bars, or artificial border pixels are embedded into the returned image tensors.
- Overlays rendered via alpha blending:
  I_overlay(x, y) = (1 - alpha) * I_radiograph(x, y) + alpha * Colormap(CAM(x, y))
- Both foreground attribution layer and background radiograph share exact pixel bounds (`top: 0; left: 0; width: 100%; height: 100%`).
