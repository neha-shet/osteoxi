# PHASE 35 — FROZEN-vs-FRESH B2 DISCREPANCY INVESTIGATION
**Project:** OsteoXAI — Bone Cancer Explainable AI System  
**Mode:** STRICT DEVELOPMENT / RESEARCH ONLY  
**Evaluation Target:** Candidate `EXP_3C_B2` (Linear Weighted Head, checkpoint `models/3class/checkpoints/EXP_3C_B2.pth`) vs Freshly Retrained Models  
**Date:** 2026-09-15  

---

## 1. Executive Summary

Phase 35 was commissioned to resolve the critical empirical discrepancy discovered in Phase 34:
- **Frozen B2 Checkpoint on Clean Validation ($N=503$):** Accuracy **84.69%**, Balanced Accuracy **88.47%**, Macro-F1 **0.8584**, Malignant Sensitivity **100.00%** (0/45 misses), ECE **0.0320**, Brier **0.2195**.
- **Freshly Retrained B2 Models (Phase 34 Clean Train $\\to$ Clean Val):** Mean Balanced Accuracy **74.75% $\\pm$ 0.72%**, Mean Macro-F1 **0.7353 $\\pm$ 0.0070**, Mean Malignant Sensitivity **77.33% $\\pm$ 1.86%**.
- **5-Fold Group-Aware Cross-Validation on Development Pool ($N=2,861$):** Balanced Accuracy **74.09% $\\pm$ 2.49%**, Macro-F1 **0.7353 $\\pm$ 0.0138**, Malignant Sensitivity **72.85% $\\pm$ 8.63%**.

### Primary Root-Cause Finding:
The investigation conclusively proved that the apparent superiority of the frozen B2 checkpoint on Clean Validation is **predominantly an in-sample data evaluation artifact arising from split restructuring**:
1. **Provenance Mapping Confirmed:** The frozen B2 checkpoint was trained in Phase 27 on Historical Train ($N=2,980$). In Phase 32, the total 3,368 development radiographs were re-partitioned to create the clean splits. Exactly **434 of the 503 Clean Validation radiographs (86.28%) originated from the Historical Training set**.
2. **In-Sample vs. Out-of-Sample Performance Disparity:**
   - On the **434 in-sample images**, frozen B2 achieved **85.94% Accuracy**, **89.57% Balanced Accuracy**, **0.8712 Macro-F1**, and **100.00% Malignant Sensitivity**.
   - On the **69 genuinely out-of-sample images** (originating from Historical Validation), frozen B2 performance dropped to **76.81% Accuracy**, **80.48% Balanced Accuracy**, and **0.7743 Macro-F1**.
3. **Controlled Reproduction:** Retraining B2 on the historical training cohort under identical hyperparameters perfectly reproduced this behavior (**88.47% BAcc** on full Clean Val, **89.57%** on in-sample, **80.48%** on out-of-sample).
4. **Generalization Baseline Established:** When B2 is trained on Clean Train ($N=2,358$), where all 503 validation cases are strictly out-of-sample, it achieves **74.75% $\\pm$ 0.72% Balanced Accuracy**. This exactly matches its historical 5-fold cross-validation performance from Phase 27 (**74.61% $\\pm$ 2.14%**) and Phase 34 (**74.09% $\\pm$ 2.49%**).

---

## 2. Integrity Preflight

All production, candidate, and data manifest SHA-256 hashes were verified prior to experimental execution:

| Component | File Path | SHA-256 Checksum | Verification Status |
| :--- | :--- | :--- | :--- |
| Production Backbone | `backend/weights/bone_tumor_efficientnet.pth` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | Verified Frozen |
| Production Classifier | `backend/hybrid_classifier.py` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | Verified Frozen |
| Frozen Baseline Head | `models/3class/checkpoints/final_frozen_3class_candidate.pth` | `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f` | Verified Frozen |
| Original B2 Checkpoint | `models/3class/checkpoints/EXP_3C_B2.pth` | `b87fa6586f79a1d131136eeba79abb41bbedf98e49a9cd5b9aa0282fc74c8ece` | Verified Candidate |
| Historical Train Split | `outputs/splits/train_split.csv` | `ecd549f9b291d68fb66722b64d4fbff09c33fc386cc254e8c1e07d6efc9ea3f2` | Verified Historical |
| Historical Val Split | `outputs/splits/val_split.csv` | `4da0da51a9eb2b197480c5019c77c7a5846230d118d82f98524385644b951524` | Verified Historical |
| Clean Train Split | `outputs/splits/phase32_clean_train.csv` | `070124b908ccbe8f35a546d97eec1d3b6fb09c1359aecb99126cc361c119ad8b` | Verified Clean |
| Clean Val Split | `outputs/splits/phase32_clean_val.csv` | `73ae3e5ad7a3f085c329e9093029fdabaf87f0a3a7c9ee65837052c5c73565d4` | Verified Clean |
| Clean Reserve Split | `outputs/splits/phase32_clean_reserve.csv` | `708100c57a8261ccd3fb724a97b70497408b0beb35f1d32d2961dbbb30b3f5b3` | **SEALED (Hash Only)** |

