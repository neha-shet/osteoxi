# OSTEOXAI — PHASE 31: DIRECT COMPARISON (SINGLE H5 VS 5-SEED ENSEMBLE)
**Date:** September 19, 2026  
**Auditor:** OsteoXAI Comparative AI Performance Analysis  
**Evaluation Scope:** Both evaluated on identical $N=3,423$ Tier A development radiographs using identical patient-level 5-fold splits.  

---

## 1. COMPARATIVE PERFORMANCE TABLE (POOLED OUT-OF-FOLD, N=3,423)

| Metric | Single H5 Model (Seed 42) | 5-Seed CNN Ensemble | Numerical Difference (Ensemble - Single H5) |
| :--- | :---: | :---: | :---: |
| **Raw Accuracy** | 74.44% | 75.75% | +1.31% |
| **Balanced Accuracy** | 69.93% | 72.15% | +2.23% |
| **Macro-F1 Score** | 0.6047 | 0.6332 | +0.0285 |
| **Weighted-F1 Score** | 0.7499 | 0.7610 | +0.0111 |
| **Malignant Sensitivity** | 89.42% (338/378) | 90.21% (341/378) | +0.79% |
| **Ewing Recall** | 44.44% (24/54) | 50.00% (27/54) | +5.56% |
| **Chondrosarcoma Recall** | 70.18% (40/57) | 71.93% (41/57) | +1.75% |
| **Malignant $\rightarrow$ Benign Misses** | 36 | 33 | -3 |
| **Malignant $\rightarrow$ Normal Misses** | 4 | 4 | +0 |
| **Benign $\rightarrow$ Malignant False Alarms** | 176 | 155 | -21 |
| **Normal $\rightarrow$ Malignant False Alarms** | 71 | 58 | -13 |

---

## 2. NUMERICAL OBSERVATIONS

1. **Accuracy & F1 Gains:**
   - Raw Accuracy increased from 74.44% to 75.75% (+1.31%).
   - Balanced Accuracy changed from 69.93% to 72.15% (+2.23%).
   - Macro-F1 increased from 0.6047 to 0.6332 (+0.0285).
   - Weighted-F1 increased from 0.7499 to 0.7610 (+0.0111).

2. **Oncology Safety Trade-off:**
   - Malignant Sensitivity changed from 89.42% (345/378) to 90.21% (341/378), with Malignant $\rightarrow$ Benign misses changing from 36 to 33.
   - Malignant $\rightarrow$ Normal misses remained constant at 4.

3. **Rare-Class Sensitivity:**
   - Ewing recall changed from 44.44% (24/54) to 50.00% (27/54).
   - Chondrosarcoma recall remained at 71.93% (41/57).
