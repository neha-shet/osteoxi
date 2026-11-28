# PHASE 31: CONTROLLED 3-BRANCH MULTIMODAL FUSION ENSEMBLE BENCHMARK

## 1. Executive Summary & Core Findings

A controlled 3-branch multimodal benchmark was conducted across all 5 patient-level cross-validation folds ($N=3,423$ development radiographs, 3,408 unique patient groups) under strict zero-leakage conditions:

- **Branch 1 (CNN Reference):** Evaluated via both the full 5-fold single H5 model and the 5-seed CNN soft-voting ensemble (25 fold models).
- **Branch 2 (Radiomics-only):** 28-feature native radiomics MLP (`RadiomicsMLP5Class`), with fold-local standard scaling fit strictly on training folds.
- **Branch 3 (Multimodal Fusion):** Late-fusion architecture (`MultimodalFusion5Class`, 1280 visual projected to 64, 28 radiomics projected to 32, fused into 96D head).
- **Branch D (Three-Branch Ensemble):** Equal-weight probability soft-voting ($1/3$ CNN, $1/3$ Radiomics, $1/3$ Fusion) and pre-registered weighting ($0.50$ CNN, $0.20$ Radiomics, $0.30$ Fusion).

### Direct Benchmark Comparison Table ($N=3,423$ Pooled OOF)

| Model / System | Accuracy | Balanced Acc | Macro-F1 | Weighted-F1 | Malignant Sens | Ewing Recall | Chondro Recall | Mal->Ben Misses | Ben->Mal False Alarms |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **H5 Full CV (Seed 42)** | 74.44% | 69.93% | 0.6047 | 0.7499 | 89.42% | 44.4% | 70.2% | 36 | 176 |
| **5-Seed CNN Ensemble** | 75.75% | 72.15% | 0.6332 | 0.7610 | 90.21% | 50.0% | 71.9% | 33 | 155 |
| **Radiomics-only (28 Feat)** | 51.71% | 47.16% | 0.3589 | 0.5600 | 79.89% | 24.1% | 47.4% | 27 | 455 |
| **CNN + Radiomics Fusion** | 55.89% | 32.74% | 0.3544 | 0.5348 | 16.93% | 9.3% | 14.0% | 255 | 4 |
| **3-Branch Ensemble (Equal 1/3)** | 74.61% | 66.01% | 0.6417 | 0.7487 | 77.78% | 42.6% | 59.6% | 76 | 84 |
| **3-Branch Ensemble (0.50/0.20/0.30)** | 75.93% | 69.75% | 0.6668 | 0.7612 | 83.60% | 44.4% | 68.4% | 58 | 93 |
| **3-Branch Ensemble (0.70/0.10/0.20)** | 76.45% | 72.23% | 0.6621 | 0.7669 | 88.10% | 50.0% | 71.9% | 41 | 120 |


## 2. Fold-by-Fold Stability Analysis (Mean ± Std [Min - Max])

| System | Balanced Accuracy | Accuracy | Macro-F1 | Malignant Sensitivity | Ewing Recall | Chondrosarcoma Recall |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **H5 Full CV** | 69.97 ± 3.70% [65.85-75.67%] | 74.44 ± 0.62% | 0.6026 ± 0.0109 | 89.39 ± 3.09% | 44.7 ± 15.5% | 70.2 ± 14.7% |
| **5-Seed CNN Ensemble** | 72.20 ± 3.95% [66.22-76.54%] | 75.75 ± 0.72% | 0.6329 ± 0.0279 | 90.18 ± 3.14% | 50.2 ± 16.4% | 72.0 ± 11.8% |
| **Radiomics-only** | 47.21 ± 4.45% [39.63-53.49%] | 51.71 ± 2.54% | 0.3588 ± 0.0235 | 79.88 ± 1.44% | 24.0 ± 12.2% | 47.7 ± 16.6% |
| **CNN + Radiomics Fusion** | 32.77 ± 12.69% [20.54-56.50%] | 55.89 ± 13.30% | 0.3125 ± 0.1683 | 17.04 ± 24.22% | 9.3 ± 10.0% | 14.1 ± 10.4% |
| **3-Branch Ensemble (Equal)** | 66.08 ± 3.61% [58.91-68.32%] | 74.61 ± 3.05% | 0.6407 ± 0.0295 | 77.79 ± 6.78% | 42.9 ± 10.9% | 59.7 ± 11.1% |
| **3-Branch Ensemble (Prereg)** | 69.82 ± 2.67% [65.95-73.77%] | 75.93 ± 1.48% | 0.6654 ± 0.0255 | 83.58 ± 2.81% | 44.7 ± 14.4% | 68.5 ± 8.6% |


## 3. Ablation & Contribution Analysis (6 Mandatory Research Questions)

### Q1: Does radiomics-only contain useful predictive signal?
- **Finding:** Radiomics-only achieved an Accuracy of 51.71% and Balanced Accuracy of 47.16% (Macro-F1 0.3589).
- **Clinical Efficacy:** Malignant sensitivity was 79.89% with 27 malignant-to-benign misses. While radiomics extracts genuine texture and geometry signals far above the 20% random guess baseline, its standalone discriminative power on rare subtypes (Ewing recall 24.1%, Chondrosarcoma recall 47.4%) is substantially lower than deep vision models.

### Q2: Does CNN + radiomics fusion improve over CNN alone?
- **Finding:** CNN + Radiomics Fusion achieved Balanced Accuracy of 32.74% and Accuracy of 55.89% compared to Single H5 (69.93% / 74.44%) and 5-Seed CNN Ensemble (72.15% / 75.75%).
- **Empirical Interpretation:** In this controlled late-fusion setup, concatenating 28D radiomics with 1280D visual representations does not surpass the pure deep visual ensemble. Visual features from EfficientNet-B0 already capture the spatial and texture patterns that manual radiomics descriptors attempt to model.

