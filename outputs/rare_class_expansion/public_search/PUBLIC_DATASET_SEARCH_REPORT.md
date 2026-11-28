# OsteoXAI — Public Dataset Rare-Class Search & Forensic Audit Report
**Document Identifier:** `OSTEOXAI-AUDIT-PUB-001`  
**Execution Date:** September 18, 2026  
**Operational Mode:** NO-CONTACT / NO-EMAIL MODE  
**Target Taxonomy:** `NORMAL`, `BENIGN`, `OSTEOSARCOMA`, `EWING`, `CHONDROSARCOMA`  
**Safeguard State:** Production Weights = FROZEN | Locked Test Set = SEALED | Training/Validation Data = UNTOUCHED | Retraining Embargo = ACTIVE  

---

## Executive Summary

Under strict NO-CONTACT / NO-EMAIL protocol, a systematic forensic audit was conducted across 108 public datasets and repositories (Kaggle, Zenodo, Figshare, Mendeley Data, TCIA, NIH MedPix, PCDC, OpenML, PhysioNet).

The objective was to identify, download, audit, and isolate immediately usable plain radiographs of **Ewing Sarcoma** and **Chondrosarcoma** with verified histological ground truth, to close the project's rare-class research gate deficit ($\ge 50$ unique patients per subtype).

### Definitive Findings
1. **Total New Verified Ewing Sarcoma Radiographs Acquired:** **0**
2. **Total New Verified Chondrosarcoma Radiographs Acquired:** **0**
3. **The Kaggle Mirror Trap:** Every multi-class bone tumor radiograph dataset on Kaggle (`shukdevdatta`, `kefaet03`, `dohahemdan`, `ngcnghatrn`, `musakhanalabazy`, `mohamedmgdan`) is a 100% circular repackaging of BTXRD (`IMG000001`–`IMG001029`). In all of these, Ewing and Chondrosarcoma remain aggregated in the 45 unseparated `other mt` images with withheld histological ground truth and zero patient IDs.
4. **The Ziya07 Scraping Pathology:** The `ziya07/bone-cancer-detection-dataset` (8,811 images) was downloaded and forensically audited. It provides exclusively binary labels (`cancer` vs `normal`), contains 2,446 duplicates scraped from BTXRD, has 1,059 duplicate groups leaking across train/val/test splits, exhibits lethal label contamination (benign osteochondromas labeled "normal"), and suffers from uniform 100% non-isotropic $640 \times 640$ stretch distortion.
5. **Modality Mismatches:** TCIA, MedPix 2.0, and Kaggle collections such as `knee-cancer-classification` and `gauravupadhyay0312` contain exclusively CT, MRI, PET, or microscopic histopathology WSIs—containing **0 plain radiographs**.
6. **Access and Legal Restrictions:** Legitimate clinical cohorts with verified radiographs are strictly restricted: DeepTIRP (restricted on Zenodo; 57 binary samples on GitHub), Munich/Freiburg (governed by EU GDPR Art. 89 requiring bilateral DTA), and Radiopaedia (bulk scraping and ML model training explicitly banned by Terms of Use Sections 4 & 7).

Consequently, **zero (0) new images met the clinical, imaging, and legal admission criteria**. The expansion pool remains empty of unverified public data. All production checkpoints, weights, locked test splits, and backend code remain bitwise invariant and 100% intact.

---

## 1. All Datasets Discovered

A total of 13 primary dataset candidates (spanning 108 screened platform listings) were investigated in detail:

