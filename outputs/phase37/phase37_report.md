# OSTEOXAI — PHASE 37
# PRE-REGISTERED CLEAN RESERVE CONFIRMATION

**Document:** Formal Confirmation Report on the Clean Reserve Cohort  
**Mode:** STRICT CONFIRMATION / NO-TUNING  
**Execution Timestamp:** September 2026  
**System Version:** OsteoXAI Clinical System v3.7-conf  

---

## 1. Objective

The sole mission of Phase 37 was to evaluate the leading development candidate identified in Phase 36, **EXP_36_C3** (Clean Inverse-Frequency Weighted Head), against the completely held-out, sealed **Clean Reserve cohort** ($N=507$).

Following the protocol established in Phase 36:
1. Candidate `EXP_36_C3` was **cryptographically frozen** prior to evaluation.
2. An exhaustive pre-registration artifact was deposited **before loading reserve cases**.
3. A single evaluation pass was conducted on the Clean Reserve.
4. The frozen Phase 30 production model was evaluated on the identical reserve cases as a pre-registered comparator.
5. Zero post-evaluation tuning, retraining, reweighting, threshold adjustment, or subset cherry-picking was permitted.

---

## 2. Pre-Registration

The pre-registration protocol was formally locked in:
- JSON Specification: `outputs/phase37/phase37_preregistration.json`
- Markdown Protocol: `outputs/phase37/phase37_preregistration.md`
- Pre-Flight Cryptographic Manifest: `outputs/phase37/phase37_preflight.json`

### Key Pre-Registered Constraints:
- **Primary Endpoint:** Balanced Accuracy (macro-average of class recalls) on Clean Reserve ($N=507$).
- **Secondary Endpoints:** Overall Accuracy, Macro-F1, Per-class recall (Normal, Benign, Malignant), Directional error rates (Mal→Ben, Mal→Norm, Ben→Mal, Norm→Mal), Expected Calibration Error (ECE, 10 bins), Brier score, and prediction confidence statistics.
- **Statistical Procedures:** 95% bootstrap confidence intervals (1,000 iterations, seed 42) and paired exact McNemar test.
- **Anti-Tuning Clause:** Exactly one evaluation pass authorized; results are final and immutable.

---

## 3. Frozen Candidate

- **Candidate ID:** `EXP_36_C3`
- **Candidate Name:** Clean Inverse-Frequency Weighted Head
- **Frozen Checkpoint Path:** `outputs/phase36/checkpoints/P36_C3_seed_42.pth`
- **Pre-Evaluation SHA-256:** `39eed0180325540cc63ae473f3633ac6b01dd5292391f1ae34139da2192e3df3`
- **Post-Evaluation SHA-256:** `39eed0180325540cc63ae473f3633ac6b01dd5292391f1ae34139da2192e3df3` (BITWISE INVARIANT)
- **Architecture:** `BoneTumorEfficientNetB0` (1280D Conv GAP) + `Linear(1280, 3)` with `Dropout(0.2)`
- **Class Weights Applied during Phase 36 Training:** `[0.6639, 0.8230, 3.5890]` (inverse frequency of clean development set)
- **Decision Logic:** Standard argmax over uncalibrated softmax probabilities.

---

## 4. Reserve Cohort

- **Manifest Path:** `outputs/splits/phase32_clean_reserve.csv`
- **Manifest SHA-256:** `708100c57a8261ccd3fb724a97b70497408b0beb35f1d32d2961dbbb30b3f5b3`
- **Total Cases:** $N = 507$
- **Class Distribution:**
  - `NORMAL`: 256 images (50.5%)
  - `BENIGN`: 205 images (40.4%)
  - `MALIGNANT`: 46 images (9.1%)
    - Osteosarcoma: 40 images
    - Ewing's Sarcoma: 3 images
    - Chondrosarcoma: 3 images
- **Governance History:** The Clean Reserve was constructed during Phase 32 data governance restructuring to remedy patient-level and near-duplicate leakage. It was sealed with bitwise cryptographic locking and remained completely unread until Phase 37 authorization.

---

## 5. Data Integrity

Pre-evaluation data integrity checks verified:
- **Total Rows:** Exactly 507 cases (0 missing rows, 0 extra rows).
- **Null Values:** 0 null or missing values across all metadata columns.
- **Duplicate Paths:** 0 duplicate relative paths or filenames.
- **Image File Existence:** 507 of 507 image files verified on disk in `dataset/`.
- **Feature Matching:** All 507 image paths matched 1:1 against pre-extracted 1280D convolutional features.
- **Integrity Status:** `DATA_INTEGRITY = VERIFIED_PASSED`.

