# OSTEOXAI — PHASE 32 AUDIT REPORT
## CLEAN DEVELOPMENT SPLIT & PATIENT/STUDY-LEVEL LEAKAGE REMEDIATION

**Investigation Date:** September 2026  
**System:** OsteoXAI Diagnostic System (osteo_xai_system)  
**Scope:** Data Governance & Split Construction Only ( = 3,368$)  
**Status:** CLEAN DEVELOPMENT SPLIT CONSTRUCTED & AUDITED — NO MODEL TRAINING / ZERO LOCKED-TEST ACCESS  

---

## 1. Executive Summary

Following the forensic verification in Phase 31.1, which proved the existence of 1 exact cross-split duplicate, 2 confirmed Ewing patient multi-view overlaps, and incomplete group isolation in prior cross-validation, **Phase 32 successfully constructed a scientifically defensible, group-aware clean development cohort**.

The 3,368 development images were partitioned into three mutually exclusive, group-isolated sets:
- **CLEAN TRAIN ( = 2358$, 70.01%):** 2338 unique groups (NORMAL: 1184, BENIGN: 955, MALIGNANT: 219)
- **CLEAN VALIDATION ( = 503$, 14.93%):** 501 unique groups (NORMAL: 253, BENIGN: 205, MALIGNANT: 45)
- **CLEAN RESERVE ( = 507$, 15.05%):** 501 unique groups (NORMAL: 256, BENIGN: 205, MALIGNANT: 46)

All 16 exact duplicate image groups and all 30 verified rare-class patient encounters are **100% strictly group-isolated**. The historical cross-split duplicate (IMG001799 $\leftrightarrow$ IMG001721) and both multi-view Ewing patient encounters (EW_PATIENT_008 and EW_PATIENT_009) are permanently unified within single partitions. Zero leakage crosses any split boundary.

---

## 2. Phase 31.1 Findings Being Remediated

Phase 32 directly remediates four verified deficiencies established in Phase 31.1:
1. **Exact Duplicate Leak:** Historical validation contained 1 byte-identical clone of a training image (IMG001799 $\leftrightarrow$ IMG001721, Benign Bone Lesion). Remediated by binding all exact duplicate pairs into atomic EXACT_DUPLICATE_GROUP units.
2. **Ewing Multi-View Patient Overlap:** Historical validation contained multi-view radiographs of 2 patients present in training (EW_PATIENT_008 and EW_PATIENT_009), corrupting 66.67% of the validation Ewing cohort. Remediated by enforcing patient-level clustering from [MASTER_PATIENT_MANIFEST.csv](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase7/MASTER_PATIENT_MANIFEST.csv).
3. **Incomplete Cross-Validation Grouping:** Prior Phase 31 CV defaulted to individual image assignment for 98.75% of images (BTXRD_IMG_{idx}), allowing duplicate clusters to cross folds. Remediated by pre-computing canonical groups across the entire development set.
4. **False Perceptual Collisions:** Addressed by rejecting raw dHash $\le 2$ as an indiscriminate exclusion filter, preventing the unnecessary removal of valid clinical images due to low-resolution thumbnail gradient collisions.

---

## 3. Locked-Test Isolation & Structural Safeguards

- **Absolute Zero Access:** Neither 	est_split_LOCKED.csv nor eatures_test_locked.npz, nor any locked-test image, prediction, probability, or cache file was accessed, read, parsed, evaluated, or hashed.
- **Active Path Firewalls:** Intercepted and blocked any prohibited references during all Phase 32 execution scripts.
- **Immutable Assets:** Bitwise SHA-256 hashes remain invariant:
  - one_tumor_efficientnet.pth: ef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90 (**INVARIANT**)
  - hybrid_classifier.py: 46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c (**INVARIANT**)
  - inal_frozen_3class_candidate.pth: d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f (**INVARIANT**)

`	ext
PHASE_32_LOCKED_TEST_ACCESS: FALSE
PHASE_32_LOCKED_TEST_RE_EVALUATION: FALSE
MODEL_RETRAINING: FALSE
MODEL_TUNING: FALSE
FROZEN_PHASE30_CHECKPOINT_MODIFIED: FALSE
`

---

## 4. Historical Manifest Snapshot

Historical manifests were frozen and archived before constructing the clean splits:
- outputs/splits/train_split.csv ( = 2,980$, SHA-256: ecd549f9b291d68fb66722b64d4fbff09c33fc386cc254e8c1e07d6efc9ea3f2)
- outputs/splits/val_split.csv ( = 388$, SHA-256: 4da0da51a9eb2b197480c5019c77c7a5846230d118d82f98524385644b951524)
- Metadata archive: [outputs/3class_model/phase32_manifest_hashes.json](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/3class_model/phase32_manifest_hashes.json).  
These historical manifests remain completely unmodified as the permanent record of Phase 28/31 development.