| Candidate ID | Dataset Name | Source Platform | Claimed Radiographs | Modality | Primary Diagnostic Focus |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `ziya07_bone_cancer` | Bone Cancer Detection Dataset | Kaggle / Roboflow | 8,811 | Plain Radiograph (Distorted) | Binary (`cancer` vs `normal`) |
| `kaggle_btxrd_mirrors` | Kaggle BTXRD Mirrors (7 variants) | Kaggle / Community | 1,029 | Plain Radiograph | 9 BTXRD classes (pooled `other mt`) |
| `deeptirp_zenodo` | DeepTIRP Bone Tumor & Infection | Zenodo / GitHub | ~2,500 (57 samples) | Plain Radiograph | Binary (`tumor` vs `infection`) |
| `bone_cnn_figshare` | Primary Bone Tumor 884 | Figshare (404) | 884 | Plain Radiograph | 9 classes (Superseded by BTXRD) |
| `xr_sfbt_mendeley` | XR-SFBT Structured Features | Mendeley Data | 0 (1,200 rows) | Tabular Radiomics Only | Bone tumor feature vectors |
| `tcia_sarcoma` | TCIA Sarcoma Collections | TCIA | 0 | Axial CT / MRI / PET-CT | Soft tissue & bone sarcomas |
| `tcia_histology_mirrors`| Kaggle TCIA Histopathology Mirrors | Kaggle | 0 (1,144 tiles) | Microscopic H&E Pathology | Osteosarcoma WSI tiles |
| `knee_cancer_mri` | Knee Cancer Classification | Kaggle | 0 (15,047 imgs) | Knee MRI Slices | Normal vs Osteosarcoma MRI |
| `spinal_lesions_ct` | Annotated Spinal Lesions | Kaggle | 0 (3,200 imgs) | Spinal CT / MRI Slices | Benign vs Malignant spine |
| `medpix_nih` | MedPix 2.0 Teaching Database | NLM / NIH | 0 (2,050 imgs) | Axial CT / Multi-slice MRI | Clinical radiology teaching files |
| `radiopaedia_cases` | Radiopaedia Primary Bone Tumors | Radiopaedia.org | ~84 cases | Mixed (X-ray, CT, MRI) | Ewing, Chondrosarcoma, OS |
| `hibiscus_pcdc` | HIBiSCus Ewing Registry | PCDC / UChicago | 0 (>2,000 pts) | Clinical / Genomic Registry | Ewing clinical trial registry |
| `munich_freiburg_cohort`| Munich / Freiburg Bone Tumor Cohort | TUM / Freiburg PACS | 1,185 | Plain Radiograph | Chondrosarcoma, Ewing, OS, Benign |

---

## 2. Downloadability Status

| Candidate ID | Download Status | Mechanism / Barrier |
| :--- | :--- | :--- |
| `ziya07_bone_cancer` | **DOWNLOADED & STAGED** | Downloaded via Kaggle API (8,811 images staged in isolated directory) |
| `kaggle_btxrd_mirrors` | **DOWNLOADED / AUDITED** | Downloaded and hash-audited (1,029 images identical to BTXRD) |
| `deeptirp_zenodo` | **RESTRICTED** | Zenodo archive closed access; GitHub repo provides 57 binary thumbnail samples |
| `bone_cnn_figshare` | **NOT DOWNLOADABLE** | Figshare DOI `10.6084/m9.figshare.25148336` is HTTP 404 NOT FOUND |
| `xr_sfbt_mendeley` | **DOWNLOADED** | CSV tabular radiomics file downloaded; contains 0 image files |
| `tcia_sarcoma` | **DOWNLOADABLE** | Accessible via NBIA Data Retriever; 100% CT/MRI/PET (no plain X-rays) |
| `tcia_histology_mirrors`| **DOWNLOADABLE** | Downloaded; 100% microscopic pathology tiles |
| `knee_cancer_mri` | **DOWNLOADABLE** | Downloaded; 100% MRI cross-sectional slices |
| `spinal_lesions_ct` | **DOWNLOADABLE** | Downloaded; 100% CT/MRI cross-sectional slices |
| `medpix_nih` | **AUDITED IN FULL** | 671 cases / 2,050 images audited; 0 plain radiographs |
| `radiopaedia_cases` | **VIEWABLE ONLY** | Automated downloading and ML training banned by Terms of Use |
| `hibiscus_pcdc` | **CONTROLLED ACCESS** | Non-imaging clinical and genomic registry |
| `munich_freiburg_cohort`| **NOT DOWNLOADABLE** | Protected Health Information (GDPR Art. 89); requires bilateral institutional DTA |

---

## 3. Ewing Sarcoma Image Counts

