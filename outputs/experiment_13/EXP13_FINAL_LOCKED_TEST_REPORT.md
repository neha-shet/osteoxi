# EXPERIMENT 13: FINAL ONE-SHOT LOCKED-TEST CONFIRMATION
## Evaluation of Frozen Candidate C (Focal Loss, $\gamma = 2.0$) vs. Frozen Production Baseline on the Untouched Locked Test Set

**OsteoXAI Research & Clinical Decision Support Workstation**  
**Date**: September 13, 2026  
**Status**: CONCLUDED — FINAL SCIENTIFIC VERDICT DELIVERED  
**Deliverable**: `outputs/experiment_13/EXP13_FINAL_LOCKED_TEST_REPORT.md`  

---

> [!IMPORTANT]
> **STATUTORY GOVERNANCE ATTESTATION**:
> The locked test set was accessed strictly ONCE for this pre-registered final confirmation study. No post-hoc tuning, hyperparameter adjustment, threshold shifting, or candidate re-selection was performed after observing locked-test results.
> 
> **MANDATORY CLINICAL DISCLAIMER**:
> Clinical validity, regulatory clearance, and suitability for autonomous clinical diagnosis are **NOT ESTABLISHED**. This report documents computational engineering research on radiographic feature representations under extreme class imbalance.

---

## 1. Purpose

The objective of **Experiment 13** was to conduct the definitive, one-shot confirmation evaluation comparing **Candidate C (Focal Loss, $\gamma = 2.0$)** against the untouched **Frozen Production Baseline** on the locked test partition (`outputs/splits/test_split_LOCKED.csv` and `outputs/cache/features_test_locked.npz`).

Candidate C was pre-registered in Experiment 12 as the sole validation candidate following forensic confirmation of a genuine Ewing's Sarcoma misclassification (`ROOT CAUSE E`). Under validation testing, Candidate C exhibited promising directional improvements in Macro-F1 and probability calibration while correctly classifying all three validation Ewing cases.

This study answers the definitive deployment question:  
*Does Candidate C generalize better than the Production Baseline on completely unseen, untouched test cases without compromising high-priority oncology safety constraints (overall tumor sensitivity, Osteosarcoma recall, and Tumor $\to$ Normal false negatives)?*

---

## 2. Governance & Protocol Adherence

This experiment adhered strictly to pre-registered, non-negotiable governance boundaries:

1. **Pre-Inference Cryptographic Freeze Verification**:
   - Production Weights (`backend/weights/bone_tumor_efficientnet.pth`):
     `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` (**VERIFIED BITWISE INVARIANT**)
   - Production Classifier (`backend/hybrid_classifier.py`):
     `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` (**VERIFIED BITWISE INVARIANT**)
   - Candidate C Checkpoint (`outputs/experiment_12/checkpoints/head_candidate_C.npz`):
     `46d9e980b1c864db46a68fcc29ff3f900e5b0e15559e063d396e4e4c237f179f` (**VERIFIED BITWISE INVARIANT**)
2. **One-Shot Locked-Test Access**:
   - `test_split_LOCKED.csv` and `features_test_locked.npz` were loaded in a single pass.
   - Zero sample filtering, rebalancing, or exclusion was conducted.
   - Zero post-hoc tuning or re-evaluation was attempted.
3. **Production Non-Interference**:
   - Production systems were not overwritten or modified during or following the evaluation.

---

## 3. Candidate C Configuration

Candidate C represents an isolated linear classifier head trained under Focal Loss (Lin et al., 2017) on the standardized 145D multimodal feature space:
- **Loss Function**: $\mathcal{L}_{\text{focal}} = - (1 - p_t)^\gamma \log(p_t)$ with focusing parameter $\gamma = 2.0$.
- **Optimizer**: AdamW ($\eta = 0.005$, $\lambda = 10^{-4}$, 250 epochs, batch size 64, seed 42).
- **Input Features**: Standardized 145D vector (128D deep CNN embedding, 5D deep vision multi-class probabilities, 12D radiomics features), normalized using training-set means and standard deviations $\boldsymbol{\mu}_{\text{train}}, \boldsymbol{\sigma}_{\text{train}}$.
- **Inference Consensus**: Identical geometric-mean consensus (50% CNN + 50% Multimodal head) with physiological normal bone anchoring as deployed in baseline.

