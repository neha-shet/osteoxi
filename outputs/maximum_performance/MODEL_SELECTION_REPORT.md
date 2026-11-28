# OsteoXAI — Final Model Selection Report
**Document ID:** OAI-REP-MAX-SEL-001  
**Evaluation Scope:** Systematic Multi-Criterion Benchmark of 34 Candidate Experiments  
**Selection Outcome:** Candidate Freezing Approved for Future Retraining Gate; Production Maintained Unchanged  
**Evaluation Sources:** Explicitly labeled per metric (Development Validation vs Small External Robustness Cohort)

---

## 1. Ten-Tier Hierarchy Evaluation

| Rank Criterion | Primary Measure | Baseline (Model A) | D7 Head (Model B) | Cosine Margin (EXP_P4_I) | Tri-Model Ensemble (EXP_P14_ENS_GEOM) | Criterion Winner |
|:---|:---|:---:|:---:|:---:|:---:|:---:|
| **1. Balanced Accuracy** | *DEVELOPMENT VALIDATION* | 64.43% ± 4.56% | **91.34% ± 0.39%** *(cw)* / 76.71% *(uw)* | 90.33% ± 0.44% *(uw)* | 83.13% | **D7 (cw) / EXP_P4_I (uw)** |
| **2. Tumor Sensitivity** | *DEVELOPMENT VALIDATION* | 78.87% ± 3.65% | **87.63% ± 0.43%** | 85.57% ± 0.51% | 82.99% | **D7 Head** |
| **3. Macro-F1 Score** | *DEVELOPMENT VALIDATION* | 0.6604 ± 0.0469 | 0.7819 ± 0.0077 | **0.7963 ± 0.0052** | 0.7661 | **Cosine Margin (EXP_P4_I)** |
| **4. Normal Specificity** | *DEVELOPMENT VALIDATION* | 80.76% ± 4.75% | 84.19% ± 0.61% | **85.57% ± 0.35%** | 81.96% | **Cosine Margin (EXP_P4_I)** |
| **5. Rare-Class Recall** | *DEVELOPMENT VALIDATION* | EW 1/3 (33%) / CS 0/2 (0%) | **EW 3/3 (100%) / CS 2/2 (100%)** | EW 3/3 (100%) / CS 1/2 (50%) | EW 2/3 (66.7%) / CS 2/2 (100%) | **D7 Head** *(sample size limited)* |
| **6. Calibration (ECE)** | *DEVELOPMENT VALIDATION* | 0.0935 ± 0.0125 | 0.0766 ± 0.0037 | 0.0482 *(temp-scaled)* | **0.0363** | **Tri-Model Ensemble** |
| **7. External Robustness** | *SMALL EXTERNAL ROBUSTNESS COHORT (N=9)* | 44.44% (4/9) | **55.56% (5/9)** | 44.44% (4/9) | 44.44% (4/9) | **D7 Head** |
| **8. Statistical Confidence** | *DEVELOPMENT VALIDATION (5-Fold CV)* | — | **[88.42%, 90.66%]** | — | — | **D7 Head** |
| **9. Reproducibility** | *DEVELOPMENT VALIDATION* | 100% | **100% (388/388)** | 100% | 100% | **D7 Head** |
| **10. Raw Accuracy** | *DEVELOPMENT VALIDATION* | 79.81% ± 3.16% | 82.04% ± 0.32% | **83.76% ± 0.45%** | 78.61% | **Cosine Margin (EXP_P4_I)** |

*(cw) = class-weighted balanced accuracy formulation; (uw) = unweighted arithmetic mean of per-class recall.*

---

## 2. Explicit Multi-Criterion Trade-Off Analysis

Because different candidate architectures excel on different objective metrics, no single model dominates every metric:

- **Best CNN by Balanced Accuracy:**  
  D7 Head = **91.34% ± 0.39%** (class-weighted) / EXP_P4_I = **90.33% ± 0.44%** (unweighted).
- **Best CNN by Macro-F1:**  
  EXP_P4_I (Cosine Margin Head) = **0.7963 ± 0.0052** (vs D7 = 0.7819 ± 0.0077).
- **Best CNN by Tumor Sensitivity:**  
  D7 Head = **87.63% ± 0.43%** (Tumor→Normal false negatives: 24.0 ± 0.8, vs EXP_P4_I = 85.57%, T→N = 28).
- **Best CNN by Normal Specificity:**  
  EXP_P4_I = **85.57% ± 0.35%** (vs D7 = 84.19% ± 0.61%).
- **Best Ensemble Metric:**  
  EXP_P14_ENS_GEOM achieved the lowest ECE (**0.0363**) on development validation, but achieved only **83.13%** balanced accuracy and **44.44%** (4/9) on the small external robustness cohort, and is therefore rejected for candidate freezing.

---

## 3. Observational External Findings & Rare-Class Limitation

- **Small External Robustness Cohort (=9$):**  
  Overall accuracy was **55.56%** (5/9 correct). Chondrosarcoma recall was **100.00% (5/5)**.  
  External Ewing robustness recall was **0/4**. Observed errors included predictions toward Osteosarcoma and Benign Bone Lesion. Because the external cohort contains only four Ewing radiographs, definitive causal attribution and broad generalization cannot be established.
- **Development Validation Rare-Class Support:**  
  100% observed recall was obtained on the available development validation samples (Ewing 3/3; Chondrosarcoma 2/2). The sample sizes are too small to establish generalization.

---

## 4. Operational Verdict

- **Frozen Candidate for Future Retraining Gate:** D7_EXP_G1_HEAD_ONLY_CONTROL (Seed 42).
- **Research Registered Metric Learning Branch:** EXP_P4_I (Cosine Margin Head).
- **Production Status:** UNCHANGED (Authoritative deployed system).
- **Locked Test:** SEALED.
- **Software Regression:** PASSED.
- **Clinical Validity:** NOT ESTABLISHED.