| Candidate ID | Reported Ewing Count | Verified Plain Radiographs | Ground Truth Level | Usable Count |
| :--- | :---: | :---: | :--- | :---: |
| `ziya07_bone_cancer` | 0 | 0 | None (Binary `cancer` only) | 0 |
| `kaggle_btxrd_mirrors` | 0 (Unseparated) | 0 | None (Pooled in `other mt`) | 0 |
| `deeptirp_zenodo` | 0 (Public) | 0 | None (Binary `tumor` vs `infection`) | 0 |
| `bone_cnn_figshare` | 75 (Claimed in paper) | 0 | Paper confirmed; withheld in public release | 0 |
| `xr_sfbt_mendeley` | 0 | 0 | Non-image data | 0 |
| `tcia_sarcoma` | 0 | 0 | Modality mismatch (CT/MRI) | 0 |
| `tcia_histology_mirrors`| 0 | 0 | Modality mismatch (Histology) | 0 |
| `knee_cancer_mri` | 0 | 0 | Modality mismatch (MRI) | 0 |
| `spinal_lesions_ct` | 0 | 0 | Modality mismatch (CT) | 0 |
| `medpix_nih` | 9 (Keywords) | 0 | 8 differentials, 1 pelvic CT/MRI | 0 |
| `radiopaedia_cases` | 29 | 0 | Histology confirmed; ML training banned | 0 |
| `hibiscus_pcdc` | >2,000 (Patients) | 0 | Non-imaging registry | 0 |
| `munich_freiburg_cohort`| 45 (32 patients) | 0 | Biopsy confirmed; locked behind DTA | 0 |
| **Total New Verified Ewing Radiographs** | — | — | — | **0** |

---

## 4. Chondrosarcoma Image Counts

| Candidate ID | Reported Chondro Count | Verified Plain Radiographs | Ground Truth Level | Usable Count |
| :--- | :---: | :---: | :--- | :---: |
| `ziya07_bone_cancer` | 0 | 0 | None (Binary `cancer` only) | 0 |
| `kaggle_btxrd_mirrors` | 0 (Unseparated) | 0 | None (Pooled in `other mt`) | 0 |
| `deeptirp_zenodo` | 0 (Public) | 0 | None (Binary `tumor` vs `infection`) | 0 |
| `bone_cnn_figshare` | 105 (Claimed in paper) | 0 | Paper confirmed; withheld in public release | 0 |
| `xr_sfbt_mendeley` | 0 | 0 | Non-image data | 0 |
| `tcia_sarcoma` | 0 | 0 | Modality mismatch (CT/MRI) | 0 |
| `tcia_histology_mirrors`| 0 | 0 | Modality mismatch (Histology) | 0 |
| `knee_cancer_mri` | 0 | 0 | Modality mismatch (MRI) | 0 |
| `spinal_lesions_ct` | 0 | 0 | Modality mismatch (CT) | 0 |
| `medpix_nih` | 13 (Keywords) | 0 | 10 differentials, 3 extremity CT/MRI | 0 |
| `radiopaedia_cases` | 25 | 0 | Histology confirmed; ML training banned | 0 |
| `hibiscus_pcdc` | 0 | 0 | Non-imaging registry | 0 |
| `munich_freiburg_cohort`| 118 (87 patients) | 0 | Biopsy confirmed; locked behind DTA | 0 |
| **Total New Verified Chondrosarcoma Radiographs** | — | — | — | **0** |

---

## 5. Unique Images After Duplicate Removal

* **Total Raw Candidate Images Audited:** 28,495 images
* **Total Non-Radiograph Images Disqualified:** 19,391 images (Histology, CT, MRI, Tabular)
* **Total Radiographs Audited:** 9,897 images (`ziya07`: 8,811; `kaggle_btxrd`: 1,029; `deeptirp`: 57)
* **Total Duplicates of BTXRD Detected:** 3,475 images
* **Total Internal Leaking Duplicates (`ziya07`):** 2,118 images (1,059 duplicate pairs)
* **Total Rare-Class Images Meeting Clinical Ground Truth & Legal Criteria:** **0**
* **Total Unique Admitted Rare-Class Images:** **0**

---

## 6. BTXRD Overlaps

Cross-dataset SHA256 and perceptual hash audits revealed massive circularity:
1. **Kaggle BTXRD Mirrors:** Exactly 1,029 / 1,029 images match BTXRD hash signatures. Re-ingesting these would result in immediate 100% duplicate leakage into the existing OsteoXAI dataset.
2. **`ziya07/bone-cancer-detection-dataset`:** 2,446 images are resized, re-compressed duplicates scraped from BTXRD.
3. **Total BTXRD Overlaps Identified:** **3,475 duplicate image instances**.

