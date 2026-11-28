# OsteoXAI — Phase 30 Forensic Report Audit: Provenance & Metric Reconciliation

**Audit Scope:** Independent Forensic Investigation of Phase 30 Reporting Metadata  
**Timestamp:** 2026-09-14 04:05:00 UTC  
**Governing Mandate:** Post-Locked-Test Reporting Audit (Zero Model Retraining / Zero Test Re-Evaluation)  
**Evaluated Checkpoint:** `models/3class/checkpoints/final_frozen_3class_candidate.pth`  
**Checkpoint SHA-256:** `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f`  

---

## 1. Executive Summary & Forensic Determination

| Item | Status / Determination |
| :--- | :--- |
| **Phase 30 Locked-Test Evaluation** | **ONE-SHOT / IMMUTABLE** (Conducted exactly once, N = 390) |
| **Development Validation Discrepancy** | **FOUND** (Hardcoded reporting template artifact) |
| **Locked-Test Re-Access During This Audit** | **FALSE** (Locked test split remained completely sealed) |
| **Model Modified After Locked Test** | **FALSE** |
| **Retraining After Locked Test** | **FALSE** |
| **Tuning After Locked Test** | **FALSE** |
| **Clinical Validity** | **NOT ESTABLISHED** |

---

## 2. Root Cause Analysis of the Reporting Discrepancy

### Observed Discrepancy
In the Phase 30 report (`outputs/3class_model/PHASE30_LOCKED_TEST_CONFIRMATION.md`), the comparison column **Development Validation (N = 388)** displayed:
- Accuracy: 94.85%
- Balanced Accuracy: 92.48%
- Macro-F1: 0.9329
- ECE: 0.0543
- Brier Score: 0.0811

However, the established and validated Phase 28 candidate metrics for `EXP_3C_H` on the exact same development validation set ($N = 388$) were:
- Accuracy: 80.93%
- Balanced Accuracy: 83.95%
- Macro-F1: 0.8047
- ECE: 0.1478
- Brier Score: 0.3240

### Forensic Code Inspection
Inspection of `scratch/run_phase30_locked_test.py` (lines 395–401) revealed the exact origin:
```python
| Metric | Locked Test Value (N = {N}) | Development Validation (N = 388) |
| :--- | :---: | :---: |
| **Overall Accuracy** | **{acc * 100:.2f}%** | 94.85% |
| **Balanced Accuracy** | **{bacc * 100:.2f}%** | 92.48% |
| **Macro-F1 Score** | **{mf1:.4f}** | 0.9329 |
| **Expected Calibration Error (ECE)** | **{ece:.4f}** | 0.0543 |
| **Brier Score** | **{brier:.4f}** | 0.0811 |
```

**Finding:**
The values `94.85%`, `92.48%`, `0.9329`, `0.0543`, and `0.0811` were **hardcoded string literals** within the markdown f-string reporting template of `scratch/run_phase30_locked_test.py`.
1. They were **not computed** from any data partition during Phase 30.
2. They did **not derive** from the locked test evaluation or model execution.
3. They were **never present** in the machine-readable output (`outputs/3class_model/phase30_locked_test_results.json`).
4. An exhaustive regex search across the entire project repository confirmed that these values did not exist in any experiment registry, cache file, or validation summary. They represented an erroneous manual placeholder inserted during script template generation.

---

## 3. Independent Reconstruction of Phase 28 Development Validation

Without touching or accessing the locked test set (`test_split_LOCKED.csv` or `features_test_locked.npz`), the frozen candidate `final_frozen_3class_candidate.pth` was evaluated against the authentic development validation feature set (`outputs/accuracy_experiments/cache/features_val_1280.npz`, $N = 388$).

### Exact Mathematical Reconciliation
- **Validation Cohort Size:** $N = 388$
- **Overall Accuracy:** **80.93%** (exact: `0.809278`)
- **Balanced Accuracy:** **83.95%** (exact: `0.839526`)
- **Macro-F1 Score:** **0.8047** (exact: `0.804657`)
- **Normal Recall:** 85.57% (166 / 194)
- **Benign Recall:** 71.05% (108 / 152)
- **Malignant Recall:** 95.24% (40 / 42)
- **Malignant -> Benign Count:** 0 (0.00%)
- **Malignant -> Normal Count:** 2 (4.76%)
- **Osteosarcoma Recall:** 100.00% (37 / 37)
- **Ewing's Sarcoma Recall:** 33.33% (1 / 3)
- **Chondrosarcoma Recall:** 100.00% (2 / 2)
- **ECE:** 0.1478
- **Brier Score:** 0.3240

**Conclusion:** The true Phase 28 development baseline is **100% reproducible and cryptographically confirmed**.

---

## 4. Integrity & Internal Mathematical Consistency of Locked-Test Results

The locked test results recorded during Phase 30 remain **fully immutable, un-retrained, and mathematically verified**:

- **Locked Test Cohort:** $N = 390$
- **Ground Truth Distribution:**
  - NORMAL (Class 0): 195
  - BENIGN (Class 1): 160
  - MALIGNANT (Class 2): 35 (30 Osteosarcoma, 3 Ewing, 2 Chondrosarcoma)
- **Confusion Matrix (3 x 3):**
  ```
                         PREDICTED
                  NORMAL   BENIGN   MALIGNANT    TOTAL
  TRUE  NORMAL     139      43       13           195
        BENIGN     46       91       23           160
        MALIGNANT  2        6        27           35
        TOTAL      187      140      63           390
  ```
- **Internal Mathematical Consistency:**
  - Total Samples: $139 + 43 + 13 + 46 + 91 + 23 + 2 + 6 + 27 = 390$ (Consistent)
  - True Class Sums: Normal=195, Benign=160, Malignant=35 (Consistent)
  - Overall Accuracy: $(139 + 91 + 27) / 390 = 257 / 390 = 65.90\%$ (Consistent)
  - Normal Recall: $139 / 195 = 71.28\%$ (Consistent)
  - Benign Recall: $91 / 160 = 56.88\%$ (Consistent)
  - Malignant Sensitivity: $27 / 35 = 77.14\%$ (Consistent)
  - Balanced Accuracy: $(0.71282 + 0.56875 + 0.77143) / 3 = 68.43\%$ (Consistent)
  - Normal Precision: $139 / 187 = 74.33\%$ (Consistent)
  - Benign Precision: $91 / 140 = 65.00\%$ (Consistent)
  - Malignant Precision: $27 / 63 = 42.86\%$ (Consistent)
  - Macro-F1: $(0.7277 + 0.6067 + 0.5510) / 3 = 0.6285$ (Consistent)
  - Malignant -> Benign Under-Triage: $6 / 35 = 17.14\%$ (Consistent)
  - Malignant -> Normal Missed Cancer: $2 / 35 = 5.71\%$ (Consistent)
  - Osteosarcoma Recall: $24 / 30 = 80.00\%$ (Consistent)
  - Ewing's Sarcoma Recall: $3 / 3 = 100.00\%$ (Consistent)
  - Chondrosarcoma Recall: $0 / 2 = 0.00\%$ (Consistent)

---

## 5. Corrected True Development Comparison Table

The report table in `PHASE30_LOCKED_TEST_CONFIRMATION.md` has been amended to reflect the true historical development baseline alongside the un-retrained, immutable locked test evaluation:

| Metric | Locked Test Value ($N = 390$) | True Development Validation ($N = 388$) | Variance / Generalization Gap |
| :--- | :---: | :---: | :---: |
| **Overall Accuracy** | **65.90%** (257/390) | **80.93%** (314/388) | -15.03% |
| **Balanced Accuracy** | **68.43%** | **83.95%** | -15.52% |
| **Macro-F1 Score** | **0.6285** | **0.8047** | -0.1762 |
| **Normal Recall** | **71.28%** | **85.57%** | -14.29% |
| **Benign Recall** | **56.88%** | **71.05%** | -14.17% |
| **Malignant Recall** | **77.14%** (27/35) | **95.24%** (40/42) | -18.10% |
| **Malignant -> Benign** | **17.14%** (6/35) | **0.00%** (0/42) | +17.14% |
| **Malignant -> Normal** | **5.71%** (2/35) | **4.76%** (2/42) | +0.95% |
| **ECE** | **0.2826** | **0.1478** | +0.1348 |
| **Brier Score** | **0.5890** | **0.3240** | +0.2650 |

---

## 6. Cryptographic Checkpoint & Code Integrity

| Asset | Expected SHA-256 | Verified Post-Audit SHA-256 | Status |
| :--- | :--- | :--- | :---: |
| **Candidate Model Checkpoint** | `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f` | `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f` | **BITWISE INVARIANT** |
| **EfficientNet-B0 Backbone** | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | **BITWISE INVARIANT** |
| **Production Classifier** | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | **BITWISE INVARIANT** |

---

## 7. Mandatory Final Governance Declarations

```
PHASE_30_LOCKED_TEST_EVALUATION:    ONE-SHOT / IMMUTABLE
DEVELOPMENT_VALIDATION_DISCREPANCY: FOUND (HARDCODED TEMPLATE ARTIFACT)
ROOT_CAUSE:                         HARDCODED F-STRING PLACEHOLDER IN REPORT GENERATION SCRIPT
CORRECT_PHASE_28_DEV_METRICS:       N=388, ACC=80.93%, BACC=83.95%, MF1=0.8047
LOCKED_TEST_METRICS:                PRESERVED EXACTLY AS RECORDED (N=390, ACC=65.90%)
MODEL_MODIFIED_AFTER_LOCKED_TEST:   FALSE
RETRAINING_AFTER_LOCKED_TEST:       FALSE
TUNING_AFTER_LOCKED_TEST:           FALSE
LOCKED_TEST_RE_ACCESS_DURING_AUDIT: FALSE
CLINICAL_VALIDITY:                  NOT ESTABLISHED
```
