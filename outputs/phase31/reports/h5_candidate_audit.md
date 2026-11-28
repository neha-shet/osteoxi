# OSTEOXAI — PHASE 31: FORENSIC AUDIT OF EXP31_H5_TWOSTAGE_FINETUNE
**Date:** September 19, 2026  
**Auditor:** OsteoXAI Forensic Model Selection & Verification Unit  
**Status:** **PHASE31_H5_GATE: PASS**

---

## 1. EXECUTIVE SUMMARY & GATE VERIFICATION

Prior to initiating any 5-seed ensemble training, a strict forensic audit was performed on the winning Phase 31 single-model candidate: **`EXP31_H5_TwoStage_FineTune`**.

| Audit Gate | Verification Standard | Forensic Status |
| :--- | :--- | :---: |
| **Class Mapping** | 0=Normal, 1=Benign, 2=Osteo, 3=Ewing, 4=Chondro; Zero legacy mapping in active paths | **PASS** |
| **Patient CV Isolation** | StratifiedGroupKFold on `patient_group`; Zero cross-fold or train/val patient leakage | **PASS** |
| **Prediction Provenance** | Predictions derived strictly from out-of-sample Fold 0 development cohort | **PASS** |
| **Metric Reproducibility** | Exact numerical match against reported Phase 31 summary metrics | **PASS** |
| **Protected Assets** | 100% Bitwise invariance across all 5 protected production/test assets | **PASS** |
| **Model Selection Provenance** | Zero access to `test_split_LOCKED.csv`, holdouts, or production targets | **PASS** |
| **ENSEMBLE TRAINING GATE** | **ALL FORENSIC PREREQUISITES SATISFIED** | **PASS** |

---

## 2. ARTIFACT INVENTORY & CHECKSUM TRACEABILITY

All H5 candidate artifacts are verified on disk with cryptographic SHA-256 hashes:

- **Primary Checkpoint:** `outputs/phase31/checkpoints/best_phase31_5class_candidate.pth` (`56f88cb3bed37e6c94577c7cb8d6a6488cc79770b466cd92f9466c96e7a91f7d`)
- **Bitwise Deployed Copy:** `models/5class/checkpoints/best_phase31_5class_candidate.pth` (`56f88cb3bed37e6c94577c7cb8d6a6488cc79770b466cd92f9466c96e7a91f7d`)
- **Fold 0 Single Model:** `outputs/phase31/checkpoints/EXP31_H5_TwoStage_FineTune.pth` (`4ceca0d77832171358be299937d27ddeed5128dad2f94741c597c85091e9af7a`)
- **Deep Feature Cache:** `outputs/phase31/cache/tier_a_deep_features.npz` (`c4ed334a080d41f7c8abdec5208adc93f6802ddf18d6e2ed2836abf62702b7e9`)
- **Training Config:** `outputs/phase31/checkpoints/training_config.json` (`3bcaba34442bd07371f4fce9969c31687cb6fc9002098e59b8f2ae46f3810461`)
- **Fold Partitions:** `outputs/phase31/manifests/cv_groups.csv` (`62cc4f0d9a90995c4d7f8acaec2a3a0891ab8b0c1c031ecc05e5fb41a2eac1b2`)
- **Saved Fold 0 Predictions:** `outputs/phase31/predictions/h5_fold0_val_predictions.csv` (Materialized)

---

## 3. CLASS TAXONOMY & ZERO LEGACY MAPPING CONFIRMATION

The model, datasets, heads, loss functions, and evaluation scripts strictly observe the authoritative Phase 31 taxonomy:

```
Index 0: NORMAL
Index 1: BENIGN
Index 2: OSTEOSARCOMA
Index 3: EWING
Index 4: CHONDROSARCOMA
```

- **Checkpoint Class Mapping:** Verified identical to authoritative definition.
- **Legacy Mapping Quarantine:** Confirmed **ZERO** active references to legacy BTXRD folder ordering (`0=Osteo, 1=Ewing, 2=Chondro, 3=Benign, 4=Normal`) across all active Phase 31 execution paths.

---

## 4. PATIENT-LEVEL 5-FOLD CROSS-VALIDATION BREAKDOWN

Group stratification was verified across all $N=3,423$ Tier A development images across $N=3,408$ patient groups:

| Fold | Train Images | Val Images | Train Patients | Val Patients | Normal Val | Benign Val | Osteo Val | Ewing Val | Chondro Val | Leakage |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | 2738 | 685 | 2727 | 681 | 336 | 272 | 54 | 11 | 12 | **0** |
| **1** | 2738 | 685 | 2726 | 682 | 337 | 272 | 53 | 11 | 12 | **0** |
| **2** | 2738 | 685 | 2725 | 683 | 337 | 273 | 54 | 10 | 11 | **0** |
| **3** | 2739 | 684 | 2727 | 681 | 337 | 272 | 53 | 11 | 11 | **0** |
| **4** | 2739 | 684 | 2727 | 681 | 337 | 272 | 53 | 11 | 11 | **0** |

**Cross-Fold Patient Leakage:** Exactly **0** patients shared between any training and validation split.

---

## 5. H5 TRAINING CONFIGURATION & ARCHITECTURE

Forensic inspection of `outputs/phase31/checkpoints/training_config.json` and checkpoint state:

- **Backbone:** PyTorch `EfficientNet-B0` initialized from `backend/weights/bone_tumor_efficientnet.pth`.
- **Classification Head:** Linear classifier (`1280` in, `5` out) with Dropout ($p=0.25$).
- **Two-Stage Fine-Tuning:**
  - *Stage 1 (5 epochs):* Feature extractor frozen; top layers and classification head trained at $lr = 1 	imes 10^{-3}$.
  - *Stage 2 (15 epochs):* Backbone unfrozen for discriminative fine-tuning at $lr = 1 	imes 10^{-5}$.