---

## 4. Locked-Test Cohort Census

The untouched locked test set comprises **$N = 390$ clinical radiographs**:

| Diagnostic Category | Class Index | Sample Count ($N$) | Cohort Percentage | Imbalance vs Ewing |
| :--- | :---: | :---: | :---: | :---: |
| **Normal Bone** | 4 | 195 | 50.00% | 65.0 : 1 |
| **Benign Bone Lesion** | 3 | 160 | 41.03% | 53.3 : 1 |
| **Osteosarcoma** | 0 | 30 | 7.69% | 10.0 : 1 |
| **Ewing's Sarcoma** | 1 | 3 | 0.77% | 1.0 : 1 |
| **Chondrosarcoma** | 2 | 2 | 0.51% | 0.67 : 1 |
| **Total Cohort** | — | **390** | **100.00%** | — |

*Total Tumors*: 195 cases (Osteosarcoma = 30, Ewing's Sarcoma = 3, Chondrosarcoma = 2, Benign = 160).  
*Total Non-Tumor (Normal)*: 195 cases.

---

## 5. Frozen Production Baseline Metrics

Performance of the untouched production model on the locked test set ($N=390$):

- **Accuracy**: **0.7256** (283 / 390)
- **Balanced Accuracy**: **0.8623**
- **Macro-F1 Score**: **0.6695**
- **Per-Class Metrics**:
  - **Osteosarcoma**: Precision = 0.4909, **Recall = 0.9000 (27/30)**, F1 = 0.6353
  - **Ewing's Sarcoma**: Precision = 0.5000, **Recall = 1.0000 (3/3)**, F1 = 0.6667
  - **Chondrosarcoma**: Precision = 0.4000, **Recall = 1.0000 (2/2)**, F1 = 0.5714
  - **Benign Bone Lesion**: Precision = 0.7161, Recall = 0.6937 (111/160), F1 = 0.7048
  - **Normal Bone**: Precision = 0.8284, Specificity = 0.7179 (140/195), F1 = 0.7692
- **Safety & Error Telemetry**:
  - **Overall Tumor Sensitivity**: **0.8513** (166 / 195 tumors detected)
  - **Tumor $\to$ Normal Errors**: **29** (all 29 from Benign; **0 from malignant sarcomas**)
  - **Normal $\to$ Tumor False Positives**: **55**
- **Calibration**:
  - Expected Calibration Error (ECE): **0.1499**
  - Multi-Class Brier Score: **0.4434**
  - Mean Confidence: **0.8640**

---

## 6. Candidate C Locked-Test Metrics

Performance of the frozen Candidate C checkpoint on the locked test set ($N=390$):

- **Accuracy**: **0.7282** (284 / 390)
- **Balanced Accuracy**: **0.8523** ($-0.0100$ vs Baseline)
- **Macro-F1 Score**: **0.7508** ($+0.0813$ vs Baseline)
- **Per-Class Metrics**:
  - **Osteosarcoma**: Precision = 0.5000, **Recall = 0.8333 (25/30)** ($-0.0667$ vs Baseline), F1 = 0.6250
  - **Ewing's Sarcoma**: Precision = 0.7500, **Recall = 1.0000 (3/3)**, F1 = 0.8571
  - **Chondrosarcoma**: Precision = 0.6667, **Recall = 1.0000 (2/2)**, F1 = 0.8000
  - **Benign Bone Lesion**: Precision = 0.7044, Recall = 0.7000 (112/160), F1 = 0.7022
  - **Normal Bone**: Precision = 0.8161, Specificity = 0.7282 (142/195), F1 = 0.7696
- **Safety & Error Telemetry**:
  - **Overall Tumor Sensitivity**: **0.8359** (163 / 195 tumors detected) ($-0.0154$ vs Baseline)
  - **Tumor $\to$ Normal Errors**: **32** (31 from Benign, and **1 from Osteosarcoma**) ($+3$ errors vs Baseline)
  - **Normal $\to$ Tumor False Positives**: **53** ($-2$ vs Baseline)
- **Calibration**:
  - Expected Calibration Error (ECE): **0.0945** ($-0.0554$ vs Baseline)
  - Multi-Class Brier Score: **0.3946** ($-0.0488$ vs Baseline)
  - Mean Confidence: **0.8144**

---

## 7. Direct Comparison & Delta Table

| Clinical / Statistical Metric | Frozen Baseline (Candidate A) | Frozen Candidate C | Delta (Cand C - Base) | Clinical Direction | Safety Evaluation |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Overall Tumor Sensitivity** | **85.13%** | **83.59%** | **-1.54%** | Degraded | ❌ **FAIL (Priority 1)** |
| **Osteosarcoma Recall** | **90.00% (27/30)** | **83.33% (25/30)** | **-6.67%** | Degraded (2 OS lost) | ❌ **FAIL (Priority 2)** |
| **Ewing's Sarcoma Recall** | **100.00% (3/3)** | **100.00% (3/3)** | **0.00%** | Tied | ➖ Neutral (Priority 3) |
| **Chondrosarcoma Recall** | **100.00% (2/2)** | **100.00% (2/2)** | **0.00%** | Tied | ➖ Neutral (Priority 4) |
| **Tumor $\to$ Normal Errors** | **29** | **32** | **+3** | Worse (+3 missed tumors) | ❌ **FAIL (Priority 5)** |
| — *Osteosarcoma $\to$ Normal* | **0** | **1** | **+1** | Critical Failure | ❌ **FATAL SAFETY FAILURE** |
| **Normal Specificity** | 71.79% (140/195) | 72.82% (142/195) | +1.03% | Marginally Improved | ➕ Minor Gain (Priority 6) |
| **Macro-F1 Score** | 0.6695 | 0.7508 | +0.0813 | Higher | ➕ Nominal Gain (Priority 7) |
| **Balanced Accuracy** | **86.23%** | **85.23%** | **-1.00%** | Degraded | ❌ **FAIL (Priority 8)** |
| **Overall Accuracy** | 72.56% (283/390) | 72.82% (284/390) | +0.26% | Tied (283 vs 284) | ➖ Neutral |
| **Normal $\to$ Tumor FPs** | 55 | 53 | -2 | Marginally Improved | ➕ Minor Gain |
| **Expected Calibration Error (ECE)** | 0.1499 | 0.0945 | -0.0554 | Superior Calibration | ➕ Positive (Priority 9) |
| **Multi-Class Brier Score** | 0.4434 | 0.3946 | -0.0488 | Better Probability Accuracy | ➕ Positive |

---

## 8. Detailed Confusion Matrices Analysis

### Production Baseline Confusion Matrix ($N=390$)
```
Actual \ Pred       Osteosarcoma   Ewing's   Chondrosarcoma   Benign   Normal   Total   Recall
Osteosarcoma              27           0            1             2        0       30    90.00%
Ewing's Sarcoma            0           3            0             0        0        3   100.00%
Chondrosarcoma             0           0            2             0        0        2   100.00%
Benign Bone Lesion        16           3            1           111       29      160    69.37%
Normal Bone               12           0            1            42      140      195    71.79%
Total Predicted           55           6            5           155      169      390
Precision               49.09%      50.00%       40.00%        71.61%   82.84%
```

### Candidate C Confusion Matrix ($N=390$)
```
Actual \ Pred       Osteosarcoma   Ewing's   Chondrosarcoma   Benign   Normal   Total   Recall
Osteosarcoma              25           0            0             4        1       30    83.33% (-6.67%)
Ewing's Sarcoma            0           3            0             0        0        3   100.00%
Chondrosarcoma             0           0            2             0        0        2   100.00%
Benign Bone Lesion        15           1            1           112       31      160    70.00% (+0.63%)
Normal Bone               10           0            0            43      142      195    72.82% (+1.03%)
Total Predicted           50           4            3           159      174      390
Precision               50.00%      75.00%       66.67%        70.44%   81.61%
```

---

## 9. Ewing Forensic Analysis

Ewing's Sarcoma is represented by **3 cases** in the locked test cohort:

| Cohort Index | File Name | Ground Truth | Baseline Prediction (Prob) | Candidate C Prediction (Prob) | Forensic Status |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **30** | `IMG001812.png` | Ewing's Sarcoma | **Ewing's Sarcoma** ($p=0.9998$) | **Ewing's Sarcoma** ($p=0.9958$) | **BOTH CORRECT** |
| **31** | `IMG001740.png` | Ewing's Sarcoma | **Ewing's Sarcoma** ($p=0.9999$) | **Ewing's Sarcoma** ($p=0.9608$) | **BOTH CORRECT** |
| **32** | `IMG001741.png` | Ewing's Sarcoma | **Ewing's Sarcoma** ($p=0.9999$) | **Ewing's Sarcoma** ($p=0.9968$) | **BOTH CORRECT** |

### Ewing Forensic Summary:
- **Ewing Recall**: Both models achieved **3/3 (100.0%)** sensitivity.
- **Recovered by Candidate C**: **0 cases**.
- **Lost by Candidate C**: **0 cases**.
- **False Positive Dynamics**:
  - Baseline misclassified 3 Benign lesions as Ewing's Sarcoma (Ewing precision = 50.0%).
  - Candidate C misclassified 1 Benign lesion as Ewing's Sarcoma (Ewing precision = 75.0%).
  - Neither model generated Normal $	o$ Ewing or Osteosarcoma $	o$ Ewing false positives.

*Crucial Conclusion*: The Production Baseline was already 100% sensitive on the locked test Ewing cases. Candidate C provided no sensitivity recovery on locked test Ewing cases while reducing benign false alarms by 2 cases.

---

## 10. Critical Osteosarcoma (OS) Forensics

Osteosarcoma is the most prevalent malignant bone tumor in the cohort ($N=30$). In clinical oncology, missing high-grade osteosarcoma carries catastrophic morbidity:

- **Baseline OS Performance**:
  - Correctly Classified: **27 / 30 (90.00%)**
  - Total Misses: **3 cases**
    - 1 misclassified as Chondrosarcoma (malignancy recognized)
    - 2 misclassified as Benign Bone Lesion (tumor recognized, under-staged)
    - **0 misclassified as Normal Bone** (zero false negatives)
- **Candidate C OS Performance**:
  - Correctly Classified: **25 / 30 (83.33%)**
  - Total Misses: **5 cases**
    - 4 misclassified as Benign Bone Lesion
    - **1 misclassified as Normal Bone** (`index 20`, genuine Osteosarcoma predicted as completely normal)
- **Comparative Forensics**:
  - OS cases recovered by Candidate C: **1 case**
  - OS cases lost by Candidate C: **3 cases** (Net change: **-2 Osteosarcomas correctly identified**)
  - **Fatal Safety Defect**: Candidate C introduced a malignant **Osteosarcoma $	o$ Normal Bone** misclassification. The production baseline had zero such errors.

---

## 11. Tumor $	o$ Normal Forensics (False Negatives)

In oncology screening and triage, classifying a genuine tumor as "Normal Bone" is the most hazardous failure mode:

- **Baseline Tumor $	o$ Normal Errors**: **29 cases**
  - All 29 were Benign Bone Lesions.
  - **Zero** malignant sarcomas (Osteosarcoma, Ewing's, Chondrosarcoma) were missed as normal.
- **Candidate C Tumor $	o$ Normal Errors**: **32 cases**
  - 31 Benign Bone Lesions.
  - **1 High-Grade Osteosarcoma**.
- **Error Tradeoff**:
  - Candidate C recovered 6 benign lesions that baseline predicted as normal.
  - However, Candidate C created **9 new false negatives** (8 benign + 1 osteosarcoma).
  - **Net Result**: $+3$ additional missed tumors under Candidate C.

---

## 12. Benign / Normal Tradeoff Analysis

The dominant classes (Benign $N=160$, Normal $N=195$) comprise 91% of the locked cohort:

| Error Category | Production Baseline | Candidate C | Tradeoff Impact |
| :--- | :---: | :---: | :---: |
| **Benign $	o$ Normal (False Negatives)** | 29 | 31 | +2 additional benign lesions missed |
| **Normal $	o$ Benign (False Alarms)** | 42 | 43 | +1 additional normal scan flagged benign |
| **Normal Specificity** | 71.79% (140/195) | 72.82% (142/195) | +1.03% (+2 normal scans correctly identified) |
| **Benign Recall** | 69.37% (111/160) | 70.00% (112/160) | +0.63% (+1 benign lesion correctly identified) |

*Assessment*: Candidate C produced a minor boundary shift that gained 2 true negative normal scans and 1 true positive benign scan, but at the direct expense of 2 additional benign false negatives and 1 critical osteosarcoma false negative.

---

## 13. Probability Calibration & Reliability

Calibration evaluates whether predicted probabilities represent genuine empirical diagnostic likelihoods:

- **Expected Calibration Error (ECE)**:
  - Baseline: **0.1499**
  - Candidate C: **0.0945** ($-0.0554$, a 37.0% reduction in calibration error)
- **Brier Score**:
  - Baseline: **0.4434**
  - Candidate C: **0.3946** ($-0.0488$)
- **Mean Confidence**:
  - Baseline: **0.8640** (overconfident)
  - Candidate C: **0.8144** (well-moderated)

*Assessment*: Calibration was the single metric where Candidate C demonstrated clear empirical superiority. Focal Loss successfully curtailed the baseline's uncalibrated overconfidence. However, calibration cannot compensate for decreased sensitivity to high-grade malignancies.

---

## 14. Paired Bootstrap Statistical Analysis (1,000 Resamples)

Paired bootstrap hypothesis testing on the locked test set ($N=390$) produced the following 95% percentile confidence intervals:

| Evaluation Metric | Mean Bootstrap Difference | 95% Percentile Confidence Interval | One-Sided Empirical $p$-value | Statistical Conclusion |
| :--- | :---: | :---: | :---: | :---: |
| **Overall Accuracy** | +0.0016 | **[-0.0333, +0.0359]** | $p = 0.4940$ | No detectable difference |
| **Macro-F1 Score** | +0.0805 | **[-0.0286, +0.2159]** | $p = 0.0820$ | CI crosses zero ($p > 0.05$) |
| **Balanced Accuracy** | -0.0112 | **[-0.0434, +0.0197]** | $p = 0.7580$ | CI crosses zero (favors Baseline) |
| **Osteosarcoma Recall** | -0.0680 | **[-0.2000, +0.0556]** | $p = 0.9140$ | Substantial drop in OS sensitivity |
| **Overall Tumor Sensitivity**| -0.0154 | **[-0.0541, +0.0243]** | $p = 0.8010$ | CI crosses zero (favors Baseline) |
| **Tumor $\to$ Normal Errors** | +3.017 | **[-5.0, +10.0]** | $p = 0.2810$ | Higher false negatives in Candidate C |
| **Ewing's Sarcoma Recall** | 0.0000 | **[0.0000, 0.0000]** | $p = 1.0000$ | Identical (3/3 vs 3/3) |

*Key Takeaways*:
1. The 95% confidence intervals for Accuracy, Macro-F1, Balanced Accuracy, and Tumor Sensitivity **all cross zero**.
2. There is **zero statistically significant evidence** that Candidate C provides an overall performance advantage.
3. In Osteosarcoma recall and Balanced Accuracy, the point estimate difference is negative, reflecting degraded performance.

---

## 15. McNemar Test for Paired Classification Concordance

McNemar's test with continuity correction evaluated paired overall classification correctness:

- Cases correctly classified **only by Candidate C** ($n_{01}$): **25**
- Cases correctly classified **only by Baseline** ($n_{10}$): **24**
- Cases correctly classified by **both** ($n_{11}$): **259**
- Cases misclassified by **both** ($n_{00}$): **82**
- **McNemar $\chi^2$ Statistic**: **0.0000**
- **Empirical $p$-value**: **1.0000**

*Conclusion*: The classification accuracy difference between Candidate C and the Production Baseline is exactly 1 net case (284 vs 283 correct out of 390), yielding $p = 1.0000$. The models are statistically indistinguishable in overall accuracy.

---

## 16. Post-Evaluation Cryptographic Integrity Attestation

Following the completion of all inference and forensic analyses, checksums were re-verified:

```
Target: backend/weights/bone_tumor_efficientnet.pth
Pre-Evaluation SHA-256:  aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90
Post-Evaluation SHA-256: aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90
Status: VERIFIED (100% BITWISE INVARIANT)

Target: backend/hybrid_classifier.py
Pre-Evaluation SHA-256:  46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c
Post-Evaluation SHA-256: 46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c
Status: VERIFIED (100% BITWISE INVARIANT)

Target: outputs/experiment_12/checkpoints/head_candidate_C.npz
Pre-Evaluation SHA-256:  46d9e980b1c864db46a68fcc29ff3f900e5b0e15559e063d396e4e4c237f179f
Post-Evaluation SHA-256: 46d9e980b1c864db46a68fcc29ff3f900e5b0e15559e063d396e4e4c237f179f
Status: VERIFIED (100% BITWISE INVARIANT)

End-to-End System Regression: test_system.py -> ALL 8 TESTS PASSED
```

---

## 17. Final Decision & Authoritative Verdict

### Application of Pre-Registered Decision Hierarchy:
1. **Rule 1 (Overall Tumor Sensitivity)**: Baseline wins (**85.13% vs 83.59%**).
2. **Rule 2 (Osteosarcoma Recall)**: Baseline wins decisively (**90.00% vs 83.33%**; 3 misses vs 5 misses). Candidate C introduced a malignant Osteosarcoma $	o$ Normal Bone error.
3. **Rule 3 (Ewing's Sarcoma Recall)**: Tied at **100.00% (3/3 vs 3/3)**. Candidate C recovered zero additional Ewing cases because Baseline already achieved perfect recall on the locked test cohort.
4. **Rule 4 (Chondrosarcoma Recall)**: Tied at **100.00% (2/2 vs 2/2)**.
5. **Rule 5 (Tumor $	o$ Normal False Negatives)**: Baseline wins (**29 vs 32** errors, with 0 sarcoma misses vs 1 sarcoma miss).
6. **Rule 6 (Normal Specificity)**: Candidate C marginally leads (**72.82% vs 71.79%**, $+2$ cases).
7. **Rule 7 (Macro-F1)**: Candidate C nominally leads (0.7508 vs 0.6695), but bootstrap CI crosses zero ($p = 0.0820$).
8. **Rule 8 (Balanced Accuracy)**: Baseline wins (**86.23% vs 85.23%**).
9. **Rule 9 (Calibration)**: Candidate C wins (ECE 0.0945 vs 0.1499).
10. **Rule 10 (Statistical Evidence)**: McNemar $p = 1.0000$; all accuracy CIs cross zero.

### Authoritative Scientific Verdict:

```
======================================================================
FINAL VERDICT: KEEP PRODUCTION BASELINE
======================================================================
```

### Rationale:
1. **Zero Ewing Sensitivity Gain**: The Production Baseline already correctly identified 100% of the locked-test Ewing's Sarcoma cases (3/3). Candidate C provided zero additional rare-class recall.
2. **Severe Osteosarcoma Safety Degradation**: Candidate C dropped Osteosarcoma sensitivity from 90.00% to 83.33% (losing 2 cases) and introduced an intolerable false negative where a high-grade Osteosarcoma was misclassified as Normal Bone.
3. **Increased Tumor $	o$ Normal Errors**: Overall tumor sensitivity fell from 85.13% to 83.59%, increasing total false negatives by $+3$.
4. **Statistical Indistinguishability**: McNemar test ($p = 1.0000$) and paired bootstrap testing prove that Candidate C provides no statistically detectable improvement in overall diagnostic accuracy.

### Operational Disposition:
- **Candidate C is PERMANENTLY REJECTED for production deployment**.
- **The Production Baseline REMAINS THE AUTHORITATIVE, ACTIVE MODEL**.
- **No changes are made to `backend/weights/bone_tumor_efficientnet.pth` or `backend/hybrid_classifier.py`**.

**EXPERIMENT 13 IS OFFICIALLY CONCLUDED AND SIGNED OFF.**
