# OsteoXAI External Validation v1 Package

This directory contains the complete artifacts, evaluation registers, and explainability visualizations for the **Inference-Only External Validation** of the production OsteoXAI model against 8 biopsy-confirmed, CC BY 4.0 rare-class radiographs.

## Directory Structure & Catalog

```
outputs/rare_class_expansion/external_validation_v1/
|-- EXTERNAL_VALIDATION_REPORT.md   # Comprehensive 12-section technical & clinical AI evaluation report
|-- MODEL_INTEGRITY_CHECK.md        # Pre/post SHA-256 cryptographic verification manifest
|-- PER_IMAGE_PREDICTIONS.csv       # Per-image predictions, confidence, and 5-class softmax probabilities
|-- PATIENT_LEVEL_RESULTS.csv       # Multi-view aggregation, concordance, and patient-level accuracy
|-- GRADCAM_RESULTS.csv             # Quantitative Grad-CAM++ statistics (area, peak, mean, centroid, tag)
|-- CONFUSION_MATRIX.csv            # 5x5 multi-class confusion matrix
|-- README.md                       # This catalog and reproduction document
`-- visualizations/                 # 8 four-panel Grad-CAM++ explanation figures (original, heatmap, overlay, saliency contour)
    |-- EW_PMC13136729_Fig1_gradcam.png
    |-- EW_PMC13381017_Fig1A_Lateral_gradcam.png
    |-- EW_PMC13381017_Fig1B_AP_gradcam.png
    |-- EW_PMC12648448_Fig1_gradcam.png
    |-- CS_PMC12867468_Fig1B_gradcam.png
    |-- CS_PMC12996726_Fig1a_gradcam.png
    |-- CS_PMC12508602_Fig1A_gradcam.png
    `-- CS_PMC12508602_Fig2A_gradcam.png
```

## Summary of Findings

* **Cohort:** 8 radiographs across 6 independent patients (4 Ewing Sarcoma, 4 Chondrosarcoma).
* **Ewing Sarcoma Raw Accuracy:** **0 / 4 (0.00%, N=4)** (0 / 3 patients).
* **Chondrosarcoma Raw Accuracy:** **0 / 4 (0.00%, N=4)** (0 / 3 patients).
* **Production Integrity:** **100% BITWISE INVARIANT** (Zero parameter updates, zero fine-tuning, zero split modifications).
* **Governance Status:** Evaluation-only holdout; locked test set and active dataset remain sealed.