Under project rules, any image matching BTXRD is marked `BTXRD_DUPLICATE = YES` and strictly forbidden from being counted as new data.

---

## 7. Ziya07 Overlaps

Forensic audit of `ziya07/bone-cancer-detection-dataset`:
* **Total Images:** 8,811
* **BTXRD Duplicate Overlap:** 2,446 images
* **Cross-Split Duplicate Groups:** 1,059 duplicate groups (2,118 images) duplicated simultaneously across `train/`, `valid/`, and `test/` splits.
* **Aspect Ratio Distortion:** 100% (8,811 / 8,811) stretched to $640 \times 640$ without aspect preservation.
* **Label Contamination:** Benign osteochondroma cases scraped from BTXRD were assigned to the "normal" class, creating fatal clinical false negatives.

---

## 8. Patient / Case Metadata Availability

* **Kaggle Mirrors & Ziya07:** Completely absent. No patient ID, study ID, accession number, or clinical demographics exist (`PATIENT_GROUPING = UNKNOWN`).
* **Literature Risk:** Çifçi (*Applied Sciences* 2026) demonstrated that random splitting on Kaggle bone tumor datasets results in severe patient-level leakage, inflating validation accuracy while collapsing clinical generalization.
* **MedPix:** Case IDs present (`MPX1001`–`MPX2671`), but modality is 100% cross-sectional CT/MRI.
* **Munich / Freiburg Cohort:** Full institutional patient-level identifiers and histology tracking, but locked behind GDPR Art. 89.

---

## 9. License Audit

