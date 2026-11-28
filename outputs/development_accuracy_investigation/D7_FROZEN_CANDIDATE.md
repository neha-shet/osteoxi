# D7 Frozen Candidate Specification

**Candidate ID:** `D7_HEAD_FINE_TUNING_FROZEN`  
**Base Architecture:** `BoneTumorEfficientNetB0` with `Dropout(0.2) -> Linear(1280, 5)`  
**Checkpoint File:** `outputs/development_accuracy_investigation/checkpoints/d7_head_frozen_seed42.pth`  
**Checkpoint SHA-256:** `ab7e4e7e06ff6d10286be2eff987e9588f6df2581941e895a9f7d9da5e78ea69`  
**Selection Epoch:** Epoch 5 / 50  
**Freezing Timestamp:** September 2026  
**Deployment Status:** STRICTLY NON-DEPLOYED — FROZEN DEVELOPMENT CANDIDATE ONLY

---

## 1. Governance Attestation

> [!IMPORTANT]
> **PRE-CONFIRMATION FREEZE AUDIT:**  
> 1. This candidate was trained and evaluated **STRICTLY ON DEVELOPMENT DATA** (`train_split.csv` and `val_split.csv`).  
> 2. The locked test set (`test_split_LOCKED.csv`, `features_test_locked.npz`) was **NEVER READ, ACCESSED, OR EVALUATED** during development, hyperparameter selection, or checkpoint generation.  
> 3. Production model assets (`backend/weights/bone_tumor_efficientnet.pth` and `backend/hybrid_classifier.py`) remain **100% BITWISE INVARIANT**.  
> 4. Candidate status is designated as:  
>    **"FROZEN DEVELOPMENT CANDIDATE — LOCKED-TEST CONFIRMATION REQUIRED"**

---

## 2. Frozen Checkpoint Architecture & Hyperparameters

- **Input Dimension:** 1280 (pre-pooled EfficientNet-B0 high-level convolutional features).
- **Output Classes:** 5 (0: Osteosarcoma, 1: Ewing's Sarcoma, 2: Chondrosarcoma, 3: Benign Bone Lesion, 4: Normal Bone).
- **Regularization:** `nn.Dropout(p=0.2)`.
- **Weight Initialization:** Gaussian distribution ($\mu=0.0, \sigma=0.02$).
- **Bias Initialization:** Zero constant (bias = 0.0).
- **Loss Function:** `nn.CrossEntropyLoss` with class weights:
  - Osteosarcoma: `2.5796`
  - Ewing's Sarcoma: `25.9082`
  - Chondrosarcoma: `42.5635`
  - Benign Bone Lesion: `0.4913`
  - Normal Bone: `0.3975`
- **Optimizer:** `AdamW(lr=1e-3, weight_decay=1e-4)`.
- **LR Schedule:** `CosineAnnealingLR(T_max=50, eta_min=1e-6)`.
- **Batch Size:** 64.
- **Selection Metric:** $	ext{Composite} = 0.6 	imes 	ext{Balanced Accuracy} + 0.4 	imes 	ext{Macro-F1} = 0.8683$.

---

## 3. Authoritative Validation Metrics (Seed 42)

```
Accuracy:                     82.47% (320 / 388)
Balanced Accuracy:            91.88%
Macro-F1 Score:               79.25%
Overall Tumor Sensitivity:    88.14% (171 / 194)
Tumor -> Normal Errors:       23 (All Benign -> Normal; 0 Sarcoma -> Normal)
Normal Specificity:           85.05% (165 / 194)
Normal -> Tumor Errors:       29 (22 Normal -> Benign; 5 Normal -> OS; 1 Normal -> EW; 1 Normal -> CS)
Osteosarcoma Recall:          100.00% (37 / 37) | Precision: 64.91% | F1: 78.72%
Ewing's Sarcoma Recall:       100.00% (3 / 3)   | Precision: 75.00% | F1: 85.71%
Chondrosarcoma Recall:        100.00% (2 / 2)   | Precision: 50.00% | F1: 66.67%
Benign Bone Lesion Recall:    74.34% (113 / 152) | Precision: 83.70% | F1: 78.75%
Normal Bone Recall:           85.05% (165 / 194) | Precision: 87.77% | F1: 86.39%
Expected Calibration Error:   7.19%
Brier Score:                  0.2885
```

---

## 4. Confusion Matrix ($N=388$)

```
Actual \ Predicted       Osteosarcoma   Ewing's   Chondro   Benign   Normal   Total   Recall
Osteosarcoma                  37           0         0        0        0       37    100.00%
Ewing's Sarcoma                0           3         0        0        0        3    100.00%
Chondrosarcoma                 0           0         2        0        0        2    100.00%
Benign Bone Lesion            15           0         1      113       23      152     74.34%
Normal Bone                    5           1         1       22      165      194     85.05%
Total Predicted               57           4         4      135      188      388
Precision                   64.91%      75.00%    50.00%   83.70%   87.77%
```
