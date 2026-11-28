# OsteoXAI — Final Deletion & Cleanup Report: 8,814-File External Dataset

**Target Staging Directory:** `data/external/bone_cancer_detection_dataset/`  
**Dataset Identifier:** `ziya07/bone-cancer-detection-dataset` (Roboflow Universe `bone-cancer-detection-xa7ru`)  
**Execution Timestamp:** 2026-09-19T01:28:50.759462  
**Status:** PERMANENT DELETION COMPLETE & FULLY VERIFIED  
**Operating Mode:** CLEANUP ONLY — ZERO RETRAINING, ZERO INFERENCE, ZERO DATASET TAMPERING  

---

## 1. Target Directory & Pre-Deletion Inventory

* **Target Path:** `data/external/bone_cancer_detection_dataset/`
* **Pre-Deletion File Count:** **8,817 files total** on disk
  * **Image Files:** **8,811 JPEG images** (100% $640 \times 640$, 100% RGB)
  * **Metadata & Manifest Files:** **6 files** (`README.dataset.txt`, `README.roboflow.txt`, `README_SOURCE.txt`, `train/_classes.csv`, `valid/_classes.csv`, `test/_classes.csv`)
* **Pre-Deletion Disk Consumption:** 223,412,163 bytes (~213.06 MB)
* **Pre-Deletion Manifest Recorded:** Stored in `outputs/rare_class_expansion/8814_utility_assessment/PRE_DELETION_INVENTORY.csv` (cataloging all 8,817 files).
* **Isolation Check:** Verified zero symlinks or junctions existed inside the target directory pointing to any protected project code or datasets.

---

## 2. Definitive Rationale for Deletion

The dataset was permanently deleted following a thorough multi-dimensional utility assessment that established:

1. **Zero Rare-Class Training Utility:**
   * Legitimate Ewing Sarcoma candidates: **0**
   * Legitimate Chondrosarcoma candidates: **0**
   * While 85 images contained `ewing` and 69 contained `chondro` in their raw filenames, all were labeled with generic binary `cancer: 1, normal: 0` without biopsy confirmation, without immunohistochemistry (CD99 diffuse membranous positivity), without molecular cytogenetics (EWSR1/FLI1 rearrangement), and without clinical case reports.
2. **Catastrophic Clinical Label Contamination:**
   * Forensic cross-referencing against BTXRD ground truth proved that **2,346 biopsy-confirmed benign bone tumors** (osteochondromas, giant cell tumors, bone cysts) and **92 malignant sarcomas** (76 osteosarcomas, 16 other malignant bone tumors) were scraped and labeled as **`normal`** bone by the upstream uploader.
   * Training on this data would severely degrade diagnostic sensitivity and penalize models for detecting genuine bone tumors.
3. **Severe Aspect-Ratio Distortion:**
   * 100% of images (8,811 / 8,811) were forcibly stretched non-isotropically to $640 \times 640$ pixels, distorting cortical bone geometry, trabecular patterns, and periosteal reaction morphology.
4. **Massive Redundancy & Split Leakage:**
   * 2,438 images are exact resized duplicates of BTXRD (already cleanly represented in the OsteoXAI primary dataset).
   * 1,059 internal duplicate groups leak across train, validation, and test splits due to repeated Roboflow export passes.
5. **Legal Chain-of-Title Defects:**
   * Derived from unconsented scraping of Chinese hospital PACS data (BTXRD) and Stanford MURA, with conflicting CC0 and CC BY 4.0 third-party claims. Ineligible for legitimate redistribution.
6. **Active Contamination Hazard:**
   * Staging 8,814 contaminated files inside `data/external/` posed a persistent operational risk of accidental ingestion into training routines.

---

## 3. Protected Artifacts & Governance Invariance Audit

Prior to and immediately following deletion, all protected assets were cryptographically verified via SHA-256 digests:

