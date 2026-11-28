# OsteoXAI — Phase 45 Execution Report: Rare-Class Expansion Dispatch Readiness
**Document Identifier:** `OSTEOXAI-REPORT-PHASE45-001`  
**Execution Date:** September 18, 2026  
**Status:** DISPATCH PACKAGES READY FOR HUMAN RESEARCHER TRANSMISSION  
**Retraining Embargo:** ACTIVE | **Production Weights:** FROZEN | **Locked Test Set:** SEALED  

---

## 1. Route A: BTXRD Rare-Class Unpooling

### 1.1 Current Pooled Classes & Rationale
In the public release of the Bone Tumor X-ray Radiograph Dataset (BTXRD, Figshare DOI `10.6084/m9.figshare.27865398`), common tumor classes like osteosarcoma (297 images) are individually isolated, but rare primary malignant bone tumors are aggregated into a single composite label: **`other mt` (45 images)**. In addition, rare benign entities are pooled under `other bt`.

Training or evaluating OsteoXAI on these 45 images under an aggregate label is clinically invalid and violates algorithmic safety governance. Obtaining the definitive, author-controlled sub-classification key is the most direct path to unlocking unpooled rare-sarcoma cases under CC BY 4.0.

### 1.2 Original Source & Author Identification
- **Title:** *A Radiograph Dataset for the Classification, Localization, and Segmentation of Primary Bone Tumors* (BTXRD)
- **Publication:** *Scientific Data* (Nature Portfolio), 2024; 12:88 (PMCID: PMC11739492)
- **Dataset Repository:** Figshare DOI `10.6084/m9.figshare.27865398`
- **Lead / Corresponding Authors:** Dr. Shuo Yao & Dr. Haoran Wang
- **Institutions:** Department of Orthopedics / Radiology, The First Affiliated Hospital of Guangxi Medical University, Baise People's Hospital, Affiliated Hospital of Youjiang Medical College for Nationalities.

### 1.3 Prepared Dispatch Package & Exact Information Requested
The complete author clarification package has been compiled in `outputs/rare_class_expansion/phase45_dispatch/btxrd/`:
- **`README.md`**: Protocol description and human researcher instructions.
- **`BTXRD_RARE_CLASS_DATA_REQUEST.md`**: Formal academic request detailing the 45 image IDs and the scientific rationale.
- **`BTXRD_RARE_CLASS_REQUEST_EMAIL.txt`**: Complete, professional email draft ready for manual researcher transmission.
- **`BTXRD_REQUESTED_FIELDS.csv`**: Pre-populated catalog containing all 45 `other mt` image IDs (`IMG000001.jpeg` through `IMG001527.jpeg`) with pre-filled center, age, gender, bone, and projection metadata, and blank target columns for:
  * `original_diagnosis`
  * `histopathological_subtype`
  * `diagnostic_confirmation` (`histopathologically confirmed` / `radiologically diagnosed` / `clinically diagnosed` / `unknown`)
  * `patient_or_case_identifier_hash` (non-identifying patient link for patient-level splitting)
  * `pre_treatment_status` (pre-surgical / hardware-free)

---

## 2. Route B: Munich / Freiburg Bone Tumor Cohort

### 2.1 Source Verification & Publication Details
- **Title:** *Multitask Deep Learning for Bone Tumor Classification and Segmentation on Plain Radiographs*
- **Authors:** Florian G. von Schacky, MD; Julian A. Luetkens, MD; et al.; Marcus R. Makowski, MD
- **Journal:** *Radiology* (RSNA), 2021; 300(3):655–666. DOI: `10.1148/radiol.2021204025`
- **Participating Centers:**
  * Department of Diagnostic and Interventional Radiology, Klinikum rechts der Isar, Technical University of Munich (TUM), Munich, Germany
  * Department of Radiology, Medical Center – University of Freiburg, Freiburg, Germany

### 2.2 Verified Cohort Distribution
The published cohort comprises 880 unique patients and 1,185 planar radiographs:
- **Chondrosarcoma:** **87 unique patients / 118 radiographs** (biopsy/resection confirmed)
- **Ewing Sarcoma:** **32 unique patients / 45 radiographs** (biopsy/resection confirmed)
- **Osteosarcoma:** **34 unique patients / 48 radiographs** (biopsy/resection confirmed)
- **Benign & Intermediate Lesions:** 727 unique patients / 974 radiographs

### 2.3 Access Mechanism, Legal Governance & ML Training Transparency
- **Access Route:** Formal research proposal followed by an institutional bilateral Data Transfer Agreement (DTA).
- **Legal Governance:** European General Data Protection Regulation (EU GDPR Art. 89), German Federal Data Protection Act (BDSG), and Bavarian Hospital Act (BayKrG).
- **Full Model Training Disclosure:** The request explicitly discloses to TUM and Freiburg that images will be used for machine-learning feature learning, classification benchmarking, and explainability validation.
- **Privacy Assurance:** Zero direct patient identifiers (names, MRNs, dates of birth) are requested or accepted. Only non-identifying patient encounter hashes (`de_identified_case_id`) are requested.