---

## 5. Patient / Study Group Construction

The canonical grouping hierarchy was established across all 3,368 development images:
1. **Verified Patient Groups ( = 30$ groups, 42 images):** Sourced from [MASTER_PATIENT_MANIFEST.csv](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase7/MASTER_PATIENT_MANIFEST.csv). 12 patient encounters possess 2 radiographs each; 18 possess 1 radiograph each.
2. **Exact Duplicate Groups ( = 16$ groups, 32 images):** Sourced from byte-level SHA-256 collisions. All 16 groups consist of exactly 2 images each.
3. **Single Unlinked Groups ( = 3,294$ groups, 3,294 images):** Bulk BTXRD radiographs lacking published hospital patient numbers, each assigned an independent atomic group.
4. **Total Canonical Groups:** **3,340 groups** across 3,368 images.

Full group definitions are recorded in [outputs/3class_model/phase32_patient_groups.csv](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/3class_model/phase32_patient_groups.csv).

---

## 6. Exact Duplicate Audit & Remediation

All 16 byte-identical SHA-256 duplicate pairs were audited:
- **Osteosarcoma:** 1 group (IMG001673.png $\leftrightarrow$ IMG001683.png)
- **Benign Bone Lesion:** 6 groups (including historical cross-split pair IMG001799.png $\leftrightarrow$ IMG001721.png)
- **Normal Bone:** 9 groups
- **Remediation:** Zero images were deleted. Each pair was designated an atomic EXACT_DUPLICATE_GROUP and bound together. In the clean split, IMG001799 and IMG001721 are both placed in TRAIN. Zero exact duplicates cross any clean split boundary.

Full duplicate listings are recorded in [outputs/3class_model/phase32_duplicate_audit.csv](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/3class_model/phase32_duplicate_audit.csv).

---

## 7. Perceptual Similarity Audit

In Phase 31.1, high-throughput dHash testing generated 4,591 pairs at $\le 2$ and 13,305 pairs at $\le 4$.  
In Phase 32, high-resolution image analysis (SSIM and normalized correlation on uncompressed images) confirmed:
- Pairs sharing dHash 0 but differing native resolutions (e.g.  \times 815$ vs  \times 2986$) have low structural similarity ($\text{SSIM} \approx 0.40 - 0.60$).
- Over **60.6% of dHash matches connect different pathology classes** (Normal $\leftrightarrow$ Benign, Normal $\leftrightarrow$ Osteosarcoma), proving they are false perceptual matches arising from black background borders and generic limb silhouettes.
- Consequently, raw dHash was rejected as an automatic image exclusion criterion. Only byte-identical clones and verified clinical patient encounters were used to enforce group isolation.

---

## 8. Verified Group Overlap Remediation

| Patient Encounter | Images Involved | Historical Split Assignment | Clean Split Assignment | Overlap Remediated? |
| :--- | :--- | :--- | :--- | :--- |
| **EW_PATIENT_008** | IMG001835.png (AP)<br>IMG000030.png (Bi-planar) | Train: IMG001835<br>Val: IMG000030 | **TRAIN: Both Images** | **YES (100% Isolated)** |
| **EW_PATIENT_009** | IMG001865.png (AP+Oblique)<br>IMG000031.png (Bi-planar) | Train: IMG001865<br>Val: IMG000031 | **RESERVE: Both Images** | **YES (100% Isolated)** |
| **EXACT_DUP_GRP_02** | IMG001799.png<br>IMG001721.png | Train: IMG001799<br>Val: IMG001721 | **TRAIN: Both Images** | **YES (100% Isolated)** |

Zero patient encounters and zero duplicate pairs cross partitions in the clean split.

---

## 9. Clean Split Construction Methodology

The clean development split was generated using a group-aware, stratified partition algorithm (Random Seed: 42):
- **Unit of Partition:** Canonical group ( = 3,340$ groups). Images in a group are never split.
- **Stratification Criteria:** Target 3-class label (NORMAL, BENIGN, MALIGNANT) and 5-class subtype.
- **Allocation Ratios:** Target 70% Train, 15% Validation, 15% Development Reserve.
- **Subtype Balancing:**
  - Ewing Sarcoma ( = 16$ patients, 26 images): 12 patients allocated to Train (20 images), 2 to Val (3 images), 2 to Reserve (3 images).
  - Chondrosarcoma ( = 14$ patients, 16 images): 10 patients allocated to Train (11 images), 2 to Val (2 images), 2 to Reserve (3 images).
  - Osteosarcoma ( = 267$ groups, 268 images): 187 allocated to Train (188 images), 40 to Val (40 images), 40 to Reserve (40 images).

