# OsteoXAI — Rare-Class Data Admission Log
**Document ID:** `OAI-LOG-ADM-001`  
**Current Phase:** Rare-Class Data Acquisition & Governance Gate  
**Authoritative Cohort:** Ewing's Sarcoma (19 unique patients / 30 radiographs), Chondrosarcoma (16 unique patients / 18 radiographs)  

---

## 1. Admission Gate Criteria & Quality Checklist

Every candidate radiograph admitted to the verified cohort underwent strict multi-parameter validation:

1. **Modality Verification:** Strict plain projection radiograph. All CT slices, MRI scout views, 3D renderings, and fluoroscopy clips were **REJECTED**.
2. **Anatomical Verification:** True osseous anatomy (femur, tibia, humerus, pelvis, rib, fibula, clavicle, spine). Non-skeletal views were **REJECTED**.
3. **Pathology Verification:** Mandatory histopathological biopsy or surgical resection report, including molecular/IHC markers (CD99/EWSR1 for Ewing; chondroid matrix/atypical chondrocytes for Chondrosarcoma). Unverified online educational cases were **REJECTED**.
4. **Patient-Level De-identification & Uniqueness:** Stable anonymized `patient_group_id`. All orthogonal views (AP, Lateral, Oblique) and follow-up examinations from the same patient remain grouped under one ID and are **NEVER counted as multiple patients**.
5. **Deduplication & Contamination Firewall:** Cryptographic SHA-256 and perceptual pHash compared against BTXRD training split, validation split, and locked test metadata. Zero test set exposure permitted.
6. **Provenance & Licensing:** Formal provenance tracing to institutional registries (Tier A), curated research biobanks (Tier B: TCIA), or peer-reviewed CC-BY literature (Tier C: PMC). Tier D repackaged Kaggle datasets are strictly prohibited.

---

## 2. Chronological Admission Decisions

| Batch / Source ID | Date Admitted | Modality Check | Pathology Check | Patient Grouping | Status | Notes |
|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **`LEGACY_BTXRD_EW`** | Pre-Phase 6 | PASS | PASS | Grouped (15 pts, 26 rads) | ADMITTED | Original BTXRD verified Ewing cases |
| **`LEGACY_BTXRD_CS`** | Pre-Phase 6 | PASS | PASS | Grouped (14 pts, 16 rads) | ADMITTED | Original BTXRD verified Chondrosarcoma cases |
| **`PMC_VERIFIED_EW`** | Phase 6 | PASS | PASS (CD99+) | Grouped (4 pts, 4 rads) | ADMITTED | Open-access peer-reviewed literature case series |
| **`PMC_VERIFIED_CS`** | Phase 6 | PASS | PASS (Histology) | Grouped (2 pts, 2 rads) | ADMITTED | Open-access peer-reviewed literature case series |
| **`TIER_D_KAGGLE_REP`**| Phase 6 | REJECTED | UNVERIFIED | Unverified | **REJECTED** | Repackaged data with unknown provenance; strict embargo |
| **`GOOGLE_WEB_PROBES`**| Phase 9 | PASS (Quality) | UNVERIFIED | Unknown | **ROBUSTNESS ONLY**| Designated as external robustness cohort; never for training |

---

## 3. Quarantined & Rejected Candidates Summary

- **Total Ineligible Candidates Scanned:** 241 web / repository images
- **CT / Cross-Sectional Rejections:** 42 images
- **Screenshots / Collages Rejections:** 38 images
- **Unverified Pathology Rejections:** 114 images
- **Duplicate / Derivative Collisions:** 47 images
- **Admitted Candidates Total:** 48 radiographs across 35 unique patients.