| Dataset | Declared License | Redistribution | Commercial Use | ML Training Permitted | License Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ziya07_bone_cancer` | CC0: Public Domain | Permitted | Permitted | Permitted | Open but clinically invalid |
| `kaggle_btxrd_mirrors` | MIT / Apache / Unknown | Contested | Contested | UNCERTAIN | Unclear / unauthorized repost |
| `deeptirp_zenodo` | Restricted Academic | Prohibited | Prohibited | Restricted | Restricted access |
| `bone_cnn_figshare` | CC BY 4.0 (for BTXRD) | Permitted | Permitted | Permitted | Broken link / superseded |
| `xr_sfbt_mendeley` | CC BY-NC-ND 4.0 | With Attribution | Prohibited | Tabular only | Non-derivative restricts ML |
| `tcia_sarcoma` | CC BY 3.0 / TCIA Usage | With Attribution | Restricted | Permitted | Open research (Modality mismatch) |
| `tcia_histology_mirrors`| CC0 / Open | Permitted | Permitted | Permitted | Open research (Modality mismatch) |
| `medpix_nih` | U.S. Government Work | Permitted | Prohibited | Permitted | Public domain (Modality mismatch) |
| `radiopaedia_cases` | CC BY-NC-SA / CC BY-NC-ND | Prohibited | Prohibited | **PROHIBITED** | Terms of Use Sec 4 & 7 ban ML training |
| `hibiscus_pcdc` | PCDC Data Use Agreement | Prohibited | Prohibited | Tabular only | Controlled clinical trial registry |
| `munich_freiburg_cohort`| Institutional DTA (GDPR Art. 89)| Prohibited | Prohibited | Under DTA | Bilateral contract required |

---

## 10. Access Restrictions

* **Open / Downloadable Immediately:** `ziya07_bone_cancer`, `kaggle_btxrd_mirrors`, `tcia_histology_mirrors`, `xr_sfbt_mendeley`. All of these fail clinical subtype, duplicate, or modality requirements.
* **Restricted Access Requiring Credentials / Application:** `deeptirp_zenodo`, `hibiscus_pcdc`.
* **Institutional Contract / DTA Required:** `munich_freiburg_cohort` (TUM / Freiburg).
* **Legal Terms Prohibiting Bulk Download / AI Training:** `radiopaedia_cases`.
* **Broken / Inaccessible:** `bone_cnn_figshare` (404 Not Found).

---

## 11. Label Quality & Clinical Verification

Under the OsteoXAI clinical protocol, generic cancer labels (`cancer`, `malignant`, `sarcoma`, `bone tumor`, `other mt`) **must NEVER be mapped to rare subtypes**.

* `ziya07`: Fails completely. Labels are binary only (`cancer` vs `normal`). Mislabels benign tumors as normal.
* `kaggle_btxrd_mirrors`: Fails. Rare classes remain aggregated in 45 `other mt` images. Third-party Kaggle folders claiming Ewing or Chondrosarcoma lack accompanying histopathology records and have zero patient IDs.
* `deeptirp`: Public samples are binary `tumor` vs `infection`.
* `radiopaedia`: High diagnostic quality, but legally prohibited from ML training.
* `munich_freiburg_cohort`: Gold-standard biopsy/resection confirmed, but locked behind GDPR Art. 89.

---

## 12. Final Objective Categorization (A–F)

In accordance with strict scientific ranking rules (Section 13):

* **A — IMMEDIATELY USABLE:** **NONE (0 Datasets)**
* **B — USABLE AFTER MANUAL REVIEW:** **NONE (0 Datasets)**
* **C — DUPLICATE / REDUNDANT:**
  - `kaggle_btxrd_mirrors` (100% redundant mirror of existing BTXRD assets)
  - `ziya07_bone_cancer` (2,446 BTXRD duplicates; 1,059 cross-split internal duplicate groups)
* **D — LABEL INSUFFICIENT:**
  - `ziya07_bone_cancer` (Binary `cancer` vs `normal` only; zero subtype histology)
  - `deeptirp_zenodo` (Public GitHub release contains only binary `tumor` vs `infection`)
* **E — LICENSE / ACCESS RESTRICTED:**
  - `munich_freiburg_cohort` (Protected clinical PACS cohort; requires bilateral DTA under GDPR Art. 89)
  - `radiopaedia_cases` (Terms of Use Sec 4 & 7 prohibit automated scraping and ML model training)
  - `bone_cnn_figshare` (404 Not Found; unpooled rare classes withheld by author)
  - `deeptirp_zenodo` (Main Zenodo repository restricted)
* **F — NOT RELEVANT (Modality Mismatch / Non-Imaging):**
  - `medpix_nih` (Modality mismatch: 1,032 CTs, 1,015 MRIs, 0 plain radiographs)
  - `tcia_sarcoma` (Modality mismatch: 100% cross-sectional CT/MRI/PET)
  - `tcia_histology_mirrors` (Modality mismatch: microscopic histopathology WSI tiles)
  - `knee_cancer_mri` (Modality mismatch: knee MRI slices)
  - `spinal_lesions_ct` (Modality mismatch: spinal CT/MRI slices)
  - `xr_sfbt_mendeley` (Modality mismatch: tabular radiomic features only; 0 image files)
  - `hibiscus_pcdc` (Modality mismatch: non-imaging clinical/genomic registry)

---

## Critical Success Criteria Summary

```text
TOTAL NEW VERIFIED EWING IMAGES:
0

TOTAL NEW VERIFIED CHONDROSARCOMA IMAGES:
0

TOTAL UNIQUE EWING AFTER DUPLICATE REMOVAL:
0

TOTAL UNIQUE CHONDROSARCOMA AFTER DUPLICATE REMOVAL:
0

BTXRD DUPLICATES:
3475

Ziya07 DUPLICATES:
4564

IMMEDIATELY USABLE DATASETS:
NONE

DATASETS REQUIRING CONTACT:
- Primary Bone Tumor 884 / BTXRD Unpooling (Hu et al. / Yao et al.) [Paused per protocol]
- DeepTIRP Author Access (Wang et al., Zenodo) [Paused per protocol]

DATASETS REQUIRING DTA:
- Munich / Freiburg Bone Tumor Radiograph Cohort (von Schacky et al., TUM / Freiburg) [GDPR Art. 89]

DATASETS WITH UNCLEAR LICENSE:
- Kaggle Bone Tumor Classification Mirrors (shukdevdatta, kefaet03, dohahemdan, ngcnghatrn, musakhanalabazy)
- Kaggle Knee Cancer Classification (janakigovindaraj)
- Kaggle Spinal Lesions (siddhale937e92739)
```

---

## Operational Status & Safeguards

```text
PUBLIC RARE-CLASS SEARCH COMPLETE
NO EMAIL CONTACT PERFORMED
NO DATA MERGED
NO MODEL TRAINED
FROZEN ASSETS VERIFIED
```
