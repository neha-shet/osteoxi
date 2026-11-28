# Predefined Future Model Selection & Acceptance Rules
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Pre-Experiment Acceptance Gates and Multi-Tiered Selection Hierarchy  
**Date**: September 2026  
**Status**: APPROVED GOVERNANCE  

---

## 1. Anti-Cherry-Picking Declaration

To preserve clinical research integrity, the model selection rule must be **established and frozen BEFORE executing any future retraining experiments**. Post-hoc metric re-weighting or switching evaluation criteria after viewing experimental results is strictly prohibited.

---

## 2. Quantitative Acceptance Thresholds

To be considered for deployment or recommendation as an upgrade over the frozen production baseline, an experimental candidate must satisfy **ALL TEN MANDATORY GATES**:

| Gate Number | Performance Metric | Production Baseline | Mandatory Future Threshold | Pass Condition |
| :---: | :--- | :---: | :---: | :---: |
| **G-01** | **Tumor Sensitivity** | 85.13% | **$\ge 85.13\%$** | Must not degrade overall tumor detection |
| **G-02** | **Tumor $\to$ Normal Errors** | 29 cases | **$\le 29$ cases** | Zero tolerance for increased missed malignancies |
| **G-03** | **Osteosarcoma Recall** | 90.00% | **$\ge 90.00\%$** | Must not compromise dominant bone cancer accuracy |
| **G-04** | **Ewing's Sarcoma Recall** | 100.0% (3/3)* | **$\ge 85.00\%$** | Evaluated on newly powered test split ($N \ge 7$) |
| **G-05** | **Chondrosarcoma Recall** | 100.0% (2/2)* | **$\ge 85.00\%$** | Evaluated on newly powered test split ($N \ge 7$) |
| **G-06** | **Normal Specificity** | 71.79% | **$\ge 71.00\%$** | Must prevent excessive healthy-patient false alarms |
| **G-07** | **Balanced Accuracy** | 86.23% | **$\ge 85.00\%$** | Preserves multi-class equity across all 5 classes |
| **G-08** | **Macro-F1 Score** | 0.6695 | **$\ge 0.6700$** | Demonstrates net improvement in harmonic mean F1 |
| **G-09** | **Expected Calibration Error** | 0.1499 | **$\le 0.1500$** | Model probabilities remain clinically trustworthy |
| **G-10** | **External Validation Improvement** | 0% (EW) / 60% (CS) | **$\ge 50.0\%$ (EW) & $\ge 75.0\%$ (CS)** | Must demonstrate generalization on external cohort |

*\*Note: Historical locked-test recall of 100% for Ewing and Chondrosarcoma was based on 3 and 2 cases respectively. Future evaluation on an adequately powered test split ($N \ge 7-8$ cases per rare class) establishes $\ge 85.00\%$ as the clinically robust target.*

---

## 3. Multi-Tiered Selection Algorithm

If multiple candidates satisfy all mandatory gates (G-01 through G-10), the winning model is selected via the sequential lexicographic tie-breaker:

```
[Candidate Pool: Satisfies G-01 through G-10]
   │
   ▼
[Tier 1 Tie-Breaker: Minimum Tumor -> Normal False Negatives]
   └── Select candidate with the fewest missed malignancies.
   │
   ▼
[Tier 2 Tie-Breaker: Combined Rare-Class Recall (Ewing Recall + Chondro Recall)]
   └── If tied on Tier 1, select candidate maximizing rare-class sensitivity.
   │
   ▼
[Tier 3 Tie-Breaker: Macro-F1 Score on Held-Out Test Split]
   └── If tied on Tier 2, select candidate maximizing harmonic mean F1.
   │
   ▼
[Tier 4 Tie-Breaker: Expected Calibration Error (ECE)]
   └── If tied on Tier 3, select candidate with the best probabilistic calibration.
```

---

## 4. Tradeoff Reporting Mandate

If an experimental candidate significantly improves rare-class recall (e.g. Ewing recall increases to 90%) but causes a moderate decrease in another metric (e.g. Osteosarcoma recall drops to 88.5% or Tumor $\to$ Normal errors rise to 31):
1. The model is **REJECTED** from automated promotion.
2. The finding must be transparently reported as a **fundamental clinical tradeoff**.
3. Under no circumstances may the research team proclaim "victory" while concealing degraded sensitivity on common malignant entities.
