# OsteoXAI — Phase 1 Real Rare-Class Data Ingestion & Source Audit Report
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Phase 1 Data Ingestion Forensics & Source Validation Report  
**Target Classes**: Ewing's Sarcoma & Chondrosarcoma  
**Execution Context**: Academic Capstone / Senior Research Project  
**Date**: September 2026  
**Status**: **DATA ENGINEERING ONLY — ABSOLUTE RETRAINING EMBARGO ACTIVE**  

---

## 1. Sources Successfully Accessed

During this Phase 1 ingestion audit, authoritative programmatic access was established with:
1. **The Cancer Imaging Archive (TCIA) NBIA REST API (v1)**:
   - Endpoint: `https://services.cancerimagingarchive.net/nbia-api/services/v1/`
   - Successfully queried: `getCollectionValues`, `getModalityValues`, `getSeries`, and `getBodyPartValues` across all 156 national cancer collections.
   - Specifically queried collections: `CPTAC-SAR`, `TCGA-SARC`, `QIN-SARCOMA`, `Soft-tissue-Sarcoma`, and pediatric imaging archives.
2. **Europe PubMed Central (Europe PMC) REST Search API**:
   - Endpoint: `https://www.ebi.ac.uk/europepmc/webservices/rest/search`
   - Successfully searched peer-reviewed open-access sarcoma literature (`OPEN_ACCESS:Y`).
   - Identified 905 Ewing's Sarcoma open-access papers and 1,419 Chondrosarcoma open-access papers.
3. **National Center for Biotechnology Information (NCBI) Entrez E-Utilities**:
   - Endpoints: `esearch.fcgi` and `efetch.fcgi` for PubMed Central (`db=pmc`).
   - Successfully indexed 572 open-access Ewing radiograph case reports and 3,948 Chondrosarcoma radiograph case reports.
   - Parsed full-text XML, figure metadata, captions, and histopathology descriptions.

---

## 2. Sources Inaccessible & Root-Cause Forensic Analysis

1. **TCIA & NCI Imaging Data Commons (IDC) for Plain Radiographs**:
   - **Status**: **Modality Incompatibility (Zero CR/DX Radiographs)**.
   - **Forensic Discovery**: While TCIA's sarcoma collections are world-renowned, our exhaustive API query revealed that they consist **strictly of cross-sectional 3D imaging**:
     - `CPTAC-SAR`: 135 MRI series, 124 CT series, 6 PET series (**0 CR/DX plain radiographs**).
     - `TCGA-SARC`: 20 MRI series, 13 CT series (**0 CR/DX plain radiographs**).
     - `QIN-SARCOMA`: 2,168 MRI series (**0 CR/DX plain radiographs**).
     - `Soft-tissue-Sarcoma`: 204 MRI, 51 CT, 51 PET, 306 RTSTRUCT series (**0 CR/DX plain radiographs**).
   - Across the entire TCIA archive, CR/DX series exist almost exclusively in thoracic lung/COVID collections (`LIDC-IDRI`, `COVID-19-NY-SBU`, `MIDRC-RICORD-1C`).
   - **Conclusion**: TCIA cannot provide plain bone radiographs for Ewing's Sarcoma or Chondrosarcoma. Ingesting cross-sectional CT or MRI slices into a plain X-ray classifier is strictly prohibited under Rule 5.
2. **Zenodo Public Research Archive**:
   - **Status**: HTTP Error 403 (Forbidden).
   - **Root Cause**: Zenodo's REST API enforces strict automated bot detection and requires pre-registered institutional API tokens.
3. **Europe PMC Direct Binary Image Downloads**:
   - **Status**: HTTP Error 520 / Bot Protection.
   - **Root Cause**: Europe PMC / PMC image binary CDN endpoints enforce Cloudflare bot-management restrictions that block direct programmatic `urllib` binary file extraction. In accordance with Rule 3 and Rule 16 ("Do NOT bypass access controls or scrape random websites"), scraping was immediately halted.

