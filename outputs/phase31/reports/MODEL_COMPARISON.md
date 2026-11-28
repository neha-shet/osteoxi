# Phase 31 — Final Model Architecture & Ensemble Comparison Report

**Evaluation Pool:** Tier A Development Validation Set (Fold 0, $N=685$)  
**Patient-Level Isolation:** 681 unique patient groups (0 patient leakage with training folds)  
**Distribution:** Normal ($N=336$), Benign ($N=272$), Osteosarcoma ($N=54$), Ewing ($N=11$), Chondrosarcoma ($N=12$).

---

## 1. Executive Comparison Table

| Metric | Best Single Model (EXP31_H5) | 5-Seed CNN Ensemble | 3-Way Branch Ensemble |
| :--- | :---: | :---: | :---: |
| **Architecture** | EfficientNet-B0 (Two-Stage Fine-Tuned) | 5-Seed Softmax Average (42, 1337, 2026, 2027, 2028) | CNN (50%) + Radiomics (20%) + Fusion (30%) |
| **Balanced Accuracy** | **77.62%** | **77.73%** | 69.96% *(Collapsed by 7.66%)* |
| **Macro-F1** | 0.6658 | **0.6988** | 0.6359 |
| **Weighted-F1** | 0.7681 | 0.7808 | **0.7923** *(Majority-class bias artifact)* |
| **Raw Accuracy** | 76.50% | 77.81% | **79.56%** *(Majority-class bias artifact)* |
| **Malignant Sensitivity** | **96.10%** (74/77) | 93.51% (72/77) | 85.71% (66/77) *(Dropped by 10.39%)* |
| **Critical Mal $\rightarrow$ Benign Misses** | **3** | 4 | **9** *(Tripled from 3 to 9)* |
| **Critical Mal $\rightarrow$ Normal Misses** | **0** | 1 | 1 |
| **Expected Calibration Error (ECE)** | 0.1398 (0.0660 calibrated) | **0.1366** | 0.2535 |
| **Brier Multi-Class Score** | 0.3586 | **0.3530** | 0.3944 |

---

## 2. Best Single Model: EXP31_H5_TwoStage_FineTune

- **Checkpoint:** `outputs/phase31/checkpoints/best_phase31_single.pth` (alias: `single_best.pth`)
- **Backbone:** EfficientNet-B0 (Stage 1: Head/top frozen, Stage 2: All layers unfrozen with Cosine Annealing)
- **Loss:** `SubtypeWeightedCrossEntropy` (damped inverse class weights, label smoothing $\epsilon=0.05$)

### Per-Class Performance
| Class | Precision | Recall | F1-Score | Support |
| :--- | :---: | :---: | :---: | :---: |
| **NORMAL** | 0.8492 | 0.7917 | 0.8194 | 336 |
| **BENIGN** | 0.7303 | 0.7390 | 0.7346 | 272 |
| **OSTEOSARCOMA** | 0.7222 | **0.9630** | 0.8254 | 54 |
| **EWING** | 0.4667 | **0.6364** | 0.5385 | 11 |
| **CHONDROSARCOMA** | 0.6429 | **0.7500** | 0.6923 | 12 |
| **Balanced Accuracy** | — | — | **77.62%** | — |
| **Macro-F1** | — | — | **0.6658** | — |
| **Weighted-F1** | — | — | **0.7681** | — |
| **ECE** | — | — | **0.1398** (0.0660 scaled) | — |
| **Brier Score** | — | — | **0.3586** | — |

### 5x5 Confusion Matrix
```
                  PREDICTED
ACTUAL        Norm  Ben   Ost   Ewing Chond | Total | Recall
Normal        266    66     2     0     2   |  336  | 79.17%
Benign         46   201    17     5     3   |  272  | 73.90%
Osteosarcoma    0     0    52     1     1   |   54  | 96.30%
Ewing           0     2     0     7     2   |   11  | 63.64%
Chondrosarcoma  0     1     1     1     9   |   12  | 75.00%
--------------------------------------------------------
Total Pred    312   270    72    14    17   |  685  | BAcc: 77.62%
```

---

## 3. 5-Seed CNN Ensemble

- **Checkpoints:** `cnn_seed42.pth`, `cnn_seed1337.pth`, `cnn_seed2026.pth`, `cnn_seed2027.pth`, `cnn_seed2028.pth`
- **Method:** Uniform Softmax Probability Averaging: $P(y=c|x) = \frac{1}{5} \sum_{k=1}^5 P_{\text{seed}_k}(y=c|x)$

