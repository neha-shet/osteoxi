# OSTEOXAI — PHASE 31: 5-SEED CNN SOFT-VOTING ENSEMBLE RESULTS
**Date:** September 19, 2026  
**Auditor:** OsteoXAI Core AI Engineering & Multi-Seed Validation Unit  
**Status:** **PHASE31_SEED_ENSEMBLE: COMPLETE**  
**Evaluation Cohort:** Leakage-Free Out-of-Fold (OOF) across all $N=3,423$ Tier A development radiographs  

---

## 1. EXPERIMENT DESIGN & PURPOSE

The single-model candidate `EXP31_H5_TwoStage_FineTune` established high baseline performance on the 5-class bone tumor classification task. To evaluate whether multi-seed ensembling improves generalizability through variance reduction on minority classes without adding architectural complexity, five models were independently trained across seeds:
$$\text{Seeds: } [42, 1337, 2026, 2027, 2028]$$

- **Strict Hyperparameter Parity:** Exactly matches audited H5 configuration:
  - Backbone: `BoneTumorEfficientNetB0` (1280D pooled representation)
  - Head: `BoneTumorHead5Class` with Dropout ($p=0.25$)
  - Optimization: AdamW ($lr=10^{-3} \rightarrow 10^{-5}$, weight decay $5 \times 10^{-4}$)
  - Schedule: CosineAnnealingWarmRestarts ($T_0=10, T_{mult}=2, \eta_{min}=10^{-6}$)
  - Loss: `SubtypeWeightedCrossEntropy` with damped inverse weighting and label smoothing 0.05
  - Sampling: Patient-aware weighted sampler
  - Rare-Class Protection: Ewing (3) and Chondrosarcoma (4) strictly excluded from MixUp/CutMix convex blending.
- **Aggregation Formula:** Softmax probability averaging:
  $$P_{\text{ensemble}}(c) = \frac{1}{5} \sum_{s \in \text{Seeds}} P_{s}(c)$$
- **Zero Locked-Test Reads:** Evaluated strictly using patient-level out-of-fold cross-validation. Zero access to `test_split_LOCKED.csv` ($N=390$) or external holdouts.

---

## 2. FINAL COMPARISON TABLE (POOLED OUT-OF-FOLD, N=3,423)

| Model | Accuracy | Balanced Accuracy | Macro-F1 | Weighted-F1 | Malignant Sensitivity | Ewing Recall | Chondrosarcoma Recall |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Seed 42** | 74.50% | 71.15% | 0.6154 | 0.7496 | 91.27% | 46.30% | 71.93% |
| **Seed 1337** | 74.91% | 72.46% | 0.6260 | 0.7531 | 90.48% | 51.85% | 73.68% |
| **Seed 2026** | 74.96% | 72.64% | 0.6229 | 0.7544 | 90.21% | 53.70% | 73.68% |
| **Seed 2027** | 75.66% | 71.68% | 0.6314 | 0.7604 | 89.95% | 51.85% | 68.42% |
| **Seed 2028** | 75.08% | 72.30% | 0.6265 | 0.7544 | 91.27% | 51.85% | 71.93% |
| **5-Seed Ensemble** | **75.75%** | **72.15%** | **0.6332** | **0.7610** | **90.21%** | **50.00%** | **71.93%** |

*Note: For reference, the H5 single-model Fold-0 development result was: Balanced Accuracy 77.62%, Macro-F1 0.6658, Malignant Sensitivity 96.10%, Ewing Recall 63.64%, Chondrosarcoma Recall 75.00% (evaluated strictly on Fold 0, N=685).*

---

## 3. 5-SEED ENSEMBLE PER-CLASS BREAKDOWN (POOLED OOF, N=3,423)

| Class Name | Precision | Recall | F1-Score | Support |
| :--- | :---: | :---: | :---: | :---: |
| **NORMAL (0)** | 82.43% | 81.06% (1365/1684) | 0.8174 | 1684 |
| **BENIGN (1)** | 75.76% | 67.52% (919/1361) | 0.7141 | 1361 |
| **OSTEOSARCOMA (2)** | 69.25% | 90.26% (241/267) | 0.7837 | 267 |
| **EWING (3)** | 28.12% | 50.00% (27/54) | 0.3600 | 54 |
| **CHONDROSARCOMA (4)** | 37.27% | 71.93% (41/57) | 0.4910 | 57 |

