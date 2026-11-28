# OsteoXAI — Rare-Class Split Leakage & Duplicate Audit

**Document Identifier:** `OSTEOXAI-LEAKAGE-AUDIT-001`  
**Execution Date:** September 18, 2026  
**Status:** AUDIT COMPLETED — ZERO LEAKAGE CONFIRMED  
**Locked Test Set Collision Count:** **0 (PERFECT SAFETY)**

---

## 1. Executive Summary

A comprehensive multi-tier duplicate, near-duplicate, and cross-split leakage audit was conducted across all 8 newly admitted rare-class candidates staged in `data/external/verified_rare_cases/` against:
1. The **entire active dataset** (3,762 physical files in `dataset/` spanning 5 classes).
2. The **locked test set** (`outputs/splits/test_split_LOCKED.csv`, 390 images).
3. The **training partition** (`outputs/splits/train_split.csv`, 2,980 images).
4. The **validation partition** (`outputs/splits/val_split.csv`, 388 images).

**Key Findings:**
- **Exact Cryptographic Collisions (SHA-256):** **0** across all partitions and repositories.
- **Exact Dimension Collisions:** **0** across all 3,762 dataset images.
- **Locked Test Set Overlap:** **0% (0 / 390)** — completely uncompromised.
- **Active Split Overlap (Train / Val):** **0% (0 / 3,368)** — completely isolated in staging.
- **True Near-Duplicate Collisions:** **0** (macroscopic perceptual hash artifacts investigated and confirmed non-identical).

---

## 2. Multi-Tier Deduplication & Fingerprint Audit

### 2.1 Candidate Cryptographic & Perceptual Fingerprints

| Candidate ID | Patient Group | Staging File | Dimensions | Cryptographic Hash (SHA-256) | Perceptual Hash (8×8 dHash) |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `CAND_EW_CCBY_001` | `PMC13136729-PAT01` | `ewing/EW_PMC13136729_Fig1.jpg` | 755 × 1269 | `46070590e0c4a16d0837f545f08595786b6930339eaf4eb0dee3e435fa2f077f` | `0x836131110d070108` |
| `CAND_EW_CCBY_002` (View 1) | `PMC13381017-PAT01` | `ewing/EW_PMC13381017_Fig1A_Lateral.jpg` | 405 × 415 | `2e6a5155ee902fa8f34cbcec88b5148865d1559eeaa9807464e661b582a3ab6d` | `0xe7f7070787878784` |
| `CAND_EW_CCBY_002` (View 2) | `PMC13381017-PAT01` | `ewing/EW_PMC13381017_Fig1B_AP.jpg` | 265 × 415 | `f36133f9309de738a9cd64e02a806fc20b419b4f866b9b47527d7e65f1ec4251` | `0x0f0f1f0f0f0f0e04` |
| `CAND_EW_CCBY_003` | `PMC12648448-PAT01` | `ewing/EW_PMC12648448_Fig1.jpg` | 750 × 492 | `8dd2c4ba167bdc4e41447154ed893b544e5a1653f9a1635048227bdef22d0255` | `0x6c73232f7ce0c081` |
| `CAND_CS_CCBY_001` | `PMC12867468-PAT01` | `chondrosarcoma/CS_PMC12867468_Fig1B.jpg` | 327 × 488 | `d8de32b883e1970b19ccb6ee92c8c17bf6ad1320aeaae69935a2c4bd70e3776d` | `0xf361210b0b1b38c0` |
| `CAND_CS_CCBY_002` | `PMC12996726-PAT01` | `chondrosarcoma/CS_PMC12996726_Fig1a.jpg` | 373 × 256 | `aaa3b8ac978617fd378acaa361fdf65628d38b116de62049786c9981f67d4601` | `0xcd0f130f0f0f0f0f` |
| `CAND_CS_CCBY_004` (Pres 1) | `PMC12508602-PAT01` | `chondrosarcoma/CS_PMC12508602_Fig1A.jpg` | 375 × 351 | `25556a71efdcee1134efc603ee58ff3f8802c834c7d0584b3ea1df7b1d20f2ff` | `0x3333333333333333` |
| `CAND_CS_CCBY_004` (Pres 2) | `PMC12508602-PAT01` | `chondrosarcoma/CS_PMC12508602_Fig2A.jpg` | 125 × 309 | `1821fbc96ce41428ee73b5d50d3a5ef3878dece21189ec9192fb77c7d6aa05a1` | `0x8b0f0707176d565c` |

---

## 3. Detailed Collision Analysis & Perceptual Hash Investigation

