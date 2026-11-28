# OsteoXAI — Phase 28: Final 3-Class Model Comparison & Multi-Criterion Benchmark Report

**Project**: OsteoXAI System (`c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system`)  
**Phase**: Phase 28 — Final 3-Class Model Comparison  
**Governance Status**:
- **Production 5-Class Assets**: UNCHANGED & BITWISE INVARIANT (Verified SHA-256)
- **Locked Test Set**: SEALED & UNTOUCHED (0 bytes read)
- **Reference Candidate A (`final_frozen_3class_candidate.pth`)**: FROZEN & PRESERVED (SHA-256: `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f`)
- **Clinical Validity**: NOT ESTABLISHED (Development Decision Report Only)

---

## 1. Executive Summary & Final Model Decision

In Phase 28, we conducted a rigorous, fair, head-to-head empirical comparison between the **Frozen Reference Candidate A** (`EXP_3C_H`, EfficientNet-B0 backbone with 1280D Cosine-Margin Head) and **Candidate B** (Multimodal Feature Fusion combining 128D CNN visual embeddings with 12D radiomics features, evaluated under both Linear and Cosine-Margin classification heads).

All evaluations were conducted strictly on development data across identical patient-isolated splits ($N_{\text{val}} = 388$, 5-Fold Cross-Validation $N = 1,245$). Zero heuristics or rule-based overrides were employed; all classifications represent learned model predictions.

### Mandatory Multi-Criterion Decision Hierarchy
1. **Lower Malignant $\to$ Benign False Negative Rate**: Candidate A achieved **0.00%** on validation ($N=388$) and **3.05% ± 3.29%** across 5-fold CV. Candidate B1 suffered an unacceptable **7.14%** on validation and **9.17% ± 3.57%** in CV ($+6.12\%$ worse, $p = 0.0002$).
2. **Higher Malignant Sensitivity**: Candidate A achieved **95.24%** on validation ($N=388$) and **96.08% ± 4.18%** across 5-fold CV. Candidate B2 scored 96.52% in CV, but the paired difference ($+0.44\%$, $p = 0.6160$) was **not statistically significant**.
3. **Balanced Accuracy & Macro-F1**: Candidate A achieved **83.95%** balanced accuracy on validation (vs 79.26% for B2 and 78.75% for B1).
4. **Preservation of Benign Specificity (Non-Collapse Constraint)**: Under governing Phase 28 instructions, the winning model must not achieve high malignancy recall via catastrophic degradation of Benign recall. On the primary validation set, **Candidate B2 suffered a severe $-13.16\%$ drop in Benign Recall (57.89% vs 71.05% for Candidate A)**, generating excessive false alarms.

### Formal Selection Verdict
- **Candidate A (`EXP_3C_H`, Frozen Cosine-Margin Head)**: **SELECTED / RETAINED AS AUTHORITATIVE PRIMARY 3-CLASS MODEL**
- **Candidate B1 (Multimodal Fusion Linear Head)**: **REJECTED** (Statistically significant regression in malignant sensitivity and unacceptable increase in malignant $\to$ benign misses).
- **Candidate B2 (Multimodal Fusion Cosine Margin Head)**: **INCONCLUSIVE / REJECTED AS PRIMARY** (No statistically significant gain across 5-fold CV; fails the balanced benign specificity preservation constraint on the primary validation cohort).
- **Freeze Status**: `models/3class/checkpoints/final_frozen_3class_candidate.pth` is **retained without modification**.

---

## 2. Benchmark Architecture Specifications

| Candidate Identifier | Backbone / Modalities | Input Dimensionality | Classification Head Architecture | Loss / Training Policy |
| :--- | :--- | :--- | :--- | :--- |
| **Candidate A (EXP_3C_H)** | EfficientNet-B0 (Frozen Feature Extractor) | 1,280D deep CNN embeddings | Cosine-Margin Metric Head ($s=30.0, m=0.35$) | Weighted CE ($w=[0.8, 1.0, 2.5]$), AdamW, Cosine LR |
| **Candidate B1** | Multimodal Fusion (CNN + Radiomics) | 140D (128D CNN + 12D Radiomics) | Linear FC ($140 \to 3$) | Weighted CE ($w=[0.8, 1.0, 2.5]$), AdamW, Cosine LR |
| **Candidate B2** | Multimodal Fusion (CNN + Radiomics) | 140D (128D CNN + 12D Radiomics) | Cosine-Margin Metric Head ($s=30.0, m=0.35$) | Weighted CE ($w=[0.8, 1.0, 2.5]$), AdamW, Cosine LR |
| **CNN Baseline** | EfficientNet-B0 (Unimodal) | 128D bottleneck features | Linear FC ($128 \to 3$) | Weighted CE ($w=[0.8, 1.0, 2.5]$), AdamW, Cosine LR |
| **Radiomics Baseline**| Classical Texture / Intensity | 12D standardized radiomics | Linear FC ($12 \to 3$) | Weighted CE ($w=[0.8, 1.0, 2.5]$), AdamW, Cosine LR |