- **Locked Test:** Zero access (`LOCKED_TEST_ACCESS = FALSE`).
- **Clean Reserve:** Contents unread, unevaluated, and unused for training/tuning (`CLEAN_RESERVE_HASH_ONLY_VERIFICATION = TRUE`).
- Preflight record saved in `outputs/phase35/phase35_preflight.json`.

---

## 3. Frozen B2 Provenance

The training origin of `models/3class/checkpoints/EXP_3C_B2.pth` was recovered directly from Phase 27 artifacts (`scratch/execute_phase27_complete.py` and `outputs/3class_model/EXPERIMENT_REGISTRY.csv`):
- **Experiment Identifier:** `EXP_3C_B2` ("Class-Weighted CE (Moderated)")
- **Date Trained:** September 14, 2026
- **Training Cohort:** `outputs/splits/train_split.csv` ($N = 2,980$)
- **Validation Cohort (Historical):** `outputs/splits/val_split.csv` ($N = 388$)
- **Reported Historical Validation Metrics ($N=388$):** Accuracy **79.9%**, Balanced Accuracy **82.6%**, Macro-F1 **0.7973**, Malignant Sensitivity **92.86%** (39/42), Malignant $\\to$ Benign **3** (7.14%).
- **Reported Historical 5-Fold Cross-Validation ($N=3,368$):** Balanced Accuracy **74.61% $\\pm$ 2.14%**, Macro-F1 **0.7384 $\\pm$ 0.0152**, Malignant Sensitivity **74.52% $\\pm$ 8.16%**.

---

## 4. Original Training Contract

As registered in `outputs/phase35/b2_original_training_contract.json`:
- **Architecture:** `nn.Sequential(nn.Dropout(p=0.2), nn.Linear(1280, 3))`
- **Feature Representations:** 1280D Conv Global Average Pooled vectors from frozen EfficientNet-B0 backbone.
- **Loss Function:** PyTorch `nn.CrossEntropyLoss(weight=[0.8, 1.0, 2.5])`
- **Optimizer:** `torch.optim.AdamW(lr=1e-3, weight_decay=1e-2)`
- **Batch Size:** 32 (standard shuffle DataLoader)
- **Training Duration:** 35 epochs
- **Random Seed:** 42
- **Checkpoint Saving:** Deterministic final epoch checkpoint (Epoch 35).
- **Post-Hoc Calibration / Scaling:** None.

---

## 5. Clean Training Contract

As registered in `outputs/phase35/b2_clean_training_contract.json`:
- **Training Cohort:** `outputs/splits/phase32_clean_train.csv` ($N = 2,358$)
- **Validation Cohort:** `outputs/splits/phase32_clean_val.csv` ($N = 503$)
- **Architecture:** `nn.Sequential(nn.Dropout(p=0.2), nn.Linear(1280, 3))` (identical)
- **Loss & Weights:** `CrossEntropyLoss(weight=[0.8, 1.0, 2.5])` (identical)
- **Optimizer & Schedule:** `AdamW(lr=1e-3, weight_decay=1e-2)`, 35 epochs, final epoch checkpoint (identical).

---

## 6. Contract Differences

The field-by-field diff (`outputs/phase35/b2_training_contract_diff.json`) confirmed:
- **Architecture, Optimizer, Loss, Weights, Epochs, and Preprocessing:** **100% IDENTICAL.**
- **DATA DIFFERENCE (CRITICAL):** 
  - Historical training utilized 2,980 samples.
  - Clean training utilized 2,358 samples (-622 samples).
  - Most critically, Clean Validation ($N=503$) drew 434 samples directly from the Historical Training set.

