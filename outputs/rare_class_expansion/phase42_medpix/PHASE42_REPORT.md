# OSTEOXAI — PHASE 42 AUDIT REPORT
## MEDPIX CASE ACQUISITION & FORENSIC RARE-CLASS VERIFICATION
**Date:** September 18, 2026  
**Investigator:** OsteoXAI Core Data Governance Agent  
**Operational Status:** COMPLETED — EMBARGO ACTIVE  

---

## EXECUTIVE SUMMARY

In **Phase 42**, the OsteoXAI system executed a forensic acquisition and clinical quality audit of the candidate cases from the **MedPix® Medical Image Teaching Database** (U.S. National Library of Medicine / NIH, peer-reviewed via MedPix 2.0 / ClinQA).

In Phase 41, preliminary automated text queries against MedPix/Open-i indicated a potential yield of **+8 Ewing Sarcoma** and **+6 Chondrosarcoma** patients (12 and 9 candidate radiographs, respectively). In Phase 42, we enforced the project's **16 Strict Acceptance Criteria**—mandating independent forensic verification of every individual case file, clinical narrative, histology record, image modality, and visual asset.

### Key Forensic Findings:
1. **Zero Plain Radiographs in MedPix 2.0:**  
   Forensic audit of all 671 cases and 2,050 images in the authoritative MedPix 2.0 archive revealed that the database consists of **1,032 CT scans (50.3%)**, **1,015 MRI scans (49.5%)**, and **3 anatomical diagrams (0.2%)**. There are **0 plain radiographs** stored in the MedPix 2.0 database.
2. **Text-Query False Positives (Differential Diagnosis Inflation):**  
   18 of the 22 candidate cases returned by naive keyword matching were non-sarcoma pathologies where "Ewing sarcoma" or "Chondrosarcoma" was discussed strictly as a differential diagnosis that was ruled out (e.g., *MPX1108* Vertebra Plana, *MPX1285* Mandibular Condyle Fracture, *MPX2078* Gastric Trichobezoar/Rapunzel Syndrome, *MPX1243* BPOP/Nora lesion, *MPX2456* Benign Enchondroma).
3. **Confirmed Sarcomas Disqualified by Modality:**  
   Even for genuine, biopsy-confirmed cases (*MPX2073* Ewing Sarcoma of ilium, *MPX2158* High-grade chondroid neoplasm, *MPX1251* Skull base chondrosarcoma, *MPX2084* Chondrosarcoma brain metastasis), all uploaded assets are **axial contrast-enhanced CT scans or multi-slice MRIs**. In *MPX2073*, although the clinical case narrative mentions that an A-P pelvic radiograph was obtained at presentation, the actual plain radiograph was never digitized or uploaded into the teaching file; only axial CTs and MRIs exist. Under **Criterion 4 ("Plain Radiograph Only")** and **Criterion 11 ("No CT/MRI/PET")**, cross-sectional imaging cannot be substituted for planar radiographs.
4. **Zero Admissions to Expansion Cohort:**  
   Because OsteoXAI strictly enforces scientific and clinical rigor, **zero (0) MedPix cases met all 16 criteria**. Not a single non-radiograph or diagnostic mimicker was admitted.
5. **Verified Baseline Cohort Maintained 100% Intact:**  
   The verified inventory remains frozen at **34 unique Ewing patients (45 radiographs)** and **32 unique Chondrosarcoma patients (35 radiographs)**. The research gate of $\ge 50$ unique patients remains **UNMET** (Ewing deficit: 16; Chondrosarcoma deficit: 18). The **RETRAINING EMBARGO REMAINS STRICTLY ACTIVE**.

---

## 1. AUDIT OF MEDPIX CASES & IMAGES INSPECTED

- **Total Cases in MedPix 2.0 Database:** 671
- **Total Images in MedPix 2.0 Database:** 2,050
- **Candidate Sarcoma Cases Inspected in Detail:** 22 cases
  - **Ewing Sarcoma Candidates:** 9 cases (16 images)
  - **Chondrosarcoma Candidates:** 13 cases (69 images)
- **Total Images Inspected Across Candidate Cases:** 85 images

All candidate cases were audited against the complete case history, diagnosis, ACR codes, differential diagnosis, modality descriptions, and visual pixel arrays.

---

## 2. DETAILED CASE-BY-CASE REJECTION AUDIT

### A. Ewing Sarcoma Candidates (9 Cases / 16 Images Inspected — 100% Rejected)