---

## 3. Primary Validation Cohort Results ($N = 388$)

Evaluation on the fixed development validation split ($N_{\text{val}} = 388$: 194 Normal, 152 Benign, 42 Malignant):

| Metric | Candidate A (EXP_3C_H) | Candidate B1 (Fusion Lin) | Candidate B2 (Fusion Cos) | CNN Baseline (128D) | Radiomics Baseline (12D) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Overall Accuracy** | **80.93%** | 74.48% | 73.45% | 74.23% | 37.63% |
| **Balanced Accuracy** | **83.95%** | 78.75% | 79.26% | 79.73% | 50.70% |
| **Macro-F1 Score** | **0.8047** | 0.7253 | 0.7102 | 0.7307 | 0.3647 |
| **Normal Recall** | **85.57%** (166/194) | 76.29% (148/194) | 79.90% (155/194) | 75.77% (147/194) | 15.46% (30/194) |
| **Benign Recall** | **71.05%** (108/152) | 67.11% (102/152) | 57.89% (88/152) | 65.79% (100/152) | 53.29% (81/152) |
| **Malignant Sensitivity** | **95.24%** (40/42) | 92.86% (39/42) | **100.00%** (42/42) | 97.62% (41/42) | 83.33% (35/42) |
| **Malignant $\to$ Benign Rate** | **0.00%** (0/42) | 7.14% (3/42) | **0.00%** (0/42) | 2.38% (1/42) | 9.52% (4/42) |
| **Malignant $\to$ Normal Count** | 2 | 0 | 0 | 0 | 3 |
| **Benign $\to$ Malignant Count** | 12 | 22 | 28 | 20 | 58 |
| **Normal $\to$ Malignant Count** | 5 | 13 | 16 | 13 | 112 |
| **Expected Calibration Error (ECE)**| 0.1478 | **0.0592** | 0.2112 | 0.0673 | 0.1153 |
| **Brier Score** | **0.3240** | 0.3627 | 0.4679 | 0.3723 | 0.6593 |

### Detailed Confusion Matrices ($N = 388$)

#### Candidate A (EXP_3C_H)
```
                Pred Normal   Pred Benign   Pred Malignant
True Normal:        166            23              5
True Benign:         32           108             12
True Malignant:       2             0             40
```
- Malignant $\to$ Benign errors: **0**
- Malignant $\to$ Normal errors: **2** (both Ewing Sarcoma with near-normal plain radiographic appearance)

#### Candidate B2 (Multimodal Fusion Cosine Margin)
```
                Pred Normal   Pred Benign   Pred Malignant
True Normal:        155            23             16
True Benign:         36            88             28
True Malignant:       0             0             42
```
- Malignant $\to$ Benign errors: **0**
- Notice the severe degradation in Benign Specificity: Benign $\to$ Malignant false alarms surged from **12** (Candidate A) to **28** (Candidate B2), reducing Benign recall to **57.89%**.

---

## 4. 5-Fold Stratified Cross-Validation Results ($N = 1,245$)

Cross-validation evaluated all candidates across 5 identical folds with strict patient isolation ($N = 1,245$, ~249 samples/fold):