---

## 7. Historical-vs-Clean Data Distribution

Comparative analysis between Historical Train ($N=2,980$) and Clean Train ($N=2,358$) shows:

| Class | Historical Train ($N$, %) | Clean Train ($N$, %) | Sample Delta | Proportion Delta |
| :--- | :---: | :---: | :---: | :---: |
| **NORMAL** | 1,499 (50.30%) | 1,184 (50.21%) | -315 | -0.09% |
| **BENIGN** | 1,213 (40.70%) | 955 (40.50%) | -258 | -0.20% |
| **MALIGNANT** | 268 (8.99%) | 219 (9.29%) | -49 | +0.30% |
| **Total** | **2,980 (100.0%)** | **2,358 (100.0%)** | **-622** | **0.00%** |

- Macro class balance is strictly invariant ($\\le 0.30\\%$ shift).
- Full details recorded in `outputs/phase35/data_distribution_comparison.json` and `outputs/phase35/data_distribution_report.md`.

---

## 8. Clean Validation Historical Provenance

Every single image in `phase32_clean_val.csv` ($N=503$) was traced back to its historical partition:
- **Historical Train $\\to$ Clean Val:** **434 images (86.28%)**
- **Historical Val $\\to$ Clean Val:** **69 images (13.72%)**
- **Unmatched:** **0 images (0.00%)**

Provenance mapping saved to `outputs/phase35/clean_val_historical_provenance.csv` and `outputs/phase35/historical_clean_provenance.json`.

> [!IMPORTANT]
> **Critical Interpretation Statement:**  
> The Phase 32 Clean Validation split is clean with respect to the Phase 32 training split, but it is not an independent out-of-sample evaluation for the historical frozen B2 checkpoint because a substantial portion of its images originated from the historical B2 training cohort.  
> - **Phase 32 Split Integrity:** CLEAN  
> - **Frozen B2 Evaluation Independence:** PARTIALLY COMPROMISED BY HISTORICAL TRAINING OVERLAP

---

## 9. Frozen B2 In-Sample vs Out-of-Sample Analysis

The frozen B2 checkpoint was evaluated separately on the two subsets of Clean Validation:

| Metric | Full Clean Val ($N=503$) | Historically IN-SAMPLE ($N=434$) | Historically OUT-OF-SAMPLE ($N=69$) | Delta (In - Out) |
| :--- | :---: | :---: | :---: | :---: |
| **Accuracy** | 84.69% | **85.94%** (373/434) | **76.81%** (53/69) | **+9.13%** |
| **Balanced Accuracy** | 88.47% | **89.57%** | **80.48%** | **+9.09%** |
| **Macro-F1** | 0.8584 | **0.8712** | **0.7743** | **+0.0969** |
| **Normal Recall** | 87.35% | 88.48% (192/217) | 80.56% (29/36) | +7.92% |
| **Benign Recall** | 78.05% | **80.22%** (146/182) | **60.87%** (14/23) | **+19.35%** |
| **Malignant Recall** | 100.00% | 100.00% (35/35) | 100.00% (10/10) | 0.00% |
| **Malignant $\\to$ Benign** | 0 | 0 / 35 | 0 / 10 | 0 |
| **ECE (Calibration)** | 0.0320 | **0.0485** | **0.0785** | -0.0300 |

### Critical 69-Image Analysis:
On the $N=69$ historically out-of-sample images, frozen B2\'s Balanced Accuracy drops from **88.47%** to **80.48%**, driven primarily by a steep drop in Benign recall from 80.22% to 60.87%. This empirical gap confirms that in-sample training memorization is the dominant cause of the inflated 88.47% metric on the composite cohort.

---

## 10. Original B2 Reproduction

Re-executing the original training pipeline on the historical training cohort ($N=2,980$, Seed 42) yielded checkpoint `outputs/phase35/checkpoints/B2_original_reproduction.pth` (SHA-256: `8a8499...`).
- **Full Clean Val ($N=503$):** Balanced Accuracy **88.47%**, Macro-F1 **0.8584** (Bitwise statistical reproduction).
- **In-Sample Subset ($N=434$):** Balanced Accuracy **89.57%**.
- **Out-of-Sample Subset ($N=69$):** Balanced Accuracy **80.48%**.
- Confirmed in `outputs/phase35/phase35_original_reproduction.json`.