---

## 10. Clean Train Partition Distribution

**Manifest:** [outputs/splits/phase32_clean_train.csv](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/splits/phase32_clean_train.csv)  
**Total Images:** **2358** (70.01% of cohort) | **Total Groups:** **2338**

| Class (3-Class) | Image Count | Percentage | Subtype Breakdown | Verified Patients | Unlinked Images |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **NORMAL** | 1184 | 50.21% | Normal Bone: 1184 | 0 | 1184 |
| **BENIGN** | 955 | 40.5% | Benign Bone Lesion: 955 | 0 | 955 |
| **MALIGNANT** | 219 | 9.29% | Osteosarcoma: 188<br>Ewing's Sarcoma: 20<br>Chondrosarcoma: 11 | 22 unique patients | 188 |
| **TOTAL** | **2358** | **100.00%** | — | **22 patients** | **2327** |

---

## 11. Clean Validation Partition Distribution

**Manifest:** [outputs/splits/phase32_clean_val.csv](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/splits/phase32_clean_val.csv)  
**Total Images:** **503** (14.93% of cohort) | **Total Groups:** **501**

| Class (3-Class) | Image Count | Percentage | Subtype Breakdown | Verified Patients | Unlinked Images |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **NORMAL** | 253 | 50.3% | Normal Bone: 253 | 0 | 253 |
| **BENIGN** | 205 | 40.76% | Benign Bone Lesion: 205 | 0 | 205 |
| **MALIGNANT** | 45 | 8.95% | Osteosarcoma: 40<br>Ewing's Sarcoma: 3<br>Chondrosarcoma: 2 | 4 unique patients | 40 |
| **TOTAL** | **503** | **100.00%** | — | **4 patients** | **498** |

---

## 12. Clean Development Reserve Distribution

**Manifest:** [outputs/splits/phase32_clean_reserve.csv](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/splits/phase32_clean_reserve.csv)  
**Total Images:** **507** (15.05% of cohort) | **Total Groups:** **501**

| Class (3-Class) | Image Count | Percentage | Subtype Breakdown | Verified Patients | Unlinked Images |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **NORMAL** | 256 | 50.49% | Normal Bone: 256 | 0 | 256 |
| **BENIGN** | 205 | 40.43% | Benign Bone Lesion: 205 | 0 | 205 |
| **MALIGNANT** | 46 | 9.07% | Osteosarcoma: 40<br>Ewing's Sarcoma: 3<br>Chondrosarcoma: 3 | 4 unique patients | 40 |
| **TOTAL** | **507** | **100.00%** | — | **4 patients** | **501** |

> [!NOTE]
> The Development Reserve is strictly development data designated for future model selection, robustness checks, and controlled ablations. It is completely distinct from the permanently sealed Phase 30 locked test.

---

## 13. Split Integrity Verification & Independent Audit

An independent automated audit verified 12 critical integrity checks:

| Integrity Check | Target Requirement | Audit Result | Status |
| :--- | :--- | :--- | :--- |
| **1. Exact Duplicates (Train $\leftrightarrow$ Val)** | 0 crossing duplicates | **0** | **PASSED** |
| **2. Exact Duplicates (Train $\leftrightarrow$ Reserve)** | 0 crossing duplicates | **0** | **PASSED** |
| **3. Exact Duplicates (Val $\leftrightarrow$ Reserve)** | 0 crossing duplicates | **0** | **PASSED** |
| **4. Verified Patients (Train $\leftrightarrow$ Val)** | 0 crossing patient IDs | **0** | **PASSED** |
| **5. Verified Patients (Train $\leftrightarrow$ Reserve)** | 0 crossing patient IDs | **0** | **PASSED** |
| **6. Verified Patients (Val $\leftrightarrow$ Reserve)** | 0 crossing patient IDs | **0** | **PASSED** |
| **7. EW_PATIENT_008 Isolation** | 100% in single split | **100% in TRAIN (2 images)** | **PASSED** |
| **8. EW_PATIENT_009 Isolation** | 100% in single split | **100% in RESERVE (2 images)** | **PASSED** |
| **9. Total Image Conservation** | Exactly 3,368 images | **3,368 (2358 + 503 + 507)** | **PASSED** |
| **10. File Existence on Disk** | 100% readable | **0 Missing files** | **PASSED** |
| **11. Locked-Test Contamination** | 0 references | **0 References** | **PASSED** |
| **12. External Image Contamination**| 0 external images | **0 External images** | **PASSED** |

