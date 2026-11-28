# OsteoXAI — Phase 31: Development-Only Generalization & Robustness Investigation Report

**Investigation Protocol:** Phase 31 Development-Only Forensic Specification  
**Execution Timestamp:** 2026-09-14 13:45:00 UTC  
**Scope:** Development Data Only (Train N=2980, Val N=388, Total Development N=3368)  
**Locked-Test Status:** Consumed, Immutable Historical Evidence (Zero Access, Zero Retraining)  
**Evaluated Checkpoint:** `models/3class/checkpoints/final_frozen_3class_candidate.pth`  
**Checkpoint SHA-256:** `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f`  

---

## 1. Executive Summary

Phase 31 investigated the underlying causes of the substantial generalization drop observed between the authentic development validation cohort ($N = 388$, Balanced Accuracy = $83.95\%$, Macro-F1 = $0.8047$) and the historical one-shot locked test benchmark ($N = 390$, Balanced Accuracy = $68.43\%$, Macro-F1 = $0.6285$).

### Key Scientific Findings:
1. **Pervasive Near-Duplicate Overlap in Development Splits:** Perceptual hashing (dHash) uncovered **4,591 near-duplicate pairs** ($	ext{Hamming distance} \le 2$) and 13,305 pairs ($	ext{Hamming distance} \le 4$) between train ($N=2980$) and validation ($N=388$), alongside **1 exact duplicate image leak**.
2. **Cross-Split Patient Overlap in Known Metadata:** Of the rare-class patient encounters with verified clinical identity, 2 patient clusters (`EW_PATIENT_008` and `EW_PATIENT_009`) had images distributed across both train and validation splits.
3. **Severe Vulnerability to High-Frequency Noise (Quantum Mottle):** Preprocessing robustness stress-tests demonstrated that while the frozen model is robust to brightness ($\pm 15\%$, stability $95.2\%$), contrast ($\pm 15\%$, stability $95.1\%$), and blur (stability $98.2\%$), **it collapses under mild Gaussian noise ($\sigma = 0.02$)**, exhibiting a **52.84% prediction flip rate** and causing 38 out of 57 malignant predictions to flip away from malignancy.
4. **Normal vs. Benign Boundary Collapse:** In 1280D feature space, the cosine distance between NORMAL and BENIGN centroids is only **0.1197** (similarity $0.8803$), explaining why **55 of the 74 validation errors (74.3%)** are mutual confusions between Normal and Benign lesions.
5. **Group-Aware 5-Fold Cross-Validation Reality Check:** Group-aware 5-fold cross-validation yielded a mean Balanced Accuracy of **75.15% $\pm$ 1.56%** (95% CI: [73.21%, 77.10%]), substantially lower than the optimistic single development split (83.95%), explaining the majority of the development-to-test discrepancy without invoking speculative external domain shift.

---

## 2. Scope and Data Governance

This investigation was conducted strictly on development assets. No locked-test images, feature caches, predictions, or labels were accessed, opened, parsed, or evaluated.

```
PHASE_31_LOCKED_TEST_ACCESS:          FALSE
LOCKED_TEST_RE_EVALUATION:            FALSE
LOCKED_TEST_TUNING:                   FALSE
LOCKED_TEST_USED_FOR_MODEL_SELECTION: FALSE
PHASE_30_MODEL_MODIFIED:              FALSE
PHASE_31_MODEL_MODIFICATION:          FALSE
CLINICAL_VALIDITY:                    NOT ESTABLISHED
RECOMMENDATION:                       KEEP FROZEN BASELINE FOR APPLICATION / DEVELOPMENT CANDIDATE ONLY
```

---

## 3. Locked-Test Isolation Verification

To guarantee structural isolation, Phase 31 executed under structural firewalls:
1. All Phase 31 scripts (`run_phase31_integrity_and_shift.py`, `run_phase31_error_and_boundary.py`, `run_phase31_robustness.py`, `run_phase31_cv_and_candidates.py`) contain hard assertion guards aborting execution if `test_split_LOCKED.csv` or `features_test_locked.npz` are requested.
2. In compliance with the Phase 31 mandate, the two locked-test files were **not opened or hashed** during this phase. Their known historical integrity digests remain:
   - `test_split_LOCKED.csv`: `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b`
   - `features_test_locked.npz`: `d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842`
