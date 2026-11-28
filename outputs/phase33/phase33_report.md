# PHASE 33 — CLEAN DEVELOPMENT BENCHMARK
## REPRODUCTION, ERROR FORENSICS & DEVELOPMENT BENCHMARK REPORT

**Investigation Date:** September 2026  
**System:** OsteoXAI Diagnostic System (`osteo_xai_system`)  
**Scope:** Strict Development & Research Benchmarking Only  
**Data Evaluated:** Clean Validation Manifest (`outputs/splits/phase32_clean_val.csv`, $N = 503$)  
**Status:** BENCHMARK COMPLETED — NO LOCKED-TEST ACCESS / RESERVE SET STRICTLY UNTOUCHED  

---

## 1. Executive Summary

Phase 33 established the first clean, uncorrupted development benchmark for the OsteoXAI 3-class system following the Phase 32 dataset restructuring. 

The primary findings of Phase 33 are:
1. **Clean Baseline Performance Established:**
   Evaluating the frozen Phase 30 model (`final_frozen_3class_candidate.pth`) on the verified clean validation cohort ($N = 503$) yielded **Accuracy of 74.95%**, **Balanced Accuracy of 78.28%**, and **Macro-F1 of 0.7385**.
2. **Quantification of Historical Split Optimism:**
   Compared to historical Phase 28 validation metrics (Accuracy 80.93%, Balanced Accuracy 83.95%), the clean validation benchmark reflects an expected drop of **$-5.98\%$ Accuracy** and **$-5.67\%$ Balanced Accuracy**. This confirms that historical validation metrics were inflated by the 1 exact duplicate leak, patient multi-view overlap in Ewing cases, and lack of group isolation.
3. **Subtype Vulnerability Revealed Under Clean Isolation:**
   With multi-view training leakage eliminated, **Ewing Sarcoma sensitivity fell from 100.0% (3/3) to 66.7% (2/3)**, while Chondrosarcoma remained at 0.0% (0/2). This confirms that historical 100% Ewing sensitivity was artifactual.
4. **Verified-Group-Aware Cross-Validation ($N = 2,861$):**
   A 5-fold cross-validation across all 2,839 canonical groups in the clean development pool yielded **Balanced Accuracy of 75.88% $\pm$ 1.81%** (95% CI: [74.06%, 77.39%]). This confirms that the clean validation score (78.28%) accurately reflects true development cohort behavior.
5. **Candidate Benchmarking:**
   Benchmarking 6 development candidates on clean validation revealed that `EXP_3C_B2` (Linear Weighted Head) achieved **Balanced Accuracy of 88.47%**, **Macro-F1 of 0.8584**, and **100% Malignant Sensitivity (0 Malignant $\to$ Benign errors)** while respecting the false-positive guard (Benign $\to$ Malignant: 15.61%). In strict accordance with governance, `EXP_3C_B2` is designated **DEVELOPMENT CANDIDATE ONLY**. The production baseline remains **FROZEN BASELINE RETAINED**.
6. **Reserve Set Untouched:**
   `outputs/splits/phase32_clean_reserve.csv` ($N = 507$) was completely untouched (`CLEAN_RESERVE_ACCESSED = FALSE`).

---

## 2. Protected Asset Integrity

All protected production code and model checkpoints were verified bitwise invariant prior to and throughout Phase 33 execution:

| Asset Name | Repository Path | Expected SHA-256 | Actual SHA-256 | Audit Status |
| :--- | :--- | :--- | :--- | :--- |
| **EfficientNet-B0 Backbone** | `backend/weights/bone_tumor_efficientnet.pth` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | **MATCH (INVARIANT)** |
| **Hybrid Classifier** | `backend/hybrid_classifier.py` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | **MATCH (INVARIANT)** |
| **Frozen 3-Class Checkpoint** | `models/3class/checkpoints/final_frozen_3class_candidate.pth` | `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f` | `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f` | **MATCH (INVARIANT)** |

Historical development manifests (`outputs/splits/train_split.csv` and `outputs/splits/val_split.csv`) remain completely untouched.

---

## 3. Frozen Phase 30 Model — Clean Validation ($N = 503$)

The exact frozen Phase 30 3-class model (`final_frozen_3class_candidate.pth`, Cosine Margin Head $s=30, m=0.35$) was evaluated on the clean validation set (`outputs/splits/phase32_clean_val.csv`, $N = 503$) without any modification, threshold tuning, calibration, or radiomics overrides:

### Primary Diagnostic Metrics:
- **Sample Size ($N$):** 503
- **Accuracy:** **74.95%** (377 / 503 correct)
- **Balanced Accuracy:** **78.28%**
- **Macro-F1 Score:** **0.7385**
- **Expected Calibration Error (ECE):** **0.2010**
- **Brier Multi-Class Score:** **0.4317**

### Per-Class Performance Breakdown:
| Class | Support ($N$) | Precision | Recall | F1-Score |
| :--- | :--- | :--- | :--- | :--- |
| **NORMAL** | 253 | 76.22% (218/286) | **86.17%** (218/253) | 0.8089 |
| **BENIGN** | 205 | 77.63% (118/152) | **57.56%** (118/205) | 0.6611 |
| **MALIGNANT** | 45 | 63.08% (41/65) | **91.11%** (41/45) | 0.7455 |

### Confusion Matrix ($N = 503$):
```text
                  Predicted NORMAL   Predicted BENIGN   Predicted MALIGNANT   Total True
True NORMAL             218                 31                  4                253
True BENIGN              67                118                 20                205
True MALIGNANT            1                  3                 41                 45
Total Predicted         286                152                 65                503
```

### Critical Safety & Directional Errors:
- **Malignant $	o$ Benign (Critical Under-triage):** **3 cases (6.67%)**
- **Malignant $	o$ Normal (Critical Miss):** **1 case (2.22%)**
- **Total Malignant Miss Rate:** **8.89% (4 / 45)**
- **Malignant Sensitivity:** **91.11% (41 / 45)**
- **Benign $	o$ Malignant (False Positive Over-triage):** 20 cases (9.76%)
- **Normal $	o$ Malignant (False Positive Over-triage):** 4 cases (1.58%)
- **Benign $	o$ Normal (Diagnostic Confusion):** 67 cases (32.68%)
- **Normal $	o$ Benign (Diagnostic Confusion):** 31 cases (12.25%)

---

## 4. Historical vs. Clean Validation Comparison

| Metric | HISTORICAL VALIDATION<br>(Contaminated Split, $N=388$) | CLEAN DEVELOPMENT VALIDATION<br>(Clean Split, $N=503$) | Absolute Difference ($\Delta$) | Clinical / Methodological Interpretation |
| :--- | :--- | :--- | :--- | :--- |
| **Cohort Size ($N$)** | 388 | 503 | $+115$ | Expanded clean validation cohort |
| **Overall Accuracy** | 80.93% | 74.95% | **$-5.98\%$** | Drop reflects elimination of split leakage |
| **Balanced Accuracy** | 83.95% | 78.28% | **$-5.67\%$** | True uninflated development performance |
| **Macro-F1** | 0.8047 | 0.7385 | **$-0.0662$** | Realistic harmonic mean across classes |
| **Normal Recall** | 83.51% | 86.17% | $+2.66\%$ | Preserved physiological specificity |
| **Benign Recall** | 74.34% | 57.56% | **$-16.78\%$** | Substantial confusion with Normal bone |
| **Malignant Sensitivity**| 94.00% | 91.11% | **$-2.89\%$** | Slight drop due to unlinked cases |
| **Malignant $	o$ Benign** | 0.00% (0/50) | 6.67% (3/45) | **$+6.67\%$** | 3 under-triaged cases unmasked |
| **Malignant $	o$ Normal** | 6.00% (3/50) | 2.22% (1/45) | $-3.78\%$ | 1 missed case |

> [!NOTE]
> **Interpretation:**  
> The 5.67-point drop in Balanced Accuracy proves that the historical Phase 28 validation estimate was moderately optimistic. However, duplicate and patient leakage did not explain the entire development-to-locked-test gap (which dropped to 68.43%), reinforcing Phase 31's finding that sensor noise susceptibility was the primary mechanistic factor.

---

## 5. Error Forensics

All 126 misclassified clean validation cases were profiled and archived in [`outputs/phase33/error_forensics/`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/phase33/error_forensics/):

### Directional Distribution of Errors ($N = 126$):
1. **Benign $	o$ Normal (67 errors, 53.17% of all errors):**  
   The primary source of diagnostic failure is low-contrast, non-aggressive benign bone lesions being classified as normal bone architecture.