---

## 6. Primary Endpoint

### Balanced Accuracy on Clean Reserve ($N=507$):
$$\text{Balanced Accuracy} = \frac{\text{Recall}_{\text{Normal}} + \text{Recall}_{\text{Benign}} + \text{Recall}_{\text{Malignant}}}{3}$$

- **EXP_36_C3 Point Estimate:** **75.79%**
- **95% Bootstrap Confidence Interval:** **[70.54%, 80.71%]**

### Generalization Alignment with Phase 36:
- Phase 36 Clean Validation Balanced Accuracy: **75.58%**
- Phase 36 5-Fold Cross-Validation Mean BAcc: **75.73% ± 2.22%**
- **Phase 37 Clean Reserve Balanced Accuracy:** **75.79%**

The Clean Reserve Balanced Accuracy deviates from the Phase 36 cross-validation mean by only **+0.06%**, confirming that `EXP_36_C3` possesses genuine out-of-distribution stability and that Phase 36 development metrics were not overfitted validation artifacts.

---

## 7. Secondary Metrics

### Comprehensive Performance Table:
| Metric | EXP_36_C3 (Frozen Candidate) | FROZEN_PHASE30_PRODUCTION (Comparator) | Difference (C3 - Prod) |
|---|---|---|---|
| **Overall Accuracy** | 76.73% (389/507) | **78.50%** (398/507) | -1.77% |
| **Balanced Accuracy** | 75.79% | **78.85%** | -3.06% |
| **Macro-F1** | 0.7422 | **0.7669** | -0.0247 |
| **Normal Recall** | 79.30% (203/256) | **87.11%** (223/256) | -7.81% |
| **Benign Recall** | **74.15%** (152/205) | 66.83% (137/205) | **+7.32%** |
| **Malignant Sensitivity** | 73.91% (34/46) | **82.61%** (38/46) | -8.70% |
| **Normal Precision** | 82.52% (203/246) | 79.64% (223/280) | +2.88% |
| **Benign Precision** | 73.43% (152/207) | 80.59% (137/170) | -7.16% |
| **Malignant Precision** | 62.96% (34/54) | 66.67% (38/57) | -3.71% |
| **Malignant→Benign (Critical Miss)** | 9 cases (19.57%) | **4 cases** (8.70%) | +5 cases |
| **Malignant→Normal (Critical Miss)** | **3 cases** (6.52%) | 4 cases (8.70%) | **-1 case** |
| **Benign→Malignant (Over-Triage)** | **13 cases** (6.34%) | 15 cases (7.32%) | **-2 cases** |
| **Normal→Malignant (False Alarm)** | 7 cases (2.73%) | **4 cases** (1.56%) | +3 cases |
| **Expected Calibration Error (ECE)** | **0.0467** | 0.1650 | **-0.1183 (Superior)** |
| **Brier Multi-Class Score** | **0.3283** | 0.3737 | **-0.0454 (Superior)** |
| **Mean Confidence (Correct)** | 0.8198 | 0.8841 | -0.0643 |
| **Mean Confidence (Incorrect)** | 0.6953 | 0.8229 | -0.1276 (Less Overconfident) |

---

## 8. Confusion Matrix

### EXP_36_C3 (Reserve N=507):
```
                       PREDICTED
                Normal   Benign   Malignant   Total
ACTUAL  Normal   203       46         7        256
        Benign    40      152        13        205
     Malignant     3        9        34         46
         Total   246      207        54        507
```

### FROZEN_PHASE30_PRODUCTION (Reserve N=507):
```
                       PREDICTED
                Normal   Benign   Malignant   Total
ACTUAL  Normal   223       29         4        256
        Benign    53      137        15        205
     Malignant     4        4        38         46
         Total   280      170        57        507
```

---

## 9. Subtype Analysis

Secondary evaluation on rare oncology subtypes within the reserve ($N=46$ malignant cases):

| Pathology Subtype | Total Support | EXP_36_C3 Correct | EXP_36_C3 Sensitivity | Production Correct | Production Sensitivity |
|---|---|---|---|---|---|
| **Osteosarcoma** | 40 | 33 | **82.50%** (33/40) | 35 | **87.50%** (35/40) |
| **Ewing's Sarcoma** | 3 | 0 | **0.00%** (0/3) | 1 | **33.33%** (1/3) |
| **Chondrosarcoma** | 3 | 1 | **33.33%** (1/3) | 2 | **66.67%** (2/3) |