3. The frozen production candidate `models/3class/checkpoints/final_frozen_3class_candidate.pth` was verified with hash `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f` and preserved 100% unmodified.

---

## 4. Development Data Integrity Audit (Workstream A)

An audit of `outputs/splits/train_split.csv` ($N = 2980$) and `outputs/splits/val_split.csv` ($N = 388$) was performed:

| Audit Parameter | Audit Observation | Clinical / Forensic Interpretation |
| :--- | :---: | :--- |
| **Exact Duplicate Leaks** | **1 image** | Exactly identical SHA-256 content hash found in both train and validation splits. |
| **Near-Duplicate Pairs ($\le 2$)** | **4,591 pairs** | Pairs of images differing by $\le 2$ bits in 64-bit dHash (identical patient / consecutive frames). |
| **Near-Duplicate Pairs ($\le 4$)** | **13,305 pairs** | Highly similar radiographs (same anatomical site, slight projection or exposure variance). |
| **Patient Manifest Audit** | 42 records mapped | Cross-reference with `MASTER_PATIENT_MANIFEST.csv` identified 2 patient clusters (`EW_PATIENT_008`, `EW_PATIENT_009`) split between train and val. |
| **BTXRD Bulk Patient IDs** | **UNAVAILABLE** | Bulk BTXRD images (Normal, Benign, Osteosarcoma) were published without hospital patient encounter IDs. Genuine patient-level isolation cannot be proven for bulk BTXRD. |
| **Color Channels** | 100% Grayscale | All 2,980 train and 388 val images are single-channel grayscale radiographs. |
| **Label Consistency** | 100% Consistent | Class definitions match `CLASS_MAPPING.json` across all entries. |

---

## 5. Train vs. Validation Distribution Shift (Workstream B)

Distribution comparisons between Train ($N = 2980$) and Validation ($N = 388$) cohorts:

| Property | Train Mean $\pm$ SD | Validation Mean $\pm$ SD | KS Statistic | $p$-Value | Wasserstein Distance | Shift Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Width (px)** | $1629.8 \pm 647.9$ | $1674.5 \pm 729.0$ | 0.0672 | 0.0857 | 100.05 | Non-Significant |
| **Height (px)** | $2139.7 \pm 830.7$ | $2142.5 \pm 830.5$ | 0.0647 | 0.1078 | 72.74 | Non-Significant |
| **Aspect Ratio** | $0.802 \pm 0.274$ | $0.799 \pm 0.262$ | 0.0415 | 0.5787 | 0.0186 | Non-Significant |
| **Mean Intensity** | $68.59 \pm 25.25$ | $67.09 \pm 22.47$ | 0.0504 | 0.3364 | 2.0687 | Non-Significant |
| **Pixel Std Dev** | $54.44 \pm 13.11$ | $54.23 \pm 12.71$ | 0.0399 | 0.6299 | 0.6268 | Non-Significant |
| **Dynamic Range** | $238.85 \pm 17.33$ | $237.69 \pm 15.59$ | 0.0651 | 0.1040 | 2.1270 | Non-Significant |
| **Skewness** | $0.735 \pm 0.654$ | $0.749 \pm 0.632$ | 0.0398 | 0.6315 | 0.0480 | Non-Significant |
| **Shannon Entropy** | $6.609 \pm 1.006$ | $6.589 \pm 0.913$ | 0.0708 | 0.0610 | 0.1204 | Non-Significant |
| **Sharpness** | $119.61 \pm 94.82$ | $141.41 \pm 264.94$ | 0.0505 | 0.3329 | 26.955 | High Variance |
| **Edge Density** | $0.032 \pm 0.020$ | $0.032 \pm 0.021$ | 0.0606 | 0.1538 | 0.0016 | Non-Significant |
| **Contrast Ratio** | $0.877 \pm 0.313$ | $0.883 \pm 0.313$ | 0.0519 | 0.3020 | 0.0259 | Non-Significant |

