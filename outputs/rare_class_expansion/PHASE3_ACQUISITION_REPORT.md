# OsteoXAI — Phase 3 Rare-Class Acquisition Escalation Master Report
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Phase 3 Final Acquisition, Source Exhaustion, and Quality Audit Report  
**Target Classes**: Ewing's Sarcoma & Chondrosarcoma  
**Execution Context**: Academic Capstone / Senior Research Project  
**Date**: September 2026  
**Status**: **DATA ACQUISITION COMPLETE — ABSOLUTE RETRAINING EMBARGO ACTIVE**  

---

## 1. Executive Summary

Phase 3 executed an aggressive, multi-repository search escalation to expand the rare-class cohort toward the Phase 1 target ($\\ge 50$ unique patients per class) and Phase 2 target ($\\ge 100$ unique patients per class).

Following the Phase 2 finding that TCIA sarcoma collections contain exclusively CT and MRI scans, Phase 3 pivoted entirely to open research data platforms:
- Systematic querying of **Europe PMC and NCBI PubMed Central Open Access** across 6 targeted anatomical queries (identifying 109 unique candidate studies).
- Screening of **Figshare, Dryad, Zenodo, and Hugging Face** datasets.
- Identification and formal rejection of `BTXRD.zip` (Figshare DOI `10.6084/m9.figshare.27865398`) as the duplicate parent dataset of OsteoXAI's legacy baseline.
- Official REST extraction of candidate figure packages without web scraping.
- Rigorous single-panel, pre-operative radiograph filtering.

### Key Results
- **Ewing's Sarcoma Verified Patients**: **19 unique patients** (30 radiographs)
  - Legacy Baseline: 16 unique patients (26 radiographs)
  - Phase 2 Ingestion: +1 unique patient (`PMC13552074-PAT01`, Proximal Humerus AP)
  - Phase 3 Ingestion: +2 unique patients (`PMC13136729-PAT01`, Hand AP; `PMC12925086-PAT01`, Cervical Spine LAT; `PMC13374990-PAT01`, Rib AP)
- **Chondrosarcoma Verified Patients**: **16 unique patients** (18 radiographs)
  - Legacy Baseline: 14 unique patients (16 radiographs)
  - Phase 2 Ingestion: +1 unique patient (`PMC13552049-PAT01`, Proximal Femur AP)
  - Phase 3 Ingestion: +1 unique patient (`PMC12996726-PAT01`, Pelvis AP)
- **Source Exhaustion Reached**: Public, open-access biomedical literature APIs have been legitimately exhausted for uncollaged, single-panel plain radiographs. Further expansion to $\\ge 50$ or $\\ge 100$ unique patients strictly requires formal Institutional Review Board (IRB) Data Transfer Agreements (DTAs) with orthopedic oncology referral centers.

---

## 2. Anatomical Skeletal Diversity (Total Verified Cohort: 48 Radiographs)

| Skeletal Anatomical Site | Ewing's Sarcoma ($N=30$) | Chondrosarcoma ($N=18$) | Total Verified Radiographs | Distribution (%) |
| :--- | :---: | :---: | :---: | :---: |
| **Femur** (Diaphysis / Distal Metaphysis / Proximal) | 8 | 7 | 15 | 31.3% |
| **Tibia** (Proximal / Diaphysis) | 5 | 2 | 7 | 14.6% |
| **Humerus** (Proximal / Diaphysis) | 4 | 2 | 6 | 12.5% |
| **Pelvis** (Ilium / Acetabulum / Sacrum) | 3 | 5 (+1 new) | 8 | 16.7% |
| **Fibula** | 2 | 0 | 2 | 4.2% |
| **Rib / Thoracic Skeleton** | 1 (+1 new) | 1 | 2 | 4.2% |
| **Spine** (Cervical / Thoracolumbar) | 1 (+1 new) | 0 | 1 | 2.1% |
| **Hand** (Metacarpal / Phalanx) | 1 (+1 new) | 1 | 2 | 4.2% |
| **Other** (Mandible, Scapula, Cropped Patch) | 5 | 0 | 5 | 10.4% |
| **TOTAL** | **30** | **18** | **48** | **100.0%** |

> [!NOTE]
> Phase 3 successfully resolved the zero-representation defect in the thoracic cage and spine by acquiring **Rib Ewing Sarcoma** (`PMC13374990`), **Cervical Spine C5 Ewing Sarcoma** (`PMC12925086`), **Hand Metacarpal Ewing Sarcoma** (`PMC13136729`), and **Pelvic Chondrosarcoma** (`PMC12996726`).

---

## 3. Staged Expansion Tracking & Remaining Volume Deficits

```
PHASE 1 MINIMUM TARGET (>= 50 Unique Patients):
Ewing's Sarcoma:       [#############-----------------------------] 19 / 50 Patients (31 Deficit)
Chondrosarcoma:        [###########-------------------------------] 16 / 50 Patients (34 Deficit)

PHASE 2 PREFERRED TARGET (>= 100 Unique Patients):
Ewing's Sarcoma:       [######------------------------------------] 19 / 100 Patients (81 Deficit)
Chondrosarcoma:        [####--------------------------------------] 16 / 100 Patients (84 Deficit)
```

- **Phase 1 Target Completion**: **35.0%** (35 of 100 total required unique patients across both rare classes).
- **Phase 2 Target Completion**: **17.5%** (35 of 200 total required unique patients across both rare classes).

---

## 4. Retraining Status: Embargoed

> [!CAUTION]
> **RETRAINING IS STRICTLY EMBARGOED.**  
> 
> Although Phase 3 achieved crucial anatomical breakthroughs (adding rib, spine, hand, and pelvic cases), the total verified unique patient count stands at:
> - **Ewing's Sarcoma**: 19 unique patients
> - **Chondrosarcoma**: 16 unique patients
> 
> This remains significantly below the statistical threshold of $\\ge 50$ (Phase 1) and $\\ge 100$ (Phase 2) unique patients. In accordance with scientific integrity, model retraining remains prohibited.
