# OSTEOXAI — PHASE 31: 5-SEED CNN SOFT-VOTING ENSEMBLE SPECIFICATION
**Date:** September 19, 2026  
**Status:** **READY FOR EXECUTION (PREREQUISITE H5 AUDIT PASSED)**  
**Target Candidate:** 5-Seed Multi-Run Averaged CNN Classifier  

---

## 1. PURPOSE & HYPOTHESIS

The single-model candidate `EXP31_H5_TwoStage_FineTune` demonstrated strong discriminative capacity on the 5-class task (Balanced Accuracy: 77.62%, Malignant Sensitivity: 96.10%, Ewing Recall: 63.64%, Chondrosarcoma Recall: 75.00%). However, variance due to stochastic gradient descent on minority classes remains a factor.

**Hypothesis:** Multi-seed soft-voting ensembling will smooth out optimization jitter and variance in rare-class decision boundaries, reducing false positives while maintaining or improving Malignant Sensitivity and Balanced Accuracy, without requiring new hyperparameter tuning or external features.

---

## 2. STRICT EXPERIMENT CONTROL & BOUNDARIES

To isolate the multi-seed effect cleanly:
- **Architecture Parity:** Exact duplicate of the validated H5 configuration (`EfficientNet-B0` + Linear Head + Dropout 0.25).
- **No Radiomics:** Exclude radiomics features from this experiment arm.
- **No TTA:** Test-Time Augmentation is excluded to isolate checkpoint ensembling.
- **No Hyperparameter Drift:** Learning rates ($10^{-3} \rightarrow 10^{-5}$), epochs (Stage 1: 5, Stage 2: 15), loss function (`SubtypeWeightedCrossEntropy` with damped inverse weighting and label smoothing 0.05), and weight decay ($5 \times 10^{-4}$) remain strictly identical across all 5 seeds.
- **Rare-Class MixUp Exclusion:** Ewing (Class 3) and Chondrosarcoma (Class 4) remain strictly excluded from synthetic convex combinations.
- **Zero Locked-Test Reads:** Neither training nor validation nor threshold selection may touch `outputs/splits/test_split_LOCKED.csv` ($N=390$) or `outputs/cache/features_test_locked.npz`.

---

## 3. CONTROLLED SEEDS

Five independent pseudo-random seeds:
1. `Seed 42` (Anchor seed)
2. `Seed 1337`
3. `Seed 2026`
4. `Seed 2027`
5. `Seed 2028`

All seeds execute on the identical patient-level 5-fold cross-validation partition (`cv_groups.csv`).

---

## 4. ENSEMBLE AGGREGATION MATHEMATICS

The ensemble combines models via **Softmax Probability Averaging** (Soft Voting):

$$P_{\text{ensemble}}(c \mid \mathbf{x}) = \frac{1}{5} \sum_{s=1}^{5} \text{Softmax}\left(\mathbf{z}^{(s)}(\mathbf{x})\right)_c$$

$$\hat{y}_{\text{ensemble}} = \arg\max_{c \in \{0, 1, 2, 3, 4\}} P_{\text{ensemble}}(c \mid \mathbf{x})$$

**Hard Majority Voting is strictly prohibited** because softmax averaging preserves class confidence margins, critical for thresholding rare sarcomas.

---

## 5. EVALUATION PROTOCOL & COMPARISON BENCHMARK

The ensemble will be evaluated on the Fold 0 development cohort ($N=685$) and benchmarked directly against the winning single-model candidate:

| Metric | Single Model Candidate (`EXP31_H5`) | 5-Seed Ensemble Expected Target | Evaluation Standard |
| :--- | :---: | :---: | :--- |
| **Balanced Accuracy** | 77.62% | $\ge 77.62\%$ | Non-inferiority / Superiority |
| **Macro-F1 Score** | 0.6658 | $\ge 0.6800$ | Variance reduction across classes |
| **Malignant Sensitivity** | 96.10% (74/77) | $\ge 93.00\%$ | High-priority oncology safety |
| **Malignant $\rightarrow$ Benign Misses** | 3 | $\le 5$ | Strict risk containment |
| **Malignant $\rightarrow$ Normal Misses** | 0 | 0 | Zero dangerous normal under-calls |
| **Ewing Recall** | 63.64% (7/11) | $\ge 63.64\%$ | Preserve rare sarcoma detection |
| **Chondrosarcoma Recall** | 75.00% (9/12) | $\ge 75.00\%$ | Preserve rare sarcoma detection |

---

## 6. DELIVERABLES & SCRIPTS

- **Execution Script:** `outputs/phase31/scripts/evaluate_seed_ensemble.py`
- **Output Predictions:** `outputs/phase31/predictions/five_seed_ensemble_fold0_val_predictions.csv`
- **Metric Verification Report:** Integrated into `outputs/phase31/reports/MODEL_COMPARISON.md`
- **Checkpoints Verified:**
  - `outputs/phase31/checkpoints/cnn_seed_42.pth`
  - `outputs/phase31/checkpoints/cnn_seed_1337.pth`
  - `outputs/phase31/checkpoints/cnn_seed_2026.pth`
  - `outputs/phase31/checkpoints/cnn_seed_2027.pth`
  - `outputs/phase31/checkpoints/cnn_seed_2028.pth`
