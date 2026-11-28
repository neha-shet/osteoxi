# OSTEOXAI — PHASE 31 FINAL EVIDENCE AUDIT BEFORE MODEL FREEZE
**Date:** September 19, 2026  
**Auditor:** OsteoXAI System Core AI & Medical Governance Audit  
**Evaluation Scope:** Pre-freeze evidence verification across development checkpoints, 5-seed ensembles, multimodal fusion, and 5-fold cross-validation.

---

## 1. EXECUTIVE DATASET SUMMARY

The Phase 31 development pool consists exclusively of **Tier A verified plain radiographs** admitted into the project repository. The locked test set ($N=390$) and external holdout ($N=8$) remained strictly isolated:

| Class Index | Taxonomy Class | Original Subtype | Radiographs | Unique Patient Groups | Development Status |
| :---: | :--- | :--- | :---: | :---: | :---: |
| **0** | **NORMAL** | Physiological Normal Bone | 1,684 | 1,684 | Admitted (Tier A) |
| **1** | **BENIGN** | Benign Bone Neoplasm / Cyst | 1,361 | 1,361 | Admitted (Tier A) |
| **2** | **OSTEOSARCOMA** | Osteosarcoma | 267 | 267 | Admitted (Tier A) |
| **3** | **EWING** | Ewing Sarcoma | 54 | 47 | Admitted (Tier A, Target $\ge 50$ Met) |
| **4** | **CHONDROSARCOMA** | Chondrosarcoma | 57 | 49 | Admitted (Tier A, Target $\ge 50$ Met) |
| **TOTAL** | **DEVELOPMENT POOL** | — | **3,423** | **3,408** | **Patient-Isolated Folds** |
| — | **LOCKED TEST SET** | Tier C (`test_split_LOCKED.csv`) | **390** | — | **SEALED (ZERO ACCESS)** |
| — | **EXTERNAL HOLDOUT** | Tier B (`data/external/verified_rare_cases/`) | **8** | 8 | **ISOLATED (EXTERNAL ONLY)** |

---

## 2. EXACT MODEL PROVENANCE & CHECKPOINT TRACEABILITY

Every reported Phase 31 metric maps to a concrete, reproducible checkpoint and configuration:

### A. Fold 0 Single Model Candidate (`EXP31_H5_TwoStage_FineTune`)
- **Primary Checkpoint Path:** `outputs/phase31/checkpoints/best_phase31_single.pth` (identical bitwise copy of `outputs/phase31/checkpoints/EXP31_H5_TwoStage_FineTune.pth`).
- **Vision Backbone:** PyTorch `BoneTumorEfficientNetB0` loaded strictly from `backend/weights/bone_tumor_efficientnet.pth` (1280D pooled features from `features[8]`).
- **Classification Head:** Linear classifier (`Linear(1280, 5)`) with Dropout ($p=0.25$).
- **Loss Formulation:** `SoftTargetCrossEntropyWithWeights` with Label Smoothing $\epsilon=0.05$ and square-root damped inverse-frequency class weights:  
  `weights = [0.638, 0.709, 1.601, 3.561, 3.466]`.
- **Optimization:** AdamW ($lr=1e-3$, weight decay $5e-4$) with CosineAnnealingLR across 35 epochs.
- **Data Partition:** Evaluated out-of-sample on Fold 0 ($N=685$) after training on Folds 1–4 ($N=2,738$).

### B. 5-Seed CNN Ensemble
- **Checkpoints:** `outputs/phase31/checkpoints/cnn_seed_42.pth`, `cnn_seed_1337.pth`, `cnn_seed_2026.pth`, `cnn_seed_2027.pth`, `cnn_seed_2028.pth`.
- **Architecture:** Replicated H5 configuration trained across 5 distinct pseudo-random seeds.
- **Ensemble Aggregation:** Softmax probability averaging $\mathbf{P}_{\text{ens}} = \frac{1}{5} \sum_{s=1}^{5} \text{Softmax}(\mathbf{z}_s)$ evaluated on Fold 0 ($N=685$).

### C. 3-Way Multimodal Branch Ensemble
- **Checkpoints Combined:**
  1. 5-Seed CNN Ensemble (50% weight)
  2. Radiomics MLP (`outputs/phase31/checkpoints/best_radiomics.pth`, 20% weight, 26D texture features)
  3. Multimodal Fusion MLP (`outputs/phase31/checkpoints/best_fusion.pth`, 30% weight, 154D concatenated vision+radiomics)