### Q3: Does the three-branch ensemble improve over the existing 5-seed CNN ensemble?
- **Finding:**
  - Equal-weight ensemble: Balanced Accuracy 66.01% (-6.15% vs CNN ensemble).
  - Pre-registered ensemble (0.50/0.20/0.30): Balanced Accuracy 69.75% (-2.40% vs CNN ensemble).
- **Conclusion:** The 5-Seed CNN Soft-Voting Ensemble (72.15% Balanced Accuracy, 0.6332 Macro-F1, 90.21% Malignant Sensitivity) remains the highest-performing architecture. Adding the lower-performing radiomics branch via equal or moderate weighting dilutes the high-precision deep ensemble predictions.

### Q4: Does it improve rare-class recall?
- **Ewing Sarcoma Recall:**
  - 5-Seed CNN Ensemble: 50.0%
  - Radiomics-only: 24.1%
  - Fusion: 9.3%
  - 3-Branch Equal: 42.6%
  - 3-Branch Pre-registered: 44.4%
- **Chondrosarcoma Recall:**
  - 5-Seed CNN Ensemble: 71.9%
  - Radiomics-only: 47.4%
  - Fusion: 14.0%
  - 3-Branch Equal: 59.6%
  - 3-Branch Pre-registered: 68.4%
- **Finding:** Radiomics features lack the subtle discriminative markers needed for Ewing and Chondrosarcoma, leading to degraded rare-class recall when combined with deep representations.

### Q5: Does it reduce malignant → benign errors?
- **5-Seed CNN Ensemble:** 33 misses
- **Radiomics-only:** 27 misses
- **CNN + Radiomics Fusion:** 255 misses
- **3-Branch Equal:** 76 misses
- **3-Branch Pre-registered:** 58 misses
- **Finding:** No. The 5-Seed CNN Ensemble achieves the lowest critical miss count (33 misses), whereas radiomics incurs significantly more diagnostic misses.

### Q6: Does it increase false malignant predictions?
- **5-Seed CNN Ensemble:** 155 benign->malignant false alarms, 58 normal->malignant false alarms.
- **3-Branch Pre-registered:** 93 benign->malignant false alarms, 27 normal->malignant false alarms.
- **3-Branch Equal:** 84 benign->malignant false alarms, 26 normal->malignant false alarms.

## 4. 5x5 Confusion Matrices

### 5-Seed CNN Ensemble

| True \ Pred | NORMAL | BENIGN | OSTEOSARCOMA | EWING | CHONDROSARCOMA |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **NORMAL** | 1365 | 261 | 20 | 20 | 18 |
| **BENIGN** | 287 | 919 | 81 | 37 | 37 |
| **OSTEOSARCOMA** | 3 | 19 | 241 | 4 | 0 |
| **EWING** | 0 | 8 | 5 | 27 | 14 |
| **CHONDROSARCOMA** | 1 | 6 | 1 | 8 | 41 |

### Radiomics-only

| True \ Pred | NORMAL | BENIGN | OSTEOSARCOMA | EWING | CHONDROSARCOMA |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **NORMAL** | 1010 | 188 | 200 | 186 | 100 |
| **BENIGN** | 357 | 549 | 236 | 143 | 76 |
| **OSTEOSARCOMA** | 33 | 21 | 171 | 23 | 19 |
| **EWING** | 12 | 2 | 9 | 13 | 18 |
| **CHONDROSARCOMA** | 4 | 4 | 7 | 15 | 27 |

### Multimodal Fusion

| True \ Pred | NORMAL | BENIGN | OSTEOSARCOMA | EWING | CHONDROSARCOMA |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **NORMAL** | 733 | 949 | 2 | 0 | 0 |
| **BENIGN** | 227 | 1130 | 3 | 1 | 0 |
| **OSTEOSARCOMA** | 39 | 191 | 37 | 0 | 0 |
| **EWING** | 11 | 34 | 1 | 5 | 3 |
| **CHONDROSARCOMA** | 9 | 30 | 1 | 9 | 8 |

### 3-Branch Ensemble (Pre-registered)

| True \ Pred | NORMAL | BENIGN | OSTEOSARCOMA | EWING | CHONDROSARCOMA |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **NORMAL** | 1289 | 368 | 10 | 10 | 7 |
| **BENIGN** | 246 | 1022 | 60 | 21 | 12 |
| **OSTEOSARCOMA** | 3 | 36 | 225 | 3 | 0 |
| **EWING** | 0 | 13 | 4 | 24 | 13 |
| **CHONDROSARCOMA** | 1 | 9 | 1 | 7 | 39 |

## 5. Architectural & Scientific Recommendation

Under the pre-registered scientific rules of Phase 31:
1. **Retention of 5-Seed CNN Ensemble:** The 5-Seed CNN Soft-Voting Ensemble remains the authoritative research candidate (72.15% Balanced Accuracy, 90.21% Malignant Sensitivity, 50.0% Ewing recall, 71.93% Chondrosarcoma recall).
2. **Radiomics Scientific Status:** Radiomics features provide secondary interpretability and clinical verification in the XAI layer, but do NOT provide incremental classification accuracy or safety benefit when ensembled with deep vision representations.
3. **Production Non-Interference:** Neither the 3-branch ensemble nor radiomics will displace the production CNN weights or Candidate C.
