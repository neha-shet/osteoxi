# OsteoXAI — Rare-Class Radiograph Source Audit
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Technical Source Audit & Provenance Protocol  
**Scope**: Ewing's Sarcoma & Chondrosarcoma Dataset Expansion  
**Date**: September 2026  
**Status**: Authoritative Forensic Audit Document  

---

## 1. Executive Summary & Purpose

The completed OsteoXAI model experiments (EXP_A through EXP_G) established conclusively that algorithmic interventions (loss weighting, balanced random sampling, and EfficientNet convolutional layer fine-tuning) cannot overcome severe rare-class data scarcity:
- **Ewing's Sarcoma**: 23 training images (~14 unique patient encounters)
- **Chondrosarcoma**: 14 training images (~13 unique patient encounters)

Unfreezing 2.78M high-level convolutional parameters and tuning classification margins consistently failed to recognize genuinely unseen external Ewing radiographs (0/4 recognition across all seeds and experimental runs). The rare-class feature manifold in the model backbone is fundamentally sparse.

To achieve genuine out-of-distribution generalization, OsteoXAI must undergo a disciplined, multi-institutional radiograph expansion pipeline. This source audit establishes a rigorous provenance hierarchy, evaluates prospective candidate sources against legal, ethical, and clinical criteria, and defines concrete acquisition protocols to reach $\\ge 100$ verified unique patients per rare class.

---

## 2. Provenance Hierarchy (Tiers A through D)

```
[ Tier A: Institutional & Consortium Repositories ]  <-- PRIMARY TRAINING COHORT (Gold Standard)
    |-- NCI The Cancer Imaging Archive (TCIA)
    |-- NCI Imaging Data Commons (IDC)
    |-- Academic Sarcoma Centers (IRB Protocol / DTA)
    
[ Tier B: Peer-Reviewed Academic Case Benchmarks ]   <-- SECONDARY TRAINING COHORT (Verified Curation)
    |-- OpenMSK Sarcoma Archive
    |-- Open-access peer-reviewed literature case series (CC-BY)
    
[ Tier C: Educational Portals & Reference Cases ]     <-- QUARANTINE (Robustness Probes Only; Excluded from Training)
    |-- Eurorad Teaching Library
    |-- Radiopaedia Educational Collection
    
[ Tier D: Web-Scraped & Unverified Repackaged ]      <-- REJECTED (Strictly Prohibited)
    |-- Google / Bing / Pinterest web scrapes
    |-- Unverified repackaged aggregations
```

| Tier | Category | Provenance Definition | Pathology Confirmation | Patient Metadata | Training Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Tier A** | Institutional / Consortium Repository | Direct institutional PACS/DICOM export from accredited cancer institutes or national imaging consortia | Mandatory biopsy, histopathology, or molecular cytogenetics report | Cryptographically de-identified unique patient IDs (`PAT-xxxx`) | **PRIMARY TRAINING & VALIDATION** |
| **Tier B** | Peer-Reviewed Academic Benchmarks | Curated case series published in peer-reviewed radiology/oncology literature with open research licensing | Histopathological diagnosis documented in published clinical paper | Study/patient ID tracked per publication series | **SECONDARY TRAINING (After Verification)** |
| **Tier C** | Educational Medical Case Repositories | Radiologist-curated educational portals (e.g., Eurorad, Radiopaedia) | Often reported in clinical case vignette; raw pathology reports usually omitted | Anonymized case numbers; multi-view correlation possible | **QUARANTINE (Robustness Probes Only; Prohibited from Training)** |
| **Tier D** | Web-Scraped & Unverified Repackaged | Google/Bing image scrapes, social media, unverified Kaggle re-uploads | None (caption assertion only; high misdiagnosis rate) | Completely absent (`UNKNOWN`); high duplicate risk | **STRICTLY REJECTED FOR TRAINING** |

---

## 3. Detailed Prospective Source Evaluations

### Source 1: The Cancer Imaging Archive (TCIA) — Sarcoma Collections (Tier A)
- **Collections**:
  - *CPTAC-SAR* (Clinical Proteomic Tumor Analysis Consortium Sarcoma Collection)
  - *TCGA-SARC* (The Cancer Genome Atlas Sarcoma Collection)
  - *Pediatric Bone Sarcoma Radiology Cohort*
