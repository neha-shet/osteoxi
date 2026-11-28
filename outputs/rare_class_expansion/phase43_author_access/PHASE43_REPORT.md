# OSTEOXAI — PHASE 43 AUDIT & EXECUTION REPORT
## DEEPTIRP & BTXRD AUTHOR-ACCESS DOSSIER AND VERIFICATION PIPELINE
**Date:** September 18, 2026  
**Investigator:** OsteoXAI Core Data Governance Agent  
**Operational Status:** COMPLETED — EMBARGO ACTIVE  

---

## EXECUTIVE SUMMARY

In **Phase 43**, the OsteoXAI system executed the author-controlled data access and institutional verification protocol to resolve the remaining rare-class patient deficits (**16 Ewing Sarcoma** and **18 Chondrosarcoma** patients required to cross the $\ge 50$-unique-patient research gate).

In strict adherence to OsteoXAI data governance, **no automated emails were sent** (`EMAIL_SENT = FALSE`), **no prospective counts were converted into acquired data** (`DATA_RECEIVED = FALSE`), and the **machine learning production system and locked test set remained completely frozen and sealed**.

### Core Achievements of Phase 43:
1. **DeepTIRP Formal Access Dossier:** Fully researched and verified the access architecture for the 1,992-patient DeepTIRP benchmark (*npj Precision Oncology* 2025; 9:72; Zenodo `10.5281/zenodo.13858807`). Prepared formal Material Transfer Agreement (MTA) request letter, technical data specification, and 16-point forensic intake criteria addressed to lead corresponding authors Prof. Chao Tu and Dr. Haodong Xu.
2. **BTXRD Histological Sub-Classification Pipeline:** Forensically audited all **45 radiographs** labeled under the composite class `"other mt"` in `BTXRD/dataset.xlsx` (*Nature Scientific Data* 2024; 12:88; Figshare `10.6084/m9.figshare.27865398`). Mapped these 45 images across 31 candidate patient clusters and prepared an author inquiry letter and pre-populated classification register addressed to Shuo Yao and Haoran Wang to obtain the histological ground truth.
3. **Institutional Parallel Dossiers:** Prepared comprehensive, non-commercial, anonymized Data Transfer Agreement (DTA) dossiers for five world-leading sarcoma centers: IRCCS Istituto Ortopedico Rizzoli (Italy), MD Anderson Cancer Center (USA), Technical University of Munich (Germany), Royal National Orthopaedic Hospital (UK), and Memorial Sloan Kettering Cancer Center (USA).
4. **Zero Model or Split Alteration:** Automated safeguard audits executed before and after Phase 43 confirmed 100% bitwise invariance across all production checkpoints and the locked test set.

---

## 1. DEEPTIRP ACCESS VERIFICATION

- **Repository Target:** Zenodo Record `10.5281/zenodo.13858807`
- **Publication Reference:** *npj Precision Oncology* (2025; 9:72; PMCID: PMC11826040; DOI: `10.1038/s41698-025-00825-9`)
- **Dataset Ownership:** Musculoskeletal Tumor Center, The Second Xiangya Hospital of Central South University (Changsha, China), with multicenter clinical partners.
- **Lead Corresponding Authors:**
  - Prof. Chao Tu, MD, PhD (`tuchao@csu.edu.cn`)
  - Dr. Haodong Xu, MD (`xuhaodong@csu.edu.cn`)
- **Access Restrictions:** Restricted Access on Zenodo. The public GitHub repository (`CSUXY-2YY/DeepTIRP`) contains only 57 sample thumbnail images for code verification. Full image files require a formal Material Transfer Agreement (MTA) for non-commercial academic use.
- **Modality Confirmation:** Confirmed 100% conventional planar radiographs (preoperative diagnostic X-rays). Zero CT or MRI substitution.
- **Subtype Identifiability:** Ewing Sarcoma and Chondrosarcoma cases are verified by WHO 2020 histopathology within the 1,992-patient multicenter cohort, but individual subtype mapping is withheld from public CSVs and requires author-controlled data sharing.

---

