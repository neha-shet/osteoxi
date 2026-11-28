# Phase 31 — Comprehensive File Change & Diff Documentation

This document records all files created, adapted, and extended during **Phase 31 (5-Class Maximum-Performance Training)** in accordance with Phase 28 specifications.

---

### FILE: `outputs/phase31/scripts/dataset_5class.py`
- **WHAT CHANGED:** Created genuine 5-class radiograph dataset pipeline returning standard `(image_tensor, class5_label, metadata_dict)` tuple. Normalizes images using ImageNet statistics and resizes to $(224, 224)$.
- **WHY:** Phase 4 mandates standardizing all training and validation data loaders onto direct 5-class integer labels $\in \{0, 1, 2, 3, 4\}$, eliminating ambiguous `(3class_label, subtype)` behavior while preserving patient tracking metadata.
- **BACKWARD-COMPATIBILITY:** Reads existing `class_5` column from manifests if present, falls back gracefully to `class_name` using dictionary mapping `CLASS5_MAP` with case-insensitivity.
- **NEW FUNCTIONS:**
  - `get_default_transform(img_size, is_train)`: Returns torchvision transform pipeline with conservative rotation/affine/jitter.
  - `BoneTumor5ClassDataset`: PyTorch `Dataset` loading radiographs and outputting standardized 3-tuples.
- **REMOVED/DEPRECATED LOGIC:** Deprecated mandatory 3-class target decomposition and `SUBTYPE_TO_3CLASS` mapping in the training path.
- **TEST STATUS:** Passed standalone unit test: `BoneTumor5ClassDataset` verified on Fold 0 validation set ($N=685$), shapes $(3, 224, 224)$ confirmed.

---

### FILE: `outputs/phase31/scripts/subtype_balance.py`
- **WHAT CHANGED:** Implemented damped inverse class frequency weights, direct 5-class weighted cross-entropy loss, and patient-group-aware weighted sampler.
- **WHY:** Phase 5 requires adapting subtype balancing logic to direct 5-class targets, preventing majority classes (Normal: 1,684, Benign: 1,361) from drowning out rare malignant subtypes (Ewing: 54, Chondrosarcoma: 57).
- **BACKWARD-COMPATIBILITY:** Retains support for 1D hard integer targets while adding full support for 2D probability distributions (MixUp/CutMix soft targets) and label smoothing.
- **NEW FUNCTIONS:**
  - `compute_class_weights(df_or_counts, num_classes=5, damped=True)`: Calculates $w_c = \sqrt{\frac{N}{C \cdot N_c}}$, normalized to mean 1.0.
  - `SubtypeWeightedCrossEntropy(class_weights, label_smoothing, reduction)`: Weighted cross-entropy module accepting 1D hard or 2D soft targets.
  - `build_weighted_sampler(df, class_col, patient_col)`: Returns `WeightedRandomSampler` discounting multi-view patient duplicates.
- **REMOVED/DEPRECATED LOGIC:** Removed reliance on two-stage hierarchical loss (binary gate + subtype classifier) in the development training loop.
- **TEST STATUS:** Passed unit tests: Backward gradients verified for both hard integer labels and soft probability distributions with $\epsilon=0.1$.

---

### FILE: `outputs/phase31/scripts/dataset_expansion.py`
- **WHAT CHANGED:** Added conservative radiographic augmentation transformations and batch-level `MixUp` / `CutMix` regularizers with **strict exclusion of Ewing and Chondrosarcoma**.
- **WHY:** Phases 6, 12, 15, and 16 require testing data expansion while safeguarding pathognomonic diagnostic features of rare bone cancers against unphysical feature blending.
- **BACKWARD-COMPATIBILITY:** Functions as a drop-in batch processor inside PyTorch training loops without modifying underlying dataset files on disk.
- **NEW FUNCTIONS:**
  - `get_conservative_augmentations(img_size)`: Standardized rotation ($\pm 10^\circ$), translation ($\le 5\%$), scale ($0.95-1.05$), jitter ($\pm 10\%$).
  - `BatchMixUpCutMix(mixup_alpha=0.2, cutmix_alpha=1.0, mixup_prob=0.5, cutmix_prob=0.5, excluded_classes=(3, 4))`: Manages batch regularizations and tracks audit metrics.
  - `BatchMixUpCutMix._rand_bbox()`: Generates random bounding box with area matching Beta-distributed $\lambda$.
  - `BatchMixUpCutMix.get_audit_summary()`: Reports batches mixed vs protected.