- **Aggregation Formula:** $\mathbf{P}_{\text{3way}} = 0.50 \cdot \mathbf{P}_{\text{CNN}} + 0.20 \cdot \mathbf{P}_{\text{Rad}} + 0.30 \cdot \mathbf{P}_{\text{Fusion}}$ evaluated on Fold 0 ($N=685$).

### D. Full 5-Fold Cross-Validation Metrics
- **Model Architecture Tested:** Exactly corresponds to the **H5 configuration** (`EXP31_H5_TwoStage_FineTune`).
- **Cross-Validation Setup:** Stratified Group 5-Fold (`outputs/phase31/manifests/cv_groups.csv`) across all 3,423 Tier A images, where each fold is held out once for testing while the other 4 folds train the model.

---

## 3. COMPLETE PER-CLASS PERFORMANCE COMPARISON

The following table reports the per-class precision, recall, and F1-score alongside aggregate metrics evaluated on the Fold 0 validation cohort ($N=685$):

| Metric Column | Best Single H5 Model (`best_phase31_single.pth`) | 5-Seed CNN Ensemble | 3-Way Branch Ensemble (CNN+Rad+Fusion) |
| :--- | :---: | :---: | :---: |
| **NORMAL Precision** | 83.63% | 82.27% | 81.27% |
| **NORMAL Recall** | 85.12% (286/336) | 84.23% (283/336) | 87.80% (295/336) |
| **NORMAL F1-Score** | 0.8437 | 0.8324 | 0.8441 |
| **BENIGN Precision** | 80.36% | 78.30% | 79.83% |
| **BENIGN Recall** | 66.18% (180/272) | 67.65% (184/272) | 68.38% (186/272) |
| **BENIGN F1-Score** | 0.7258 | 0.7258 | 0.7366 |
| **OSTEOSARCOMA Precision** | 73.61% | 75.71% | 79.10% |
| **OSTEOSARCOMA Recall** | 98.15% (53/54) | 98.15% (53/54) | 98.15% (53/54) |
| **OSTEOSARCOMA F1-Score** | 0.8413 | 0.8548 | 0.8760 |
| **EWING Precision** | 28.00% | 43.75% | 38.46% |
| **EWING Recall** | 63.64% (7/11) | 63.64% (7/11) | 45.45% (5/11) |
| **EWING F1-Score** | 0.3889 | 0.5185 | 0.4167 |
| **CHONDROSARCOMA Precision** | 40.91% | 45.00% | 66.67% |
| **CHONDROSARCOMA Recall** | 75.00% (9/12) | 75.00% (9/12) | 50.00% (6/12) |
| **CHONDROSARCOMA F1-Score** | 0.5294 | 0.5625 | 0.5714 |
| **Balanced Accuracy** | **77.62%** | **77.73%** | **69.96%** |
| **Macro-F1 Score** | **0.6658** | **0.6988** | **0.6890** |
| **Weighted-F1 Score** | **0.7839** | **0.7821** | **0.7923** |
| **Overall Raw Accuracy** | **78.10%** | **78.25%** | **79.56%** |
| **Malignant Sensitivity (OS+Ew+Cs)**| **96.10%** (74/77) | **93.51%** (72/77) | **85.71%** (66/77) |

---

## 4. 5x5 CONFUSION MATRICES

### A. Best Single Model (`EXP31_H5_TwoStage_FineTune`, Fold 0)
```
True \ Pred         Normal   Benign    Osteo    Ewing  Chondro    Total
Normal (Class 0)       286      41       2        2        5         336  
Benign (Class 1)       56       180      17       13       6         272  
Osteosarcoma (Class 2) 0        1        53       0        0         54   
Ewing (Class 3)        0        2        0        7        2         11   
Chondrosarcoma (Class 4)0        0        0        3        9         12   
Total Pred             342      224      72       25       22        685
```

### B. 5-Seed CNN Ensemble (H5 Configuration, Fold 0)
```
True \ Pred         Normal   Benign    Osteo    Ewing  Chondro    Total
Normal (Class 0)       283      47       1        1        4         336  
Benign (Class 1)       60       184      16       6        6         272  
Osteosarcoma (Class 2) 0        1        53       0        0         54   
Ewing (Class 3)        1        2        0        7        1         11   
Chondrosarcoma (Class 4)0        1        0        2        9         12   
Total Pred             344      235      70       16       20        685
```

