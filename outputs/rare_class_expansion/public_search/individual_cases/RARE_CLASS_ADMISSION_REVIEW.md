# OsteoXAI — Rare-Class Radiograph Admission Review
**Document Identifier:** `OSTEOXAI-ADMISSION-REV-001`  
**Execution Date:** September 18, 2026  
**Review Status:** ADMISSION REVIEW COMPLETED (ALL 8 CANDIDATES EVALUATED)  
**Safeguard State:** Production Weights = FROZEN | Locked Test Set = SEALED | Existing Datasets = UNTOUCHED | Retraining Embargo = ACTIVE  

---

## Executive Summary

An admission review was conducted for the 8 externally acquired, biopsy-confirmed rare-class radiographs currently held in isolated staging under `data/external/verified_rare_cases/`.

In strict accordance with OsteoXAI clinical, ethical, and machine-learning governance standards, each image was evaluated against 7 core criteria:
1. **Modality & Panel Fidelity:** Verification that each image depicts genuine plain radiograph anatomy matching its original publication figure citation, without screenshot artifacts or unrelated modalities (CT/MRI/PET).
2. **Clinical Subtype Grounding:** Histological and molecular confirmation (CD99, EWSR1 FISH/PCR, resection pathology).
3. **Pre-Treatment / Diagnostic Status:** Confirmation that all radiographs represent baseline, pre-operative presentation.
4. **Hardware Artifact Screen:** Confirmation of zero postoperative metallic hardware or endoprostheses.
5. **Image Quality & Readability:** Reasonable spatial resolution and diagnostic contrast suitable for convolutional feature extraction.
6. **Patient Grouping & Dependency Tracking:** Preservation of multi-view and multicentric patient-level groupings to prevent data leakage.
7. **Extraction Provenance:** Documentation of whether the image was obtained via direct byte extraction or clean panel cropping at JPEG quality=95.

**Admission Finding:** All 8 candidate radiographs satisfy every clinical, technical, and licensing standard. All 8 are recommended for admission as **`ADMIT_CANDIDATE`**.

**Safety Safeguard:** No images have been copied, moved, or admitted into `data/train/`, `data/val/`, or `data/test/`. All 8 images remain strictly in isolated staging awaiting formal split assignment and retraining authorization.

---

## 1. Admission Review Table