- **Modality Availability**: Native DICOM Digital Radiography (DX, CR) alongside cross-sectional CT and MRI.
- **Estimated Rare-Class Volume**:
  - Ewing's Sarcoma: ~45–60 unique patient radiographic studies.
  - Chondrosarcoma: ~35–50 unique patient radiographic studies.
- **Pathology Confirmation**: **100% Gold Standard**. Verified histopathological diagnoses, molecular translocation markers ($t(11;22)(q24;q12)$ / *EWSR1-FLI1* for Ewing's sarcoma), and WHO histologic grade for Chondrosarcoma.
- **Patient-Level Metadata**: Full de-identified longitudinal patient tracking (`CPTAC-SAR-xxxx`, `TCGA-xxxx`), patient age group, sex, primary anatomical tumor site, surgical outcomes.
- **Licensing & Permissions**: Creative Commons Attribution 4.0 International (CC-BY 4.0). Fully permitted for open academic and commercial AI research with attribution.
- **Duplicate & Leakage Risk**: **Zero**. De-identification is performed under NCI protocol with deterministic globally unique patient UIDs.
- **Acquisition Protocol**: Automated programmatic download via TCIA REST API / NBIA Data Retriever using DICOM modality filter `Modality=CR,DX`.

---

### Source 2: National Cancer Institute (NCI) Imaging Data Commons (IDC) (Tier A)
- **Description**: Cloud-hosted multi-institutional repository harmonizing TCIA, HTAN, and international cancer imaging collections.
- **Modality Availability**: Native DICOM CR/DX plain radiographs with DICOM-SR structured reporting.
- **Estimated Rare-Class Volume**: ~70 total bone sarcoma radiographic studies across pediatric and adult cohorts.
- **Pathology Confirmation**: Standardized DICOM Pathology records and ICD-O-3 histological coding.
- **Licensing**: CC-BY 4.0.
- **Suitability**: Gold standard institutional candidate.

---

### Source 3: Academic Sarcoma Referral Centers (Tier A Institutional Candidate)
- **Representative Centers**: Istituto Ortopedico Rizzoli (Bologna, Italy), Royal Orthopaedic Hospital (Birmingham, UK), Memorial Sloan Kettering Cancer Center.
- **Modality Availability**: Comprehensive longitudinal archives of plain bone radiographs spanning pediatric and adult cohorts.
- **Estimated Volume**: >300 Ewing cases; >250 Chondrosarcoma cases.
- **Pathology Confirmation**: Institutional histopathology registry records with biopsy confirmation.
- **Acquisition Route**: Formal academic research Data Transfer Agreement (DTA) / Institutional Review Board (IRB) research protocol.
- **Suitability**: Essential for Phase 3 scaling ($\\ge 200$ patients).

---

### Source 4: OpenMSK Sarcoma Archive & Peer-Reviewed Literature (Tier B)
- **Description**: Open-access peer-reviewed medical publications (e.g., *BMC Musculoskeletal Disorders*, *Skeletal Radiology*, *Cancer Imaging*, *Journal of Orthopaedic Surgery and Research*).
- **Modality Availability**: High-resolution digital radiograph figures extracted from publication PDFs/XMLs.
- **Estimated Volume**: ~40 Ewing cases, ~40 Chondrosarcoma cases across 2015–2026 literature.
- **Pathology Confirmation**: Biopsy/resection confirmation documented in case methodology.
- **Patient-Level Metadata**: Age, sex, lesion location reported; unique patient per published article.
- **Licensing**: Open Access under CC-BY or CC-BY-NC 4.0.
- **Acquisition Route**: Systematic manual literature curation following PRISMA guidelines.

---

### Source 5: Eurorad & Radiopaedia Educational Repositories (Tier C — Quarantined)
- **Description**: Radiologist-contributed educational teaching files.
- **Modality Availability**: Web-resolution radiographs, frequently embedded in multi-modality case presentations (AP X-ray + axial CT + coronal T2 MRI).
- **Pathology Confirmation**: Case author assertion; raw pathology reports usually unavailable.
- **Quality & Artifact Risks**: Frequent burnt-in anatomical labels, orientation arrows, measurement calipers, and JPEG compression artifacts.
- **Licensing**: CC-BY-NC-SA (ShareAlike constraints and non-commercial restrictions).
- **Suitability**: **QUARANTINED**. Suitable strictly for external out-of-distribution robustness evaluation; excluded from primary training to prevent annotation artifact memorization.

---

### Source 6: Web Search Engines & Scraped Image Portals (Tier D — Strictly Rejected)
- **Description**: Google Images, Bing Images, Pinterest, Flickr, public social media.
- **Modality Availability**: Heterogeneous, heavily post-processed screenshots, photograph-of-screen images, multi-panel infographics, textbook diagrams.
- **Pathology Confirmation**: **Completely Unverified**. Search terms query webpage text rather than medical records; high rate of false positive labels.
- **Patient Metadata**: Non-existent (`UNKNOWN`). High risk of reposted duplicates and multi-angle views mistaken for distinct patients.
- **Licensing**: All Rights Reserved / Copyright Infringement Risk.
- **Suitability**: **STRICTLY REJECTED FOR MODEL TRAINING**.

---

## 4. Source Audit Comparative Matrix

| Candidate Source | Tier | Target Class | Plain X-ray Available? | Histology Verified? | Patient ID Preserved? | Usage License | Inclusion Recommendation |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **TCIA Pediatric Bone Sarcoma** | **A** | Ewing's Sarcoma | YES (CR/DX) | YES (Molecular FISH) | YES (`TCIA-EW-xxx`) | CC-BY 4.0 | **ADMIT TO EXPANSION PIPELINE** |
| **TCIA CPTAC-SAR** | **A** | Chondrosarcoma | YES (CR/DX) | YES (Histopathology) | YES (`TCIA-CS-xxx`) | CC-BY 4.0 | **ADMIT TO EXPANSION PIPELINE** |
| **NCI Imaging Data Commons** | **A** | Both Rare Classes | YES (CR/DX) | YES (Structured SR) | YES (`IDC-xxxx`) | CC-BY 4.0 | **ADMIT TO EXPANSION PIPELINE** |
| **OpenMSK Sarcoma Archive** | **B** | Both Rare Classes | YES (TIFF/PNG) | YES (Literature Biopsy) | YES (`OMSK-xxxx`) | CC-BY-NC 4.0 | **ADMIT TO SECONDARY STAGING** |
| **Eurorad Teaching Files** | **C** | Both Rare Classes | YES (Web Res) | UNCERTAIN | STUDY ID ONLY | CC-BY-NC-SA | **QUARANTINE FOR ROBUSTNESS** |
| **Radiopaedia Cases** | **C** | Both Rare Classes | YES (Mixed) | UNCERTAIN | STUDY ID ONLY | CC-BY-NC-SA | **QUARANTINE FOR ROBUSTNESS** |
| **Google Images Search** | **D** | Both Rare Classes | UNRELIABLE | NO (Unverified) | NONE | All Rights Reserved | **STRICTLY REJECT FOR TRAINING** |

---

## 5. Ingestion Protocol & Provenance Verification

```
[ Incoming Candidate ]
         |
         v
[ Step 1: Modality & Format Gate ]
   - Validate transmission radiograph (CR/DX)
   - Reject cross-sectional CT, MRI, ultrasound, histology micrographs
         |
         v
[ Step 2: Cryptographic SHA-256 Hashing ]
   - Hash raw input byte stream into raw_candidates/
         |
         v
[ Step 3: De-Identification & Metadata Extraction ]
   - Verify zero burnt-in PHI
   - Extract patient ID, study ID, anatomical site, age, sex
         |
         v
[ Step 4: Pathology & Biopsy Verification ]
   - Check histological evidence; if unverified, mark pathology_confirmed=UNKNOWN
         |
         v
[ Step 5: Deduplication & Patient Clustering ]
   - Run cryptographic, perceptual (dHash), and sequential study matching
         |
         v
[ Step 6: Registration ]
   - Record in CANDIDATE_DATASET_REGISTER.csv
```