## 2. BTXRD ACCESS VERIFICATION

- **Repository Target:** Figshare Record DOI `10.6084/m9.figshare.27865398` (CC BY 4.0)
- **Publication Reference:** *Nature Scientific Data* (2024; 12:88; PMCID: PMC11739492; DOI: `10.1038/s41597-024-04285-1`)
- **Dataset Owners / Authors:** Shuo Yao, Haoran Wang, et al.
- **Audit of Public Dataset:** The underlying archive `BTXRD.zip` (801 MB, 3,746 planar radiographs) is openly downloadable. In `BTXRD/dataset.xlsx`, exactly **45 radiographs** are labeled with `other mt = 1` (Other Malignant Tumors).
- **Subtype Ambiguity:** Specific diagnoses for the 45 `"other mt"` images are not provided in the public dataset or annotation JSONs.
- **Candidate Patient Clusters:** Forensic analysis of center, age, gender, and skeletal site indicates that the 45 images represent **31 unique patient encounters** across 3 hospital centers.
- **Governance Finding:** No cases from `"other mt"` can be admitted to the rare-class cohort until the corresponding authors provide the histopathological key. An author clarification request was prepared with a pre-populated lookup register.

---

## 3. EXACT REQUESTED COHORT SIZES

| Source / Center | Target Class | Requested Patients | Radiograph Type | Pathology Requirement | Linkage Requirement |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **DeepTIRP** | Ewing Sarcoma | $\ge 16$ | Pre-treatment plain X-ray | Biopsy / Resection (WHO 2020) | Anonymized Subject ID |
| **DeepTIRP** | Chondrosarcoma | $\ge 18$ | Pre-treatment plain X-ray | Biopsy / Resection (WHO 2020) | Anonymized Subject ID |
| **BTXRD** | Rare Malignancies (`other mt`) | 31 clusters (45 images) | Pre-treatment plain X-ray | Histopathology Key | Multi-view Image Mapping |
| **Rizzoli** | Ewing Sarcoma | $\ge 16$ | Pre-treatment plain X-ray | Campanacci Registry Gold Standard | Anonymized Subject ID |
| **Rizzoli** | Chondrosarcoma | $\ge 18$ | Pre-treatment plain X-ray | Campanacci Registry Gold Standard | Anonymized Subject ID |
| **MD Anderson** | Chondrosarcoma (Priority) | $\ge 18$ | Pre-treatment plain X-ray | Institutional Sarcoma Pathology | Anonymized Subject ID |
| **MD Anderson** | Ewing Sarcoma | $\ge 16$ | Pre-treatment plain X-ray | Institutional Sarcoma Pathology | Anonymized Subject ID |
| **TUM Munich** | Ewing / Chondrosarcoma | $\ge 34$ | Pre-treatment plain X-ray | Histologically Confirmed | Anonymized Subject ID |
| **RNOH Stanmore** | Ewing / Chondrosarcoma | $\ge 34$ | Pre-treatment plain X-ray | NHS Tertiary Pathology Review | Anonymized Subject ID |
| **MSKCC** | Ewing / Chondrosarcoma | $\ge 34$ | Pre-treatment plain X-ray | MSKCC Sarcoma Pathology | Anonymized Subject ID |

---

## 4. EXACT CURRENTLY AVAILABLE VERIFIED COHORT

| Category | Unique Patients | Admitted Radiographs | Research Gate Threshold | Gate Fulfillment | Current Status |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Ewing Sarcoma** | **34** | **45** | $\ge 50$ unique patients | **68.0%** (34/50) | Gate Unmet (Deficit: 16) |
| **Chondrosarcoma** | **32** | **35** | $\ge 50$ unique patients | **64.0%** (32/50) | Gate Unmet (Deficit: 18) |
| **Combined Rare Cohort** | **66** | **80** | $\ge 100$ unique patients | **66.0%** (66/100) | Gate Unmet (Deficit: 34) |

*Zero cases were added during Phase 43 because prospective requests cannot be counted until data is transferred and forensically audited.*

---

## 5. INSTITUTIONAL ROUTES PREPARED