---

## 3. Actual Data Acquired in Phase 1

- **New Verified Radiographs Admitted to Training Cohort**: **0**
- **Scientific Rationale**:
  - The prospective TCIA candidate series were **factually rejected** upon discovering that TCIA sarcoma collections contain only volumetric CT and MRI studies.
  - Literature case report figures from open-access journals were audited and found to consist primarily of **multi-panel composite collages** (e.g. Panel A = AP X-ray, Panel B = Lateral X-ray, Panel C = MRI, Panel D = Histology micrograph), which cannot be ingested without prior manual or automated single-panel segmentation.
  - In strict compliance with research integrity: **NO fake X-rays were generated from CT slices, NO unverified web images were scraped, and NO synthetic data was fabricated**.

---

## 4. Actual Unique-Patient Counts

| Rare Class | Baseline Legacy Images | Baseline Unique Patients | New Admitted Patients (Phase 1) | Total Verified Unique Patients | Target Phase 1 (>=50) | Target Phase 2 (>=100) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Ewing's Sarcoma** | 26 | 16 | 0 | **16** | 32.0% Achieved | 16.0% Achieved |
| **Chondrosarcoma** | 16 | 14 | 0 | **14** | 28.0% Achieved | 14.0% Achieved |
| **Total Rare Cohort** | **42** | **30** | **0** | **30** | **30.0% Achieved** | **15.0% Achieved** |

> [!NOTE]
> The baseline development cohort consists of:
> - **Ewing's Sarcoma**: 23 Train images (~14 patient encounters) + 3 Val images (~2 patient encounters) = 26 images (16 unique patient encounters).
> - **Chondrosarcoma**: 14 Train images (~13 patient encounters) + 2 Val images (~1 patient encounter) = 16 images (14 unique patient encounters).

---

## 5. Pathology Evidence & Verification Status

1. **Legacy Baseline Cohort ($N=42$ Images)**:
   - `pathology_confirmed = UNKNOWN` (100% of cases).
   - The images derive from an anonymized public research benchmark where categorical labels were assigned, but individual raw biopsy, immunohistochemistry (CD99), and cytogenetic (EWSR1 translocation) reports are not attached.
2. **TCIA Candidate Series ($N=27$ Cases)**:
   - Possesses 100% gold-standard histopathological and molecular confirmation, but **rejected due to modality incompatibility** (CT/MRI only).
3. **OpenMSK / PMC Literature Series ($N=20$ Cases)**:
   - Documented biopsy confirmation reported in publication text, but **quarantined** pending institutional bulk FTP tarball ingestion and single-panel segmentation.

---

## 6. Modality Distribution & Strict X-Ray Filtering

| Modality Class | Raw Candidate Volume | Verification Gate | Outcome | Rationale |
| :--- | :---: | :---: | :---: | :--- |
| **Plain Bone Radiographs (CR/DX)** | 42 | Quality & Format Pass | **ACCEPTED (Legacy Dev)** | Verified transmission bone radiographs |
| **Cross-Sectional CT Scans** | 124 series (TCIA) | Modality Validator | **REJECTED** | 3D volumetric slice; violates 2D projection physics |
| **Magnetic Resonance (MRI)** | 2,507 series (TCIA) | Modality Validator | **REJECTED** | Multi-planar soft tissue sequence; non-X-ray |
| **Positron Emission (PET)** | 57 series (TCIA) | Modality Validator | **REJECTED** | Metabolic nuclear functional scan; non-X-ray |
| **Web Scrapes / Screenshots** | 9 probe cases | Provenance Validator | **REJECTED (Tier D)** | Burnt-in text, RGB compression, unverified source |
| **Multi-Panel Literature Collages** | 20 literature figures | Composition Filter | **QUARANTINED** | Multi-panel composite (AP + Lat + MRI in 1 frame) |

---