| Case ID | Stated Case Diagnosis | Actual Modality | True Pathology / Reason | Rejection Decision |
| :--- | :--- | :--- | :--- | :--- |
| **MPX1108** | Vertebra plana | Axial CT / MRI | Eosinophilic granuloma / trauma. Ewing only in differential. | **REJECTED** (Diagnosis Mismatch + Modality CT/MRI) |
| **MPX1201** | Glioblastoma multiforme | Brain MRI | Intracranial GBM. Ewing only in differential. | **REJECTED** (Diagnosis Mismatch + Modality MRI) |
| **MPX1243** | BPOP (Nora lesion) | MRI | Bizarre parosteal osteochondromatous proliferation. Benign. | **REJECTED** (Diagnosis Mismatch + Modality MRI) |
| **MPX1285** | Mandibular condyle fracture | CT | Traumatic fracture. Ewing only in differential. | **REJECTED** (Diagnosis Mismatch + Modality CT) |
| **MPX2078** | Rapunzel syndrome / Trichobezoar | Abdominal CT | Gastric hairball with duodenal extension. | **REJECTED** (Diagnosis Mismatch + Modality CT) |
| **MPX2064** | Osteoblastoma | Spine CT / MRI | Benign osteoblastoma. Ewing only in differential. | **REJECTED** (Diagnosis Mismatch + Modality CT/MRI) |
| **MPX2463** | Probable rhabdomyosarcoma | Soft Tissue MRI | Soft tissue RMS. Ewing only in differential. | **REJECTED** (Diagnosis Mismatch + Modality MRI) |
| **MPX2372** | Giant cell tumor | Extremity MRI | GCT of tendon sheath. Ewing only in differential. | **REJECTED** (Diagnosis Mismatch + Modality MRI) |
| **MPX2073** | **Ewing Sarcoma** (22yo M) | Axial CT & MRI | Confirmed Ewing Sarcoma of right ilium. However, uploaded assets are **axial contrast-enhanced CT scans** (`synpic12217`, `synpic12218`) and **MRIs** (`synpic12212`, `12214`, `12215`, `12216`). **Zero plain radiographs uploaded.** | **REJECTED** (Modality Disqualified: CT/MRI Only; No Plain Radiograph) |

### B. Chondrosarcoma Candidates (13 Cases / 69 Images Inspected — 100% Rejected)

| Case ID | Stated Case Diagnosis | Actual Modality | True Pathology / Reason | Rejection Decision |
| :--- | :--- | :--- | :--- | :--- |
| **MPX2158** | **High-grade chondroid neoplasm** | Extremity MRI | Confirmed high-grade chondroid malignancy. Uploaded assets are 12 MRI slices (`synpic52003`-`52014`). Zero plain radiographs. | **REJECTED** (Modality Disqualified: MRI Only) |
| **MPX1251** | **Chondrosarcoma of skull base** | Skull Base MRI | Biopsy-confirmed skull base chondrosarcoma. Uploaded assets are 10 MRI slices (`synpic27552`-`27561`). Zero plain radiographs. | **REJECTED** (Modality Disqualified: MRI Only) |
| **MPX2084** | **Chondrosarcoma brain metastasis** | Brain MRI | Metastatic chondrosarcoma to brain. Uploaded assets are 3 brain MRI slices (`synpic40680`-`40682`). Zero plain radiographs. | **REJECTED** (Modality Disqualified: MRI Only + Non-Bone Site) |
| **MPX1214** | Endolymphatic sac tumor | Temporal MRI | Non-sarcoma tumor. Chondrosarcoma only in differential. | **REJECTED** (Diagnosis Mismatch + Modality MRI) |
| **MPX1496** | Fibrous dysplasia of clivus | Head CT / MRI | Benign fibrous lesion. Chondrosarcoma in differential. | **REJECTED** (Diagnosis Mismatch + Modality CT/MRI) |
| **MPX1980** | Chondroblastoma w/ secondary ABC | Knee MRI | Benign chondroblastoma. Chondrosarcoma in differential. | **REJECTED** (Diagnosis Mismatch + Modality MRI) |
| **MPX2314** | Embryonal rhabdomyosarcoma | Pelvic CT / MRI | Malignant soft tissue RMS. Chondrosarcoma in differential. | **REJECTED** (Diagnosis Mismatch + Modality CT/MRI) |
| **MPX2455** | Osteochondroma | Knee MRI | Benign osteochondroma. Chondrosarcoma in differential. | **REJECTED** (Diagnosis Mismatch + Modality MRI) |
| **MPX1022** | Intraosseous lipoma | Femur MRI | Benign fat tumor. Chondrosarcoma in differential. | **REJECTED** (Diagnosis Mismatch + Modality MRI) |
| **MPX1319** | Osteochondroma | Femur MRI | Benign osteochondroma. Chondrosarcoma in differential. | **REJECTED** (Diagnosis Mismatch + Modality MRI) |
| **MPX1709** | Periosteal chondroma | Finger MRI | Benign periosteal chondroma. Chondrosarcoma in differential. | **REJECTED** (Diagnosis Mismatch + Modality MRI) |
| **MPX2128** | Enchondroma | Hand MRI | Benign enchondroma. Chondrosarcoma in differential. | **REJECTED** (Diagnosis Mismatch + Modality MRI) |
| **MPX2456** | Enchondroma | Femur MRI | Benign enchondroma. Chondrosarcoma in differential. | **REJECTED** (Diagnosis Mismatch + Modality MRI) |