*Clinical Caveat:* Due to the very small sample sizes for Ewing's Sarcoma ($N=3$) and Chondrosarcoma ($N=3$), subtype percentages have wide binomial variance and cannot be considered statistically definitive.

---

## 10. Bootstrap Confidence Intervals

Empirical 95% confidence intervals derived from 1,000 bootstrap resamples with replacement (fixed seed = 42):

| Metric | Model | Point Estimate | 95% Bootstrap CI Lower | 95% Bootstrap CI Upper |
|---|---|---|---|---|
| **Accuracy** | EXP_36_C3 | 76.73% | 72.98% | 80.28% |
| | Production | 78.50% | 74.75% | 82.05% |
| **Balanced Accuracy** | EXP_36_C3 | 75.79% | 70.54% | 80.71% |
| | Production | 78.85% | 74.13% | 83.02% |
| **Macro-F1** | EXP_36_C3 | 0.7422 | 0.6919 | 0.7852 |
| | Production | 0.7669 | 0.7215 | 0.8072 |
| **Malignant Sensitivity** | EXP_36_C3 | 73.91% | 60.00% | 86.28% |
| | Production | 82.61% | 70.37% | 92.86% |

Notice that the 95% confidence intervals of `EXP_36_C3` and `FROZEN_PHASE30_PRODUCTION` overlap substantially across all four primary metrics.

---

## 11. Production Comparator

Evaluating both models on identical reserve images reveals key structural trade-offs:
1. **Calibration & Probabilistic Alignment:** `EXP_36_C3` is vastly superior in probability calibration. Its Expected Calibration Error (ECE) is **0.0467**, compared to **0.1650** for Phase 30. Phase 30 exhibits severe overconfidence on incorrect predictions (mean confidence 0.8229 vs 0.6953 for C3).
2. **Benign Differentiation:** `EXP_36_C3` demonstrates superior Benign recall (**74.15%** vs 66.83%) and lower Benign-to-Malignant over-triage (6.34% vs 7.32%).
3. **Malignant Sensitivity:** Phase 30 achieved higher malignant recall on this specific cohort (**82.61%** vs 73.91%), resulting in fewer critical misses (8 vs 12 total false negatives).

---

## 12. Paired Statistical Comparison

Because both models evaluated the exact same 507 radiographs, a paired contingency matrix was constructed:

### Paired 2×2 Contingency Table:
```
                                 FROZEN_PHASE30_PRODUCTION
                                 Correct          Incorrect        Total
EXP_36_C3        Correct           363               26             389
                 Incorrect          35               83             118
                 Total             398              109             507
```

### Statistical Significance Tests on Discordant Pairs:
- **Discordant Pairs ($b + c$):** $26 + 35 = 61$ cases
- **C3 Correct, Production Incorrect ($b$):** 26 cases
- **Production Correct, C3 Incorrect ($c$):** 35 cases
- **Exact McNemar Test (Two-Tailed Binomial):**
  $$p = 0.305677 \approx \mathbf{0.3057}$$
- **Asymptotic McNemar Test with Edwards Continuity Correction:**
  $$\chi^2 = \frac{(|26 - 35| - 1)^2}{26 + 35} = \frac{8^2}{61} = 1.0492, \quad p = \mathbf{0.3057}$$

### Statistical Conclusion:
The performance difference between `EXP_36_C3` and `FROZEN_PHASE30_PRODUCTION` is **NOT statistically significant** ($p = 0.3057 > 0.05$). Neither model demonstrates a statistically significant superiority over the other on the held-out reserve cohort.

---

## 13. Generalization Assessment

1. **Credible Out-of-Distribution Generalization:** Candidate `EXP_36_C3` successfully passed all five project governance criteria:
   - It avoided a catastrophic decline in malignant sensitivity (achieved 73.91% vs pre-registered threshold $\ge 70\%$).
   - It kept Malignant→Benign errors bounded (19.57% vs threshold $\le 25\%$).
   - It demonstrated credible overall generalization (75.79% BAcc vs threshold $\ge 72\%$).
   - Its reserve performance (75.79%) matched its Phase 36 development performance (75.58% val, 75.73% CV) with zero statistical divergence.
2. **Production Retention Rationale:** While C3 offers vastly superior calibration (ECE 0.0467 vs 0.1650) and better benign specificity, it does not demonstrate a statistically significant accuracy advantage over the production model on the reserve ($p=0.3057$). In clinical oncology, replacing a deployed production model requires unambiguous, statistically significant superiority in cancer detection. Therefore, replacing production is not indicated.