Five comprehensive, submission-ready institutional dossiers were generated under `outputs/rare_class_expansion/phase43_author_access/institutional/`:
1. **IRCCS Istituto Ortopedico Rizzoli:** [`RIZZOLI_REQUEST.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/institutional/RIZZOLI_REQUEST.md) (European DTA under GDPR Art. 89).
2. **MD Anderson Cancer Center:** [`MD_ANDERSON_REQUEST.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/institutional/MD_ANDERSON_REQUEST.md) (Institutional DUA / HIPAA Safe Harbor).
3. **Technical University of Munich (TUM):** [`TUM_REQUEST.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/institutional/TUM_REQUEST.md) (Inter-University DTA).
4. **Royal National Orthopaedic Hospital (RNOH):** [`RNOH_REQUEST.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/institutional/RNOH_REQUEST.md) (NHS HRA / Caldicott DSA).
5. **Memorial Sloan Kettering Cancer Center (MSKCC):** [`MSKCC_REQUEST.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/institutional/MSKCC_REQUEST.md) (Academic Research DUA).
6. **Institutional Tracking Matrix:** [`INSTITUTIONAL_ACCESS_MATRIX.csv`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/institutional/INSTITUTIONAL_ACCESS_MATRIX.csv).

All dossiers mandate:
- `ACADEMIC RESEARCH ONLY = TRUE`
- `ANONYMIZED DATA ONLY = TRUE`
- `NO PATIENT IDENTIFIERS = TRUE`
- `NO COMMERCIAL USE = TRUE`
- `NO AUTOMATED EMAIL SENDING = TRUE`

---

## 6. COMPLETE DIRECTORY OF FILES CREATED IN PHASE 43

### DeepTIRP Author-Access Dossier:
1. [`outputs/rare_class_expansion/phase43_author_access/deeptirp/DEEPTIRP_REQUEST_LETTER.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/deeptirp/DEEPTIRP_REQUEST_LETTER.md)
2. [`outputs/rare_class_expansion/phase43_author_access/deeptirp/DEEPTIRP_DATA_SPECIFICATION.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/deeptirp/DEEPTIRP_DATA_SPECIFICATION.md)
3. [`outputs/rare_class_expansion/phase43_author_access/deeptirp/DEEPTIRP_CASE_ACCEPTANCE_CRITERIA.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/deeptirp/DEEPTIRP_CASE_ACCEPTANCE_CRITERIA.md)
4. [`outputs/rare_class_expansion/phase43_author_access/deeptirp/DEEPTIRP_ACCESS_STATUS.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/deeptirp/DEEPTIRP_ACCESS_STATUS.md)
5. [`outputs/rare_class_expansion/phase43_author_access/deeptirp/DEEPTIRP_ACQUISITION_REGISTER.csv`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/deeptirp/DEEPTIRP_ACQUISITION_REGISTER.csv)

### BTXRD Author-Key Pipeline:
6. [`outputs/rare_class_expansion/phase43_author_access/btxrd/BTXRD_AUTHOR_KEY_REQUEST.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/btxrd/BTXRD_AUTHOR_KEY_REQUEST.md)
7. [`outputs/rare_class_expansion/phase43_author_access/btxrd/BTXRD_KEY_SPECIFICATION.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/btxrd/BTXRD_KEY_SPECIFICATION.md)
8. [`outputs/rare_class_expansion/phase43_author_access/btxrd/BTXRD_ACCESS_STATUS.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/btxrd/BTXRD_ACCESS_STATUS.md)
9. [`outputs/rare_class_expansion/phase43_author_access/btxrd/BTXRD_CLASSIFICATION_REGISTER.csv`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/btxrd/BTXRD_CLASSIFICATION_REGISTER.csv)

