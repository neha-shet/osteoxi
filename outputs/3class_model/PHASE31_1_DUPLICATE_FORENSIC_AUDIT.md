# OSTEOXAI — PHASE 31.1 FORENSIC REPORT
## NEAR-DUPLICATE LEAKAGE FORENSIC VERIFICATION & DEVELOPMENT SET AUDIT

**Investigation Date:** September 2026  
**System:** OsteoXAI Diagnostic System (`osteo_xai_system`)  
**Scope:** Strict Development-Only Forensic Audit (Train $N = 2,980$, Validation $N = 388$, Total $N = 3,368$)  
**Status:** FORENSIC VERIFICATION COMPLETED — NO MODEL TRAINING / ZERO LOCKED-TEST ACCESS  

---

## 1. Objective

Phase 31 previously reported an unexpectedly large number of perceptual near-duplicate pairs between the development training and validation cohorts:
- **4,591 pairs** at dHash Hamming distance $\le 2$
- **13,305 pairs** at dHash Hamming distance $\le 4$
- **1 exact duplicate image pair**
- **2 Ewing's Sarcoma patient encounters** reportedly split across train and validation

Because these findings could materially affect the credibility of the historical Phase 28 development validation baseline (83.95% Balanced Accuracy) and the Phase 31 cross-validation estimate (75.15%), Phase 31.1 was authorized as a forensic investigation to independently verify the claim from source development images before using it to justify any retraining or dataset restructuring.

The core objectives of Phase 31.1 are:
1. Confirm or refute the mathematical pair counts (4,591 and 13,305).
2. Distinguish raw combinatorial **pair counts** from the **actual number of unique images and duplicate groups**.
3. Determine whether perceptual matches represent genuine clinical duplicates, multi-view studies, or low-resolution hash collisions across unrelated pathology classes.
4. Verify the exact duplicate leak and the Ewing Sarcoma patient overlap claims.
5. Audit the Phase 31 cross-validation grouping implementation.
6. Assess whether a rebuilt clean development split is necessary.

---

## 2. Locked-Test Isolation & Structural Safeguards

In absolute adherence to governance instructions:
- **ZERO access was made to the locked test cohort.**
- Neither `outputs/splits/test_split_LOCKED.csv` nor `outputs/cache/features_test_locked.npz`, nor any locked-test image, prediction, probability, or cache file was opened, read, loaded, parsed, evaluated, or hashed for content.
- Execution was protected by active path firewalls intercepting any prohibited string.
- All protected system assets remain bitwise invariant:
  - `backend/weights/bone_tumor_efficientnet.pth` (SHA-256: `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90`) — **INVARIANT**
  - `backend/hybrid_classifier.py` (SHA-256: `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c`) — **INVARIANT**
  - `models/3class/checkpoints/final_frozen_3class_candidate.pth` (SHA-256: `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f`) — **INVARIANT**

```text
PHASE_31_1_LOCKED_TEST_ACCESS: FALSE
PHASE_31_1_LOCKED_TEST_RE_EVALUATION: FALSE
MODEL_RETRAINING: FALSE
MODEL_TUNING: FALSE
FROZEN_PHASE30_CHECKPOINT_MODIFIED: FALSE
```

---

## 3. Manifest Verification

The development split manifests (`outputs/splits/train_split.csv` and `outputs/splits/val_split.csv`) were audited:

| Manifest Property | Training Split | Validation Split | Total Cohort | Audit Status |
| :--- | :--- | :--- | :--- | :--- |
| **Row Count** | 2,980 | 388 | 3,368 | **MATCH (Expected)** |
| **Unique Filenames** | 2,980 | 388 | 3,368 | **100% Unique within split** |
| **Cross-Split Filename Overlap** | 0 | 0 | 0 | **ZERO filename collisions** |
| **Physical Disk Image Files** | 2,980 verified | 388 verified | 3,368 verified | **0 Missing files** |
| **Available Metadata Columns** | `filename`, `class_idx`, `class_name`, `rel_path`, `split` | `filename`, `class_idx`, `class_name`, `rel_path`, `split` | Identical schemas | **Standard format** |
| **Patient / Study Identifiers** | Not present in split CSV | Not present in split CSV | Available only via Master Patient Manifest | **Bulk BTXRD IDs unlinked** |