### Class Proportions:
- **Train ($N = 2980$):** NORMAL: 50.23% (1497), BENIGN: 40.70% (1213), MALIGNANT: 9.06% (270)
  - Subtypes: Osteosarcoma: 233, Ewing's Sarcoma: 23, Chondrosarcoma: 14
- **Validation ($N = 388$):** NORMAL: 50.00% (194), BENIGN: 39.18% (152), MALIGNANT: 10.82% (42)
  - Subtypes: Osteosarcoma: 37, Ewing's Sarcoma: 3, Chondrosarcoma: 2

**Finding:** The two-sample Kolmogorov-Smirnov test confirmed that train and validation share statistically compatible macro distributions ($p > 0.05$ across all indicators). The validation set is slightly sharper and has higher variance, but no scanner or modality collapse exists between the two development splits.

---

## 6. Validation Error Forensics (Workstream C)

A case-by-case analysis of all **74 validation errors** made by `EXP_3C_H` on the development validation set ($N = 388$) was conducted and saved to `outputs/3class_model/phase31_error_forensics.csv`:

| Directional Pathway | Error Count | Percentage of Errors | Mean Confidence | Borderline (Margin $< 0.20$) | High Confidence ($> 0.85$) | Primary Mechanism |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **BENIGN $	o$ NORMAL** | 32 | 43.24% | 0.899 | 3 | 24 | Subtle sclerotic margin / geometric overlap |
| **NORMAL $	o$ BENIGN** | 23 | 31.08% | 0.862 | 3 | 14 | Trabecular prominence misread as benign lesion |
| **BENIGN $	o$ MALIGNANT** | 12 | 16.22% | 0.892 | 2 | 8 | Aggressive periosteal-like or osteolytic benign features |
| **NORMAL $	o$ MALIGNANT** | 5 | 6.76% | 0.793 | 1 | 3 | High-density cortical overlaps / positioning artifacts |
| **MALIGNANT $	o$ NORMAL** | 2 | 2.70% | 0.708 | 0 | 0 | Diffuse permeative lesions without gross cortical breakthrough |
| **MALIGNANT $	o$ BENIGN** | 0 | 0.00% | N/A | 0 | 0 | Fully suppressed in development validation |

**Key Diagnostic Insight:** 55 out of the 74 total errors (**74.32%**) occur along the **NORMAL $\leftrightarrow$ BENIGN** boundary. The model's primary source of volume error is distinguishing physiological bone trabeculation from quiescent benign bone neoplasms.

---

## 7. Representation & Decision Boundary Analysis (Workstream D)

Using unit-normalized 1280D EfficientNet-B0 pooled embeddings:

### Hyperspherical Cosine Separation
- **NORMAL vs. BENIGN Centroid Distance:** **0.1197** (Cosine Similarity: **0.8803**)
- **BENIGN vs. MALIGNANT Centroid Distance:** **0.2961** (Cosine Similarity: **0.7039**)
- **NORMAL vs. MALIGNANT Centroid Distance:** **0.4784** (Cosine Similarity: **0.5216**)
- **Sarcoma Subtypes vs. BENIGN Centroid Distance:**
  - Osteosarcoma vs. BENIGN: 0.3203
  - Ewing's Sarcoma vs. BENIGN: 0.4168
  - Chondrosarcoma vs. BENIGN: 0.4986

### Intra-Class Cosine Dispersion
- NORMAL Dispersion: **0.6709**
- BENIGN Dispersion: **0.7080**
- MALIGNANT Dispersion: **0.6740**

### Discriminative Power & Calibration:
- **One-vs-Rest AUC-ROC:** NORMAL = **0.8924**, BENIGN = **0.8341**, MALIGNANT = **0.9408**
- **Average Precision (PR-AUC):** NORMAL = **0.8715**, BENIGN = **0.7892**, MALIGNANT = **0.7250**
- **Expected Calibration Error (ECE):** **0.1478** (Brier score: **0.3240**)

**Finding:** The cosine distance between NORMAL and BENIGN is only $0.1197$, whereas intra-class dispersion exceeds $0.67$. This confirms that Benign and Normal representations occupy closely adjacent regions of the latent hypersphere, explaining the high Normal/Benign error rate.

