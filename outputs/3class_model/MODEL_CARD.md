# OsteoXAI — 3-Class Model Card (Phase 27)
**Model Identifier:** `OsteoXAI-3C-CosineMargin-v1`  
**Release Date:** September 14, 2026  
**Model Type:** Multimodal Deep Metric Learning & Radiomic Consensus Classifier  
**Status:** Development Candidate Frozen (Primary Classifier)  
**Governance:** Production 5-Class Retained; Locked Test Sealed & Invariant  

---

## 1. Model Overview

The OsteoXAI 3-Class Model is a specialized diagnostic classifier designed to categorize plain musculoskeletal bone radiographs into three clinically actionable tiers:
- **`CLASS 0: NORMAL`** — Physiological bone architecture, intact cortex, homogeneous trabecular pattern.
- **`CLASS 1: BENIGN`** — Non-aggressive bone neoplasm with sharp geographic margins, preserved or expansile remodeled cortex.
- **`CLASS 2: MALIGNANT`** — Primary malignant bone sarcoma (Osteosarcoma, Ewing's Sarcoma, Chondrosarcoma) exhibiting cortical permeation, matrix mineralization, or periosteal reaction.

### **Architecture Summary:**
- **Visual Backbone:** Pretrained EfficientNet-B0 feature extractor (conv-layer feature maps: $1280 \times 7 \times 7$, global average pooled to 1280D).
- **Classification Head:** Angular Metric Learning Cosine Margin Head (`CosineMarginHead3Class`, $s = 30.0, m = 0.35$).
- **Multimodal Engine:** `Hybrid3Classifier` combining 1280D deep vision representations with 12D musculoskeletal oncology radiomic biomarkers (cortical disruption index, spiculation index, Codman's triangle ratio, heterogeneity).
- **Checkpoint Location:** `models/3class/checkpoints/final_frozen_3class_candidate.pth`
- **Checkpoint SHA-256:** `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f`

---

## 2. Intended Use & Clinical Scope

### **Intended Use:**
- AI-assisted decision support for radiologists, orthopedic surgeons, and clinical oncologists evaluating suspected bone tumors on plain radiographs.
- Automated triaging to prevent catastrophic diagnostic dismissal of malignant bone tumors as benign.

### **Out-of-Scope & Contraindications:**
- Autonomous diagnosis without physician review.
- Non-musculoskeletal anatomical scans (e.g., chest radiographs, abdominal X-rays).
- Advanced cross-sectional modalities (CT, MRI, PET) — model is trained exclusively on plain projection radiographs.

---

## 3. Training & Validation Datasets

| Split | Normal | Benign | Osteosarcoma | Ewing's Sarcoma | Chondrosarcoma | Total Malignant | Total Images |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Train Split** | 1,499 | 1,213 | 231 | 23 | 14 | 268 | **2,980** |
| **Validation Split** | 194 | 152 | 37 | 3 | 2 | 42 | **388** |
| **Combined Development** | 1,693 | 1,365 | 268 | 26 | 16 | 310 | **3,368** |
| **Locked Test Set (SEALED)** | *Untouched* | *Untouched* | *Untouched* | *Untouched* | *Untouched* | *Untouched* | **390 (Sealed)** |

- **Duplicate Audit:** Complete cryptographic hash audit verified 0 image collisions across partitions.
- **Patient Isolation:** Train and validation partitions exhibit 0 patient identifier overlap.

---

## 4. Performance Metrics

### **Validation Set Performance ($N = 388$):**
- **Top-1 Accuracy:** 80.93% (314 / 388)
- **Balanced Accuracy:** 83.95%
- **Macro-F1 Score:** 0.8047
- **Malignant Sensitivity:** **95.24% (40 / 42 cases)**
- **Malignant $\to$ Benign Rate:** **0.00% (0 / 42 cases)**
- **Normal Bone Specificity:** 85.57% (166 / 194 cases)
- **Benign Bone Specificity:** 71.05% (108 / 152 cases)
- **Brier Calibration Score:** 0.3240

### **5-Fold Stratified Cross-Validation ($N = 3,368$):**
- **Balanced Accuracy:** $75.52\% \pm 1.51\%$ (95% CI: $[74.19\%, 76.84\%]$)
- **Malignant Sensitivity:** $83.23\% \pm 3.53\%$ (95% CI: $[80.13\%, 86.32\%]$)
- **Malignant $\to$ Benign Rate:** $10.97\% \pm 4.76\%$ (95% CI: $[6.80\%, 15.14\%]$)
- **Normal Recall:** $81.27\% \pm 2.35\%$ (95% CI: $[79.22\%, 83.33\%]$)
- **Benign Recall:** $62.05\% \pm 3.54\%$ (95% CI: $[58.95\%, 65.15\%]$)

---

## 5. Subtype Breakdown & External Probes

### **Subtype Malignancy Recall (Validation Cohort):**
- **Osteosarcoma:** 100.0% (37 / 37 cases)
- **Chondrosarcoma:** 100.0% (2 / 2 cases)
- **Ewing's Sarcoma:** 33.3% (1 / 3 Malignant, 2 Normal, **0 Benign**)

### **Exploratory Web Image Probes (Sanity Check):**
- **User Uploaded Ewing Sarcoma Radiograph (Image 1, former Benign 56.3% in legacy 5-class):**
  - Classified as **MALIGNANT** with **95.1% Vision / 95.9% Hybrid Confidence** ($<0.01\%$ Benign).
- **User Uploaded Ewing Pelvis Radiograph (Image 2):**
  - Classified as **MALIGNANT** with **91.4% Vision / 93.8% Hybrid Confidence**.

---

## 6. Limitations & Governance Disclaimers

1. **Rare-Class Scarcity:** While malignant pooling groups 310 sarcomas together, Ewing's Sarcoma ($N=26$) and Chondrosarcoma ($N=16$) remain rare. Institutional data acquisition is underway to expand these cohorts.
2. **Subtle Cortical Presentation:** Early round-cell permeative lesions with minimal cortical interruption may exhibit elevated normal probabilities; such cases trigger epistemic uncertainty flags.
3. **MANDATORY CLINICAL DISCLAIMER:** Clinical validity, regulatory clearance, and suitability for autonomous clinical diagnosis are **NOT ESTABLISHED**. For investigational and decision-support use only.