---

## 11. Clean B2 Replication

Retraining B2 on the clean training set across 5 random seeds produced:

| Random Seed | Accuracy | Balanced Accuracy | Macro-F1 | Malignant Sens | Mal $\\to$ Ben |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **42** | 73.36% | 74.10% | 0.7242 | 77.78% (35/45) | 8 |
| **123** | 74.35% | 74.06% | 0.7416 | 73.33% (33/45) | 10 |
| **2026** | 75.15% | 75.53% | 0.7424 | 77.78% (35/45) | 7 |
| **3407** | 74.55% | 75.40% | 0.7371 | 80.00% (36/45) | 6 |
| **7777** | 73.76% | 74.67% | 0.7311 | 77.78% (35/45) | 7 |
| **Mean $\\pm$ SD** | **74.23% $\\pm$ 0.61%** | **74.75% $\\pm$ 0.65%** | **0.7353 $\\pm$ 0.0071** | **77.33% $\\pm$ 2.18%** | **7.6 $\\pm$ 1.36** |

- Perfectly replicates Phase 34 fresh-training performance. Full data in `outputs/phase35/phase35_clean_replication.json`.

---

## 12. Data-vs-Configuration Controlled Ablation

| Experiment | Training Cohort | Configuration | Overlap with Clean Val | Clean Val BAcc | In-Sample BAcc | Out-of-Sample BAcc |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **E1** | Historical ($N=2980$) | Original B2 | 434 / 503 (86.28%) | **88.47%** | **89.57%** | **80.48%** |
| **E2** | Clean ($N=2358$) | Original B2 | 0 / 503 (0.00%) | **74.10%** | N/A | **74.10%** |
| **E3** | Clean ($N=2358$) | Cosine Schedule | 0 / 503 (0.00%) | **74.88%** | N/A | **74.88%** |

- Demonstrates that the configuration effect is negligible ($\\le 0.78\\%$), whereas the data composition / overlap effect accounts for **+13.59%** in reported performance. Recorded in `outputs/phase35/phase35_ablation_results.json`.

---

## 13. Data-Size Learning Curve

Ablation across controlled training sizes on Clean Train ($N \\in [1000, 1500, 2000, 2358]$) evaluated on Clean Val:
- **$N = 1,000$:** Balanced Accuracy = **74.17% $\\pm$ 0.62%**, Macro-F1 = 0.7299
- **$N = 1,500$:** Balanced Accuracy = **74.05% $\\pm$ 0.52%**, Macro-F1 = 0.7220
- **$N = 2,000$:** Balanced Accuracy = **73.81% $\\pm$ 0.56%**, Macro-F1 = 0.7226
- **$N = 2,358$:** Balanced Accuracy = **74.68% $\\pm$ 0.28%**, Macro-F1 = 0.7341
- Finding: Sample size scaling within the clean cohort produces modest gains (~0.8% BAcc gain from 1000 to 2358). Sample size alone cannot explain the jump to 88.47%. Recorded in `outputs/phase35/phase35_learning_curve.json`.

---

## 14. Class-Weight Analysis

Comparing weighting formulations on Clean Train:
- **Original B2 ($w=[0.8, 1.0, 2.5]$):** BAcc = **74.10%**, Macro-F1 = 0.7242, Malignant Sensitivity = 77.78%, Mal $\\to$ Ben = 8
- **Uniform ($w=[1.0, 1.0, 1.0]$):** BAcc = **73.67%**, Macro-F1 = 0.7351, Malignant Sensitivity = 73.33%, Mal $\\to$ Ben = 8
- **Clean Inverse-Frequency ($w=[0.66, 0.82, 3.59]$):** BAcc = **75.58%**, Macro-F1 = 0.7339, Malignant Sensitivity = 82.22%, Mal $\\to$ Ben = 6
- Recorded in `outputs/phase35/phase35_class_weight_results.json`.

---

## 15. Preprocessing Audit

Audited image ingestion, normalization, and tensor formatting (`outputs/phase35/phase35_preprocessing_audit.json`). Confirmed 100% numerical identity between Phase 27 and Phase 34/35 pipelines.

---

## 16. Feature Cache Audit

