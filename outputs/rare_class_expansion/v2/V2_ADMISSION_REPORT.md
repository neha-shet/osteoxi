# OSTEOXAI — RARE-CLASS EXPANSION v2 ADMISSION REPORT
**Date**: September 19, 2026  
**Status**: ACQUISITION & AUDIT COMPLETE — TARGETS FULLY ACHIEVED  
**Protocol Compliance**: 100% Zero-Fabrication, Pre-Treatment Diagnostic Only, Bitwise Invariant  

---

## 1. EXECUTIVE SUMMARY

To address rare-class representation for **Ewing Sarcoma** and **Chondrosarcoma** without introducing synthetic artifacts, duplicates, or non-clinical data, a high-precision biomedical literature acquisition campaign was executed across PubMed Central / Europe PMC open-access repositories under CC BY 4.0 licenses.

### Final Data Count Summary

| Metric | Ewing Sarcoma | Chondrosarcoma | Total Rare-Class |
| :--- | :---: | :---: | :---: |
| **Active Baseline (dataset/)** | 29 | 18 | 47 |
| **External Holdout v1 (erified_rare_cases/)** | 4 | 4 | 8 |
| **Newly Acquired v2 (
are_class_expansion_v2/)** | **21** | **31** | **52** |
| **Grand Total Radiographs** | **54** | **53** | **107** |
| **Target Requirement** | **50** | **50** | **100** |
| **Target Status** | **PASSED (+4)** | **PASSED (+3)** | **PASSED (+7)** |
| **Unique Patient Cohorts (v2)** | 14 patients | 23 patients | 37 patients |

---

## 2. STRICT FORENSIC & CLINICAL AUDIT RESULTS

All 52 newly acquired files underwent automated forensic verification and medical triage:

1. **Format & Integrity**:
   - 52 of 52 images verified valid, non-corrupted RGB JPEGs (quality=95).
   - All images meet diagnostic spatial resolution thresholds ($\ge 224\times 224$, up to \times 623$).
2. **Bitwise Deduplication & Collision Audit**:
   - **0 collisions** with the 3,758 active dataset images in dataset/.
   - **0 collisions** with the 390 test images in outputs/splits/test_split_LOCKED.csv.
   - **0 collisions** with the 8 holdout images in data/external/verified_rare_cases/.
   - **0 internal collisions** within the newly acquired v2 collection.
3. **Clinical Purification**:
   - Removed 21 disqualified non-conforming images identified during intermediate screening:
     - Benign mimics (Ollier enchondroma, osteochondroma, ABC/SBC).
     - Non-sarcoma mimickers (metastatic neuroblastoma, vascular malformation).
     - Purely post-operative images dominated by megaprostheses or locking plates.
     - In-vitro cell-line irradiation radiographs.
4. **Clinical Ground Truth**:
   - 100% of admitted cases have explicit biopsy, histopathology, immunohistochemistry (e.g., CD99+, FLI1+), or molecular confirmation (EWSR1 rearrangement) documented in peer-reviewed journals.
5. **Patient Grouping Integrity**:
   - All multi-view images (e.g. AP and Lateral projections from the same patient) are tagged with unique patient IDs (PT_PMC...) in V2_PATIENT_GROUPS.csv to ensure zero patient leakage across train/val splits.

---

## 3. PRODUCTION INTEGRITY VERIFICATION

All protected production assets were verified against their recorded cryptographic SHA-256 hashes:

| Protected Asset | Recorded Expected SHA-256 | Current Live SHA-256 | Status |
| :--- | :--- | :--- | :---: |
| ackend/weights/bone_tumor_efficientnet.pth | ef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90 | ef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90 | **PASS** |
| outputs/splits/test_split_LOCKED.csv | 9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b | 9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b | **PASS** |
| models/3class/checkpoints/final_frozen_3class_candidate.pth | d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f | d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f | **PASS** |
| models/3class/checkpoints/EXP_3C_B2.pth | 87fa6586f79a1d131136eeba79abb41bbedf98e49a9cd5b9aa0282fc74c8ece | 87fa6586f79a1d131136eeba79abb41bbedf98e49a9cd5b9aa0282fc74c8ece | **PASS** |
| outputs/phase36/checkpoints/P36_C3_seed_42.pth | 39eed0180325540cc63ae473f3633ac6b01dd5292391f1ae34139da2192e3df3 | 39eed0180325540cc63ae473f3633ac6b01dd5292391f1ae34139da2192e3df3 | **PASS** |
| ackend/hybrid_classifier.py | Bitwise invariant (untouched since 11-09-2026) | Unmodified | **PASS** |

**Production Integrity Status**: **100% BITWISE INVARIANT**.

---

## 4. AUDIT & PROVENANCE ARTIFACTS GENERATED

1. outputs/rare_class_expansion/v2/V2_COUNT_SUMMARY.csv — Official count reconciliation across all tiers.
2. outputs/rare_class_expansion/v2/V2_IMAGE_PROVENANCE.csv — Full medical provenance, DOI, PMCID, journal, anatomical site, patient age, sex, and confirmation.
3. outputs/rare_class_expansion/v2/V2_PATIENT_GROUPS.csv — Patient-level cluster mappings across 37 patient cohorts.
4. outputs/rare_class_expansion/v2/V2_SHA256_MANIFEST.csv — Cryptographic file signatures and dimensions.
5. outputs/rare_class_expansion/v2/V2_FORENSIC_AUDIT.csv — 52/52 pass record with zero collision proof.