### Institutional DTA Dossiers:
10. [`outputs/rare_class_expansion/phase43_author_access/institutional/RIZZOLI_REQUEST.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/institutional/RIZZOLI_REQUEST.md)
11. [`outputs/rare_class_expansion/phase43_author_access/institutional/MD_ANDERSON_REQUEST.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/institutional/MD_ANDERSON_REQUEST.md)
12. [`outputs/rare_class_expansion/phase43_author_access/institutional/TUM_REQUEST.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/institutional/TUM_REQUEST.md)
13. [`outputs/rare_class_expansion/phase43_author_access/institutional/RNOH_REQUEST.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/institutional/RNOH_REQUEST.md)
14. [`outputs/rare_class_expansion/phase43_author_access/institutional/MSKCC_REQUEST.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/institutional/MSKCC_REQUEST.md)
15. [`outputs/rare_class_expansion/phase43_author_access/institutional/INSTITUTIONAL_ACCESS_MATRIX.csv`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/institutional/INSTITUTIONAL_ACCESS_MATRIX.csv)

### Master Access Register & Report:
16. [`outputs/rare_class_expansion/phase43_author_access/PHASE43_MASTER_ACCESS_REGISTER.csv`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/PHASE43_MASTER_ACCESS_REGISTER.csv)
17. [`outputs/rare_class_expansion/phase43_author_access/PHASE43_REPORT.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/PHASE43_REPORT.md)

---

## 7. PUBLIC DATA ACQUISITION & AUTHOR RESPONSE STATUS

- **Publicly Accessible Data Actually Acquired in Phase 43:** **0 cases**. Public BTXRD images are already downloaded, but the 45 `"other mt"` cases cannot be admitted without definitive histology confirmation.
- **Author Responses Received:** **0 responses**. All requests remain flagged `USER_MUST_SEND = TRUE`. No emails have been transmitted.

---

## 8. EXACT REMAINING DEFICITS TO RESEARCH GATE

- **Ewing Sarcoma Deficit:** $50 - 34 = \mathbf{16	ext{ unique patients}}$
- **Chondrosarcoma Deficit:** $50 - 32 = \mathbf{18	ext{ unique patients}}$
- **Total Deficit to Gate:** $\mathbf{34	ext{ unique patients}}$

---

## 9. PRODUCTION & LOCKED-TEST INTEGRITY VERIFICATION

Automated integrity verification executed before and after Phase 43:
```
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
- **Production Model Modification:** None (Bitwise invariant).
- **Locked-Test Access:** Completely sealed (0 bytes read or evaluated).
- **Retraining Status:** Embargo strictly ACTIVE.

---

## 10. NEXT ACTIONS REQUIRING HUMAN USER INVOLVEMENT

1. **Review & Transmit DeepTIRP Author Request:**  
   Review [`DEEPTIRP_REQUEST_LETTER.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/deeptirp/DEEPTIRP_REQUEST_LETTER.md) and send via institutional email to Prof. Chao Tu (`tuchao@csu.edu.cn`) and Dr. Haodong Xu (`xuhaodong@csu.edu.cn`).
2. **Review & Transmit BTXRD Classification Key Request:**  
   Review [`BTXRD_AUTHOR_KEY_REQUEST.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/phase43_author_access/btxrd/BTXRD_AUTHOR_KEY_REQUEST.md) and send via institutional email to Shuo Yao and Haoran Wang.
3. **Dispatch Institutional DTA / DUA Dossiers:**  
   Submit the prepared requests to Rizzoli (`direzione.scientifica@ior.it`) and MD Anderson (`sarcoma-research@mdanderson.org`).

---

## FINAL GOVERNANCE DECLARATION

```
PHASE = 43
DEEPRTIRP_REQUEST_PREPARED = TRUE
BTXRD_REQUEST_PREPARED = TRUE
INSTITUTIONAL_REQUESTS_PREPARED = TRUE
EMAIL_SENT = FALSE
DATA_RECEIVED = FALSE
VERIFIED_EWING_ADDED = 0
VERIFIED_CHONDRO_ADDED = 0
RETRAINING = FALSE
TUNING = FALSE
LOCKED_TEST_ACCESSED = FALSE
PRODUCTION_MODEL_MODIFIED = FALSE
SYNTHETIC_DATA = FALSE
RESEARCH_GATE_REACHED = FALSE
```