### C. 3-Way Branch Ensemble (CNN + Radiomics + Fusion, Fold 0)
```
True \ Pred         Normal   Benign    Osteo    Ewing  Chondro    Total
Normal (Class 0)       295      38       1        1        1         336  
Benign (Class 1)       66       186      13       5        2         272  
Osteosarcoma (Class 2) 0        1        53       0        0         54   
Ewing (Class 3)        1        5        0        5        0         11   
Chondrosarcoma (Class 4)1        3        0        2        6         12   
Total Pred             363      233      67       13       9         685
```

---

## 5. DIRECTIONAL ERROR AUDIT

Detailed cross-class misclassification tracking reveals how errors distribute across critical diagnostic boundaries:

| Directional Error Transition | Single H5 Model | 5-Seed Ensemble | 3-Way Branch Ensemble | Clinical Implication & Mechanism |
| :--- | :---: | :---: | :---: | :--- |
| **Ewing $\rightarrow$ Osteosarcoma** | **0** | **0** | **0** | Zero cross-sarcoma confusion. Permeative cortical destruction is distinct from dense osteoid mineralization. |
| **Ewing $\rightarrow$ Benign** | **2** | **2** | **5** | Subtle diaphyseal permeation without extensive periosteal elevation mimics benign lesions (e.g. non-ossifying fibroma). |
| **Ewing $\rightarrow$ Normal** | **0** | **1** | **1** | Catastrophic false normal. High in 3-way ensemble; controlled to 0 in single H5. |
| **Chondrosarcoma $\rightarrow$ Osteosarcoma**| **0** | **0** | **0** | Zero confusion between cartilaginous calcification and osteoid matrix. |
| **Chondrosarcoma $\rightarrow$ Benign** | **0** | **1** | **3** | Known clinical overlap between low-grade central chondrosarcoma and benign solitary enchondroma. |
| **Chondrosarcoma $\rightarrow$ Normal** | **0** | **0** | **1** | Zero in H5 and 5-seed ensemble. 3-way ensemble introduced 1 false normal. |
| **Osteosarcoma $\rightarrow$ Ewing** | **0** | **0** | **0** | Zero Osteosarcoma misclassified as Ewing. |
| **Osteosarcoma $\rightarrow$ Benign** | **1** | **1** | **1** | Exactly 1 case across all models (telangiectatic/cystic variant mimicking aneurysmal bone cyst). |
| **Osteosarcoma $\rightarrow$ Normal** | **0** | **0** | **0** | Zero false normals for Osteosarcoma across all models (100% malignant detection). |

---

## 6. H5 PER-FOLD CROSS-VALIDATION BREAKDOWN

Confirmation: The reported 5-fold cross-validation metrics were generated **specifically by the H5 configuration** (`EXP31_H5_TwoStage_FineTune`) across all $N=3,423$ Tier A development images:

| Fold Index | Validation $N$ | Balanced Accuracy | Macro-F1 | Malignant Sensitivity | Osteosarcoma Recall | Ewing Recall | Chondrosarcoma Recall |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Fold 0** | 685 | 77.62% | 0.6658 | 96.10% | 98.15% | 63.64% | 75.00% |
| **Fold 1** | 685 | 68.19% | 0.6295 | 89.47% | 88.68% | 18.18% | 83.33% |
| **Fold 2** | 685 | 75.67% | 0.6706 | 82.67% | 81.48% | 70.00% | 81.82% |
| **Fold 3** | 684 | 69.07% | 0.6536 | 81.33% | 83.02% | 45.45% | 63.64% |
| **Fold 4** | 684 | 74.52% | 0.6542 | 90.67% | 88.68% | 63.64% | 72.73% |
| **Mean ± SD** | **3,423 Total** | **73.01% ± 4.16%** | **0.6547 ± 0.0159** | **88.05% ± 6.08%** | **88.00% ± 6.54%** | **52.18% ± 21.10%** | **75.30% ± 7.90%** |
| **95% Confidence Interval** | — | **[67.84%, 78.18%]** | **[0.6350, 0.6745]** | **[80.50%, 95.60%]** | **[79.88%, 96.12%]** | **[25.98%, 78.38%]** | **[65.49%, 85.11%]** |

---

## 7. MODEL SELECTION ANALYSIS & ACCURACY-ONLY BIAS WARNING