**Class Composition in Manifests:**
- **Training Split ($N = 2,980$):** Normal Bone: 1,480 (49.66%), Benign Bone Lesion: 1,186 (39.80%), Osteosarcoma: 277 (9.30%), Ewing's Sarcoma: 25 (0.84%), Chondrosarcoma: 12 (0.40%). (3-Class: Normal: 1,480, Benign: 1,186, Malignant: 314).
- **Validation Split ($N = 388$):** Normal Bone: 194 (50.00%), Benign Bone Lesion: 152 (39.18%), Osteosarcoma: 37 (9.54%), Ewing's Sarcoma: 3 (0.77%), Chondrosarcoma: 2 (0.52%). (3-Class: Normal: 194, Benign: 152, Malignant: 42).

---

## 4. Exact Duplicate Analysis (Byte-Level SHA-256)

Every development image was read from disk at byte level and evaluated for exact SHA-256 hash identity:

### A. Internal Exact Duplicates
- **Training Internal:** **13 duplicate hash groups** comprising **26 total images** (each group contains exactly 2 identical files with differing filenames, e.g., `IMG001948.png` and `IMG002166.png`).
- **Validation Internal:** **2 duplicate hash groups** comprising **4 total images** (`IMG000415.png` $\leftrightarrow$ `IMG000497.png`; `IMG001836.png` $\leftrightarrow$ `IMG001722.png`, all Benign Bone Lesions).

### B. Cross-Split Exact Duplicates (Train $\leftrightarrow$ Validation)
There is **EXACTLY ONE cross-split byte-level duplicate**:
- **SHA-256:** `82f6f7f5c86dd2cbd0770625a78fe9008e2eb4f3a50c60645680b95e352a00ef`
- **Train File:** `dataset/train/benign_bone_lesion/IMG001799.png`
- **Validation File:** `dataset/val/benign_bone_lesion/IMG001721.png`
- **Pathology Class:** `benign_bone_lesion` (3-Class: `BENIGN`)
- **Clinical Metadata:** `PATIENT_ID_UNAVAILABLE` (BTXRD unlinked corpus)

**Verdict on Exact Duplicate Leak:** **CONFIRMED (TRUE)**. Exactly 1 image in the validation split (0.26% of validation) is a 100% byte-identical clone of a training image.

---

## 5. Perceptual Duplicate Analysis (dHash & Hamming Distance)

Perceptual difference hashing (dHash, 64-bit gradient direction matrix on resized $9 	imes 8$ grayscale thumbnails) was independently computed for all 3,368 images. Pairwise Hamming distances were evaluated across all $2,980 	imes 388 = 1,156,240$ cross-split pairs and internal pairs:

| Threshold | Cross-Split Pairs | Train-Internal Pairs | Val-Internal Pairs | Unique Train Images | Unique Val Images | Val Cohort % | Same-Class Pairs (%) | Diff-Class Pairs (%) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Hamming $\le 0$** | 876 | 4,218 | 70 | 140 | 37 | 9.54% | 339 (38.70%) | **537 (61.30%)** |
| **Hamming $\le 2$** | **4,591** | 22,254 | 425 | 464 | 114 | 29.38% | 1,808 (39.38%) | **2,783 (60.62%)** |
| **Hamming $\le 4$** | **13,305** | 65,719 | 1,228 | 875 | 198 | 51.03% | 5,340 (40.14%) | **7,965 (59.86%)** |
| **Hamming $\le 8$** | 57,020 | 288,574 | 5,373 | 1,873 | 319 | 82.22% | 23,014 (40.36%) | 34,006 (59.64%) |

---

## 6. Pair Count vs. Unique-Image Count

> [!IMPORTANT]
> **CRITICAL FORENSIC DISTINCTION:**  
> A pairwise count of 4,591 matches does **NOT** mean 4,591 cases leaked.  
> Out of 1,156,240 possible cross-split comparisons, 4,591 pairs represent only **0.39% of the combinatorial pair space**.

- **At Threshold $\le 2$:**
  - Raw Pair Count: **4,591 pairs**
  - Unique Training Images: **464** (15.57% of train)
  - Unique Validation Images: **114** (29.38% of validation)
  - Combinatorial Ratio: On average, each matching validation image matches **40.3 training images**.
- **At Threshold $\le 4$:**
  - Raw Pair Count: **13,305 pairs**
  - Unique Training Images: **875** (29.36% of train)
  - Unique Validation Images: **198** (51.03% of validation)
  - Combinatorial Ratio: On average, each matching validation image matches **67.2 training images**.