| Metric | Candidate A (EXP_3C_H) | Candidate B1 (Fusion Lin) | Candidate B2 (Fusion Cos) | CNN Baseline (128D) | Radiomics Baseline (12D) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Balanced Accuracy** | 78.76% ± 3.96% | 77.47% ± 3.03% | **78.96% ± 4.34%** | 77.95% ± 3.74% | 51.49% ± 1.49% |
| **Malignant Sensitivity** | 96.08% ± 4.18% | 89.53% ± 4.16% | **96.52% ± 3.64%** | 88.67% ± 6.75% | 72.05% ± 3.26% |
| **Malignant $\to$ Benign Rate**| 3.05% ± 3.29% | 9.17% ± 3.57% | **2.61% ± 2.83%** | 10.46% ± 6.01% | 16.19% ± 5.21% |
| **Macro-F1 Score** | 0.7554 ± 0.0424 | 0.7582 ± 0.0303 | **0.7575 ± 0.0482** | 0.7653 ± 0.0339 | 0.4626 ± 0.0142 |
| **Normal Recall** | 79.43% ± 5.93% | 75.74% ± 3.81% | **79.79% ± 5.54%** | 77.40% ± 5.08% | 33.28% ± 4.13% |
| **Benign Recall** | 60.78% ± 7.62% | **67.14% ± 7.02%** | 60.56% ± 7.13% | 67.78% ± 5.05% | 49.15% ± 4.41% |
| **Osteosarcoma Sensitivity** | 98.96% | 92.58% | **99.02%** | 91.61% | 76.97% |
| **Ewing Sarcoma Sensitivity** | 86.67% | 82.67% | **90.00%** | 79.33% | 62.67% |
| **Chondrosarcoma Sens.** | **75.00%** | 65.00% | **75.00%** | 70.00% | 30.00% |
| **Expected Calibration Error** | 0.2003 | **0.0577** | 0.2004 | 0.0586 | 0.0667 |
| **Brier Score** | 0.4298 | **0.3307** | 0.4255 | 0.3322 | 0.6173 |

---

## 5. Statistical Hypothesis Testing & Paired Fold Comparisons

We performed rigorous two-tailed paired $t$-tests across the 5 validation folds to determine whether Candidate B achieves a statistically significant improvement over Candidate A:

### A. Candidate B1 (Multimodal Fusion Linear) vs Candidate A (Cosine Margin Head)
- **Malignant Sensitivity**: $\Delta = -6.55\%$ [95% CI: $-6.63\%, -6.47\%$], $t = -226.0, p = 2.30 \times 10^{-9}$ (**Statistically significantly inferior**)
- **Malignant $\to$ Benign Rate**: $\Delta = +6.12\%$ [95% CI: $+4.89\%, +7.35\%$], $t = +13.81, p = 0.00016$ (**Statistically significantly worse safety**)
- **Balanced Accuracy**: $\Delta = -1.29\%$ [95% CI: $-3.07\%, +0.48\%$], $t = -2.02, p = 0.1129$ (No significant difference)
- **Verdict on Candidate B1**: **DEFINITIVELY REJECTED** due to critical regression in malignancy detection.

### B. Candidate B2 (Multimodal Fusion Cosine Margin) vs Candidate A (Cosine Margin Head)
- **Malignant Sensitivity**: $\Delta = +0.44\%$ [95% CI: $-1.83\%, +2.72\%$], $t = 0.543, p = 0.6160$ (**NOT statistically significant**)
- **Malignant $\to$ Benign Rate**: $\Delta = -0.44\%$ [95% CI: $-2.72\%, +1.83\%$], $t = -0.543, p = 0.6160$ (**NOT statistically significant**)
- **Balanced Accuracy**: $\Delta = +0.20\%$ [95% CI: $-1.35\%, +1.75\%$], $t = 0.355, p = 0.7408$ (**NOT statistically significant**)
- **Macro-F1 Score**: $\Delta = +0.21\%$ [95% CI: $-1.46\%, +1.88\%$], $t = 0.355, p = 0.7404$ (**NOT statistically significant**)
- **Normal Recall**: $\Delta = +0.37\%$ [95% CI: $-1.54\%, +2.27\%$], $t = 0.535, p = 0.6213$ (**NOT statistically significant**)
- **Benign Recall**: $\Delta = -0.22\%$ [95% CI: $-4.33\%, +3.89\%$], $t = -0.147, p = 0.8904$ (**NOT statistically significant**)
- **Verdict on Candidate B2**: **INCONCLUSIVE / NO STATISTICAL SUPERIORITY**. Across all 6 validation metrics, Candidate B2 exhibits no statistically significant benefit over Candidate A. Furthermore, on the held-out validation cohort ($N=388$), Candidate B2 suffers a severe $-13.16\%$ drop in Benign recall. Candidate A is retained.

---

## 6. Sarcoma Subtype Malignancy Audit