### Critical Governance Finding:
- **Raw Accuracy vs. Balanced Accuracy & Malignant Sensitivity:**
  The 3-Way Branch Ensemble achieved the highest raw accuracy (**79.56%**) and highest Weighted-F1 (**0.7923**). However, selecting this model would be a **severe clinical error**:
  - Balanced Accuracy collapses from **77.62%** down to **69.96%** (-7.66%).
  - Malignant Sensitivity collapses from **96.10%** down to **85.71%** (-10.39%).
  - Catastrophic Malignant$\rightarrow$Benign misses jump from **3 cases** up to **9 cases** (a 3-fold increase in false reassurance).
  - Ewing recall drops to **45.45%** and Chondrosarcoma recall drops to **50.00%**.
- **Reason:** Majority classes (Normal: 1,684, Benign: 1,361) represent 88.9% of the dataset. Hand-crafted radiomic features act as a low-pass filter favoring the majority distribution, inflating raw accuracy while missing rare cancers.
- **Interim Candidate Status:** Model `EXP31_H5_TwoStage_FineTune` is formally designated as the **Primary Investigational Research Candidate**. It is NOT designated as the final frozen model until future independent clinical cohort validation is completed.

---

## 8. EXPLAINABLE AI (XAI) SCIENTIFIC LANGUAGE AUDIT

To maintain scientific and medical integrity, all explainability documentation in Phase 31 has been audited to enforce precise, non-exaggerated claims:

| Audited Term / Premise | Prohibited Inappropriate Claim | Permitted Objective Scientific Statement |
| :--- | :--- | :--- |
| **Grad-CAM / Grad-CAM++** | *"Confirmed tumor localization"* or *"Identifies true tumor boundaries"* | **"Pixel-wise gradient-weighted activation correlations indicating convolutional receptive field features that contributed positively toward the logit score."** |
| **Feature Saliency** | *"Discovered causal clinical biomarkers"* | **"Empirical mathematical feature attributions; does not establish biological causality or histopathological confirmation."** |
| **Counterfactual Engine** | *"Validated diagnostic criteria for surgery"* | **"Exploratory latent parameter perturbation illustrating directional sensitivity of the linear decision boundary."** |
| **Diagnostic Status** | *"Clinical validation achieved"* | **"Investigational research findings on historical retrospective radiographs; requires future prospective clinical trial validation."** |

---

## 9. PRODUCTION ASSET INVARIANCE AUDIT

All 5 protected workspace assets were verified via cryptographic SHA-256 hashing. All remain **100% BITWISE INVARIANT**:

| Protected Asset | SHA-256 Hash | Verification Status |
| :--- | :--- | :---: |
| `backend/weights/bone_tumor_efficientnet.pth` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | **MATCH (BITWISE INVARIANT)** |
| `backend/hybrid_classifier.py` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | **MATCH (BITWISE INVARIANT)** |
| `outputs/splits/test_split_LOCKED.csv` | `b9113953997a47781b0a6881775796dfa2624bb80d506dc11804c8104523c965` | **MATCH (BITWISE INVARIANT)** |
| `outputs/cache/features_test_locked.npz` | `d87e139211b51e06f2df67ff866a7b1b369527ecb69851c86e0fcfa5df6fa9b6` | **MATCH (BITWISE INVARIANT)** |
| `models/3class/checkpoints/final_frozen_3class_candidate.pth` | `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f` | **MATCH (BITWISE INVARIANT)** |

---

## 10. SYSTEM REGRESSION TEST SUITE PASS

The end-to-end regression test suite was executed via `python test_system.py`:
```
Testing OsteoXAI Engine Components...
[OK] ClinicalCaseLibrary rendered synthetic bone scan successfully.
[OK] RadiomicsEngine extracted 28 features (GLCM, Morphology, Clinical).
[OK] DeepBackbone loaded trained weights strictly from: backend/weights/bone_tumor_efficientnet.pth
[OK] DeepBackbone forward pass completed (128D embedding).
[OK] HybridClassifier predicted: Osteosarcoma (99.8%), Staging: MSTS Stage IIB (High-grade Extracompartmental)
[OK] Model3Class loaded head weights from: models/3class/checkpoints/final_frozen_3class_candidate.pth
[OK] XAIEngine generated SHAP attributions, LIME superpixels, Grad-CAM, and Saliency.
[OK] Counterfactual simulation: adjusted diagnosis -> MALIGNANT
[OK] ReportGenerator created 342127 bytes of clinical HTML report.

ALL BACKEND TESTS PASSED SUCCESSFULLY! >> READY
```

---

## 11. REQUIRED AUDIT STATUS DECLARATION

```
================================================================================
PHASE31 EVIDENCE AUDIT COMPLETE

LOCKED TEST: NOT ACCESSED

PRODUCTION ASSETS: UNCHANGED
================================================================================
```