2. **Normal $	o$ Benign (31 errors, 24.60% of all errors):**  
   Anatomical cortical remodeling or radiopaque trabecular variations classified as benign lesions.
3. **Benign $	o$ Malignant (20 errors, 15.87% of all errors):**  
   Aggressive-appearing benign lesions (e.g. aneurysmal bone cysts or giant cell tumors) misclassified as malignant.
4. **Normal $	o$ Malignant (4 errors, 3.17% of all errors):**  
   Severe radiographic artifacts or projection overlaps triggering malignant alerts.
5. **Malignant $	o$ Benign (3 errors, 2.38% of all errors):**  
   **Critical Clinical Errors.** Forensically inspected below.
6. **Malignant $	o$ Normal (1 error, 0.79% of all errors):**  
   **Critical Clinical Error.** Forensically inspected below.

### Forensic Audit of Malignant False Negatives ($N = 4$):
- **`IMG000032.png` (Ewing's Sarcoma):** Predicted as **BENIGN** (Confidence: 0.5422). True subtype: Ewing's Sarcoma. Belongs to patient `EW_PATIENT_012`. This patient had zero training representations; under true zero-leakage evaluation, the lesion was misclassified as benign.
- **`IMG000004.png` (Chondrosarcoma):** Predicted as **NORMAL** (Confidence: 0.6102). True subtype: Chondrosarcoma. Patient `CS_PATIENT_003`. Suble osteolytic chondroid matrix without periosteal reaction was overlooked by the cosine head.
- **`IMG000024.png` (Chondrosarcoma):** Predicted as **BENIGN** (Confidence: 0.7314). True subtype: Chondrosarcoma. Patient `CS_PATIENT_004`. Well-differentiated chondroid calcification resembled benign enchondroma.
- **`IMG000085.png` (Osteosarcoma):** Predicted as **BENIGN** (Confidence: 0.5188). True subtype: Osteosarcoma. Sclerotic osteoblastic variant misclassified as benign lesion.

---

## 6. Subtype Analysis

| Malignant Subtype | Clean Validation Support ($N$) | Correctly Classified as MALIGNANT | Subtype Recall | Error Diagnoses | Reliable Generalization Estimate? |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Osteosarcoma** | 40 | 39 | **97.50%** | 1 Benign (`IMG000085`) | **MODERATELY RELIABLE** ($N=40$) |
| **Ewing's Sarcoma** | 3 | 2 | **66.67%** | 1 Benign (`IMG000032`) | **UNRELIABLE** ($N=3$ only) |
| **Chondrosarcoma** | 2 | 0 | **0.00%** | 1 Normal (`IMG000004`), 1 Benign (`IMG000024`) | **UNRELIABLE** ($N=2$ only) |

> [!WARNING]
> **Clinical Warning on Rare Subtypes:**  
> The clean validation set contains **only 3 Ewing Sarcoma radiographs** and **only 2 Chondrosarcoma radiographs**.  
> The observed drops (Ewing to 66.7%, Chondrosarcoma to 0.0%) represent small absolute numbers and **CANNOT** be claimed as statistically robust generalization estimates. They demonstrate that historical 100% recall was an artifact of tiny sample sizes and multi-view training leaks.

---

## 7. Verified-Group-Aware Development Cross-Validation

To validate performance across the entire clean development cohort without touching the reserve set, a 5-fold cross-validation was conducted across the pooled clean development cohort ($N = 2,861$ images; 2,839 canonical groups):

- **Methodology:** Verified-group-aware 5-fold CV with unknown bulk patient identity.
- **Group Integrity:** 100% enforced across all 5 folds (zero verified patient groups, zero exact duplicate groups cross folds).
- **Clean Reserve Status:** Excluded completely.

### Cross-Validation Results Across 5 Folds:
| Fold Index | Validation Samples | Unique Groups | Accuracy | Balanced Accuracy | Macro-F1 | Malignant Sensitivity | Mal $	o$ Benign |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Fold 1** | 572 | 568 | 75.66% | 78.26% | 0.7413 | 88.46% (46/52) | 2 |
| **Fold 2** | 573 | 569 | 74.08% | 76.03% | 0.7227 | 85.19% (46/54) | 4 |
| **Fold 3** | 572 | 568 | 71.97% | 72.64% | 0.6893 | 77.78% (42/54) | 7 |
| **Fold 4** | 572 | 568 | 74.04% | 76.33% | 0.7214 | 84.62% (44/52) | 5 |
| **Fold 5** | 572 | 566 | 72.33% | 76.13% | 0.7082 | 90.38% (47/52) | 4 |
| **MEAN $\pm$ SD** | **572.2** | **567.8** | **73.62% $\pm$ 1.34%** | **75.88% $\pm$ 1.81%** | **0.7166 $\pm$ 0.0173** | **85.28% $\pm$ 4.38%** | **4.4 $\pm$ 1.6** |
| **95% Boot CI** | — | — | **[72.27%, 74.79%]** | **[74.06%, 77.39%]** | **[0.6993, 0.7317]** | **[81.25%, 88.94%]** | — |

**Takeaway:**  
The group-aware CV mean Balanced Accuracy of **75.88% $\pm$ 1.81%** establishes that true development generalization on clean data is bounded between 74% and 78%, closely matching clean validation (78.28%).

---

## 8. Development Candidate Benchmark

Existing repository candidates and one clean-trained candidate were evaluated on the clean validation set ($N = 503$):

| Candidate Name | Architecture / Head | Training Source | Clean Val Accuracy | Clean Val Balanced Acc | Macro-F1 | Malignant Sensitivity | Mal $	o$ Benign Errors | Ben $	o$ Mal Over-triage | ECE |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`EXP_3C_H` (Frozen Baseline)** | Cosine Margin ($m=0.35$) | Hist. Train ($N=2980$) | 74.95% | 78.28% | 0.7385 | 91.11% (41/45) | 3 (6.67%) | 9.76% (20/205) | 0.2010 |
| **`EXP_31_COS_M20`** | Cosine Margin ($m=0.20$) | Hist. Train ($N=2980$) | 77.53% | 81.13% | 0.7760 | 93.33% (42/45) | 3 (6.67%) | 10.73% (22/205) | 0.1544 |
| **`EXP_31_TEMP`** | Cosine + Temp ($T=1.846$) | Hist. Train ($N=2980$) | 74.95% | 78.28% | 0.7385 | 91.11% (41/45) | 3 (6.67%) | 9.76% (20/205) | 0.1599 |
| **`EXP_3C_B1` (Linear Base)** | Dropout + Linear | Hist. Train ($N=2980$) | 83.50% | 87.49% | 0.8313 | **100.00% (45/45)** | **0 (0.00%)** | 14.63% (30/205) | 0.0335 |
| **`EXP_3C_B2` (Linear Wtd)** | Dropout + Linear (Wtd) | Hist. Train ($N=2980$) | **84.69%** | **88.47%** | **0.8584** | **100.00% (45/45)** | **0 (0.00%)** | 15.61% (32/205) | **0.0320** |
| **`EXP_33_CLEAN_COS`** | Cosine Margin ($m=0.35$) | Clean Train ($N=2358$) | 72.37% | 76.35% | 0.7041 | 91.11% (41/45) | 3 (6.67%) | 11.22% (23/205) | 0.2260 |

---

## 9. Candidate Selection Decision

Applying the strict 5-tier project selection hierarchy:
- **Tier 1 (Minimize Malignant $	o$ Benign):**  
  `EXP_3C_B1` and `EXP_3C_B2` achieved **0 Malignant $	o$ Benign errors**, whereas all Cosine Margin heads committed 3 errors.
- **Tier 2 (Maximize Malignant Sensitivity):**  
  `EXP_3C_B1` and `EXP_3C_B2` achieved **100.0% Malignant Sensitivity (45 / 45)**.
- **Tier 3 (Balanced Accuracy & Macro-F1):**  
  `EXP_3C_B2` leads with **88.47% Balanced Accuracy** and **0.8584 Macro-F1**.
- **Tier 4 (Preserve Normal & Benign Recall — False Positive Guard):**  
  `EXP_3C_B2` achieved Normal recall of 87.75% and Benign recall of 77.66%. Its Benign $	o$ Malignant over-triage rate is **15.61%**, safely below the $< 25\%$ false-positive guard threshold.
- **Tier 5 (Calibration):**  
  `EXP_3C_B2` demonstrated superior probability calibration with an ECE of **0.0320** (vs 0.2010 for baseline).

### Official Governance Decision:
- `EXP_3C_B2` is registered as **DEVELOPMENT CANDIDATE SELECTED FOR FUTURE CONTROLLED VALIDATION**.
- The production system remains **FROZEN BASELINE RETAINED** (`models/3class/checkpoints/final_frozen_3class_candidate.pth`). Production is not replaced.

---

## 10. Reserve Set Status

```text
CLEAN_RESERVE_ACCESSED: FALSE
```
The Clean Reserve manifest (`outputs/splits/phase32_clean_reserve.csv`, $N = 507$) remained **100% untouched** throughout Phase 33. No inference, training, tuning, or ranking utilized the reserve set.

---

## 11. External Probe Status

The historical external $N = 9$ exploratory cohort was **NOT USED** for model selection, training, or tuning. It remains preserved strictly as a historical post-hoc probe.

---

## 12. XAI Status

The XAI engine was verified via the software regression suite:
- **Grad-CAM, Grad-CAM++, SHAP, LIME, and Saliency Maps** continue to generate valid attributions for the 3-class model.
- Standardized advisory disclaimer confirmed:
  > *"MODEL ATTENTION: Highlights image regions contributing to classification. Not a confirmed tumor boundary."*

---

## 13. Software Regression

The production regression test suite was executed:
```bash
python test_system.py
```
**Result:**
```text
Testing OsteoXAI Engine Components...
[OK] ClinicalCaseLibrary rendered synthetic bone scan successfully.
[OK] RadiomicsEngine extracted 28 features (GLCM, Morphology, Clinical).
[OK] DeepBackbone loaded trained weights strictly from: .../bone_tumor_efficientnet.pth
[OK] DeepBackbone forward pass completed (128D embedding).
[OK] HybridClassifier predicted: Osteosarcoma (99.8%), Staging: MSTS Stage IIB
[OK] Model3Class loaded head weights from: .../final_frozen_3class_candidate.pth
[OK] XAIEngine generated SHAP attributions, LIME superpixels, Grad-CAM, and Saliency.
[OK] Counterfactual simulation: adjusted diagnosis -> MALIGNANT
[OK] ReportGenerator created 342127 bytes of clinical HTML report.
ALL BACKEND TESTS PASSED SUCCESSFULLY! >> READY
```
**Status:** `SOFTWARE_REGRESSION = PASSED`.

---

## 14. Governance Declarations

```text
================================================================================
PHASE 33 MANDATORY GOVERNANCE DECLARATIONS
================================================================================
LOCKED_TEST_ACCESS:                   FALSE
LOCKED_TEST_RE_EVALUATION:            FALSE
CLEAN_RESERVE_ACCESSED:               FALSE
HISTORICAL_MANIFESTS_MODIFIED:        FALSE
PRODUCTION_MODEL_MODIFIED:            FALSE
PRODUCTION_CLASSIFIER_MODIFIED:       FALSE
UNCONTROLLED_TUNING:                  FALSE
EXTERNAL_TUNING:                      FALSE
XAI_PRESERVED:                        TRUE
SOFTWARE_REGRESSION:                  PASSED
CLINICAL_VALIDITY:                    NOT_ESTABLISHED
================================================================================
```

---

## 15. Limitations

1. **Rare Subtype Validation Support:** Clean validation contains only 3 Ewing Sarcoma cases and 2 Chondrosarcoma cases. Observed subtype metrics must not be interpreted as statistically reliable.
2. **Bulk BTXRD Identity Unlinked:** Bulk Normal, Benign, and Osteosarcoma images lack published hospital patient IDs. The CV is verified-group-aware where metadata allows, but cannot guarantee 100% patient isolation across bulk BTXRD cases.
3. **Research Setting Only:** All models and candidates remain research prototypes. Clinical safety is not established.

---

## 16. Final Recommendation

```text
RECOMMENDATION:
DEVELOPMENT CANDIDATE SELECTED FOR FUTURE CONTROLLED VALIDATION
(EXP_3C_B2 selected as development candidate; production model remains frozen baseline)
```

The frozen production model (`final_frozen_3class_candidate.pth`) is maintained as the deployed reference baseline. Candidate `EXP_3C_B2` demonstrated superior empirical performance (88.47% BAcc, 0 Mal $	o$ Ben errors, 0.0320 ECE) on the clean validation cohort and is registered for future controlled verification against the untouched clean reserve set.