### 2.4 Prepared Dispatch Package
Staged in `outputs/rare_class_expansion/phase45_dispatch/munich_freiburg/`:
- **`README.md`**: Regulatory overview and workflow.
- **`MUNICH_FREIBURG_ACCESS_REQUEST.md`**: Formal academic research access proposal and compliance tables.
- **`MUNICH_FREIBURG_REQUEST_EMAIL.txt`**: Academic inquiry letter to Dr. von Schacky and Prof. Dr. Makowski.
- **`MUNICH_FREIBURG_REQUIRED_INFORMATION.csv`**: Data dictionary specifying all 10 requested variables.
- **`MUNICH_FREIBURG_ACCESS_CHECKLIST.md`**: 4-phase institutional compliance and DTA execution checklist.

---

## 3. Comprehensive List of Files Created

The following 11 files were engineered and verified during Phase 45:

### Route A — BTXRD Author Key
1. `outputs/rare_class_expansion/phase45_dispatch/btxrd/README.md`
2. `outputs/rare_class_expansion/phase45_dispatch/btxrd/BTXRD_RARE_CLASS_DATA_REQUEST.md`
3. `outputs/rare_class_expansion/phase45_dispatch/btxrd/BTXRD_RARE_CLASS_REQUEST_EMAIL.txt`
4. `outputs/rare_class_expansion/phase45_dispatch/btxrd/BTXRD_REQUESTED_FIELDS.csv`

### Route B — Munich / Freiburg Institutional Cohort
5. `outputs/rare_class_expansion/phase45_dispatch/munich_freiburg/README.md`
6. `outputs/rare_class_expansion/phase45_dispatch/munich_freiburg/MUNICH_FREIBURG_ACCESS_REQUEST.md`
7. `outputs/rare_class_expansion/phase45_dispatch/munich_freiburg/MUNICH_FREIBURG_REQUEST_EMAIL.txt`
8. `outputs/rare_class_expansion/phase45_dispatch/munich_freiburg/MUNICH_FREIBURG_REQUIRED_INFORMATION.csv`
9. `outputs/rare_class_expansion/phase45_dispatch/munich_freiburg/MUNICH_FREIBURG_ACCESS_CHECKLIST.md`

### Ingestion Protocol & Tracking
10. `outputs/rare_class_expansion/phase45_dispatch/FUTURE_INGESTION_SPEC.md`
11. `outputs/rare_class_expansion/phase45_dispatch/RARE_CLASS_EXPANSION_TRACKER.csv`
12. `outputs/rare_class_expansion/phase45_dispatch/PHASE45_REPORT.md` (this report)

---

## 4. What Has NOT Been Changed

Strict adherence to data safety rules was maintained throughout execution:

```text
data/train: UNCHANGED
data/val: UNCHANGED
data/test: UNCHANGED
test_split_LOCKED.csv: UNCHANGED (SHA-256: b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b)
production checkpoints: UNCHANGED (EfficientNet-B0 weights invariant)
production models: UNCHANGED (hybrid_classifier.py invariant)
```

- **New Ewing images integrated into training:** **0**
- **New Chondrosarcoma images integrated into training:** **0**
- **Existing BTXRD images:** **0 modified**
- **Existing labels:** **0 relabeled**
- **Models retrained:** **0**

---

## 5. Next Actions

### USER ACTION REQUIRED (Human Researcher)
1. **Review Route A Draft:** Inspect `outputs/rare_class_expansion/phase45_dispatch/btxrd/BTXRD_RARE_CLASS_REQUEST_EMAIL.txt` and attached `BTXRD_REQUESTED_FIELDS.csv`.
2. **Review Route B Draft:** Inspect `outputs/rare_class_expansion/phase45_dispatch/munich_freiburg/MUNICH_FREIBURG_REQUEST_EMAIL.txt` and attached `MUNICH_FREIBURG_ACCESS_REQUEST.md`.
3. **Manual Dispatch:** Send the approved inquiry emails manually from your academic institutional email account.
4. **Log Outreach:** Update `outputs/rare_class_expansion/phase45_dispatch/RARE_CLASS_EXPANSION_TRACKER.csv` with exact dates of transmission.

### AUTHOR ACTION REQUIRED (BTXRD)
- Review the 45-image catalog and populate `BTXRD_REQUESTED_FIELDS.csv` with confirmed histopathological diagnoses and patient grouping hashes.

### INSTITUTION ACTION REQUIRED (TUM / Freiburg)
- Review academic collaboration proposal, evaluate cohort availability under local ethics approvals, and issue bilateral Data Transfer Agreement (DTA) template.

### FUTURE TECHNICAL ACTION (OsteoXAI System)
- Upon receipt of any response, execute the ingestion and deduplication protocols specified in `outputs/rare_class_expansion/phase45_dispatch/FUTURE_INGESTION_SPEC.md`.
- Re-run automated safeguard integrity checks prior to any candidate staging.
