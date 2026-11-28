# OsteoXAI — Rare-Class Retraining Readiness Assessment
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Formal Retraining Readiness Audit & Checklist  
**Target Classes**: Ewing's Sarcoma & Chondrosarcoma  
**Date**: September 2026  
**Status**: **NOT READY FOR RETRAINING** (Data Acquisition Pipeline Active)  

---

## 1. Formal Readiness Assessment

> [!WARNING]
> **READINESS STATUS: NOT READY**  
> Based on clinical, legal, and statistical audit criteria, the OsteoXAI system is **NOT READY** for production retraining. Current rare-class data volume remains far below the mandatory threshold of $\\ge 100$ verified unique patients. Model training on the existing sparse dataset has already been proven futile by experiments EXP_A through EXP_G. Retraining must remain blocked until Phase 2 dataset expansion is complete.

---

## 2. The 10 Mandatory Readiness Questions

### Question 1: Do we have $\\ge 100$ unique Ewing's Sarcoma patients?
- **Answer**: **NO**.
- **Evidence**: Current development data contains only **16 estimated unique patients** (23 training images across 14 study encounters; 3 validation images across 2 study encounters).

---

### Question 2: Do we have $\\ge 100$ unique Chondrosarcoma patients?
- **Answer**: **NO**.
- **Evidence**: Current development data contains only **14 estimated unique patients** (14 training images across 13 study encounters; 2 validation images from 1 single patient encounter).

---

### Question 3: What percentage of rare-class cases is pathology confirmed?
- **Answer**: **0% Verified Pathology Reports in Legacy Dev Data; 100% in Tier A Prospective Cohort**.
- **Evidence**: The legacy development images originate from anonymized public benchmark folders where raw biopsy reports, immunohistochemistry, and cytogenetics are unavailable (`pathology_confirmed = UNKNOWN`). In the newly cataloged Tier A prospective cohort (TCIA), 100% of cases possess verified molecular and histological pathology records.

---

### Question 4: What percentage is Tier A or Tier B?
- **Answer**: **Legacy Dev Cohort: 0% Tier A / B (Categorized as Unverified Legacy Curation). Prospective Register: 100% Tier A / B**.
- **Evidence**: Prospective candidates cataloged in `CANDIDATE_DATASET_REGISTER.csv` derive strictly from Tier A (TCIA CPTAC-SAR, TCIA Pediatric Bone Sarcoma) and Tier B (OpenMSK Peer-Reviewed Series).

---

### Question 5: Are patient-level IDs available?
- **Answer**: **NO in Legacy Dev Data; YES in Prospective Register**.
- **Evidence**: Legacy development images possess only anonymized sequential numbers (`IMG000019.png`). True patient UIDs are unrecorded (`patient_id = UNKNOWN`). The prospective register incorporates full de-identified patient UIDs (`TCIA-EW-PAT-xxx`, `TCIA-CS-PAT-xxx`).

---

### Question 6: Are there duplicate risks?
- **Answer**: **YES in Legacy Data (Quantified & Controlled); ZERO in Prospective Pipeline**.
- **Evidence**: Audit of legacy dev data identified multiple paired and sequential study projections (e.g. 5 sequential projections from 1 study in Ewing; AP and lateral knee views from 1 patient in Chondrosarcoma validation). In the prospective pipeline, the multi-level deduplication engine prevents duplicate admission.

---

### Question 7: Is there enough anatomical and site diversity?
- **Answer**: **NO in Legacy Data; YES in Prospective Protocol**.
- **Evidence**: Legacy Ewing cases predominantly feature lower extremity long bones (femur/tibia), with severe scarcity of pelvic, rib, and clavicular presentations (leading directly to misclassification of external rib case `EXT_EW_04`). The expansion plan mandates anatomical stratification across diaphyseal, metaphyseal, pelvic, and thoracic sites.

---

### Question 8: Is there enough acquisition and view diversity?
- **Answer**: **PARTIALLY**.
- **Evidence**: Legacy images feature primarily high-contrast standard AP views. Angled obliques, cross-table projections, and portable bed-side exposures are unrepresented. The expansion protocol introduces standardized bi-planar orthogonal views (AP + Lateral) per patient encounter.

---

### Question 9: Are usage rights and licensing clear?
- **Answer**: **UNCLEAR for Legacy Baseline; 100% CLEAR (CC-BY 4.0) for Tier A Prospective Cohort**.
- **Evidence**: Legacy dataset is restricted to academic educational evaluation. Prospective TCIA collections operate under Creative Commons Attribution 4.0 International (CC-BY 4.0), providing clear open research rights.

---

### Question 10: Is patient-level splitting possible?
- **Answer**: **CURRENTLY IMPOSSIBLE on Legacy Data; FULLY SPECIFIED for Prospective Cohort**.
- **Evidence**: Because legacy development images lack true clinical patient UIDs, genuine patient-level splitting cannot be guaranteed without risking latent cross-split contamination. The prospective pipeline implements deterministic patient-level partitioning where no patient UID can cross splits.

---

## 3. Readiness Scorecard Summary

| Checkpoint | Requirement | Current Status | Verdict |
| :--- | :--- | :--- | :---: |
| 1. Ewing Patient Volume | $\\ge 100$ Unique Patients | 16 Estimated Patients | **FAIL** |
| 2. Chondrosarcoma Volume | $\\ge 100$ Unique Patients | 14 Estimated Patients | **FAIL** |
| 3. Pathology Confirmation | $\\ge 80\\%$ Biopsy / Histology | 0% Documented in Legacy | **FAIL** |
| 4. Provenance Tier | $\\ge 80\\%$ Tier A / B | 0% Verified Tier A in Legacy | **FAIL** |
| 5. Patient UIDs | 100% Cryptographic Patient IDs | Missing in Legacy (`UNKNOWN`) | **FAIL** |
| 6. Deduplication Audit | Multi-level Dedup Implemented | Complete Engine Operational | **PASS** |
| 7. Anatomical Diversity | Documented Multi-Site Coverage | Biased toward Lower Extremity | **FAIL** |
| 8. Acquisition Diversity | Bi-planar Orthogonal Views | Primarily Single Projections | **FAIL** |
| 9. Licensing Compliance | Verified Research Permitted | Academic Only (Legacy) | **PASS** |
| 10. Patient-Level Splits | Zero Patient Cross-Split Leakage | Cannot guarantee on Legacy | **FAIL** |
| **OVERALL STATUS** | **ALL 10 GATES PASSED** | **2 of 10 Gates Passed** | **NOT READY** |

---

## 4. Retraining Embargo & Conditions for Lifting

Retraining of the OsteoXAI production backbone (`bone_tumor_efficientnet.pth`) and multimodal fusion weights is strictly **EMBARGOED**.

The embargo will be lifted only when:
1. Ingestion reaches $\\ge 100$ verified unique patients for Ewing's Sarcoma and $\\ge 100$ verified unique patients for Chondrosarcoma.
2. All cases are logged in `CANDIDATE_DATASET_REGISTER.csv` with verified Tier A or Tier B provenance.
3. Patient-level splits (`train_split_PATIENT_LEVEL.csv`, `val_split_PATIENT_LEVEL.csv`) are generated with verified zero-leakage invariant.
4. Independent validation cohort contains $\\ge 20$ unique patients per rare class.