---

## 3. SUMMARY OF ACCEPTANCE & REJECTION NUMBERS

- **Ewing Sarcoma Cases Accepted:** 0
- **Ewing Sarcoma Radiographs Accepted:** 0
- **Chondrosarcoma Cases Accepted:** 0
- **Chondrosarcoma Radiographs Accepted:** 0
- **Ewing Sarcoma Cases Rejected:** 9
- **Ewing Sarcoma Images Rejected:** 16
- **Chondrosarcoma Cases Rejected:** 13
- **Chondrosarcoma Images Rejected:** 69
- **Total Candidates Rejected:** 22 cases / 85 images

---

## 4. PATIENT-LEVEL DEDUPLICATION RESULTS

- Every candidate case was assigned a unique synthetic patient identifier (`MEDPIX_PT_MPX...`).
- None of the MedPix cases duplicated existing cases from the Europe PMC literature cohort (`outputs/rare_class_expansion/verified/`).
- However, because **zero cases satisfied the modality and diagnostic acceptance criteria**, zero patients qualified for admission.
- **Rule Enforced:** `IMAGE COUNT != PATIENT COUNT`. No artificial augmentation, slicing, or modality substitution was permitted to inflate patient counts.

---

## 5. EXACT UPDATED RARE-CLASS TOTALS & GAPS

| Metric | Ewing Sarcoma | Chondrosarcoma | Combined Rare Cohort |
| :--- | :---: | :---: | :---: |
| **Current Verified Baseline (Phase 41)** | **34 patients / 45 images** | **32 patients / 35 images** | **66 patients / 80 images** |
| **MedPix Verified Cases Added (Phase 42)** | **+0 patients / +0 images** | **+0 patients / +0 images** | **+0 patients / +0 images** |
| **Updated Verified Inventory** | **34 patients / 45 images** | **32 patients / 35 images** | **66 patients / 80 images** |
| **Research Gate Threshold** | $\ge 50$ patients | $\ge 50$ patients | $\ge 100$ patients |
| **Current Gate Fulfillment** | **68.0%** (34/50) | **64.0%** (32/50) | **66.0%** (66/100) |
| **Remaining Deficit to Gate** | **16 unique patients** | **18 unique patients** | **34 unique patients** |
| **Research Gate Status** | **UNMET** | **UNMET** | **UNMET** |

---

## 6. PRODUCTION & LOCKED-TEST INTEGRITY AUDIT

Pre-work and post-work verification were executed using `outputs/rare_class_expansion/audit/verify_production_integrity.py`.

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
- **Retraining / Fine-Tuning:** None (Embargo active).
- **Locked-Test Access:** Completely sealed (0 bytes read or evaluated).
- **Synthetic Data Generated:** None.

---

## 7. FILES CREATED & MODIFIED