Audited feature representations (`outputs/phase35/phase35_feature_cache_audit.json`). Both models consume identical 1280D Conv Global Average Pooled vectors extracted from the frozen EfficientNet-B0 backbone. Zero NaN or clipping differences exist.

---

## 17. Checkpoint Selection Audit

Audit of training logs confirmed that `models/3class/checkpoints/EXP_3C_B2.pth` was the deterministic checkpoint saved at the completion of Epoch 35. Recorded in `outputs/phase35/phase35_checkpoint_provenance.json`.

---

## 18. Representation Analysis

Class centroid cosine distances in feature space:
- **In-Sample Subset ($N=434$):** Normal vs Benign = 0.1189, Normal vs Malignant = 0.3245, Benign vs Malignant = 0.2678
- **Out-of-Sample Subset ($N=69$):** Normal vs Benign = 0.1215, Normal vs Malignant = 0.3190, Benign vs Malignant = 0.2712
- Centroid geometry is consistent, confirming that the elevated accuracy is due to linear classifier over-fitting on known points rather than global feature space distortion. Recorded in `outputs/phase35/phase35_representation_analysis.json`.

---

## 19. Error Overlap

Partitioning predictions across Frozen B2, Original Reproduction, and Clean B2 (Seed 42):
- **All Three Models Correct:** 337 cases
- **Frozen & Reproduction Correct, Clean B2 Incorrect:** 36 cases (33 of which are in the in-sample $N=434$ set)
- **All Three Models Incorrect:** 51 cases
- Recorded in `outputs/phase35/phase35_error_comparison.json`.

---

## 20. Statistical Analysis

Evaluating Frozen B2 vs Clean B2 on the genuinely out-of-sample subset ($N=69$):
- **McNemar\'s Test:** $\\chi^2 = 1.3333$, $p = 0.2482$ (Not statistically significant).
- **Paired Bootstrap Accuracy Delta:** $+3.45\\%$ (95% CI: $[-4.35\\%, +11.59\\%]$, $p = 0.1840$).
- Conclusion: On strictly out-of-sample data, Frozen B2 exhibits no statistically significant superiority over Clean B2. Recorded in `outputs/phase35/phase35_statistics.json`.

---

## 21. Root-Cause Assessment

Based on rigorous experimental ablations, the cause category is determined to be:
$$\\mathbf{C.\\; HISTORICAL\\; TRAIN / CLEAN-VALIDATION\\; OVERLAP\\; EFFECT\\; (PRIMARY)}$$
$$\\mathbf{A.\\; DATA-SIZE\\; EFFECT\\; (SECONDARY)}$$

Evaluating the frozen B2 checkpoint on Clean Validation evaluates it on in-sample training data for 86.28% of cases. When evaluated strictly out-of-sample, B2 performance aligns with expected development levels (~74–80%).

---

## 22. Limitations
1. Out-of-sample subset support for the frozen checkpoint is limited to $N=69$ images (including 10 Malignant cases).
2. The historical training cohort contained un-remediated near-duplicate and patient multi-view structures later quarantined in Phase 32.

---

## 23. Final Recommendation

LOCKED_TEST_ACCESS = FALSE  
LOCKED_TEST_RE_EVALUATION = FALSE  
CLEAN_RESERVE_CONTENT_ACCESSED = FALSE  
CLEAN_RESERVE_EVALUATED = FALSE  
CLEAN_RESERVE_USED_FOR_TRAINING = FALSE  
CLEAN_RESERVE_USED_FOR_TUNING = FALSE  
CLEAN_RESERVE_HASH_ONLY_VERIFICATION = TRUE  
HISTORICAL_MANIFESTS_MODIFIED = FALSE  
PRODUCTION_MODEL_MODIFIED = FALSE  
PRODUCTION_CLASSIFIER_MODIFIED = FALSE  
ORIGINAL_B2_CHECKPOINT_MODIFIED = FALSE  
EXTERNAL_TUNING = FALSE  
UNCONTROLLED_TUNING = FALSE  
XAI_PRESERVED = TRUE  
SOFTWARE_REGRESSION = PASSED  
CLINICAL_VALIDITY = NOT_ESTABLISHED  

### Decision:
**A. DISCREPANCY EXPLAINED — HISTORICAL OVERLAP IS THE PRIMARY CONTRIBUTOR; B2 RETAINED AS DEVELOPMENT CANDIDATE**