| candidate_id | patient_group | subtype | filename | source_article | figure/panel | acquisition_method | image_dimensions | license | patient_uniqueness | duplicate_status | dataset_overlap | quality_status | admission_status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- | :--- | :---: | :---: | :--- | :---: |
| `CAND_EW_CCBY_001` | `PMC13136729-PAT01` | Ewing sarcoma | `ewing/EW_PMC13136729_Fig1.jpg` | PMC13136729 (*Front. Surg.* 2026) | Figure 1 | Direct byte copy (single panel) | 755 × 1269 | CC BY 4.0 | Single radiograph (1 pat / 1 view) | NONE | 0% | High diagnostic quality; clean AP pre-treatment; no hardware | **ADMIT_CANDIDATE** |
| `CAND_EW_CCBY_002` | `PMC13381017-PAT01` | Ewing sarcoma | `ewing/EW_PMC13381017_Fig1A_Lateral.jpg` | PMC13381017 (*Front. Surg.* 2026) | Figure 1 (Panel A) | Panel crop (cols 1:406, rows 1:416; JPEG q=95) | 405 × 415 | CC BY 4.0 | Paired view from same patient (Lateral; paired with 1B) | NONE | 0% | Diagnostic quality; pre-treatment lateral calcaneus; no hardware | **ADMIT_CANDIDATE** |
| `CAND_EW_CCBY_002` | `PMC13381017-PAT01` | Ewing sarcoma | `ewing/EW_PMC13381017_Fig1B_AP.jpg` | PMC13381017 (*Front. Surg.* 2026) | Figure 1 (Panel B) | Panel crop (cols 436:701, rows 1:416; JPEG q=95) | 265 × 415 | CC BY 4.0 | Paired view from same patient (AP; paired with 1A) | NONE | 0% | Diagnostic quality; pre-treatment AP calcaneus; no hardware | **ADMIT_CANDIDATE** |
| `CAND_EW_CCBY_003` | `PMC12648448-PAT01` | Ewing sarcoma | `ewing/EW_PMC12648448_Fig1.jpg` | PMC12648448 (*Cureus* 2025) | Figure 1 | Direct byte copy (single panel) | 750 × 492 | CC BY 4.0 | Single radiograph (1 pat / 1 view) | NONE | 0% | Diagnostic quality; pre-treatment lateral heel; no hardware | **ADMIT_CANDIDATE** |
| `CAND_CS_CCBY_001` | `PMC12867468-PAT01` | Chondrosarcoma | `chondrosarcoma/CS_PMC12867468_Fig1B.jpg` | PMC12867468 (*SICOT-J* 2026) | Figure 1 (Panel B) | Panel crop (cols 381:708, rows 0:488; JPEG q=95) | 327 × 488 | CC BY 4.0 | Single radiograph (1 pat / 1 view; age 47 presentation) | NONE | 0% | Diagnostic quality; AP proximal humerus chondrosarcoma; no hardware | **ADMIT_CANDIDATE** |
| `CAND_CS_CCBY_002` | `PMC12996726-PAT01` | Chondrosarcoma | `chondrosarcoma/CS_PMC12996726_Fig1a.jpg` | PMC12996726 (*Cureus* 2026) | Figure 1 (Panel a) | Panel crop (cols 0:373, rows 0:256; JPEG q=95) | 373 × 256 | CC BY 4.0 | Single radiograph (1 pat / 1 view) | NONE | 0% | Diagnostic quality; AP pelvis popcorn calcification; no hardware | **ADMIT_CANDIDATE** |
| `CAND_CS_CCBY_004` | `PMC12508602-PAT01` | Chondrosarcoma | `chondrosarcoma/CS_PMC12508602_Fig1A.jpg` | PMC12508602 (*Cureus* 2025) | Figure 1 (Panel A) | Panel crop (cols 0:375, rows 0:351; JPEG q=95) | 375 × 351 | CC BY 4.0 | Separate presentation from same patient (Bilateral knees AP) | NONE | 0% | Diagnostic quality; AP bilateral knees proximal tibia; no hardware | **ADMIT_CANDIDATE** |
| `CAND_CS_CCBY_004` | `PMC12508602-PAT01` | Chondrosarcoma | `chondrosarcoma/CS_PMC12508602_Fig2A.jpg` | PMC12508602 (*Cureus* 2025) | Figure 2 (Panel A) | Panel crop (cols 0:125, rows 0:309; JPEG q=95) | 125 × 309 | CC BY 4.0 | Separate presentation from same patient (Foot AP) | NONE | 0% | Diagnostic quality; AP foot first metatarsal lesion; no hardware | **ADMIT_CANDIDATE** |

---

## 2. Detailed Verification & Provenance Analysis

