# Phase 31 — Comprehensive Codebase Audit Report
## 3-Class Assumption Mapping and 5-Class Architecture Transition

**Project:** OsteoXAI — Explainable Artificial Intelligence for Bone Tumor Radiographs  
**Audit Scope:** Codebase inspection of model heads, datasets, balancing logic, loss modules, XAI engine, and evaluation pipelines.  
**Objective:** Identify every location where 3-class (`NORMAL`, `BENIGN`, `MALIGNANT`) assumptions exist and document required adaptations for direct 5-class operation:
- `0 = NORMAL`
- `1 = BENIGN`
- `2 = OSTEOSARCOMA`
- `3 = EWING`
- `4 = CHONDROSARCOMA`

---

## 1. Executive Summary

| Subsystem / Layer | Historical Behavior (Phase 30) | Phase 31 Target Behavior | Action Required |
| :--- | :--- | :--- | :--- |
| **Model Classification Head** | `nn.Linear(1280, 3)` (Normal, Benign, Malignant) | `BoneTumorHead5Class`: `nn.Linear(1280, 5)` | Adapt head to output 5 direct logits. Preserve backbone. |
| **Target Label Mapping** | Collapsed: OS, Ewing, Chondro $\rightarrow$ Malignant (2) | Direct: OS $\rightarrow$ 2, Ewing $\rightarrow$ 3, Chondro $\rightarrow$ 4 | Use `CLASS5_LABELS` as primary ground truth. |
| **Subtype Balancing** | Rebalanced 3 classes; internal subtype tracking | Direct 5-class `WeightedRandomSampler` | Adapt `subtype_balance.py` to 5-class inverse frequencies. |
| **Loss Function** | 3-Class CrossEntropy with subtype weighting | 5-Class `SubtypeWeightedCrossEntropy` | Support hard & soft 5-class targets + label smoothing. |
| **Data Augmentation** | (image, 3class, subtype) | (image, class5_label, metadata) | Adapt `dataset_expansion.py` + batch MixUp/CutMix (rare excluded). |
| **Multimodal Fusion** | 3-class fusion head (128D visual + 28D radiomics) | 5-class fusion head (`MultimodalFusion5Class`) | Train 5-class MLP on 28 radiomics features. |
| **Explainability (XAI)** | Target class index in {0, 1, 2} | Target class index in {0, 1, 2, 3, 4} | Target specific sarcoma subtype in Grad-CAM / Grad-CAM++. |
| **Production Assets** | `hybrid_classifier.py` & frozen weights | Bitwise Invariant (Protected) | Retain 100% frozen; verify SHA-256 digests. |

---

## 2. File-by-File Detailed Audit Table

### A. Core Backend Modules

#### 1. `backend/model_3class.py`
- **Location:** Line 2, Lines 21–23, Lines 39–45
- **Current Behavior:**
  ```python
  # Target Classes: 0: NORMAL, 1: BENIGN, 2: MALIGNANT
  def __init__(self, in_features: int = 1280, num_classes: int = 3, ...):
      self.fc = nn.Linear(in_features, num_classes)
  ```
- **Required Modification:** 
  Retain for backward compatibility with frozen `models/3class/checkpoints/final_frozen_3class_candidate.pth`. Implement Phase 31 `BoneTumorHead5Class` in `outputs/phase31/scripts/ablation_harness.py` and `backend/deep_backbone.py` with `num_classes = 5`.

#### 2. `backend/hybrid_3class.py`
- **Location:** Line 20 (`CLASSES = ["NORMAL", "BENIGN", "MALIGNANT"]`), Line 25 (`num_classes = 3`)
- **Current Behavior:** Combines 3-class deep predictions with radiomics for tri-class probability routing.
- **Required Modification:** Extend with `Hybrid5ClassClassifier` or evaluate 5-class fusion in `outputs/phase31/scripts/ablation_harness.py` (`MultimodalFusion5Class`), producing 5-element probability vectors.