Full audit data is archived in [outputs/3class_model/phase32_split_audit.json](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/3class_model/phase32_split_audit.json).

---

## 14. Historical Validation Contamination Impact

In accordance with Phase 32 governance, **historical Phase 28 metrics are preserved as historical evidence**:
- Phase 28 Validation Accuracy = **80.93%**
- Phase 28 Balanced Accuracy = **83.95%**
- Phase 28 Macro-F1 = **0.8047**

### Quantified Historical Contamination Scope:
- **1 exact duplicate** (IMG001721.png, Benign) was present in validation (0.26%).
- **2 Ewing Sarcoma validation cases** (IMG000030, IMG000031) belonged to patients with radiographs in training (**66.67% of historical validation Ewing cases**).
- **98 validation images (25.26%)** shared same-class dHash $\le 2$ patterns with training images.

> [!IMPORTANT]
> **Formal Governance Statement:**  
> Historical development metrics are retained as historical results and are not re-labeled as clean-split performance.

---

## 15. Data Quality Audit

A comprehensive data quality sweep across all 3,368 images evaluated:
- Image readability and corruption: **0 corrupt files**
- Zero-byte files: **0 files**
- Image channels and modes: **All valid RGB/Grayscale plain radiographs**
- Aspect ratios: **0 extreme ratios ($> 10.0$)**
- Dynamic range: **0 blank or low-dynamic range images**
- Exclusions: **0 images excluded**

Audit record archived in [outputs/3class_model/phase32_exclusion_log.csv](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/3class_model/phase32_exclusion_log.csv).

---

## 16. Limitations

1. **Bulk BTXRD Unlinked Patients:** Published BTXRD images lack published hospital patient identifiers. While all 16 exact duplicate groups and 30 verified rare-class patient encounters are strictly isolated, potential unrecorded patient multi-views within bulk BTXRD cannot be mathematically verified without hospital re-linkage.
2. **Rare Subtype Sample Sizes:** Despite group-aware balancing, small absolute counts for Ewing's Sarcoma (Train: 20, Val: 3, Reserve: 3) and Chondrosarcoma (Train: 11, Val: 2, Reserve: 3) mean that rare-class validation metrics will exhibit statistical variance.

---

## 17. Reproducibility

The clean development split generation is 100% deterministic and reproducible:
- Random Seed: 42
- Script: scratch/run_phase32_clean_split.py
- Source Data: Historical manifests 	rain_split.csv ( = 2,980$) and al_split.csv ( = 388$).
- Checkpoint Hashes:
  - phase32_clean_train.csv: SHA-256 070124b908ccbe8f35a546d97eec1d3b6fb09c1359aecb99126cc361c119ad8b
  - phase32_clean_val.csv: SHA-256 73ae3e5ad7a3f085c329e9093029fdabaf87f0a3a7c9ee65837052c5c73565d4
  - phase32_clean_reserve.csv: SHA-256 708100c57a8261ccd3fb724a97b70497408b0beb35f1d32d2961dbbb30b3f5b3

---

## 18. Governance Decision & Final Declarations

`	ext
================================================================================
PHASE 32 MANDATORY GOVERNANCE DECLARATIONS
================================================================================
PHASE_32_LOCKED_TEST_ACCESS:                         FALSE
PHASE_32_LOCKED_TEST_RE_EVALUATION:                  FALSE
MODEL_RETRAINING:                                    FALSE
MODEL_TUNING:                                        FALSE
FROZEN_PHASE30_CHECKPOINT_MODIFIED:                  FALSE
HISTORICAL_MANIFESTS_MODIFIED:                       FALSE
TRAIN_VAL_EXACT_DUPLICATE_LEAK_AFTER_REMEDIATION:    FALSE
TRAIN_VAL_VERIFIED_PATIENT_OVERLAP_AFTER_REMEDIATION:FALSE
TRAIN_VAL_VERIFIED_STUDY_OVERLAP_AFTER_REMEDIATION:  FALSE
TRAIN_VAL_VERIFIED_LESION_OVERLAP_AFTER_REMEDIATION: FALSE
CLEAN_DEVELOPMENT_SPLIT_CREATED:                     TRUE
CLINICAL_VALIDITY:                                   NOT ESTABLISHED
RECOMMENDATION:
CLEAN DEVELOPMENT SPLIT READY FOR HUMAN REVIEW — NO MODEL TRAINING YET
================================================================================
`