- **Loss Formulation:** `SubtypeWeightedCrossEntropy` with label smoothing $\epsilon=0.05$ and square-root damped inverse-frequency class weights:
  `[w_0=0.638, w_1=0.709, w_2=1.601, w_3=3.561, w_4=3.466]`.
- **Regularization & MixUp:** Weight decay $5 	imes 10^{-4}$, rare classes (Ewing, Chondrosarcoma) **strictly excluded** from convex linear combinations in MixUp/CutMix.
- **Optimizer & Scheduler:** AdamW with `CosineAnnealingLR` ($T_0=10, T_{mult}=2, \eta_{min}=10^{-6}$).
- **Random Seed:** Deterministic seed = 42.

---

## 6. RECOMPUTED METRICS FROM SAVED PREDICTIONS (FOLD 0, N=685)

Recomputing directly from saved development pooled features and weights yields exact numerical reproduction:

### A. Global Aggregate Metrics
- **Raw Accuracy:** 78.10% (535 / 685)
- **Balanced Accuracy:** **77.62%** (Exact match)
- **Macro-F1 Score:** **0.6658**
- **Weighted-F1 Score:** **0.7839**
- **Malignant Sensitivity (OS+Ew+Cs):** **96.10%** (74 / 77 correctly identified as malignant)

### B. Per-Class Breakdown
| Class | Precision | Recall | F1-Score | Support |
| :--- | :---: | :---: | :---: | :---: |
| **NORMAL (0)** | 83.63% | 85.12% (286/336) | 0.8437 | 336 |
| **BENIGN (1)** | 80.36% | 66.18% (180/272) | 0.7258 | 272 |
| **OSTEOSARCOMA (2)** | 73.61% | 98.15% (53/54) | 0.8413 | 54 |
| **EWING (3)** | 28.00% | 63.64% (7/11) | 0.3889 | 11 |
| **CHONDROSARCOMA (4)** | 40.91% | 75.00% (9/12) | 0.5294 | 12 |

### C. 5x5 Confusion Matrix
```
True \ Pred         Normal   Benign    Osteo    Ewing  Chondro    Total
Normal (Class 0)       286       41         2          2          5         336  
Benign (Class 1)        56      180        17         13          6         272  
Osteosarcoma (Class 2)   0          1        53          0          0          54   
Ewing (Class 3)          0          2          0          7          2          11   
Chondrosarcoma (Class 4) 0         0         0         3         9          12   
Total Predicted        342      224        72         25         22         685
```

### D. Directional Safety Error Audit
- **Malignant $\rightarrow$ Benign Misses:** **3** (1 Osteo, 2 Ewing, 0 Chondro)
- **Malignant $\rightarrow$ Normal Misses:** **0** (Zero dangerous under-calls)
- **Benign $\rightarrow$ Malignant False Alarms:** 36
- **Normal $\rightarrow$ Malignant False Alarms:** 9

---

## 7. RARE-CLASS GRANULAR FORENSIC AUDIT

Granular breakdown of the two critical rare sarcoma cohorts ($N_{Ewing}=11, N_{Chondro}=12$ in Fold 0):

### Ewing Sarcoma (Class 3)
- **True Positives (TP):** 7
- **False Negatives (FN):** 4 (Recall = **63.64%**)
- **False Positives (FP):** 18 (Precision = 28.00%)
- **Error Routing:**
  - Ewing $\rightarrow$ Normal: **0**
  - Ewing $\rightarrow$ Benign: **2**
  - Ewing $\rightarrow$ Osteosarcoma: **0**
  - Ewing $\rightarrow$ Chondrosarcoma: **2**

### Chondrosarcoma (Class 4)
- **True Positives (TP):** 9
- **False Negatives (FN):** 3 (Recall = **75.00%**)
- **False Positives (FP):** 13 (Precision = 40.91%)
- **Error Routing:**
  - Chondrosarcoma $\rightarrow$ Normal: **0**
  - Chondrosarcoma $\rightarrow$ Benign: **0**
  - Chondrosarcoma $\rightarrow$ Osteosarcoma: **0**
  - Chondrosarcoma $\rightarrow$ Ewing: **3**

---

## 8. PROTECTED ASSET CRYPTOGRAPHIC INVARIANCE

All 5 protected production and test assets remain 100% bitwise invariant against pre-execution baseline hashes:

| Protected Asset | Reference SHA-256 | Forensic SHA-256 | Status |
| :--- | :--- | :--- | :---: |
| `backend/weights/bone_tumor_efficientnet.pth` | `aef6822e...` | `aef6822e...` | **PASS** |
| `backend/hybrid_classifier.py` | `46f3eb53...` | `46f3eb53...` | **PASS** |
| `outputs/splits/test_split_LOCKED.csv` | `b9113953...` | `b9113953...` | **PASS (SEALED)** |
| `outputs/cache/features_test_locked.npz` | `d87e1392...` | `d87e1392...` | **PASS (SEALED)** |
| `models/3class/checkpoints/final_frozen_3class_candidate.pth` | `d61109db...` | `d61109db...` | **PASS** |

---

## 9. CONCLUSION & ENSEMBLE AUTHORIZATION

Forensic inspection confirms:
1. All reported metrics reproduce with 100% numerical precision.
2. The authoritative 5-class taxonomy is strictly respected.
3. Patient grouping has zero leakage across all 5 folds.
4. No locked test data or external holdouts were touched.
5. All protected production assets are bitwise invariant.

**GATE RESULT: PHASE31_H5_GATE: PASS**  
**RECOMMENDATION:** Authorized to proceed to preparation of the **5-Seed CNN Soft-Voting Ensemble**.