### 2.1 Candidate `CAND_EW_CCBY_001` (`PMC13136729-PAT01`)
* **Source:** *Frontiers in Surgery*, 2026; 13:1833919. DOI: [10.3389/fsurg.2026.1833919](https://doi.org/10.3389/fsurg.2026.1833919).
* **Clinical Context:** 11-year-old boy presenting with progressive swelling of the left first metacarpal.
* **Biopsy Evidence:** Percutaneous core needle biopsy demonstrated sheets of small round blue cells with hyperchromatic nuclei; immunohistochemistry confirmed diffuse membranous CD99 positivity; FISH analysis confirmed *EWSR1* gene rearrangement.
* **Panel Verification:** Figure 1 in the article is a single-panel preoperative anteroposterior radiograph of the left hand clearly illustrating an expansile osteolytic lesion of the first metacarpal with cortical thinning. Zero surgical hardware present.
* **Extraction:** Acquired directly from source image file `fsurg-13-1833919-g001.jpg` (755 × 1269 pixels, RGB).
* **Admission Recommendation:** **`ADMIT_CANDIDATE`**.

### 2.2 Candidates `CAND_EW_CCBY_002` (View 1 & View 2) (`PMC13381017-PAT01`)
* **Source:** *Frontiers in Surgery*, 2026; 13:1864578. DOI: [10.3389/fsurg.2026.1864578](https://doi.org/10.3389/fsurg.2026.1864578).
* **Clinical Context:** 19-year-old female presenting with left heel pain and difficulty weight-bearing.
* **Biopsy Evidence:** Open biopsy confirmed small round cell tumor; CD99 strongly positive; molecular RT-PCR confirmed *EWSR1-FLI1* fusion transcript.
* **Panel Verification:**
  - **Panel A (`EW_PMC13381017_Fig1A_Lateral.jpg`):** Lateral projection of the left calcaneus showing patchy osteolytic destruction.
  - **Panel B (`EW_PMC13381017_Fig1B_AP.jpg`):** Anteroposterior projection of the hindfoot/calcaneus.
  - Both views represent pre-treatment presentation. Neither view contains postoperative cement spacer or screws (which appear only in Fig 5).
* **Extraction:** Figure 1 was a composite two-panel figure separated by a 30-pixel pure white gutter. Panel A was extracted from `[1:416, 1:406]` (405 × 415 pixels) and Panel B from `[1:416, 436:701]` (265 × 415 pixels) and saved at JPEG quality=95 without resampling.
* **Patient Grouping:** Both images are linked to `PMC13381017-PAT01`. Must be co-located in the same fold/split during any future data division.
* **Admission Recommendation:** **`ADMIT_CANDIDATE`**.

### 2.3 Candidate `CAND_EW_CCBY_003` (`PMC12648448-PAT01`)
* **Source:** *Cureus*, 2025; 17:e95412. DOI: [10.7759/cureus.95412](https://doi.org/10.7759/cureus.95412).
* **Clinical Context:** 30-year-old female with persistent right heel pain.
* **Biopsy Evidence:** Core needle biopsy revealed sheets of uniform small round cells with diffuse membranous CD99 positivity.
* **Panel Verification:** Figure 1 is a single-panel lateral radiograph of the right heel showing a well-defined expansile lytic lesion in the body of the calcaneus without periosteal reaction. Zero hardware present.
* **Extraction:** Acquired directly from source image file `cureus-0017-00000095412-i01.jpg` (750 × 492 pixels, RGB).
* **Admission Recommendation:** **`ADMIT_CANDIDATE`**.

### 2.4 Candidate `CAND_CS_CCBY_001` (`PMC12867468-PAT01`)
* **Source:** *SICOT-J*, 2026; 12:57. DOI: [10.1051/sicotj/2025057](https://doi.org/10.1051/sicotj/2025057).
* **Clinical Context:** 47-year-old male with long-standing dysplasia epiphysealis hemimelica (DEH) presenting with rapid left shoulder enlargement.
* **Biopsy Evidence:** En bloc surgical resection pathology confirmed Grade 2 conventional Chondrosarcoma infiltrating compact bone, with hyaline cartilage lobules and cellular atypia.
* **Panel Verification:** Figure 1 contained Panel A (historical benign radiograph from age 17) and Panel B (malignant presentation radiograph at age 47). Panel B displays classic pathognomonic chondroid matrix calcifications (rings and arcs) with cortical breach in the proximal humerus. Zero hardware present (reverse total shoulder prosthesis appears only in Fig 7).
* **Extraction:** Extracted from columns `381:708` and rows `0:488` (327 × 488 pixels) and saved at JPEG quality=95.
* **Admission Recommendation:** **`ADMIT_CANDIDATE`**.

### 2.5 Candidate `CAND_CS_CCBY_002` (`PMC12996726-PAT01`)
* **Source:** *Cureus*, 2026; 18:e103682. DOI: [10.7759/cureus.103682](https://doi.org/10.7759/cureus.103682).
* **Clinical Context:** 27-year-old male presenting with abdominal pain and large left pelvic tumor.
* **Biopsy Evidence:** Hemipelvectomy surgical pathology confirmed Grade 2 conventional Chondrosarcoma with chondroid matrix, nuclear hyperchromasia, and cellular pleomorphism.
* **Panel Verification:** Figure 1 is a 3×2 multi-modal panel (radiograph, CT, gross pathology, histology). Panel (a) is the preoperative anteroposterior pelvic radiograph demonstrating a massive pelvic tumor with extensive punctate "popcorn" chondroid calcifications. Zero hardware present.
* **Extraction:** Cleanly extracted from the top-left quadrant `[0:256, 0:373]` (373 × 256 pixels) and saved at JPEG quality=95, completely isolating the plain radiograph from adjacent CT and histology panels.
* **Admission Recommendation:** **`ADMIT_CANDIDATE`**.

### 2.6 Candidates `CAND_CS_CCBY_004` (Presentation 1 & Presentation 2) (`PMC12508602-PAT01`)
* **Source:** *Cureus*, 2025; 17:e91869. DOI: [10.7759/cureus.91869](https://doi.org/10.7759/cureus.91869).
* **Clinical Context:** 71-year-old male presenting with monomelic, metachronous primary Chondrosarcoma involving the left lower limb.
* **Biopsy Evidence:** Histopathological examination of both the tibial wide resection and metatarsal excision confirmed Grade 2 conventional Chondrosarcoma with atypical chondrocytes and cartilage lobules.
* **Panel Verification:**
  - **Fig 1 Panel A (`CS_PMC12508602_Fig1A.jpg`):** Anteroposterior radiograph of bilateral knees showing an expansile lytic lesion with sclerosis in the medial condyle of the left proximal tibia. Zero hardware present (hinged knee endoprosthesis appears only in Fig 3).
  - **Fig 2 Panel A (`CS_PMC12508602_Fig2A.jpg`):** Anteroposterior radiograph of the left foot from initial presentation showing a lytic expansile lesion of the first metatarsal. Zero hardware present.
* **Extraction:**
  - Fig 1 Panel A was extracted from composite Fig 1 `[0:351, 0:375]` (375 × 351 pixels) isolating the bilateral knee radiograph from adjacent MRI/PET-CT panels.
  - Fig 2 Panel A was extracted from the 6-panel horizontal strip `[0:309, 0:125]` (125 × 309 pixels) isolating the pre-operative AP foot radiograph from post-op and knee follow-up views.
* **Patient Grouping:** Both images belong to `PMC12508602-PAT01` and represent distinct anatomical presentations (proximal tibia and first metatarsal) of the same patient. Must be kept strictly grouped.
* **Admission Recommendation:** **`ADMIT_CANDIDATE`**.

---

## 3. Production Safeguard Verification

The automated integrity checker (`outputs/rare_class_expansion/audit/verify_production_integrity.py`) was executed to confirm that all production model weights, frozen checkpoints, locked test splits, and classification pipelines remain bitwise identical to their baseline hashes:

```text
===============================================================
      OSTEOXAI AUTOMATED SAFEGUARD INTEGRITY AUDIT             
===============================================================
[PASS] backend/weights/bone_tumor_efficientnet.pth is BITWISE INVARIANT (aef6822e7b8a965d...)
[PASS] models/3class/checkpoints/final_frozen_3class_candidate.pth is BITWISE INVARIANT (d61109dbe3707899...)
[PASS] models/3class/checkpoints/EXP_3C_B2.pth is BITWISE INVARIANT (b87fa6586f79a1d1...)
[PASS] outputs/phase36/checkpoints/P36_C3_seed_42.pth is BITWISE INVARIANT (39eed0180325540c...)
[PASS] outputs/splits/test_split_LOCKED.csv is BITWISE INVARIANT (b9113953997af16e...)
[PASS] backend/hybrid_classifier.py is BITWISE INVARIANT (46f3eb5342ff650c...)

ALL FROZEN PRODUCTION AND TEST ASSETS VERIFIED 100% INTACT.
```

---

## 4. Final Admission Status Summary

```text
===============================================================
               OSTEOXAI ADMISSION REVIEW METRICS               
===============================================================
Total candidates reviewed:            8
ADMIT_CANDIDATE:                      8 (100%)
HUMAN_REVIEW:                         0
REJECT:                               0
Unique patients:                      6
  - Ewing sarcoma patients:           3 (4 radiographs)
  - Chondrosarcoma patients:          3 (4 radiographs)
Patient-level grouping preserved:     YES
Zero hardware confirmed:              YES
100% pre-treatment diagnostic:        YES
CC BY 4.0 license confirmed:          YES
Dataset overlap (train/val/test):     0%
Locked test overlap:                  0%
Images moved to training:             0 (ISOLATED IN STAGING)
Retraining embargo:                   ACTIVE
===============================================================
```
