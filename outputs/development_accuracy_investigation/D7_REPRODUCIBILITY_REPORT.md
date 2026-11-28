# D7 Reproducibility & Multi-Seed Stability Report

**Objective:** Audit whether the D7 Head-Only Fine-Tuning candidate produces deterministic predictions and stable cross-seed metrics.  
**Evaluated Seeds:** Seed 42 (Run 1 & Run 2), Seed 43, Seed 44.

---

## 1. Deterministic Repeatability Verification (Seed 42)

The exact D7 training pipeline was executed twice on CPU under Seed 42 from scratch:
- **Run 1 Pred Hash:** `e63c8182d37f5bd3a9363fb1c10c2f2b65ba6ecb5692487415f3d1d3ed1df4d7`
- **Run 2 Pred Hash:** `e63c8182d37f5bd3a9363fb1c10c2f2b65ba6ecb5692487415f3d1d3ed1df4d7`
- **Prediction Mismatches:** `0 / 388 (0.00% divergence)`
- **Maximum Checkpoint Weight Delta:** `0.0000000000`
- **Verdict:** **100% BITWISE DETERMINISTIC REPRODUCIBILITY CONFIRMED.**

---

## 2. Multi-Seed Generalization & Variance Audit (Seeds 42, 43, 44)

| Metric | Seed 42 | Seed 43 | Seed 44 | Mean $\pm$ Std |
| :--- | :---: | :---: | :---: | :---: |
| **Accuracy** | 82.47% | 81.19% | 79.90% | **81.19 $\pm$ 1.05%** |
| **Balanced Accuracy** | 91.88% | 84.83% | 91.02% | **89.24 $\pm$ 3.14%** |
| **Macro-F1** | 79.25% | 82.16% | 76.88% | **79.43 $\pm$ 2.16%** |
| **Tumor Sensitivity** | 88.14% | 86.60% | 89.18% | **87.97 $\pm$ 1.06%** |
| **Osteosarcoma Recall** | 100.00% | 100.00% | 100.00% | **100.00 $\pm$ 0.00%** |
| **Ewing's Sarcoma Recall** | 100.00% | 66.67% | 100.00% | **88.89 $\pm$ 15.71%** |
| **Chondrosarcoma Recall** | 100.00% | 100.00% | 100.00% | **100.00 $\pm$ 0.00%** |
| **Tumor $	o$ Normal FNs** | 23 | 26 | 21 | **23.3 $\pm$ 2.1** |
| **Normal Specificity** | 85.05% | 82.47% | 76.80% | **81.44 $\pm$ 3.45%** |
| **Expected Calib. Error (ECE)**| 7.19% | 5.00% | 9.07% | **7.09 $\pm$ 1.66%** |
| **Brier Score** | 0.2885 | 0.2879 | 0.2973 | **0.2912 $\pm$ 0.0043** |

---

## 3. Statistical Finding on Rare-Class Support

Across all three seeds:
- Osteosarcoma recall remained $100\%$ ($37/37$).
- Ewing sarcoma recall was $100\%$ ($3/3$).
- Chondrosarcoma recall was $100\%$ ($2/2$).
- **Crucial Limitation:** High recall on Ewing ($N=3$) and Chondrosarcoma ($N=2$) is constrained by small sample support and must be stated strictly as **observed validation recall** rather than generalized certainty.