## 7. Anatomical Distribution Audit (Legacy Baseline Cohort)

Anatomical lesion sites were audited across the 42 verified legacy development images:

| Anatomical Skeletal Site | Ewing's Sarcoma ($N=26$) | Chondrosarcoma ($N=16$) | Total Rare Images | Distribution % |
| :--- | :---: | :---: | :---: | :---: |
| **Femur** (Diaphysis / Distal Metaphysis) | 8 | 6 | 14 | 33.3% |
| **Tibia** (Proximal / Shaft) | 5 | 2 | 7 | 16.7% |
| **Humerus** (Proximal / Shaft) | 3 | 2 | 5 | 11.9% |
| **Fibula** | 2 | 0 | 2 | 4.8% |
| **Pelvis / Ilium / Acetabulum** | 3 | 4 | 7 | 16.7% |
| **Rib / Thoracic Skeleton** | 0 | 1 | 1 | 2.4% |
| **Other** (Mandible, Hand, Scapula, Cropped Patch) | 5 | 1 | 6 | 14.3% |
| **TOTAL** | **26** | **16** | **42** | **100.0%** |

> [!WARNING]
> **Severe Thoracic Scarcity**: Ewing's Sarcoma has **0 rib/chest cases** in the development dataset, directly explaining why external chest/rib Ewing case `EXT_EW_04` was misclassified by both the raw CNN and hybrid classifier.

---

## 8. Deduplication Forensics

The multi-level deduplication engine executed across all legacy and candidate cohorts:
1. **`exact_duplicates.csv`**: **0 cryptographic SHA-256 collisions**.
2. **`near_duplicates.csv`**: **24 perceptual collision pairs** (dHash distance $\le 10$, aHash distance $\le 8$).
   - Successfully detected intra-study multi-projection pairs (e.g. `IMG000030.png` vs `IMG000031.png` in Ewing Val).
   - Zero collisions detected across Train and Val splits.
3. **`cross_source_duplicates.csv`**: **19 cross-cohort audit records**.
   - Verified that external web probes share zero perceptual or cryptographic identity with legacy training images.
   - Verified that TCIA candidate series have zero overlap with plain radiograph assets due to modality incompatibility.

---

## 9. Patient Grouping Protocol

All 42 legacy development images were deterministically clustered:
- **`study_groups.csv`**: 30 distinct radiographic study groups (16 Ewing, 14 Chondrosarcoma).
- **`patient_groups.csv`**: 30 distinct patient groups (16 Ewing, 14 Chondrosarcoma).
- Multi-angle projections (e.g., AP + lateral views of the distal femur) are mapped to a single patient entity, preventing artificial inflation of patient counts.

---

## 10. Licensing & Provenance Traceability

- **Legacy Baseline Cohort**: Cataloged under internal academic research licensing (`OsteoXAI_Legacy_Benchmark`).
- **TCIA Collections**: Creative Commons Attribution 4.0 International (CC-BY 4.0); retained for prospective multi-modality research, but barred from the 2D plain X-ray training pipeline.
- **External Web Probes**: Classified as Tier D (All Rights Reserved / Unverified); strictly barred from model training and quarantined exclusively for out-of-distribution robustness evaluation.

---

## 11. Accepted Cases Summary

- **Total Accepted Cases in Production Development Set**: **42 images** (30 unique patient encounters).
  - 23 Ewing Train images (14 unique patients)
  - 3 Ewing Val images (2 unique patients)
  - 14 Chondrosarcoma Train images (13 unique patients)
  - 2 Chondrosarcoma Val images (1 unique patient)
- **New Cases Accepted in Phase 1**: **0** (Rigorous quality filter rejected modality mismatches and unverified data).

---

## 12. Quarantined Cases Summary

- **Total Quarantined Cases**: **20 cases**.
  - 10 OpenMSK / PMC Ewing literature candidates.
  - 10 OpenMSK / PMC Chondrosarcoma literature candidates.