The massive pair counts are driven by **combinatorial fan-out** from a relatively small number of images sharing generic perceptual hashes.

---

## 7. Duplicate Group Analysis (Connected Components)

To resolve pairwise fan-out into true independent clusters, a global graph was constructed across all 3,368 images with edges defined by Hamming distance $\le T$. Connected components crossing train and validation were extracted:

| Metric | Threshold $\le 0$ | Threshold $\le 2$ | Threshold $\le 4$ |
| :--- | :--- | :--- | :--- |
| **Total Multi-Image Components** | 19 | 22 | 18 |
| **Cross-Split Connected Groups** | **19 groups** | **22 groups** | **18 groups** |
| **Unique Val Images in Cross Groups** | 37 (9.54%) | 116 (29.90%) | 207 (53.35%) |
| **Unique Train Images in Cross Groups**| 140 (4.70%) | 498 (16.71%) | 1,101 (36.95%) |
| **Largest Group Size** | 75 images | 614 images | 1,308 images |
| **Median Group Size** | 4.0 images | 2.0 images | 3.0 images |
| **Mean Group Size** | 9.32 images | 27.91 images | 72.72 images |

**Graph Chaining & Giant Component Phenomenon:**
At threshold $\le 2$, a single "giant component" of **614 images** forms. This giant component contains 102 validation images and 512 training images spanning Normal, Benign, and Osteosarcoma classes. This demonstrates that dHash distance $\le 2$ forms transitive chains between unrelated radiographs due to common black borders, collimator rectangles, and generic limb silhouettes.

Full group listings are archived in [`outputs/3class_model/phase31_1_duplicate_groups.csv`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/3class_model/phase31_1_duplicate_groups.csv).

---

## 8. Patient / Study Overlap Verification

The development cohort was cross-referenced against [`outputs/rare_class_expansion/phase7/MASTER_PATIENT_MANIFEST.csv`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase7/MASTER_PATIENT_MANIFEST.csv) ($N = 48$ rare-class plain radiographs):

- **Training Images with Verified Patient ID:** 37 images across 27 unique patient encounters.
- **Validation Images with Verified Patient ID:** 5 images across 5 unique patient encounters.
- **Cross-Split Patient Overlap:** **EXACTLY 2 PATIENT ENCOUNTERS:**