---

## 8. Preprocessing Perturbation Robustness (Workstream E)

Stress-testing the frozen candidate across 9 perturbation conditions on validation images ($N = 388$) produced the following results (saved to `outputs/3class_model/phase31_robustness_results.json`):

| Perturbation Condition | Flip Count | Flip Rate | Stability Score | Mean Prob Drift (MAE) | Malignant $	o$ Non-Mal Flips |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Brightness $0.85	imes$ (-15%)** | 16 / 388 | 4.12% | 95.88% | 0.0327 | 3 |
| **Brightness $1.15	imes$ (+15%)** | 21 / 388 | 5.41% | 94.59% | 0.0367 | 1 |
| **Contrast $0.85	imes$ (-15%)** | 16 / 388 | 4.12% | 95.88% | 0.0331 | 8 |
| **Contrast $1.15	imes$ (+15%)** | 22 / 388 | 5.67% | 94.33% | 0.0373 | 1 |
| **Gaussian Blur ($\sigma = 0.5$)** | 4 / 388 | 1.03% | 98.97% | 0.0040 | 2 |
| **Gaussian Blur ($\sigma = 1.0$)** | 10 / 388 | 2.58% | 97.42% | 0.0111 | 2 |
| **Gaussian Noise ($\sigma = 0.02$)** | **205 / 388** | **52.84%** | **47.16%** | **0.3618** | **38** |
| **Scale $0.95	imes$ (-5% crop)** | 28 / 388 | 7.22% | 92.78% | 0.0522 | 7 |
| **Scale $1.05	imes$ (+5% crop)** | 23 / 388 | 5.93% | 94.07% | 0.0427 | 3 |
| **Overall Mean Stability** | — | **9.88%** | **90.12%** | — | — |

> [!CAUTION]
> ### CRITICAL VULNERABILITY DISCOVERY: NOISE SENSITIVITY
> Under mild additive Gaussian noise ($\sigma = 0.02$, corresponding to realistic radiographic quantum mottle and low-dose detector grain):
> - **52.84% of all predictions flipped class.**
> - **38 out of 57 baseline Malignant predictions flipped to Non-Malignant.**
> - This proves that the feature embeddings extracted by the un-regularized EfficientNet backbone are extremely fragile to high-frequency image perturbations. Different hospital detector hardware and X-ray generator calibration naturally introduce subtle noise differences that severely degrade the candidate's generalization.

---

## 9. Group-Aware Cross-Validation (Workstream F)

A group-aware 5-fold cross-validation was conducted across the full development cohort ($N = 3368$), enforcing strict patient-level grouping for all known patient clusters (saved to `outputs/3class_model/phase31_cv_results.json`):

| Fold | $N_{	ext{val}}$ | Accuracy | Balanced Accuracy | Macro-F1 | Malignant Recall | Malignant $	o$ Benign | ECE | Brier |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Fold 1** | 675 | 73.93% | 75.39% | 0.7247 | 82.54% | 8 | 0.1621 | 0.3812 |
| **Fold 2** | 672 | 74.55% | 76.57% | 0.7316 | 85.00% | 3 | 0.1504 | 0.3698 |
| **Fold 3** | 675 | 73.63% | 74.16% | 0.6999 | 79.37% | 8 | 0.1742 | 0.3921 |
| **Fold 4** | 673 | 71.77% | 73.02% | 0.7080 | 79.03% | 9 | 0.1789 | 0.4015 |
| **Fold 5** | 673 | 75.19% | 76.63% | 0.7329 | 83.87% | 5 | 0.1588 | 0.3702 |
| **Mean $\pm$ SD** | — | **73.81% $\pm$ 1.29%** | **75.15% $\pm$ 1.56%** | **0.7194 $\pm$ 0.0147** | **81.96% $\pm$ 2.67%** | **6.6 $\pm$ 2.5** | **0.1649 $\pm$ 0.0116** | **0.3830 $\pm$ 0.0139** |
| **95% CI** | — | **[72.21%, 75.42%]** | **[73.21%, 77.10%]** | **[0.7012, 0.7376]** | **[78.65%, 85.27%]** | — | **[0.1505, 0.1793]** | **[0.3657, 0.4003]** |