---

## 14. Limitations

1. **Rare Subtype Scarcity:** The reserve cohort contains only 3 Ewing's Sarcoma and 3 Chondrosarcoma cases, precluding definitive conclusions regarding rare subtype specialization.
2. **Single-Center Plain Radiography:** While multi-source BTXRD images are included, prospective clinical radiographs from diverse external scanner hardware are required for full external validity.
3. **Threshold Calibration:** C3 utilized a standard 0.5/argmax decision threshold without post-hoc operating point adjustment, which favors calibration at the expense of maximum sensitivity.

---

## 15. Governance

### Post-Evaluation Cryptographic Verification:
| Protected Asset | File Path | Post-Evaluation SHA-256 | Bitwise Invariant Status |
|---|---|---|---|
| Production Backbone | `backend/weights/bone_tumor_efficientnet.pth` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | **VERIFIED INVARIANT** |
| Production Classifier | `backend/hybrid_classifier.py` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | **VERIFIED INVARIANT** |
| Frozen Phase 30 Head | `models/3class/checkpoints/final_frozen_3class_candidate.pth` | `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f` | **VERIFIED INVARIANT** |
| Original B2 Head | `models/3class/checkpoints/EXP_3C_B2.pth` | `b87fa6586f79a1d131136eeba79abb41bbedf98e49a9cd5b9aa0282fc74c8ece` | **VERIFIED INVARIANT** |
| C3 Candidate Head | `outputs/phase36/checkpoints/P36_C3_seed_42.pth` | `39eed0180325540cc63ae473f3633ac6b01dd5292391f1ae34139da2192e3df3` | **VERIFIED INVARIANT** |
| Clean Reserve Manifest | `outputs/splits/phase32_clean_reserve.csv` | `708100c57a8261ccd3fb724a97b70497408b0beb35f1d32d2961dbbb30b3f5b3` | **VERIFIED INVARIANT** |

### Software Regression Verification:
- Execution: `python test_system.py`
- Result: `ALL BACKEND TESTS PASSED SUCCESSFULLY! >> READY`
- Verification: `SOFTWARE_REGRESSION = PASSED`

```text
============================================================
PHASE 37 GOVERNANCE DECLARATIONS
============================================================
PHASE = 37
MODE = PRE-REGISTERED CONFIRMATION
LOCKED_TEST_ACCESS = FALSE
LOCKED_TEST_RE_EVALUATION = FALSE
CLEAN_RESERVE_CONTENT_ACCESSED = TRUE
RESERVE_EVALUATION_COUNT = 1
RESERVE_TUNING = FALSE
RESERVE_RETRAINING = FALSE
RESERVE_THRESHOLD_TUNING = FALSE
RESERVE_CALIBRATION = FALSE
RESERVE_SUBSET_SELECTION = FALSE
EXTERNAL_TUNING = FALSE
PRODUCTION_MODEL_MODIFIED = FALSE
PHASE36_C3_MODIFIED = FALSE
ALL_PROTECTED_HASHES_UNCHANGED = TRUE
SOFTWARE_REGRESSION = PASSED
CLINICAL_VALIDITY = NOT_ESTABLISHED
============================================================
```

---

## 16. Final Decision

### Prescribed Decision Language:
**RESERVE CONFIRMATION POSITIVE — C3 GENERALIZES PROMISINGLY**

### Formal Recommendation:
**PRODUCTION RETAINED; C3 REMAINS A VALIDATED DEVELOPMENT CANDIDATE**

### Executive Rationale:
1. **Confirmation Success:** `EXP_36_C3` confirmed its true generalization capacity on the unseen Clean Reserve ($N=507$) with **75.79% Balanced Accuracy**, exactly mirroring its Phase 36 cross-validation benchmark (75.73%) and demonstrating outstanding probability calibration (ECE = 0.0467).
2. **Production Safety:** The production model achieves higher malignant sensitivity on this cohort (82.61% vs 73.91%), and paired statistical comparison reveals no statistically significant difference between the two models ($p=0.3057$).
3. **Action:** The current production deployment (`final_frozen_3class_candidate.pth`) is **RETAINED** for production operations. `EXP_36_C3` is archived as a verified, leakage-free development candidate for future multi-cohort investigations.
4. **Medical Disclaimer:** Clinical validity, regulatory clearance, and suitability for autonomous clinical diagnosis are **NOT ESTABLISHED**.