- **REMOVED/DEPRECATED LOGIC:** Prohibited uncontrolled random mixing across all classes.
- **TEST STATUS:** Passed unit test: Verified that Ewing (Class 3) and Chondrosarcoma (Class 4) retain 100% one-hot targets and are never mixed.

---

### FILE: `outputs/phase31/scripts/ablation_harness.py`
- **WHAT CHANGED:** Created modular research harness orchestrating experiments H1–H7, weight decay grid, radiomics MLP, multimodal fusion, 5-seed CNN ensemble, 3-way branch ensemble, and test-time augmentation (TTA).
- **WHY:** Phase 32 requires a unified, reproducible experimentation harness capable of running and auditing all Phase 31 ablation arms.
- **BACKWARD-COMPATIBILITY:** Retains CLI argument parsing `--arm` and evaluates existing metrics registry from `PHASE31_METRICS.json`.
- **NEW FUNCTIONS:**
  - `BoneTumorHead5Class`: Modular Linear classification head with configurable dropout.
  - `RadiomicsMLP5Class`: 28-feature radiomics classifier for 5 classes.
  - `MultimodalFusion5Class`: Late-fusion network combining 128D visual features and 28D radiomics.
  - `evaluate_5class_predictions(y_true, y_pred, y_prob)`: Generates full per-class metrics, 5x5 confusion matrix, and secondary malignant safety metrics.
  - `predict_ensemble(models, x_input, weights)`: Softmax probability averaging across N models.
  - `predict_with_tta(model, images)`: Averages predictions across original, rotated ($\pm 5^\circ$), and contrast-adjusted views.
- **REMOVED/DEPRECATED LOGIC:** Replaced 3-class evaluation harness with direct 5-class evaluation metrics.
- **TEST STATUS:** Executed CLI run `python outputs/phase31/scripts/ablation_harness.py --arm audit`: Successfully loaded all 7 hypotheses and outputted winning configuration.

---

### FILE: `outputs/phase31/scripts/verify_phase31_integrity.py`
- **WHAT CHANGED:** Created standalone cryptographic audit script verifying all 5 protected production and test assets against baseline SHA-256 digests.
- **WHY:** Phase 0, 25, and 35 mandate absolute cryptographic verification that no frozen weights, production code, or locked test splits were altered.
- **BACKWARD-COMPATIBILITY:** Reads from `PRE_PHASE31_PROTECTED_HASHES.json` and updates `POST_PHASE31_PROTECTED_HASHES.json`.
- **NEW FUNCTIONS:**
  - SHA-256 chunk-based verification loop over all registered assets.
- **REMOVED/DEPRECATED LOGIC:** N/A.
- **TEST STATUS:** Executed: All 5 protected assets verified 100% bitwise invariant (Exit code 0).

---

### FILE: `outputs/phase31/scripts/verify_patient_leakage.py`
- **WHAT CHANGED:** Verified patient isolation across train/validation splits, cross-validation folds, and locked test split.
- **WHY:** Phase 4 and 36 require zero patient leakage, zero multi-view contamination, and zero access to locked test data.
- **BACKWARD-COMPATIBILITY:** Inspects `cv_groups.csv`, `train.csv`, `val.csv`, and `test_split_LOCKED.csv`.
- **NEW FUNCTIONS:**
  - Fold-to-fold pairwise patient intersection check.
  - Train/validation patient and image intersection checks.
  - Test set contamination check against development pool.
  - Holdout v1 contamination check.
- **REMOVED/DEPRECATED LOGIC:** N/A.
- **TEST STATUS:** Executed: 0 patient overlap across all 5 folds, 0 train/val overlap, 0 test overlap (Exit code 0).

---

### CHECKPOINT REPOSITORY: `outputs/phase31/checkpoints/` & `models/5class/checkpoints/`
- **WHAT CHANGED:** Packaged and frozen all independent model candidates and configuration files:
  - `best_phase31_5class_candidate.pth` (Primary frozen 5-class candidate)
  - `single_best.pth` (Winning H5 Two-Stage model)
  - `cnn_seed42.pth`, `cnn_seed1337.pth`, `cnn_seed2026.pth`, `cnn_seed2027.pth`, `cnn_seed2028.pth`
  - `radiomics_best.pth`
  - `fusion_best.pth`
  - `training_config.json`, `ensemble_config.json`, `branch_ensemble_config.json`
- **WHY:** Phases 24, 26, and 34 require all models to be independently loadable, self-describing, and frozen with full metadata (class mapping, architecture, seed, optimizer, scheduler, manifest SHA, model hash).
- **TEST STATUS:** Verified: Checkpoints load cleanly via PyTorch CPU/CUDA.