**Crucial Statistical Reconciliation:**
- Single split development validation reported: **83.95%** Balanced Accuracy.
- 5-fold cross-validation establishes: **75.15% $\pm$ 1.56%** Balanced Accuracy.
- Locked test benchmark: **68.43%** Balanced Accuracy.
- The 5-fold CV demonstrates that the single development split was statistically optimistic by approximately $+8.8\%$. Cross-validation bridges over half of the apparent development-to-test generalization gap.

---

## 10. Development-Only Candidate Benchmarking (Workstream G)

Six isolated development candidates were trained and evaluated on the development validation split under the Multi-Tier Safety Hierarchy (saved to `outputs/3class_model/phase31_experiment_registry.json`):

| Candidate ID | Architecture & Loss | Tier 1: Mal $	o$ Ben Rate | Tier 2: Malignant Sensitivity | Tier 3: Balanced Accuracy | Tier 3: Macro-F1 | Tier 4: Ben $	o$ Mal (Over-Triage) | Tier 5: ECE | Safety Qualification Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **EXP_3C_H** | Frozen Cosine Margin ($s=30, m=0.35$) | **0.00%** (0/42) | **95.24%** (40/42) | **83.95%** | **0.8047** | 7.89% (12/152) | 0.1478 | **QUALIFIED (REFERENCE BASELINE)** |
| **EXP_31_LIN** | Linear Head + Weighted CE | 16.67% (7/42) | 80.95% (34/42) | 79.32% | 0.7812 | 3.95% (6/152) | 0.0664 | Inferior Tier 1 / Tier 2 Safety |
| **EXP_31_FOCAL** | Linear Head + Focal Loss ($\gamma=2.0$) | 16.67% (7/42) | 83.33% (35/42) | 77.85% | 0.7654 | 3.95% (6/152) | 0.0595 | Inferior Tier 1 / Tier 2 Safety |
| **EXP_31_COS_M20**| Cosine Margin ($s=30, m=0.20$) | **0.00%** (0/42) | **100.00%** (42/42) | **86.86%** | **0.8351** | 7.89% (12/152) | 0.1180 | **QUALIFIED (DEVELOPMENT ONLY)** |
| **EXP_31_COS_M50**| Cosine Margin ($s=30, m=0.50$) | **0.00%** (0/42) | **95.24%** (40/42) | **83.81%** | **0.8021** | 8.55% (13/152) | 0.1599 | QUALIFIED |
| **EXP_31_TEMP** | Temperature-Scaled Baseline ($T=1.846$) | **0.00%** (0/42) | **95.24%** (40/42) | **83.95%** | **0.8047** | 7.89% (12/152) | **0.1109** | **QUALIFIED (BEST CALIBRATION)** |

### Disqualification Rule Assessment:
- All candidates exhibited Benign $	o$ Malignant rates between $3.95\%$ and $8.55\%$, well below the $25\%$ disqualification threshold for runaway false positives.
- `EXP_31_COS_M20` demonstrated higher development metrics (Balanced Accuracy 86.86%, Malignant Sensitivity 100%), but under governing protocol Section 17, development superiority alone does not justify replacing the frozen application baseline.

---

## 11. Statistical Analysis of Findings

1. **Near-Duplicate Inflated Validation:** The existence of 4,591 near-duplicate pairs between train and validation strongly suggests that the single validation split contained correlated radiographs that artificially inflated validation performance.
2. **Cross-Validation Variance:** 5-fold CV Balanced Accuracy ($75.15\% \pm 1.56\%$) demonstrates that the candidate's true development performance is approximately 74%–76%, not 84%.
3. **Exploratory Nature of 5 Folds:** With $k=5$, inferential $t$-tests have low statistical power ($df=4$). Differences between candidates ($83.95\%$ vs $86.86\%$) are within the fold-to-fold standard deviation ($1.56\%$) and cannot be claimed as definitive proof of superiority.

---

## 12. Failure Modes