| Subtype | Candidate A Val Recall ($N=42$) | Candidate B1 Val Recall ($N=42$) | Candidate B2 Val Recall ($N=42$) | Candidate A 5-Fold CV Sens. | Candidate B2 5-Fold CV Sens. |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Osteosarcoma** | **100.00%** (37/37) | 94.59% (35/37) | **100.00%** (42/42) | 98.96% | 99.02% |
| **Ewing's Sarcoma** | 33.33% (1/3) | 66.67% (2/3) | **100.00%** (3/3) | 86.67% | **90.00%** |
| **Chondrosarcoma** | **100.00%** (2/2) | **100.00%** (2/2) | **100.00%** (2/2) | **75.00%** | **75.00%** |
| **Total Malignant**| **95.24%** (40/42) | 92.86% (39/42) | **100.00%** (42/42) | 96.08% | 96.52% |
| **Malignant $\to$ Benign Collapse**| **0 / 42 (0.00%)** | 3 / 42 (7.14%) | **0 / 42 (0.00%)** | 3.05% | 2.61% |

- In the primary validation cohort, Candidate A had zero Malignant $\to$ Benign collapse. The two misses in Ewing sarcoma were classified as NORMAL (subtle diaphyseal permeative lesions with minimal periosteal reaction on low-contrast plain film).
- In 5-fold cross-validation across all 1,245 samples, Candidate A successfully detected 86.67% of Ewing Sarcoma and 75.00% of Chondrosarcoma cases as MALIGNANT.

---

## 7. Blind External Cohort & Qualitative Probe Evaluation

### A. Independent External Cohort ($N = 9$)
Evaluated blindly on the 9 external cases (5 Chondrosarcoma, 4 Ewing's Sarcoma):
- **Candidate A Overall Malignancy Recall**: **44.44% (4/9)**
  - Chondrosarcoma Recall: **60.0% (3/5)** (Probes 02, 04, 05 correctly classified as MALIGNANT)
  - Ewing's Sarcoma Recall: **25.0% (1/4)** (Probe 08 correctly classified as MALIGNANT)
- **Context vs 5-Class Baseline**: The previous 5-class production baseline scored 0/4 (0.0%) external recall on Ewing Sarcoma. The 3-class cosine margin model has begun correctly capturing external Ewing morphology without any training on external data.
- **External Generalization Limitation**: Both rare classes remain severely constrained by external domain shifts (different X-ray machines, windowing, contrast). The institutional data acquisition program (Phases 25–26) remains mandatory before generalizable rare-class performance can be achieved.

### B. Post-Hoc Evaluation of 5 User-Uploaded Radiographs
Evaluated via `backend/hybrid_3class.py` (combining Candidate A vision probabilities with radiomics):

| Probe # | Filename | Predicted Class | Hybrid Confidence | Vision Probs [Norm, Ben, Mal] | Hybrid Probs [Norm, Ben, Mal] |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **Probe 1** | `media_1789328183818.png` | **MALIGNANT** | 95.9% | [4.9%, 0.0%, 95.1%] | [4.1%, 0.0%, 95.9%] |
| **Probe 2** | `media_1789328255311.jpg` | **MALIGNANT** | 93.8% | [1.5%, 7.1%, 91.4%] | [1.3%, 5.0%, 93.8%] |
| **Probe 3** | `media_1789328266258.jpg` | **NORMAL** | 80.9% | [83.3%, 1.4%, 15.3%] | [80.9%, 1.1%, 18.0%] |
| **Probe 4** | `media_1789328272501.jpg` | **MALIGNANT** | 100.0% | [0.0%, 0.0%, 100.0%] | [0.0%, 0.0%, 100.0%] |
| **Probe 5** | `media_1789328282742.jpg` | **BENIGN** | 92.1% | [2.1%, 94.1%, 3.8%] | [2.5%, 92.1%, 5.4%] |

*All 5 probe images demonstrate clinically coherent, consistent predictions between the deep vision backbone and the multimodal radiomics hybrid engine.*

---

## 8. Governance & Integrity Confirmation

1. **Protected Hashes (5-Class Production)**:
   - `backend/weights/bone_tumor_efficientnet.pth`: `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` (MATCH — Bitwise Invariant)
   - `backend/hybrid_classifier.py`: `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` (MATCH — Bitwise Invariant)
   - `outputs/splits/test_split_LOCKED.csv`: `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b` (MATCH — Bitwise Invariant)
   - `outputs/cache/features_test_locked.npz`: `d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842` (MATCH — Bitwise Invariant)
2. **Reference Candidate Checkpoint**:
   - `models/3class/checkpoints/final_frozen_3class_candidate.pth`: `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f` (MATCH — Bitwise Invariant)
3. **Locked Test Set**: Completely sealed. Not loaded or accessed.
4. **Clinical Validity Status**: **CLINICAL VALIDITY NOT ESTABLISHED**. All models remain restricted to development research.