#### 3. `backend/xai_engine.py`
- **Location:** Line 7, Line 46 (`CLASSES_3C = ["NORMAL", "BENIGN", "MALIGNANT"]`), Line 74
- **Current Behavior:** Hooks gradients for classes 0, 1, or 2 to generate Grad-CAM, SHAP, and LIME overlays.
- **Required Modification:** Ensure XAI pipeline targets 5-class indices (specifically Index 2 for Osteosarcoma, 3 for Ewing, 4 for Chondrosarcoma) so clinical users inspect subtype-specific gradient activations. Terminology must strictly state "MODEL ATTENTION" rather than "confirmed tumor boundary".

#### 4. `backend/hybrid_classifier.py` (PROTECTED PRODUCTION ASSET)
- **Location:** Lines 12–18 (`CLASSES = ["Osteosarcoma", "Ewing's Sarcoma", "Chondrosarcoma", "Benign Bone Lesion", "Normal Bone"]`)
- **Current Behavior:** Production inference engine with calibrated normal/tumor gate and multi-class subtype evaluation.
- **Required Modification:** **STRICTLY ZERO MODIFICATION.** SHA-256 hash must remain `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c`.

---

### B. Training, Balancing & Augmentation Pipeline

#### 5. `outputs/phase31/scripts/subtype_balance.py`
- **Location:** Functions `compute_class_weights()`, `SubtypeWeightedCrossEntropy`, `build_weighted_sampler()`
- **Current Behavior:** Previously mapped individual subtypes into 3 coarse classes before computing weights.
- **Required Modification:** Eliminate `SUBTYPE_TO_3CLASS` mapping. Compute damped inverse class frequencies directly across the 5 authoritative classes (`NORMAL: 0, BENIGN: 1, OSTEOSARCOMA: 2, EWING: 3, CHONDROSARCOMA: 4`). Support hard targets, soft target distributions, and label smoothing ($\epsilon=0.1$).

#### 6. `outputs/phase31/scripts/dataset_5class.py`
- **Location:** Class `BoneTumor5ClassDataset`, function `get_default_transform()`
- **Current Behavior:** Standardizes input pipelines to return `(image, class5_label, metadata)`.
- **Required Modification:** Fully implemented. Extracts class index directly from `class_5` column in manifests. Retains metadata (`patient_group`, `anatomical_site`, `source_pool`, `sha256`) for downstream audits.

#### 7. `outputs/phase31/scripts/dataset_expansion.py`
- **Location:** Classes `BatchMixUpCutMix`, function `get_conservative_augmentations()`
- **Current Behavior:** Previously applied image-level augmentations without batch-level convex mixing safeguards.
- **Required Modification:** Implement batch-level `MixUp` ($\alpha=0.2, p=0.5$) and `CutMix` ($\alpha=1.0, p=0.5$) with **strict exclusion of Ewing (3) and Chondrosarcoma (4)** to prevent pathological feature dilution.

#### 8. `outputs/phase31/scripts/ablation_harness.py`
- **Location:** Experiments `EXP31_A` through `EXP31_G`, ensemble builders, evaluation routines.
- **Current Behavior:** Unified harness orchestrating baseline, sampling, weighted loss, augmentations, fine-tuning, ensembles, and TTA.
- **Required Modification:** Fully implemented with CLI arguments (`--arm`) supporting both discrete ablation testing and cross-validation verification.

---

### C. Experimental Prototypes & Legacy Scripts

#### 9. `experiments/prototypical_fewshot/train_prototypical.py` & `model_prototypical.py`
- **Location:** Line 41, Line 69, Line 177, Line 304 (`num_classes = 3`)
- **Current Behavior:** Experimental metric-learning prototype with 3-class distance projections.
- **Required Modification:** Isolated to historical experiment archive; does not govern primary Phase 31 training.

---

## 3. Pre-Flight Protection Verification

All 5 protected production assets have been verified against baseline SHA-256 digests:
1. `backend/weights/bone_tumor_efficientnet.pth` $\rightarrow$ `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` (**INVARIANT**)
2. `backend/hybrid_classifier.py` $\rightarrow$ `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` (**INVARIANT**)
3. `outputs/splits/test_split_LOCKED.csv` $\rightarrow$ `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b` (**SEALED**)
4. `outputs/cache/features_test_locked.npz` $\rightarrow$ `d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842` (**SEALED**)
5. `models/3class/checkpoints/final_frozen_3class_candidate.pth` $\rightarrow$ `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f` (**INVARIANT**)

*Audit completed without unauthorized source file modification.*