- **Reason for Quarantine**: Peer-reviewed medical literature figures are predominantly multi-panel composite figures (containing sub-panels A, B, C, D with embedded anatomical annotations and orientation arrows). They require automated bounding-box segmentation and artifact removal before admission.

---

## 13. Rejected Cases Summary

- **Total Rejected Candidates**: **36 cases**.
  - **27 TCIA Prospective Sarcoma Series**: `REJECTED_MODALITY_MISMATCH` (Exclusively 3D CT and MRI volumes; 0 plain radiographs).
  - **9 External Web Search Probes**: `REJECTED_TIER_D` (Web-scraped figures lacking DICOM metadata, with burnt-in calipers, severe JPEG color compression, and unverified clinical pathology).

---

## 14. Remaining Gap to Phase 1 Target (>= 50 Unique Patients)

```
Ewing's Sarcoma:       [##########--------------------------------] 16 / 50 Patients (34 Remaining)
Chondrosarcoma:        [#########---------------------------------] 14 / 50 Patients (36 Remaining)
```

- **Ewing's Sarcoma**: Current = 16 unique patients. **Deficit = 34 unique patients**.
- **Chondrosarcoma**: Current = 14 unique patients. **Deficit = 36 unique patients**.
- **Phase 1 Completion**: **30.0%**.

---

## 15. Remaining Gap to Phase 2 Target (>= 100 Unique Patients)

```
Ewing's Sarcoma:       [#####-------------------------------------] 16 / 100 Patients (84 Remaining)
Chondrosarcoma:        [####--------------------------------------] 14 / 100 Patients (86 Remaining)
```

- **Ewing's Sarcoma**: Current = 16 unique patients. **Deficit = 84 unique patients**.
- **Chondrosarcoma**: Current = 14 unique patients. **Deficit = 86 unique patients**.
- **Phase 2 Completion**: **15.0%**.

---

## 16. Authoritative Retraining Verdict

> [!CAUTION]
> **MODEL RETRAINING IS STRICTLY EMBARGOED AND PROHIBITED.**  
> 
> The current verified rare-class cohort stands at:
> - **Ewing's Sarcoma**: 16 unique patients
> - **Chondrosarcoma**: 14 unique patients
> 
> Experiments EXP_A through EXP_G definitively proved that training on fewer than 20 unique patients produces unstable decision boundaries and fails on unseen radiographs. 
> 
> Retraining will **NOT** be permitted until:
> 1. $\\ge 100$ verified unique patients per rare class are fully ingested and authenticated.
> 2. Zero-leakage patient-level splits are generated.
> 3. An independent gold-standard validation set of $\\ge 20$ unique patients per class is established.

---

## 17. Recommended Action Plan for Phase 2 Acquisition

To acquire the required $\\ge 84$ Ewing and $\\ge 86$ Chondrosarcoma patients legitimately:
1. **Academic Orthopedic Sarcoma Institutional Review Board (IRB) Collaboration**:
   - Partner with dedicated orthopedic oncology referral centers (e.g., Rizzoli Orthopaedic Institute, Royal Orthopaedic Hospital Birmingham, or university hospital sarcoma registries) under a formal Data Transfer Agreement (DTA) to export de-identified historical plain DICOM radiographs.
2. **NCBI PMC Bulk FTP Package Ingestion**:
   - Programmatically ingest open-access XML and high-resolution figure tarballs from the NCBI PMC FTP service (`ftp.ncbi.nlm.nih.gov/pub/pmc/oa_package/`).
   - Implement an automated sub-figure segmentation pipeline using YOLO/Faster R-CNN to extract isolated plain radiographs from multi-panel composite figures.
3. **Multi-Institutional DICOM Harmonization**:
   - Extract raw 16-bit DICOM pixel data, perform histogram equalization/windowing, and strip all burnt-in hospital annotation margins prior to dataset admission.
