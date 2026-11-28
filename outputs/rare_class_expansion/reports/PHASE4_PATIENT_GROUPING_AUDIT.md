# Phase 4 Patient Grouping & Multi-View Deduplication Audit
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Audit Target**: Patient-Level vs. Radiograph-Level Accounting & Anatomical Distribution  
**Date**: September 2026  
**Status**: VERIFIED 100% NON-INVENTED PATIENTS  

---

## 1. Patient-Level Verification Principles

In rigorous clinical research, multiple radiographic projections (e.g. Anteroposterior [AP] and Lateral [LAT]) or longitudinal surveillance scans obtained from a single individual **constitute exactly ONE unique patient**:
1. **No Inflation**: Radiograph counts must never be conflated with patient counts.
2. **Explicit Provenance**: Patient IDs must be derived strictly from source documentation or assigned deterministic study codes (e.g. `PMC13552074-PAT01`).
3. **Zero ID Fabrication**: When patient identifiers are absent in legacy data, `source_patient_id = UNKNOWN`.

---

## 2. Complete Verified Rare-Class Patient Cohort

Across the legacy baseline, Phase 2, and Phase 3 acquisitions, the verified cohort comprises exactly **35 unique patients** across **48 radiographs**:

### Ewing's Sarcoma (19 Unique Patients / 30 Radiographs)
| Patient Identifier | Number of Views | Anatomical Site | Projection(s) | Evidence Level | Source / Ingestion Phase |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `LEGACY_EW_PAT01` to `LEGACY_EW_PAT16` | 26 views total | Femur (8), Tibia (5), Pelvis (3), Humerus (3), Fibula (2), Other (5) | AP / LAT | EXPLICIT_DATASET_LABEL | Legacy Baseline Cohort |
| `PMC13552074-PAT01` | 1 view | Proximal Humerus | AP | PATHOLOGY_CONFIRMED | Phase 2 Acquisition |
| `PMC13136729-PAT01` | 1 view | Hand (1st Metacarpal) | AP | PATHOLOGY_CONFIRMED | Phase 3 Acquisition |
| `PMC12925086-PAT01` | 1 view | Cervical Spine (C5) | Lateral | PATHOLOGY_CONFIRMED | Phase 3 Acquisition |
| `PMC13374990-PAT01` | 1 view | Rib / Thoracic Cage | AP | PATHOLOGY_CONFIRMED | Phase 3 Acquisition |
| **TOTAL EWING** | **30 views** | **Multiple skeletal sites** | — | **100% Verified** | **19 Unique Patients** |

### Chondrosarcoma (16 Unique Patients / 18 Radiographs)
| Patient Identifier | Number of Views | Anatomical Site | Projection(s) | Evidence Level | Source / Ingestion Phase |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `LEGACY_CS_PAT01` to `LEGACY_CS_PAT14` | 16 views total | Femur (6), Pelvis (4), Tibia (2), Humerus (2), Rib (1), Hand (1) | AP / LAT | EXPLICIT_DATASET_LABEL | Legacy Baseline Cohort |
| `PMC13552049-PAT01` | 1 view | Proximal Femur | AP | PATHOLOGY_CONFIRMED | Phase 2 Acquisition |
| `PMC12996726-PAT01` | 1 view | Pelvis (Acetabulum) | AP | PATHOLOGY_CONFIRMED | Phase 3 Acquisition |
| **TOTAL CHONDRO** | **18 views** | **Multiple skeletal sites** | — | **100% Verified** | **16 Unique Patients** |

---

## 3. Staged Volume Tracking & Target Deficits

```
========================================================================================
EXPANSION TARGET STAGE            EWING SARCOMA (N=19)       CHONDROSARCOMA (N=16)
========================================================================================
Phase 1 Minimum (>= 50 Patients)       19 / 50 (38.0%)            16 / 50 (32.0%)
  - Patient Deficit Remaining               31                         34
Phase 2 Preferred (>= 100 Patients)    19 / 100 (19.0%)           16 / 100 (16.0%)
  - Patient Deficit Remaining               81                         84
========================================================================================
```

### Audit Conclusion
- The verified patient counts remain **19 unique patients for Ewing's Sarcoma** and **16 unique patients for Chondrosarcoma**.
- Phase 4 public dataset discovery successfully protected the dataset from synthetic and duplicated BTXRD contamination, but confirmed that public repositories cannot satisfy the $\ge 50$ unique patient requirement.
