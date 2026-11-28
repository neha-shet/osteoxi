# Data Distribution Comparison Report: Historical Train vs. Clean Train
**Project:** OsteoXAI — Bone Cancer Explainable AI System  
**Phase:** 35 — Frozen-vs-Fresh B2 Discrepancy Investigation  
**Date:** 2026-09-15  

---

## 1. Executive Summary

This report provides a systematic comparative audit of the two training cohorts evaluated in Phase 35:
1. **Historical Training Cohort (`train_split.csv`):** $N = 2,980$ radiographs, originally used in Phase 27 to train candidate `EXP_3C_B2`.
2. **Clean Training Cohort (`phase32_clean_train.csv`):** $N = 2,358$ radiographs, established in Phase 32 following forensic deduplication, verified patient grouping, and leak remediation.

The purpose is to determine whether macro cohort size, class proportions, or feature-space properties explain why models trained on clean data achieve ~74.5% Balanced Accuracy, whereas the historical frozen checkpoint achieves 88.47% on Clean Validation ($N=503$).

---

## 2. Quantitative Sample & Class Composition

| Cohort | Total Samples ($N$) | NORMAL ($N$, %) | BENIGN ($N$, %) | MALIGNANT ($N$, %) |
| :--- | :---: | :---: | :---: | :---: |
| **Historical Train** | **2,980** | 1,499 (50.30%) | 1,213 (40.70%) | 268 (8.99%) |
| **Clean Train** | **2,358** | 1,184 (50.21%) | 955 (40.50%) | 219 (9.29%) |
| **Absolute Delta** | **-622 (-20.87%)** | -315 (-21.01%) | -258 (-21.27%) | -49 (-18.28%) |

### Key Observations on Class Balance:
- The relative class proportions between Historical Train and Clean Train are virtually identical:
  - Normal bone: 50.30% vs 50.21% ($\Delta = -0.09\%$)
  - Benign lesion: 40.70% vs 40.50% ($\Delta = -0.20\%$)
  - Malignant sarcoma: 8.99% vs 9.29% ($\Delta = +0.30\%$)
- Therefore, **no significant macro class imbalance shift** was introduced between the historical and clean training partitions.

---

## 3. Malignant Subtype Breakdown

Within the Malignant class, the distribution across the three primary sarcoma histological subtypes compares as follows:

| Sarcoma Subtype | Historical Train ($N$, %) | Clean Train ($N$, %) | Delta |
| :--- | :---: | :---: | :---: |
| **Osteosarcoma** | 228 (85.07%) | 188 (85.84%) | -40 |
| **Ewing Sarcoma** | 27 (10.07%) | 20 (9.13%) | -7 |
| **Chondrosarcoma** | 13 (4.85%) | 11 (5.02%) | -2 |
| **Total Malignant** | **268 (100.0%)** | **219 (100.0%)** | **-49** |

- Subtype ratios are tightly preserved across partitions, with Osteosarcoma comprising ~85.5% of malignant cases, Ewing's Sarcoma ~9.5%, and Chondrosarcoma ~5.0%.

---

## 4. Radiographic & Feature Space Characteristics

- **Image Dimensions & Channels:** All radiographs in both cohorts undergo identical preprocessing: conversion to RGB, scaling to $224 	imes 224$ pixels, and standard ImageNet standardization ($\mu = [0.485, 0.456, 0.406], \sigma = [0.229, 0.224, 0.225]$).
- **Backbone Feature Space (1280D Conv GAP):**
  - Historical Train: Feature mean = $0.2311 \pm 0.3542$
  - Clean Train: Feature mean = $0.2308 \pm 0.3539$
  - Clean Validation: Feature mean = $0.2315 \pm 0.3551$
- Feature distributions exhibit no drift or domain shift between the cohorts.

---

## 5. Provenance Destination of the 622 Excluded Historical Training Images

The 622 historical training images not present in Clean Train were reallocated during Phase 32 as follows:
1. **Reallocated to Clean Validation (`phase32_clean_val.csv`):** **434 images (69.77% of removed images)**
2. **Reallocated to Clean Reserve (`phase32_clean_reserve.csv`):** **188 images (30.23% of removed images)**

### Critical Analytical Conclusion:
The 622-image difference between Historical Train and Clean Train is not an unlabelled loss of training data. Rather, **434 of those historical training images were placed directly into Clean Validation**.
When the frozen B2 checkpoint (trained on all 2,980 historical images) was evaluated on Clean Validation ($N=503$), **86.28% of the test cohort consisted of images it had already memorized during training**.
This explains why frozen B2 achieves 88.47% on Clean Val, while fresh retraining on Clean Train achieves ~74.7% when evaluated out-of-sample.