| Protected File Path | Expected SHA-256 Digest | Post-Deletion SHA-256 Digest | Integrity Status |
| :--- | :--- | :--- | :--- |
| `backend/weights/bone_tumor_efficientnet.pth` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | **BITWISE INVARIANT** |
| `backend/hybrid_classifier.py` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | **BITWISE INVARIANT** |
| `models/3class/checkpoints/final_frozen_3class_candidate.pth` | `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f` | `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f` | **BITWISE INVARIANT** |
| `models/3class/checkpoints/EXP_3C_B2.pth` | `b87fa6586f79a1d131136eeba79abb41bbedf98e49a9cd5b9aa0282fc74c8ece` | `b87fa6586f79a1d131136eeba79abb41bbedf98e49a9cd5b9aa0282fc74c8ece` | **BITWISE INVARIANT** |
| `outputs/phase36/checkpoints/P36_C3_seed_42.pth` | `39eed0180325540cc63ae473f3633ac6b01dd5292391f1ae34139da2192e3df3` | `39eed0180325540cc63ae473f3633ac6b01dd5292391f1ae34139da2192e3df3` | **BITWISE INVARIANT** |
| `outputs/splits/test_split_LOCKED.csv` | `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b` | `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b` | **BITWISE INVARIANT** |
| `outputs/splits/train_split.csv` | `ecd549f9b291d68fb66722b64d4fbff09c33fc386cc254e8c1e07d6efc9ea3f2` | `ecd549f9b291d68fb66722b64d4fbff09c33fc386cc254e8c1e07d6efc9ea3f2` | **BITWISE INVARIANT** |
| `outputs/splits/val_split.csv` | `4da0da51a9eb2b197480c5019c77c7a5846230d118d82f98524385644b951524` | `4da0da51a9eb2b197480c5019c77c7a5846230d118d82f98524385644b951524` | **BITWISE INVARIANT** |
| `outputs/cache/features_test_locked.npz` | `d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842` | `d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842` | **BITWISE INVARIANT** |

---

## 4. Post-Deletion Verification Results

1. **Target Directory Status:**
   `data/external/bone_cancer_detection_dataset/` does **not exist** on disk. All 8,817 files were permanently and cleanly removed.
2. **Sibling Datasets Intact:**
   All sibling directories in `data/external/` (including `verified_rare_cases/`, `rare_class_expansion_v2/`, `public_rare_class_candidates/`, `radiopaedia/`, etc.) remain intact.
3. **Active 5-Class Dataset Count Verification:**
   * **TRAIN Split:** **2,980 images** (100% matched)
   * **VAL Split:** **388 images** (100% matched)
   * **TEST Split (LOCKED):** **390 images** (100% matched)
   * **TOTAL Active Images:** **3,758 images** (100% matched)
4. **Active 5-Class Class Distribution Verification:**
   * **NORMAL (`normal_bone`):** **1,888 images**
   * **BENIGN (`benign_bone_lesion`):** **1,525 images**
   * **OSTEOSARCOMA (`osteosarcoma`):** **298 images**
   * **EWING (`ewings_sarcoma`):** **29 images**
   * **CHONDROSARCOMA (`chondrosarcoma`):** **18 images**
   * **Total:** **3,758 images** (Zero drift, zero additions, zero deletions)
5. **External Verified Rare Cases Available:**
   * **Ewing Sarcoma:** **4 external radiographs** (`data/external/verified_rare_cases/ewing/`)
   * **Chondrosarcoma:** **4 external radiographs** (`data/external/verified_rare_cases/chondrosarcoma/`)
   * Total verified external holdout: **8 radiographs** (100% intact, SHA-256 confirmed).
6. **Audit Reports Preserved:**
   * `outputs/rare_class_expansion/8814_utility_assessment/UTILITY_ASSESSMENT_REPORT.md`
   * `outputs/rare_class_expansion/8814_utility_assessment/RETENTION_DECISION.md`
   * `outputs/rare_class_expansion/8814_utility_assessment/UTILITY_SUBSET_MANIFEST.csv`
   * `outputs/rare_class_expansion/8814_utility_assessment/PRE_DELETION_INVENTORY.csv`
   * `data/external/verified_rare_cases/IMAGE_PROVENANCE.csv`
   * `data/external/verified_rare_cases/ACQUISITION_SHA256_MANIFEST.csv`
   * `outputs/rare_class_expansion/external_validation_v1/EXTERNAL_VALIDATION_REPORT.md`
   * `outputs/rare_class_expansion/public_search/`
7. **Explicit Operational Statements:**
   * **NO MODEL TRAINING OCCURRED.**
   * **NO MODEL FINE-TUNING OCCURRED.**
   * **NO INFERENCE OR SPLIT RE-EVALUATION OCCURRED.**
   * **NO FILES OUTSIDE THE SPECIFIED TARGET DIRECTORY WERE DELETED OR MODIFIED.**