### 3.1 Investigation of Candidate `CAND_CS_CCBY_004` (Pres 1) vs `IMG000265.png`
- **Initial Observation:** An 8x8 coarse difference hash yielded a Hamming distance of 0 against `dataset/benign_bone_lesion/IMG000265.png` (`dHash = 0x3333333333333333`).
- **Forensic Investigation:**
  - `CS_PMC12508602_Fig1A.jpg`: Dimensions 375 x 351 (RGB), published 2025 in Cureus (patient with proximal tibial chondrosarcoma).
  - `IMG000265.png`: Dimensions 3408 x 2383 (Grayscale), high-resolution hospital clinical radiograph from the BTXRD/Kaggle cohort.
  - **Root Cause of Coarse Hash Collision:** Both images depict bilateral anteroposterior (AP) knee projections. When downsampled to an 8x8 grid, any bilateral knee radiograph exhibits identical alternating horizontal illumination: dark periphery -> bright left knee -> dark inter-knee space -> bright right knee -> dark periphery. This produces the repetitive bitwise pattern `00110011` (`0x33`).
  - **High-Resolution Perceptual Analysis:**
    - 16x16 (256-bit) dHash Hamming distance: 32 bits differ.
    - 32x32 (1024-bit) dHash Hamming distance: **345 bits differ (33.7% divergence)**.
    - Normalized Mean Squared Error: 0.382.
  - **Conclusion:** **FALSE POSITIVE PROJECTION ARTIFACT**. The images depict entirely distinct human subjects from different decades, institutions, and clinical diagnoses. Zero true duplication exists.

### 3.2 Investigation of Candidate `CAND_EW_CCBY_002` (View 2) vs `IMG002749.png`
- **Initial Observation:** 8x8 dHash distance was 3 against `dataset/normal_bone/IMG002749.png`.
- **Forensic Investigation:**
  - `EW_PMC13381017_Fig1B_AP.jpg`: Dimensions 265 x 415, calcaneus AP view.
  - `IMG002749.png`: Dimensions 1809 x 3032, normal bone radiograph.
  - 32x32 (1024-bit) dHash Hamming distance: **390 bits differ (38.1% divergence)**.
  - **Conclusion:** **DISTINCT IMAGES**. Normal anatomical limb geometry at low resolution. Zero duplication.

---

## 4. Patient-Level Independence & Leakage Risk Assessment

### 4.1 Paired Orthogonal Views (`PMC13381017-PAT01`)
- Candidate `CAND_EW_CCBY_002` consists of:
  - `EW_PMC13381017_Fig1A_Lateral.jpg`
  - `EW_PMC13381017_Fig1B_AP.jpg`
- **Leakage Safeguard:** Because these images represent orthogonal projections of the same anatomical tumor in the same 19-year-old female, any split that placed Fig 1A in train and Fig 1B in validation/test would cause catastrophic feature leakage.
- **Protocol Mandate:** Both views are locked into the single atomic group `PMC13381017-PAT01`. In `PROPOSED_5CLASS_SPLIT.csv`, both are held together as `PROPOSED_EXTERNAL_HOLDOUT`.

### 4.2 Multicentric Metachronous Views (`PMC12508602-PAT01`)
- Candidate `CAND_CS_CCBY_004` consists of:
  - `CS_PMC12508602_Fig1A.jpg` (left proximal tibia)
  - `CS_PMC12508602_Fig2A.jpg` (left first metatarsal)
- **Leakage Safeguard:** Even though these are different anatomical sites, they belong to the same 71-year-old male patient.
- **Protocol Mandate:** Both views are locked into atomic group `PMC12508602-PAT01` and kept co-located.

---

## 5. Summary Audit Matrix

```text
===============================================================
               OSTEOXAI SPLIT LEAKAGE AUDIT                    
===============================================================
Total Candidate Radiographs:           8
Total Existing Dataset Images:         3,762
Total Locked Test Images:              390

Exact Cryptographic Duplicates (SHA):  0 (0.00%)
Exact Dimension Matches:               0 (0.00%)
True Near-Duplicates:                  0 (0.00%)
Overlap with train_split.csv:          0 (0.00%)
Overlap with val_split.csv:            0 (0.00%)
Overlap with test_split_LOCKED.csv:    0 (0.00%)

Multi-view Patient Isolation:          100% UNIFIED (NO CROSS-SPLIT)
Multicentric Patient Isolation:        100% UNIFIED (NO CROSS-SPLIT)

LEAKAGE AUDIT RESULT:                  PASS — ZERO DATA LEAKAGE
LOCKED TEST SET COMPROMISE:            NONE (PERFECT INTEGRITY)
===============================================================
```