### Files Created:
1. `outputs/rare_class_expansion/phase42_medpix/raw/MPX2073_synpic12217.png` (Pelvic axial CT downloaded for modality audit)
2. `outputs/rare_class_expansion/phase42_medpix/raw/MPX2073_synpic12218.png` (Pelvic axial contrast CT downloaded for modality audit)
3. `outputs/rare_class_expansion/phase42_medpix/metadata/images_overview.csv` (354 KB MedPix image overview table)
4. `outputs/rare_class_expansion/phase42_medpix/metadata/Case_topic.json` (3.1 MB MedPix case topic archive)
5. `outputs/rare_class_expansion/phase42_medpix/metadata/Descriptions.json` (1.27 MB MedPix image descriptions)
6. `outputs/rare_class_expansion/phase42_medpix/metadata/alignment.csv` (2.7 MB ClinQA VQA alignments)
7. `outputs/rare_class_expansion/phase42_medpix/audit/forensic_case_inspection.py`
8. `outputs/rare_class_expansion/phase42_medpix/audit/summarize_candidate_images.py`
9. `outputs/rare_class_expansion/phase42_medpix/audit/inspect_hf_medpix.py`
10. `outputs/rare_class_expansion/phase42_medpix/audit/download_medpix_metadata.py`
11. `outputs/rare_class_expansion/phase42_medpix/audit/download_alignment_csv.py`
12. `outputs/rare_class_expansion/phase42_medpix/audit/find_confirmed_cases.py`
13. `outputs/rare_class_expansion/phase42_medpix/audit/print_all_candidates.py`
14. `outputs/rare_class_expansion/phase42_medpix/audit/test_openi_coll.py`
15. `outputs/rare_class_expansion/phase42_medpix/MEDPIX_VERIFICATION_REGISTER.csv` (85 images cataloged with full clinical, modality, and rejection data)
16. `outputs/rare_class_expansion/phase42_medpix/MEDPIX_PATIENT_REGISTER.csv` (22 candidate patients cataloged)
17. `outputs/rare_class_expansion/phase42_medpix/PHASE42_REPORT.md` (This report)

### Files Modified:
- None. Production weights, locked test splits, and master registers were preserved without corruption or false admissions.

---

## 8. NEXT LEGITIMATE ACQUISITION ROUTES TO CLOSE THE GAP

With public literature and open teaching databases exhausted for plain radiographs, the remaining deficit of **16 Ewing** and **18 Chondrosarcoma** patients must be resolved through verified research access routes:

### Priority 1: Author-Controlled Dataset Sub-Cohort Release (Estimated: 2–4 weeks)
1. **DeepTIRP Preoperative Radiograph Sub-Cohort Request:**
   - **Target:** DeepTIRP Zenodo Record (10.5281/zenodo.13858807 / *npj Precision Oncology* 2025; 9:72).
   - **Lead Investigator:** Prof. Chao Tu / Dr. Haodong Xu (`tuchao@csu.edu.cn`, `xuhaodong@csu.edu.cn`).
   - **Cohort Available:** 1,992 multicenter primary bone tumor plain radiographs, including documented Ewing sarcoma and Chondrosarcoma subsets.
   - **Action:** Dispatch prepared outreach letter (`outputs/rare_class_expansion/phase41_public_access/access_instructions/DEEPTIRP_AUTHOR_REQUEST_INSTRUCTION.md`).
2. **BTXRD Histological Sub-Classification Key Request:**
   - **Target:** BTXRD Dataset (*Nature Scientific Data* 2024; 12:88 / Figshare 10.6084/m9.figshare.27865398).
   - **Lead Authors:** Shuo Yao / Haoran Wang.
   - **Cohort Available:** 45 primary malignant bone tumor plain radiographs labeled as `"other mt"`.
   - **Action:** Dispatch prepared key inquiry (`outputs/rare_class_expansion/phase41_public_access/access_instructions/BTXRD_AUTHOR_KEY_INQUIRY_INSTRUCTION.md`).

### Priority 2: Institutional Data Transfer Agreements (DTA / DUA)
1. **Istituto Ortopedico Rizzoli (IOR), Bologna, Italy:**
   - Formal DTA request via Scientific Directorate (`direzione.scientifica@ior.it`).
   - Rizzoli hosts over 3,000 historic bone sarcoma planar radiographs with gold-standard histopathological annotations.
2. **MD Anderson Cancer Center / RNOH Sarcoma Registries:**
   - Dedicated chondrosarcoma institutional registry outreach.

---

## FINAL GOVERNANCE DECLARATION

```
PHASE = 42
MEDPIX_ACQUISITION_EXECUTED = TRUE
VERIFIED_EWING_ADDED = 0
VERIFIED_CHONDRO_ADDED = 0
TOTAL_VERIFIED_EWING = 34
TOTAL_VERIFIED_CHONDRO = 32
RETRAINING = FALSE
TUNING = FALSE
LOCKED_TEST_ACCESSED = FALSE
PRODUCTION_MODEL_MODIFIED = FALSE
SYNTHETIC_DATA = FALSE
EMAIL_SENT = FALSE
RESEARCH_GATE_REACHED = FALSE
```
