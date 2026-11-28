# OsteoXAI — Phase 30: One-Shot Locked-Test Confirmation Report

**Governing Specification:** Section 22 Locked-Test Confirmation Protocol  
**Evaluation Scope:** ONE-SHOT LOCKED-TEST CONFIRMATION (NON-CLINICAL DEVELOPMENT EVALUATION)  
**Execution Timestamp:** 2026-09-13 21:48:58 UTC  
**Model Checkpoint:** `models/3class/checkpoints/final_frozen_3class_candidate.pth`  
**Model SHA-256:** `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f`  
**Locked-Test Split:** `outputs/splits/test_split_LOCKED.csv` (SHA-256: `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b`)  
**Cohort Size:** N = 390 radiographs  

---

> [!WARNING]
> ### STRICT REGULATORY & GOVERNANCE DISCLAIMER
> 1. **ONE-SHOT ONLY:** This evaluation was executed exactly once. Zero iterative tuning, threshold search, or re-training was performed or permitted.
> 2. **NO MODEL SELECTION / POST-HOC TUNING:** These results reflect the unbiased confirmation of the frozen candidate. The model will NOT be altered based on these results.
> 3. **NON-CLINICAL EVALUATION:** This is a retrospective technical confirmation on a held-out benchmark split. **CLINICAL VALIDITY IS NOT ESTABLISHED.**
> 4. **AUTONOMOUS USE FORBIDDEN:** This software is not cleared or approved by any medical device regulatory agency (e.g. FDA, CE-MDR). It is intended exclusively for investigational pair-programming research.

---

## 1. Summary Performance Metrics

| Metric | Locked Test Value (N = 390) | Development Validation (N = 388) |
| :--- | :---: | :---: |
| **Overall Accuracy** | **65.90%** | 80.93% |
| **Balanced Accuracy** | **68.43%** | 83.95% |
| **Macro-F1 Score** | **0.6285** | 0.8047 |
| **Expected Calibration Error (ECE)** | **0.2826** | 0.1478 |
| **Brier Score** | **0.5890** | 0.3240 |

---

## 2. Per-Class Diagnostic Performance

| Target Class | Support | Precision | Recall (Sensitivity) | F1-Score |
| :--- | :---: | :---: | :---: | :---: |
| **NORMAL (Class 0)** | 195 | 74.33% | 71.28% | 0.7277 |
| **BENIGN (Class 1)** | 160 | 65.00% | 56.88% | 0.6067 |
| **MALIGNANT (Class 2)** | 35 | 42.86% | 77.14% | 0.5510 |

---

## 3. High-Risk Directional Safety Error Analysis

| Directional Transition | Risk Category | Misclassification Count | Error Rate |
| :--- | :---: | :---: | :---: |
| **MALIGNANT $\to$ BENIGN** | Critical False Negative (Under-triage) | **6 / 35** | **17.14%** |
| **MALIGNANT $\to$ NORMAL** | Fatal False Negative (Missed Cancer) | **2 / 35** | **5.71%** |
| **BENIGN $\to$ MALIGNANT** | False Positive (Over-triage / Anxiety) | **23 / 160** | **14.37%** |
| **NORMAL $\to$ MALIGNANT** | False Positive (Unnecessary Workup) | **13 / 195** | **6.67%** |

---

## 4. Sarcoma Subtype Forensic Recall (Target = MALIGNANT)

| Source Sarcoma Subtype | Support | Predicted MALIGNANT | Predicted BENIGN | Predicted NORMAL | Subtype Malignancy Recall |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Osteosarcoma** | 30 | 24 | 4 | 2 | **80.00%** |
| **Ewing's Sarcoma** | 3 | 3 | 0 | 0 | **100.00%** |
| **Chondrosarcoma** | 2 | 0 | 2 | 0 | **0.00%** |

---

## 5. Confusion Matrix (3 $\times$ 3)

```
                       PREDICTED
                NORMAL   BENIGN   MALIGNANT    TOTAL
TRUE  NORMAL     139      43       13           195
      BENIGN     46       91       23           160
      MALIGNANT  2        6        27           35
      TOTAL      187      140      63           390
```

---

## 6. Cryptographic Provenance & Hash Audit

| Asset | File Path | Expected SHA-256 | Post-Eval SHA-256 | Status |
| :--- | :--- | :--- | :--- | :---: |
| **Candidate Model** | `models/3class/checkpoints/final_frozen_3class_candidate.pth` | `d61109dbe3707899...` | `d61109dbe3707899...` | **BITWISE INVARIANT** |
| **Locked Split CSV** | `outputs/splits/test_split_LOCKED.csv` | `b9113953997af16e...` | `b9113953997af16e...` | **BITWISE INVARIANT** |
| **Locked Features NPZ** | `outputs/cache/features_test_locked.npz` | `d87e139211b53510...` | `d87e139211b53510...` | **BITWISE INVARIANT** |
| **Deep Backbone** | `backend/weights/bone_tumor_efficientnet.pth` | `aef6822e7b8a965d...` | `aef6822e7b8a965d...` | **BITWISE INVARIANT** |
| **Production Classifier**| `backend/hybrid_classifier.py` | `46f3eb5342ff650c...` | `46f3eb5342ff650c...` | **BITWISE INVARIANT** |

---

## 7. Mandatory Final Governance Declarations

```
LOCKED_TEST_ACCESSED:           TRUE
EVALUATION_COUNT:               1
MODEL_MODIFIED_AFTER_EVALUATION: FALSE
RETRAINING_AFTER_EVALUATION:    FALSE
TUNING_AFTER_EVALUATION:        FALSE
CLINICAL_VALIDITY:              NOT ESTABLISHED
```
