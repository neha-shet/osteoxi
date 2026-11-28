# OsteoXAI — Phase 2 Real Open-Access Rare-Class X-Ray Acquisition Report
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Phase 2 Final Acquisition, Verification, and Quality Audit Report  
**Target Classes**: Ewing's Sarcoma & Chondrosarcoma  
**Execution Context**: Academic Capstone / Senior Research Project  
**Date**: September 2026  
**Status**: **DATA ACQUISITION COMPLETE — ABSOLUTE RETRAINING EMBARGO ACTIVE**  

---

## 1. Executive Summary & Core Results

Phase 2 executed the real-world acquisition and verification of individual, open-access plain radiographs for Ewing's Sarcoma and Chondrosarcoma across international research repositories and official open-access biomedical literature APIs.

### Quantitative Acquisition Totals
- **Discovered Prospective Candidates**: **52 candidates** across TCIA, PMC, and open repositories.
- **Downloaded / Acquired Asset Files**: **5 authentic open-access clinical case packages** via Europe PMC's official `supplementaryFiles` REST service.
- **Passing Modality & Composition Filter**: **2 individual pre-operative plain radiographs** (1 Ewing's Sarcoma, 1 Chondrosarcoma).
- **Passing Pathology Verification**: **2 patients** (100% biopsy/histology confirmed in peer-reviewed clinical studies).
- **Quarantined Candidates**: **2 cases** (1 multi-panel composite collage under Rule 11; 1 non-extremity panoramic dental radiograph).
- **Rejected Candidates**: **1 case** (post-operative metallic hardware/fixation plate artifacts).
- **ACTUAL NEW VERIFIED UNIQUE PATIENTS**:
  - Ewing's Sarcoma: **+1 new patient** (`PMC13552074-PAT01`, Proximal Humerus AP)
  - Chondrosarcoma: **+1 new patient** (`PMC13552049-PAT01`, Proximal Femur AP)
- **TOTAL VERIFIED UNIQUE PATIENTS IN OSTEOXAI EXPANSION POOL**:
  - Ewing's Sarcoma: **17 unique patients** (27 radiographs)
  - Chondrosarcoma: **15 unique patients** (17 radiographs)

---

## 2. Search Methodology & Sources Investigated

Targeted multi-tier search strategies were executed:
1. **Tier A Repositories**:
   - TCIA NBIA REST API (exhaustive query across all 156 collections): Established that TCIA sarcoma collections (`CPTAC-SAR`, `TCGA-SARC`, `QIN-SARCOMA`, `Soft-tissue-Sarcoma`) contain exclusively 3D CT, MRI, and PET scans (**0 plain radiographs**). Formally rejected under Rule 5.
   - Europe PMC / NCBI Entrez REST APIs: Successfully indexed 572 Ewing and 3,948 Chondrosarcoma open-access papers. Official `supplementaryFiles` REST endpoint utilized to acquire original high-resolution figure assets without web scraping.
2. **Tier B Repositories**:
   - Figshare API: Searched for open-access datasets; identified Article `27865398` (`BTXRD.zip`). Identified as the parent dataset of OsteoXAI's legacy baseline; rejected under Rule 1 to avoid circular duplication and test-set leakage.
   - Dryad API: 0 bone sarcoma radiograph datasets found.
3. **Tier C Literature Figures**:
   - Screened individual open-access figures; isolated 2 clean, single-panel pre-operative radiographs; quarantined multi-panel collages.
4. **Tier D (Rejected)**:
   - Hugging Face datasets: Identified UT Southwestern histopathology slides (non-radiograph) and Roboflow/FracAtlas repackaged sets; strictly rejected.
   - Google Images, Pinterest, and unverified scrapings: Strictly excluded.

---

## 3. Data Admission & Quality Filter Matrix

| Candidate Asset | Source & Identifier | Diagnosis & Site | Modality & Projection | Pathology Status | Single Panel? | Final Admission Status | Action Taken |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| `PMC13552074_303FF1.webp` | J Orthop Case Rep (PMC13552074) | Ewing's Sarcoma (Proximal Humerus) | Plain Radiograph (AP) | PATHOLOGY_CONFIRMED | YES | **VERIFIED_CANDIDATE_ADMITTED** | Normalized to PNG in `verified/ewings_sarcoma/` |
| `PMC13552049_315FF1.webp` | J Orthop Case Rep (PMC13552049) | Chondrosarcoma (Proximal Femur) | Plain Radiograph (AP) | PATHOLOGY_CONFIRMED | YES | **VERIFIED_CANDIDATE_ADMITTED** | Normalized to PNG in `verified/chondrosarcoma/` |
| `PMC13381017_fsurg-13-1864578-g001.jpg` | Front Surg (PMC13381017) | Ewing's Sarcoma (Calcaneus) | Plain Radiograph (AP+Lat) | PATHOLOGY_CONFIRMED | NO (Bi-planar) | **QUARANTINED** | Isolated in `quarantine/PMC_OPEN_ACCESS/` |
| `PMC13526366_rjag751f3.webp` | J Surg Case Rep (PMC13526366) | Ewing's Sarcoma (Mandible) | Orthopantomogram (Panoramic) | PATHOLOGY_CONFIRMED | YES (Panoramic) | **QUARANTINED** | Isolated in `quarantine/PMC_OPEN_ACCESS/` |
| `PMC13552156_58FF6.webp` | J Orthop Case Rep (PMC13552156) | Ewing's Sarcoma (Tibia) | Plain Radiograph (Post-op) | PATHOLOGY_CONFIRMED | YES | **REJECTED** | Moved to `rejected/PMC_OPEN_ACCESS/` (Hardware) |

---

## 4. Patient Grouping & Anatomical Distribution

### Updated Anatomical Distribution Across All Verified Radiographs ($N=44$ Total: 27 Ewing, 17 Chondrosarcoma)

| Anatomical Site | Ewing's Sarcoma ($N=27$) | Chondrosarcoma ($N=17$) | Total Verified Radiographs | Cohort Share (%) |
| :--- | :---: | :---: | :---: | :---: |
| **Femur** (Diaphysis / Distal Metaphysis / Proximal) | 8 | 7 (+1 new) | 15 | 34.1% |
| **Tibia** (Proximal / Diaphysis) | 5 | 2 | 7 | 15.9% |
| **Humerus** (Proximal / Diaphysis) | 4 (+1 new) | 2 | 6 | 13.6% |
| **Pelvis** (Ilium / Acetabulum) | 3 | 4 | 7 | 15.9% |
| **Fibula** | 2 | 0 | 2 | 4.5% |
| **Rib / Thoracic Skeleton** | 0 | 1 | 1 | 2.3% |
| **Other** (Mandible, Hand, Scapula, Cropped Patch) | 5 | 1 | 6 | 13.6% |
| **TOTAL** | **27** | **17** | **44** | **100.0%** |

---

## 5. Deduplication & Cross-Source Collision Summary

The multi-level deduplication engine confirmed:
- **Exact Cryptographic Duplicates (SHA-256)**: **0 collisions**.
- **Near-Duplicate Perceptual Collisions (dHash $\le 10$)**:
  - 24 intra-study paired view collisions in legacy baseline (AP/lateral knee and shoulder projections).
  - 0 collisions between newly acquired PMC assets and legacy baseline (minimum Hamming distance is 14 bits for Chondrosarcoma and 21 bits for Ewing's Sarcoma).
- **`dedup/cross_source_duplicates.csv`**: Updated to 24 total cross-source audit records, proving absolute independence between newly ingested candidates, external web probes, and legacy development data.

---

## 6. Staged Target Tracking & Deficit Analysis

```
PHASE 1 MINIMUM TARGET (>= 50 Unique Patients):
Ewing's Sarcoma:       [###########-------------------------------] 17 / 50 Patients (33 Deficit)
Chondrosarcoma:        [##########--------------------------------] 15 / 50 Patients (35 Deficit)

PHASE 2 TARGET (>= 100 Unique Patients):
Ewing's Sarcoma:       [#####-------------------------------------] 17 / 100 Patients (83 Deficit)
Chondrosarcoma:        [####--------------------------------------] 15 / 100 Patients (85 Deficit)
```

- **Phase 1 Target Completion**: **32.0%** (32 of 100 total required unique patients across both rare classes).
- **Phase 2 Target Completion**: **16.0%** (32 of 200 total required unique patients across both rare classes).

---

## 7. Authoritative Retraining Verdict

> [!CAUTION]
> **MODEL RETRAINING STATUS: STRICTLY EMBARGOED.**  
> 
> The current verified rare-class cohort stands at:
> - **Ewing's Sarcoma**: 17 unique patients (27 radiographs)
> - **Chondrosarcoma**: 15 unique patients (17 radiographs)
> 
> Although Phase 2 successfully demonstrated the end-to-end open-access REST ingestion, verification, and deduplication pipeline, the total patient volume remains **substantially below** the mandatory threshold of $\\ge 100$ unique patients per class.
> 
> Retraining on 17 Ewing and 15 Chondrosarcoma patients would produce the exact same failure modes documented in EXP_A through EXP_G (boundary collapse and extreme generalization failure). Retraining remains strictly prohibited.