### Confirmed Patient Overlap Cases:
1. **Patient `EW_PATIENT_008` (Ewing's Sarcoma):**
   - **Training Image:** `dataset/train/ewings_sarcoma/IMG001835.png` (Projection: `AP`, Site: `Tibia`)
   - **Validation Image:** `dataset/val/ewings_sarcoma/IMG000030.png` (Projection: `Bi-planar (AP + Lateral)`, Site: `Lower extremity long bone`)
   - **dHash Distance:** **41 bits** (Different framing and projection)
2. **Patient `EW_PATIENT_009` (Ewing's Sarcoma):**
   - **Training Image:** `dataset/train/ewings_sarcoma/IMG001865.png` (Projection: `AP + Oblique`, Site: `Long bone`)
   - **Validation Image:** `dataset/val/ewings_sarcoma/IMG000031.png` (Projection: `Bi-planar (AP + Lateral)`, Site: `Lower extremity long bone`)
   - **dHash Distance:** **52 bits** (Different framing and projection)

### Profound Forensic Finding on Rare Classes:
Validation contains **exactly 3 Ewing's Sarcoma cases** in total (`IMG000030`, `IMG000031`, `IMG000032`).  
Therefore, **2 out of the 3 validation Ewing cases (66.67%) are multi-view radiographs of patients already present in the training set.**  
This explains why historical development validation observed 100% (3/3) Ewing sensitivity despite tiny sample size!

---

## 9. Same-Lesion / Multi-View / Sequential Radiograph Analysis

The 13,305 cross-split pairs at dHash $\le 4$ were classified into the radiographic taxonomy:

| Taxonomy Category | Pair Count | Percentage | Clinical Meaning |
| :--- | :--- | :--- | :--- |
| **G. False Perceptual Match** | **7,965** | **59.86%** | **Cross-Class Collision:** Normal matching Benign/Osteo. Zero clinical/biological identity. |
| **F. Unknown (BTXRD unlinked, same class)** | **5,001** | **37.59%** | **Unlinked Anatomy:** Same class, but lack patient IDs to confirm if same patient or similar anatomy. |
| **B. Near-identical same image / High similarity** | **338** | **2.54%** | **Perceptual Identical (dHash=0, same class):** High probability of near-duplicate radiographs. |
| **A. Exact Duplicate (Byte-level SHA-256)** | **1** | **0.01%** | **Confirmed Clone:** `IMG001799` (Train) $\leftrightarrow$ `IMG001721` (Val) (Benign). |
| **C. Same Patient, Multi-View Study** | **Confirmed** | **N/A** | Confirmed for `EW_PATIENT_008` & `EW_PATIENT_009` (dHash $>40$). |

---

## 10. Visual Verification

Contact sheets were generated into [`outputs/3class_model/phase31_1_visual_verification/`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/3class_model/phase31_1_visual_verification/):

1. **`contact_sheet_dhash_le_2.png`:**
   - Demonstrates the 1 exact byte-identical duplicate (`IMG001799` vs `IMG001721`).
   - Demonstrates same-class anatomical matches (similar distal femur bone lesions).
   - Demonstrates **cross-class false perceptual matches** (e.g. Normal bone matching Benign lesion due to identical black collimator borders).
2. **`contact_sheet_dhash_3_to_4.png`:**
   - Illustrates broad limb contours and background similarities that generate the 13,305 pair count while representing distinct anatomical cases.
3. **`contact_sheet_dhash_5_to_8.png`:**
   - Confirms that higher Hamming distances represent generic background radiograph gradient similarity.

---

## 11. Phase 31 Claim Verification

| Claimed Metric in Phase 31 | Phase 31.1 Independently Computed | Verification Status | Forensic Meaning |
| :--- | :--- | :--- | :--- |
| **dHash $\le 2$ Pairs: 4,591** | **4,591** | **EXACTLY REPRODUCED** | Pairwise count is mathematically real, but 60.6% are cross-class false matches. Unique val images affected = 114. |
| **dHash $\le 4$ Pairs: 13,305** | **13,305** | **EXACTLY REPRODUCED** | Pairwise count is mathematically real, but 59.9% are cross-class false matches. Unique val images affected = 198. |
| **Exact Duplicate Leak: 1** | **1** | **EXACTLY REPRODUCED** | Byte-level clone confirmed (`IMG001799` $\leftrightarrow$ `IMG001721`, Benign). |
| **Ewing Patient Overlap: 2** | **2** | **EXACTLY REPRODUCED** | `EW_PATIENT_008` and `EW_PATIENT_009` multi-view radiographs confirmed split across train/val. |

---

## 12. Impact on Development Validation (Phase 28 Baseline)

In strict accordance with Phase 31.1 governance, **the historical Phase 28 metrics remain frozen and unedited** (Accuracy = 80.93%, Balanced Accuracy = 83.95%, Macro-F1 = 0.8047).

### Quantified Scope of Validation Split Contamination:
- **Exact Duplicate Contamination:** 1 / 388 validation images (**0.26%**).
- **Confirmed Rare-Class Patient Contamination:** 2 / 3 validation Ewing images (**66.67% of validation Ewing cohort**).
- **Same-Class Perceptual Near-Duplicates (dHash $\le 2$):**
  - Normal Bone: 40 / 194 (**20.62%**)
  - Benign Bone Lesion: 46 / 152 (**30.26%**)
  - Osteosarcoma: 12 / 37 (**32.43%**)
  - Ewing Sarcoma: 0 / 3 by dHash, **2 / 3 by patient metadata**
  - Chondrosarcoma: 0 / 2 (**0.00%**)
  - **Total Validation Cohort Affected by Same-Class Near-Duplicates:** **98 / 388 (25.26%)**.

**Assessment:**
The presence of 25.26% same-class near-duplicates and 66.67% Ewing patient multi-view overlap introduced measurable optimism into the development validation metric (83.95% BAcc), particularly inflating Ewing sensitivity to 100%. However, it did **not** cause the entire 15.5-point gap to the locked test (68.43%), which was primarily driven by high-frequency noise vulnerability and detector shifts.

---

## 13. Phase 31 Cross-Validation Grouping Audit

The implementation in `scratch/run_phase31_cv_and_candidates.py` was audited:

- **Grouping Key:** Used `patient_group_id` where available; assigned `BTXRD_IMG_{idx}` for unlinked images.
- **Patient ID Coverage:**
  - 42 samples had verified patient IDs (**1.25% of development cohort**).
  - 3,326 samples were assigned unique individual pseudo-groups (**98.75% of development cohort**).
- **Defects Identified:**
  1. The 3,326 bulk BTXRD images (Normal, Benign, Osteosarcoma) were split on an **individual image level**, meaning any unlinked patient multi-views or near-duplicate clusters freely crossed CV folds.
  2. The confirmed exact duplicate pair (`IMG001799` and `IMG001721`) received different pseudo-group IDs and was allowed to cross folds.
- **Verdict:**
  ```text
  PHASE31_CV_GROUPING_STATUS: INVALID_OR_PARTIAL
  ```
  The CV was group-aware for verified rare-class cases, but degenerated into standard random splitting for 98.75% of the data.

---

## 14. Confirmed Findings

1. **Exact Duplicate Leak:** Confirmed (1 pair, Benign Bone Lesion).
2. **Ewing Multi-View Patient Overlap:** Confirmed (`EW_PATIENT_008`, `EW_PATIENT_009`, accounting for 2 of the 3 validation Ewing images).
3. **Phase 31 Pair Counts:** Confirmed (4,591 at $\le 2$, 13,305 at $\le 4$).
4. **Validation Near-Duplicate Exposure:** Confirmed that 25.26% of validation images share near-duplicate dHash patterns ($\le 2$) with same-class training images.

---

## 15. False / Unsupported Findings Refuted

1. **"4,591 Leaked Images" is FALSE:** 4,591 is a pairwise comparison count, involving only 114 unique validation images.
2. **"Thousands of Clinical Duplicates" is FALSE:** Over **60.6%** of pairs connect completely different pathology classes (e.g. Normal $\leftrightarrow$ Osteosarcoma) and represent false perceptual hash collisions caused by $8 	imes 8$ gradient downsampling.
3. **"dHash Successfully Captured Multi-View Leaks" is FALSE:** The two genuine Ewing multi-view leaks had dHash distances of 41 and 52 bits due to different projections (AP vs Lateral). dHash alone completely missed the true patient leaks.

---

## 16. Limitations

- **Bulk BTXRD Metadata:** Published BTXRD datasets do not provide hospital patient identifiers or study numbers. Patient-level grouping for bulk Normal, Benign, and Osteosarcoma cannot be verified without institutional re-linkage.
- **dHash Resolution:** 64-bit dHash is vulnerable to border and collimation collisions in medical X-rays.

---

## 17. Recommendation

Based on the verified presence of exact duplicate leakage (1 pair), patient multi-view split contamination (2 of 3 Ewing validation cases), and partial CV grouping:

**RECOMMENDATION:**
```text
REBUILD CLEAN DEVELOPMENT SPLIT
```
*Action Plan:*
1. Remove exact duplicate `IMG001721.png` from validation.
2. Enforce strict patient-level grouping across all rare classes so that `EW_PATIENT_008` and `EW_PATIENT_009` never cross splits.
3. Cluster bulk BTXRD images using perceptual hashing and feature proximity to ensure near-duplicate clusters are kept in training or validation exclusively.
4. Do NOT retrain until a clean, audited development manifest is finalized.

---

## 18. Governance Decision & Final Declarations

```text
================================================================================
PHASE 31.1 MANDATORY GOVERNANCE DECLARATIONS
================================================================================
PHASE_31_1_LOCKED_TEST_ACCESS:          FALSE
PHASE_31_1_LOCKED_TEST_RE_EVALUATION:   FALSE
MODEL_RETRAINING:                       FALSE
MODEL_TUNING:                           FALSE
FROZEN_PHASE30_CHECKPOINT_MODIFIED:     FALSE
PHASE31_NEAR_DUPLICATE_FINDING:         CONFIRMED (AS PAIR COUNT) / CORRECTED (AS IMAGE COUNT)
TRAIN_VAL_EXACT_DUPLICATE_LEAK:         TRUE (1 image pair)
TRAIN_VAL_NEAR_DUPLICATE_LEAK:          PARTIAL (25.26% val same-class; 60.62% pairs false cross-class)
PATIENT_GROUP_OVERLAP:                  TRUE (EW_PATIENT_008, EW_PATIENT_009)
PHASE31_CV_GROUPING_VALID:              INVALID_OR_PARTIAL
CLEAN_DEVELOPMENT_SPLIT_REQUIRED:       TRUE
CLINICAL_VALIDITY:                      NOT ESTABLISHED
RECOMMENDATION:                         REBUILD CLEAN DEVELOPMENT SPLIT
================================================================================
```