### Per-Class Performance
| Class | Precision | Recall | F1-Score | Support |
| :--- | :---: | :---: | :---: | :---: |
| **NORMAL** | 0.8447 | 0.8244 | 0.8343 | 336 |
| **BENIGN** | 0.7509 | 0.7390 | 0.7449 | 272 |
| **OSTEOSARCOMA** | 0.7424 | 0.9074 | 0.8167 | 54 |
| **EWING** | 0.5000 | **0.6364** | 0.5600 | 11 |
| **CHONDROSARCOMA** | 0.6429 | **0.7500** | 0.6923 | 12 |
| **Balanced Accuracy** | — | — | **77.73%** | — |
| **Macro-F1** | — | — | **0.6988** | — |
| **Weighted-F1** | — | — | **0.7808** | — |
| **ECE** | — | — | **0.1366** | — |
| **Brier Score** | — | — | **0.3530** | — |

### 5x5 Confusion Matrix
```
                  PREDICTED
ACTUAL        Norm  Ben   Ost   Ewing Chond | Total | Recall
Normal        277    56     2     1     0   |  336  | 82.44%
Benign         50   201    14     5     2   |  272  | 73.90%
Osteosarcoma    0     1    49     3     1   |   54  | 90.74%
Ewing           1     2     0     7     1   |   11  | 63.64%
Chondrosarcoma  0     1     1     1     9   |   12  | 75.00%
--------------------------------------------------------
Total Pred    328   261    66    17    13   |  685  | BAcc: 77.73%
```

---

## 4. 3-Way Multimodal Branch Ensemble

- **Checkpoints:** `single_best.pth` (50%), `radiomics_best.pth` (20%), `fusion_best.pth` (30%)
- **Method:** Soft Probability Weighted Combination on Fold 0

### Per-Class Performance
| Class | Precision | Recall | F1-Score | Support |
| :--- | :---: | :---: | :---: | :---: |
| **NORMAL** | 0.8413 | **0.8661** | 0.8534 | 336 |
| **BENIGN** | 0.7812 | 0.7353 | 0.7576 | 272 |
| **OSTEOSARCOMA** | 0.7692 | 0.9259 | 0.8403 | 54 |
| **EWING** | 0.4444 | **0.3636** *(Severe Drop)* | 0.4000 | 11 |
| **CHONDROSARCOMA** | 0.6667 | **0.5000** *(Severe Drop)* | 0.5714 | 12 |
| **Balanced Accuracy** | — | — | **69.96%** | — |
| **Macro-F1** | — | — | **0.6359** | — |
| **Weighted-F1** | — | — | **0.7923** | — |
| **ECE** | — | — | **0.2535** | — |
| **Brier Score** | — | — | **0.3944** | — |

### 5x5 Confusion Matrix
```
                  PREDICTED
ACTUAL        Norm  Ben   Ost   Ewing Chond | Total | Recall
Normal        291    43     1     0     1   |  336  | 86.61%
Benign         54   200    13     4     1   |  272  | 73.53%
Osteosarcoma    0     2    50     1     1   |   54  | 92.59%
Ewing           0     4     0     4     3   |   11  | 36.36%
Chondrosarcoma  1     3     1     1     6   |   12  | 50.00%
--------------------------------------------------------
Total Pred    346   252    65    10    12   |  685  | BAcc: 69.96%
```

---

## 5. Critical Synthesis & Model Selection Rationale

1. **Accuracy Paradox in Medical Imaging**: The 3-way branch ensemble achieves the highest raw accuracy (79.56%) and weighted-F1 (0.7923). However, because Normal and Benign lesions constitute 88.76% of the validation split, this high raw score is driven entirely by pushing predictions into majority classes. Balanced Accuracy collapses from 77.62% to 69.96%, Ewing recall collapses from 63.64% to 36.36%, Chondrosarcoma recall collapses from 75.00% to 50.00%, and critical malignant-to-benign misses triple from 3 to 9.
2. **Clinical Decision Winner**: **`EXP31_H5_TwoStage_FineTune`** is selected as the primary clinical candidate because it minimizes false-negative oncology risk (Malignant Sensitivity: **96.10%**, only 3 misses total), preserves rare-class sensitivity (Ewing: 63.64%, Chondro: 75.00%), and yields the highest single-model Balanced Accuracy (77.62%).
3. **Ensemble Deployment Alternative**: The **5-Seed CNN Ensemble** achieves the best overall calibration (Brier: **0.3530**, ECE: **0.1366**) and highest Macro-F1 (**0.6988**) while maintaining identical rare-class recall (Ewing: 63.64%, Chondro: 75.00%).
