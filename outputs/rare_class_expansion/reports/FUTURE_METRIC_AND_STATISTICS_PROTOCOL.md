# Future Metric & Statistical Analysis Protocol
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Evaluation Metrics, Safety Hierarchy, Bootstrap Analysis, and Fusion Transition Protocol  
**Date**: September 2026  
**Status**: APPROVED PROTOCOL  

---

## 1. Clinical Safety Hierarchy

Model performance must NOT be judged by overall accuracy alone. In orthopedic oncology, misclassifying a malignant sarcoma as normal bone is catastrophic. Candidate models must be evaluated against the strict **10-level Clinical Safety Hierarchy**:

```
========================================================================================
LEVEL    METRIC                                  OPERATIONAL THRESHOLD & GOVERNANCE
========================================================================================
  1      Tumor Sensitivity (Any Tumor vs. Normal) Must be >= 85.13% (Production Baseline)
  2      Tumor -> Normal False Negatives          Must be <= 29 cases (Zero tolerance for increase)
  3      Osteosarcoma Recall                      Must be >= 90.00% (No degradation of primary tumor)
  4      Ewing's Sarcoma Recall                   Must be >= 85.00%
  5      Chondrosarcoma Recall                    Must be >= 85.00%
  6      Normal Specificity                       Must be >= 71.00% (Avoid clinical alarm fatigue)
  7      Macro-F1 Score                           Must be >= 0.670 (Unweighted multiclass balance)
  8      Balanced Accuracy                        Must be >= 85.00%
  9      Calibration (ECE & Brier Score)          ECE <= 0.150, Brier <= 0.4434
 10      Overall Accuracy                         Evaluated last; never overrides Levels 1-5
========================================================================================
```

> [!CAUTION]
> **Safety Rejection Rule:** Any experimental candidate that improves overall accuracy or rare-class recall at the expense of increasing Tumor $\to$ Normal false negatives (Level 2) or degrading Osteosarcoma recall below 90% (Level 3) is **IMMEDIATELY DISQUALIFIED**.

---

## 2. Statistical Analysis Protocol

To ensure conclusions are scientifically defensible and reproducible:

### A. Patient-Level Bootstrap Confidence Intervals
1. Point estimates must never be reported in isolation.
2. For every metric, compute **95% Bias-Corrected and Accelerated (BCa) bootstrap confidence intervals** using $B = 1,000$ resamples.
3. Resampling must be conducted at the **patient level** (cluster bootstrap), resampling entire patient entities rather than individual radiographs.

### B. Paired Statistical Comparisons
1. All candidate models must be evaluated on identical case-by-case predictions on the held-out test split.
2. For binary tumor detection and per-class outcomes, compute **McNemar's test** with continuity correction:
   $$\chi^2 = \frac{(|b - c| - 1)^2}{b + c}$$
   where $b$ is the count of cases correct under Candidate but incorrect under Baseline, and $c$ is the count of cases correct under Baseline but incorrect under Candidate.
3. If the $95\%$ confidence interval for the metric difference $\Delta$ includes zero ($0 \in [\text{CI}_{\text{lower}}, \text{CI}_{\text{upper}}]$), the result must be formally classified as **"INCONCLUSIVE / NO DEMONSTRATED ADVANTAGE"**, regardless of point estimates.

---

## 3. Multimodal Fusion Transition Analysis

Forensic auditing of the baseline model revealed that multimodal fusion can occasionally suppress rare-class CNN probabilities in favor of benign radiomics priors. Future retraining must record the classification state before and after fusion:

### Monitored Probabilities
- $P_{\text{CNN}}(\text{Ewing})$ vs. $P_{\text{Hybrid}}(\text{Ewing})$
- $P_{\text{CNN}}(\text{Chondro})$ vs. $P_{\text{Hybrid}}(\text{Chondro})$

### Transition State Classification
For every rare-class case in the validation and test splits, categorize the transition from CNN to Hybrid:
1. **Retained Rare-Class:** CNN predicted rare class $\to$ Hybrid retained rare class.
2. **Suppressed to Benign:** CNN predicted rare class $\to$ Hybrid flipped prediction to Benign Bone Lesion.
3. **Suppressed to Normal:** CNN predicted rare class $\to$ Hybrid flipped prediction to Normal (Critical Error).
4. **Shifted to Osteosarcoma:** CNN predicted rare class $\to$ Hybrid flipped prediction to Osteosarcoma.
5. **Shifted to Alternate Rare Class:** CNN Ewing $\to$ Hybrid Chondrosarcoma (or vice versa).

> [!NOTE]
> A retrained model is acceptable only if the rate of "Suppressed to Benign" transitions on confirmed rare-class cases is reduced by $\ge 50\%$ relative to the production baseline without increasing Normal false alarms.