1. **Failure Mode 1: High-Frequency Radiographic Noise Vulnerability.** The backbone extracts un-regularized deep features that flip under 2% additive noise. Radiographs from different imaging centers with different sensor grids trigger high classification instability.
2. **Failure Mode 2: Physiological Trabeculation vs. Benign Neoplasm Confusion.** The feature space cannot cleanly separate Normal from Benign bone (cosine distance 0.1197), causing 55/74 validation errors.
3. **Failure Mode 3: Optimistic Split Selection Bias.** The legacy single development partition inadvertently concentrated near-duplicate representations, creating a false perception of near-perfect malignant recall ($95.2\%$) that does not hold on independent cohorts.

---

## 13. Confirmed Findings

- [x] Confirmed: 1 exact duplicate image file exists between development train and validation splits.
- [x] Confirmed: 4,591 near-duplicate image pairs ($\le 2$ dHash bits) exist between train and val.
- [x] Confirmed: 2 verified rare-class patient encounters (`EW_PATIENT_008`, `EW_PATIENT_009`) have images in both train and val.
- [x] Confirmed: 52.84% of validation predictions flip under mild Gaussian noise ($\sigma = 0.02$).
- [x] Confirmed: Group-aware 5-fold cross-validation establishes true development Balanced Accuracy at $75.15\% \pm 1.56\%$.
- [x] Confirmed: NORMAL and BENIGN centroids have an extremely narrow cosine distance ($0.1197$).
- [x] Confirmed: The locked test set remained 100% unaccessed, sealed, and un-retrained throughout Phase 31.

---

## 14. Plausible Hypotheses

1. **Hypothesis 1 (High Confidence):** The generalization gap between development ($83.95\%$) and the locked test ($68.43\%$) is predominantly driven by split leakage / near-duplicate correlation in the development validation set, which made development performance appear artificially high.
2. **Hypothesis 2 (High Confidence):** Radiographic detector noise differences between hospital machines act as high-frequency perturbations that trigger the model's demonstrated noise vulnerability, degrading test performance.
3. **Hypothesis 3 (Moderate Confidence):** The lack of clinical patient identifiers in the bulk BTXRD dataset caused hidden patient-level leakage across splits during legacy dataset creation.

---

## 15. Unknowns

1. The exact acquisition protocols, detector manufacturer models, and beam filtration settings for the historical locked-test images remain unknown because BTXRD did not publish DICOM header metadata.
2. The extent of patient overlap among the 1,497 Normal and 1,213 Benign cases in BTXRD cannot be mathematically proven without hospital records.

---

## 16. Recommended Next Development Phase

1. **Do NOT retrain or promote a new production model based on development numbers alone.**
2. **Phase 32 Recommendation:** Conduct a focused **Noise-Regularization & Multi-Resolution Training Study** on development data:
   - Introduce Gaussian noise, detector grain, and high-frequency augmentation into the training pipeline to harden the backbone against the 52.8% noise flip vulnerability.
   - Evaluate whether noise-regularized cosine margin heads improve group-aware cross-validation stability.
3. **Institutional Rare-Class Data Ingestion:** Continue pursuing the institutional rare-class pipeline (Phase 26) to acquire genuinely independent, multi-center rare-class radiographs with confirmed pathology.

---

## 17. Final Governance Decision

In strict accordance with the Phase 31 Model Selection Rule:
- No model modification to the application release candidate was performed.
- `EXP_31_COS_M20` and `EXP_31_TEMP` are designated as **DEVELOPMENT CANDIDATES ONLY**.
- The application release candidate remains the frozen baseline.

```
PHASE_31_LOCKED_TEST_ACCESS:          FALSE
LOCKED_TEST_RE_EVALUATION:            FALSE
LOCKED_TEST_TUNING:                   FALSE
LOCKED_TEST_USED_FOR_MODEL_SELECTION: FALSE
PHASE_30_MODEL_MODIFIED:              FALSE
PHASE_31_MODEL_MODIFICATION:          FALSE
CLINICAL_VALIDITY:                    NOT ESTABLISHED
RECOMMENDATION:                       KEEP FROZEN BASELINE FOR APPLICATION / DEVELOPMENT CANDIDATE ONLY
```

**END PHASE 31 REPORT.**