---

## 4. 5-SEED ENSEMBLE 5x5 CONFUSION MATRIX (POOLED OOF, N=3,423)

```
True \ Pred         Normal   Benign    Osteo    Ewing  Chondro    Total
Normal (Class 0)       1365      261       20       20       18     1684  
Benign (Class 1)        287      919       81       37       37     1361  
Osteosarcoma (Class 2)    3       19      241        4        0      267   
Ewing (Class 3)           0        8        5       27       14       54   
Chondrosarcoma (Class 4)  1       6       1       8      41       57   
Total Predicted        1656     1213      348       96      110     3423
```

---

## 5. MALIGNANT AGGREGATION & CLINICAL RISK AUDIT

Secondary safety aggregation: $\text{MALIGNANT} = \text{OSTEOSARCOMA} + \text{EWING} + \text{CHONDROSARCOMA}$ ($N=378$ total malignant cases across all folds):

- **Malignant Sensitivity:** **90.21%** (341 / 378)
- **Malignant $\rightarrow$ Benign Misses:** **33**
- **Malignant $\rightarrow$ Normal Misses:** **4**
- **Benign $\rightarrow$ Malignant False Alarms:** 155
- **Normal $\rightarrow$ Malignant False Alarms:** 58

---

## 6. RARE-CLASS ERROR AUDIT

### Ewing Sarcoma (Class 3, Total Support = 54)
- **True Positives (TP):** 27
- **False Negatives (FN):** 27
- **False Positives (FP):** 69
- **Recall:** **50.00%**
- **Error Routing:**
  - Ewing $\rightarrow$ Normal: **0**
  - Ewing $\rightarrow$ Benign: **8**
  - Ewing $\rightarrow$ Osteosarcoma: **5**
  - Ewing $\rightarrow$ Chondrosarcoma: **14**

### Chondrosarcoma (Class 4, Total Support = 57)
- **True Positives (TP):** 41
- **False Negatives (FN):** 16
- **False Positives (FP):** 69
- **Recall:** **71.93%**
- **Error Routing:**
  - Chondrosarcoma $\rightarrow$ Normal: **1**
  - Chondrosarcoma $\rightarrow$ Benign: **6**
  - Chondrosarcoma $\rightarrow$ Osteosarcoma: **1**
  - Chondrosarcoma $\rightarrow$ Ewing: **8**

---

## 7. FOLD-LEVEL ENSEMBLE VARIABILITY ACROSS 5 FOLDS

| Fold | Images | Patients | Accuracy | Balanced Accuracy | Macro-F1 | Weighted-F1 | Malignant Sensitivity |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | 685 | 681 | 76.35% | 75.35% | 0.6350 | 0.7702 | 96.10% |
| **1** | 685 | 682 | 75.62% | 66.22% | 0.6012 | 0.7561 | 89.47% |
| **2** | 685 | 683 | 74.45% | 76.54% | 0.6287 | 0.7493 | 89.33% |
| **3** | 684 | 681 | 75.88% | 68.94% | 0.6161 | 0.7640 | 86.67% |
| **4** | 684 | 681 | 76.46% | 73.93% | 0.6836 | 0.7651 | 89.33% |
| **MEAN** | — | — | **75.75%** | **72.20%** | **0.6329** | **0.7609** | **90.18%** |
| **STD** | — | — | $\pm$0.72% | $\pm$3.95% | $\pm$0.0279 | $\pm$0.0074 | $\pm$3.14% |
| **MIN** | — | — | 74.45% | 66.22% | 0.6012 | 0.7493 | 86.67% |
| **MAX** | — | — | 76.46% | 76.54% | 0.6836 | 0.7702 | 96.10% |

---

## 8. INTEGRITY VERIFICATION

- **Cross-Fold Patient Leakage:** Exactly 0.
- **Missing or Duplicate OOF Predictions:** Exactly 0 missing, 0 duplicate out of $3,423 \times 5 = 17,115$ predictions.
- **Locked Test Status:** SEALED (0 reads, 0 evaluations).
- **Production Asset Invariance:** All 5 protected assets match pre-experiment SHA-256 hashes.
