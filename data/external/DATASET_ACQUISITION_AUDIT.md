# OsteoXAI External Dataset Acquisition Audit
**Document Identifier:** `OSTEOXAI-AUDIT-DATA-EXT-001`  
**Evaluation Scope:** Systematic discovery, forensic audit, licensing review, and isolated staging of candidate external datasets for Ewing sarcoma and Chondrosarcoma cohort expansion.  
**Taxonomy Target:** `NORMAL`, `BENIGN`, `OSTEOSARCOMA`, `EWING`, `CHONDROSARCOMA`  
**System Safeguard State:** Production Weights = FROZEN | Locked Test Set = SEALED | Training/Validation Data = UNTOUCHED | Retraining Embargo = ACTIVE  

---

## 1. Executive Summary

This audit establishes a rigorous, forensic, and evidence-based assessment of all candidate external datasets identified for potentially addressing the rare-class deficit in OsteoXAI (Ewing Sarcoma: current verified 34 patients / 45 radiographs; Chondrosarcoma: current verified 32 patients / 35 radiographs; research gate requirement $\ge 50$ unique patients per subtype).

Six external datasets spanning open-access platforms (Kaggle, Figshare, Roboflow), peer-reviewed academic literature, institutional PACS repositories, collaborative clinical databases, and pediatric cancer research commons were investigated:
1. **Kaggle "Bone Tumor Classification" Mirrors & Çifçi (2026) Candidate:** Repackagings of the Bone Tumor X-ray Radiograph Dataset (BTXRD) and TCIA histology patches. Contains zero unpooled, verified Ewing or Chondrosarcoma plain radiographs beyond existing project data.
2. **884-Image Primary Bone Tumor Radiograph Dataset (Hu et al. / Bone-CNN):** Claimed Figshare DOI (`10.6084/m9.figshare.25148336`) is 404 NOT FOUND. Superseded by BTXRD (`10.6084/m9.figshare.27865398`), where rare classes were pooled into 45 aggregate "other mt" images with withheld subtype ground truth.
3. **Munich / Freiburg Bone Tumor Radiograph Cohort (von Schacky et al., Radiology 2021):** A high-value clinical PACS cohort of 880 patients (87 Chondrosarcoma, 32 Ewing sarcoma). Access is legally controlled under EU GDPR Art. 89, requiring a formal bilateral Data Transfer Agreement (DTA) and ethics approval (dossier prepared in Phase 44). Not publicly downloadable online.
4. **Radiopaedia Primary Bone Tumor Cases:** Approximately 84 community-contributed cases (~29 Ewing, 25 Chondrosarcoma). Radiopaedia Terms of Use (Sections 4 & 7) explicitly forbid automated scraping, bulk data acquisition, and machine learning training ingestion without an enterprise data license.
5. **Harmonization International Bone Sarcoma Consortium (HIBiSCus / PCDC):** A clinical registry of >2,000 Ewing sarcoma patients hosted at the University of Chicago containing demographic, genomic, and outcome data, but exactly **0 plain radiographs**.
6. **Bone Cancer Detection Dataset (Ziya07 / Roboflow Universe):** 8,811 images downloaded and forensically audited. Strictly binary (`cancer` vs `normal`); zero histological subtype labels; 2,446 images are duplicates from BTXRD with severe label contamination (benign osteochondromas mislabeled as "normal"); 100% of images suffer from severe non-isotropic $640 \\times 640$ stretch distortion.

**Critical Outcome:** Across all public, immediately downloadable datasets, **exactly 0 new verified, histopathologically confirmed Ewing sarcoma or Chondrosarcoma plain radiographs** are available for immediate model training. All publicly posted "bone tumor" Kaggle archives are circular repostings of BTXRD or binary Roboflow scrapes. The legitimate expansion path remains institutional author/PACS outreach (Phase 44 dispatch packs to TUM Munich and Dr. Hu). Main training data, validation splits, and locked test splits remain 100% unmodified and bitwise invariant.

---

## 2. Candidate Datasets

| Dataset | Source / Platform | Downloadable | License | X-ray Modality | Ewing Cases | Chondrosarcoma Cases | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Kaggle Bone Tumor Classification** | Kaggle (`shukdevdatta`, `kefaet03`, `mohamedmgdan`) | YES (BTXRD Mirror) | MIT / Apache 2.0 / Unknown | Plain Radiograph | 0 verified new (Pooled in BTXRD) | 0 verified new (Pooled in BTXRD) | `NOT SUITABLE` |
| **Primary Bone Tumor 884** | Hu et al. / Bone-CNN (Figshare) | NO (DOI 404) | None (Unreachable) | Plain Radiograph | 0 downloadable (Pooled in BTXRD) | 0 downloadable (Pooled in BTXRD) | `NOT DOWNLOADABLE` |
| **Munich / Freiburg Cohort** | von Schacky et al., *Radiology* 2021 | NO (Clinical PACS) | Institutional DTA (GDPR Art. 89) | Plain Radiograph | 32 patients (45 radiographs) | 87 patients (118 radiographs) | `NOT DOWNLOADABLE` |
| **Radiopaedia Cases** | Radiopaedia.org | VIEWABLE ONLY (Scraping Banned) | CC BY-NC-SA / CC BY-NC-ND + Terms | Mixed (X-ray / CT / MRI) | ~29 cases | ~25 cases | `VALIDATION ONLY` |
| **HIBiSCus / PCDC** | Univ. of Chicago PCDC Portal | YES (Controlled Clinical) | PCDC Data Use Agreement | Clinical / Genomics Only (No X-ray) | 0 radiographs (>2,000 clinical) | 0 radiographs | `NOT SUITABLE` |
| **Bone Cancer Detection (Ziya07)** | Kaggle / Roboflow Universe | YES (Downloaded, 8,811 imgs) | CC0: Public Domain | Plain Radiograph | 0 (Binary only) | 0 (Binary only) | `DO NOT USE` |

---

## 3. Dataset-by-Dataset Findings

### 3.1 Kaggle Bone Tumor Classification (Mirrors & Çifçi 2026 Reference)
* **Provenance & Tracing:** The dataset cited in recent multimodal literature (e.g. Çifçi, *Applied Sciences* 2026) as containing ~180 bone tumor radiographs across 3 classes was forensically traced across the Kaggle platform. Candidate listings include `shukdevdatta/btxrd-bone-tumor-9-class-annotated` (1.15 GB), `kefaet03/bone-tumor-classification` (2.39 GB zip / 4.2 GB uncompressed), `mohamedmgdan/bone-tumor-x-ray-with-object-detection` (844 MB), and `musakhanalabazy/bone-tumor-dataset` (360 MB).
* **Download & Staging Status:** Inspected and staged under `data/external/kaggle_bone_tumor_classification/`.
* **Internal Structure & Files:** Mirror structure directly contains `BTXRD/Annotations/IMG000001.json` through `IMG001029.json` or YOLO bounding box files.
* **Classes & Class Counts:** In `shukdevdatta`, 9 classes are organized; however, Ewing sarcoma and Chondrosarcoma are not independently separated with validated ground truth. In `kefaet03`, the files mirror the exact 1,029 BTXRD images. Other listings (`gauravupadhyay0312/osteosarcoma`, `tarunperisetti/datasettcia`, `kavishreeps/sarcoma-prediction`) contain TCIA H&E histopathology tiles (1,144 tiles), not radiographs.
* **Metadata & Patient Identifiers:** Completely absent. No patient ID, study ID, accession number, or clinical demographics exist. Çifçi (2026) explicitly noted this fatal flaw, stating that the Kaggle radiographs lacked persistent patient identifiers, creating severe patient-level leakage risks across random splits.
* **Image Formats & Resolutions:** Formats are standard 8-bit JPEG. Resolutions vary according to the original BTXRD scans.
* **Duplicate & BTXRD Overlap:** 100% overlap with existing BTXRD data already present in OsteoXAI.
* **License & Restrictions:** Reposted under MIT, Apache 2.0, or Unknown without proof of patient consent or original institutional data-transfer rights.
* **Verdict:** Redundant circular reposting of data already in the project. Adds 0 new cases.

### 3.2 884-Image Primary Bone Tumor Radiograph Dataset (Hu et al. / Bone-CNN)
* **Provenance & Tracing:** Published by Hu et al. in *Bone-CNN*, describing 884 radiographs across 9 primary bone tumor classes (Osteosarcoma, Chondrosarcoma, Ewing sarcoma, Giant cell tumor, Fibrosarcoma, Osteoblastoma, Osteochondroma, Hemangioma, Chordoma).
* **Download & Staging Status:** NOT PUBLICLY DOWNLOADABLE. Staging folder created at `data/external/primary_bone_tumor_884/`.
* **Repository & DOI:** Claimed DOI `10.6084/m9.figshare.25148336` yields HTTP 404 NOT FOUND.
* **Dataset Evolution:** The authors subsequently expanded and published the BTXRD repository at `10.6084/m9.figshare.27865398` (1,029 images). However, in the released BTXRD, rare tumors were intentionally pooled into an aggregate class termed "other mt" (45 images). The distinct sub-histology labels for Ewing sarcoma and Chondrosarcoma were withheld from public distribution.
* **Author Outreach:** Formal author-controlled acquisition dispatch was created in Phase 44 (`outputs/rare_class_expansion/phase44_dispatch/btxrd/`). Until Dr. Hu responds with the unpooled mapping, this dataset cannot be staged as an independent 9-class dataset.
* **Verdict:** Unreachable via public link; superseded by BTXRD aggregate release.

### 3.3 Munich / Freiburg Bone Tumor Cohort (von Schacky et al., Radiology 2021)
* **Provenance & Tracing:** Published in *Radiology* (2021; 300:655-666, DOI: `10.1148/radiol.2021204025`). High-quality multi-institutional cohort from TUM Klinikum rechts der Isar (730 patients) and Freiburg University Hospital (150 patients).
* **Download & Staging Status:** NOT DOWNLOADABLE via public web link. Staging folder established at `data/external/munich_freiburg_bone_tumor/`.
* **Cohort Metrics:** 880 unique patients, 1,185 radiographs. Histologically confirmed diagnoses include:
  - Chondrosarcoma: 87 unique patients (118 radiographs)
  - Ewing sarcoma: 32 unique patients (45 radiographs)
  - Osteosarcoma: 34 unique patients (48 radiographs)
  - Benign / intermediate entities: 727 patients (974 radiographs)
* **Metadata & Provenance:** Full clinical provenance, gold-standard biopsy/resection histopathology confirmation, patient-level isolation, and anatomical segmentation masks.
* **Legal & Regulatory Requirements:** Protected Health Information governed by EU GDPR (Art. 89), German BDSG, and BayKrG. Requires a formal bilateral Data Transfer Agreement (DTA) and Ethikkommission approval.
* **OsteoXAI Dispatch Pack:** Prepared in Phase 44 (`outputs/rare_class_expansion/phase44_dispatch/tum/`) addressed to Dr. von Schacky and Prof. Dr. Makowski.
* **Verdict:** Highest clinical and scientific quality, but strictly non-public; requires executed DTA before data ingestion.

### 3.4 Radiopaedia Primary Bone Tumor Case Collections
* **Provenance & Tracing:** Case collections assembled from Radiopaedia.org, encompassing approximately 84 primary bone tumor cases (29 Ewing sarcoma, 25 Chondrosarcoma, 30 Osteosarcoma).
* **Download & Staging Status:** Staging folder created at `data/external/radiopaedia/`. Images NOT downloaded due to explicit legal restrictions.
* **License Audit:** Individual cases are licensed under Creative Commons Non-Commercial (CC BY-NC-SA or CC BY-NC-ND). Crucially, the **Radiopaedia Terms of Use (Sections 4 & 7)** strictly govern the site:
  1. Automated bulk scraping, harvesting, or spidering is explicitly prohibited.
  2. Use of images to train, validate, evaluate, or benchmark artificial intelligence or machine learning models without an explicit written enterprise data license agreement with Radiopaedia Australia Pty Ltd is strictly prohibited.
  3. The "No Derivatives" (ND) restriction prevents preprocessing, cropping, resizing, normalization, or feature representation extraction.
* **Imaging Quality:** Heterogeneous modalities (CT, MRI, X-ray mixed); severe lossy JPEG compression; annotations, arrows, and measurement markers burned into pixel matrices.
* **Verdict:** VALIDATION ONLY / POTENTIAL REFERENCE ONLY — strictly prohibited from automated ingestion into ML training pipeline.

### 3.5 Harmonization International Bone Sarcoma Consortium (HIBiSCus / PCDC)
* **Provenance & Tracing:** Pediatric Cancer Data Commons (PCDC) at the University of Chicago. Aggregates data from international clinical trials (EURO-E.W.I.N.G. 99, COG, etc.) encompassing >2,000 Ewing sarcoma patients.
* **Download & Staging Status:** Staging folder created at `data/external/hibiscus/`.
* **Modality Audit:** HIBiSCus is exclusively a clinical, phenotypic, and genomic data repository. It tracks patient demographics, disease stage, EWSR1 fusion status, chemotherapy protocols, and survival outcomes. It contains exactly **0 plain radiographs**.
* **Verdict:** NOT SUITABLE FOR DIRECT X-RAY TRAINING.

### 3.6 Bone Cancer Detection Dataset (Ziya07 / Roboflow Universe)
* **Provenance & Tracing:** Downloaded via Kaggle API (`ziya07/bone-cancer-detection-dataset`) and staged in `data/external/bone_cancer_detection_dataset/`.
* **File & Split Audit:** 8,811 total JPEG images across three pre-defined splits:
  - Train: 7,049 images (`_classes.csv`: 4,500 cancer, 2,549 normal)
  - Valid: 881 images (`_classes.csv`: 559 cancer, 322 normal)
  - Test: 881 images (`_classes.csv`: 559 cancer, 322 normal)
  - Dataset totals: 5,618 cancer, 3,193 normal.
* **Resolution & Format:** Exactly 100% of images (8,811 / 8,811) are formatted as 3-channel RGB JPEGs resized to exactly $640 \\times 640$ pixels.
* **Preprocessing & Morphological Distortion:** Severe non-isotropic stretching. Radiographs with natural rectangular aspect ratios (e.g. $1:2$ or $3:4$ long-bone views) were stretched uniformly into a square $640 \\times 640$ matrix without aspect-preserving padding, severely distorting cortical bone thickness, periosteal reaction geometry, and lesion borders.
* **Duplicate & Overlap Audit:**
  - Internal duplicates: 1,059 duplicate hash groups involving 2,118 identical images distributed across train, valid, and test splits (severe split leakage).
  - BTXRD overlap: 2,446 images are resized duplicates scraped from BTXRD.
  - Fatal clinical label noise: Benign osteochondroma cases scraped from BTXRD were assigned to the "normal" class in this dataset, creating lethal false-negative clinical contamination.
* **Patient Metadata:** Completely absent.
* **Verdict:** DO NOT USE. Zero subtype labels, severe label contamination, BTXRD duplication, and morphological distortion.

---

## 4. OsteoXAI Label Mapping

Strict adherence to the OsteoXAI clinical protocol forbids mapping generic cancer labels to subtype categories. Source labels must be confirmed by histopathology:

| Source Dataset | Source Label | Sample Count | Target OsteoXAI Class | Diagnostic Confidence | Mapping Action | Clinical Rationale |
| :--- | :--- | :---: | :--- | :---: | :--- | :--- |
| `kaggle_bone_tumor_classification` | Ewing Sarcoma | 60 | `EWING` | LOW | DO NOT MAP | Circular BTXRD derivative; unverified ground truth; zero patient IDs. |
| `kaggle_bone_tumor_classification` | Chondrosarcoma | 60 | `CHONDROSARCOMA` | LOW | DO NOT MAP | Circular BTXRD derivative; unverified ground truth; zero patient IDs. |
| `kaggle_bone_tumor_classification` | Osteosarcoma | 60 | `OSTEOSARCOMA` | LOW | DO NOT MAP | Duplicate of existing OsteoXAI BTXRD cases. |
| `primary_bone_tumor_884` | Ewing sarcoma | 75 | `EWING` | HIGH (Paper) / NONE (Release) | AWAIT AUTHOR UNPOOLING | Paper confirmed histology, but release pooled into "other mt". |
| `primary_bone_tumor_884` | Chondrosarcoma | 105 | `CHONDROSARCOMA` | HIGH (Paper) / NONE (Release) | AWAIT AUTHOR UNPOOLING | Paper confirmed histology, but release pooled into "other mt". |
| `munich_freiburg_bone_tumor` | Chondrosarcoma | 118 | `CHONDROSARCOMA` | HIGH | CONDITIONAL UPON DTA | Biopsy-confirmed PACS cohort (87 unique patients). |
| `munich_freiburg_bone_tumor` | Ewing sarcoma | 45 | `EWING` | HIGH | CONDITIONAL UPON DTA | Biopsy-confirmed PACS cohort (32 unique patients). |
| `radiopaedia` | Ewing sarcoma | 29 | `EWING` | MEDIUM | VALIDATION ONLY / DO NOT MERGE | Legally restricted by Terms of Use; AI training prohibited without license. |
| `radiopaedia` | Chondrosarcoma | 25 | `CHONDROSARCOMA` | MEDIUM | VALIDATION ONLY / DO NOT MERGE | Legally restricted by Terms of Use; AI training prohibited without license. |
| `bone_cancer_detection_dataset` | cancer | 5,618 | `CANNOT MAP` | NONE | DO NOT MAP | Generic cancer cannot be assigned to rare subtype classes. |
| `bone_cancer_detection_dataset` | normal | 3,193 | `NORMAL` | LOW | DO NOT MAP | Severe label noise: benign osteochondromas mislabeled as normal. |

---

## 5. Ewing Sarcoma Expansion Potential

* **Current Verified Baseline:** 34 unique patients / 45 radiographs.
* **Deficit to Research Gate ($\ge 50$ patients):** 16 unique patients.
* **Publicly Acquired Verified Ewing Radiographs from Investigated Datasets:** **0**.
* **Detailed Breakdown:**
  - Kaggle mirrors (`shukdevdatta`, `kefaet03`, etc.): 0 new verified images (repackaged BTXRD).
  - Primary Bone Tumor 884: 0 publicly downloadable images (DOI 404; author outreach pending).
  - Munich / Freiburg Cohort: 0 immediately available (+32 patients / +45 radiographs locked behind DTA).
  - Radiopaedia: 0 legally usable for training (+29 cases restricted to browser reference).
  - HIBiSCus: 0 radiographs (genomic/clinical database only).
  - Bone Cancer Detection (Ziya07): 0 (binary only; no subtype classification).
* **Conclusion:** The public domain contains 0 unencumbered, non-duplicated, histopathologically confirmed Ewing sarcoma radiographs. The gate of $\ge 50$ patients can only be attained through institutional DTA execution (Munich/Freiburg) or author unpooling (BTXRD).

---

## 6. Chondrosarcoma Expansion Potential

* **Current Verified Baseline:** 32 unique patients / 35 radiographs.
* **Deficit to Research Gate ($\ge 50$ patients):** 18 unique patients.
* **Publicly Acquired Verified Chondrosarcoma Radiographs from Investigated Datasets:** **0**.
* **Detailed Breakdown:**
  - Kaggle mirrors: 0 new verified images (repackaged BTXRD).
  - Primary Bone Tumor 884: 0 publicly downloadable images (DOI 404; author outreach pending).
  - Munich / Freiburg Cohort: 0 immediately available (+87 patients / +118 radiographs locked behind DTA).
  - Radiopaedia: 0 legally usable for training (+25 cases restricted to browser reference).
  - HIBiSCus: 0 radiographs.
  - Bone Cancer Detection (Ziya07): 0.
* **Conclusion:** Exactly 0 verified Chondrosarcoma radiographs are available for immediate training ingestion. The Munich/Freiburg cohort alone (+87 patients) would comfortably surpass the research gate once the bilateral DTA is signed.

---

## 7. BTXRD Overlap Analysis

A central requirement of OsteoXAI data governance is preventing duplicate ingestion of BTXRD images. Cross-dataset hashing revealed massive circularity:

1. **`bone_cancer_detection_dataset` (Ziya07 / Roboflow):**
   - 2,446 images match BTXRD filenames and visual signatures.
   - Exact SHA256 matches: 0 (due to Roboflow re-encoding, JPEG re-compression, and $640 \\times 640$ resizing).
   - Perceptual / feature overlap: 2,446 images.
   - Severe contamination: Roboflow scraping assigned benign osteochondromas to the `normal` class.
2. **Kaggle Mirrors (`shukdevdatta`, `kefaet03`, `musakhanalabazy`):**
   - 1,029 / 1,029 images are direct, bitwise or re-formatted copies of BTXRD.
   - Exact SHA256 / filename matches: 1,029.
   - Re-ingesting these would result in 100% data leakage into existing training/test distributions.
3. **Primary Bone Tumor 884 (Hu et al.):**
   - Direct parent lineage to BTXRD.
4. **Munich / Freiburg Cohort:**
   - 0% overlap. Independent German university clinical cohort.

---

## 8. Patient-Level Leakage Risk

* **The Core Vulnerability:** In medical imaging, evaluating models on images from patients whose other radiographs were used during training causes catastrophic data leakage and artificially inflated performance estimates.
* **Kaggle & Roboflow Absence of Identifiers:** Neither `ziya07/bone-cancer-detection-dataset` nor the Kaggle bone tumor mirrors provide patient, study, or accession identifiers.
* **Internal Split Leakage Detected:** Forensic audit of `ziya07` identified **1,059 duplicate image groups (2,118 images)** appearing simultaneously in `train/`, `valid/`, and `test/` splits. Training on these splits results in immediate memorization rather than generalization.
* **Institutional Governance Requirement:** OsteoXAI enforces strict patient-level splitting (as locked in `outputs/splits/test_split_LOCKED.csv`). No dataset lacking persistent patient identifiers can be admitted into the production or rare-class evaluation pipeline.

---

## 9. License / Academic Use Assessment

| Dataset | Declared License | Redistribution | Commercial Use | ML Model Training | Legal Recommendation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kaggle_bone_tumor_classification` | MIT / Apache 2.0 / Unknown | Contested | Contested | UNCERTAIN / HIGH RISK | **FLAG FOR LEGAL REVIEW:** Third-party re-upload of patient scans without documented consent. |
| `primary_bone_tumor_884` | CC BY 4.0 (for BTXRD) | Permitted | Permitted | PERMITTED (If acquired) | **SAFE UPON RELEASE:** Requires author unpooling. |
| `munich_freiburg_bone_tumor` | Institutional DTA (GDPR Art. 89) | Prohibited | Prohibited | PERMITTED (Under DTA) | **FORMAL CONTRACT REQUIRED:** Bilateral agreement and ethics approval. |
| `radiopaedia` | CC BY-NC-SA / CC BY-NC-ND + Terms | Prohibited | Prohibited | PROHIBITED WITHOUT LICENSE | **STRICT PROHIBITION:** Terms of Use explicitly forbid ML training ingestion. |
| `hibiscus` | PCDC Data Use Agreement | Prohibited | Prohibited | TABULAR ONLY | **RESTRICTED:** Non-imaging clinical data only. |
| `bone_cancer_detection_dataset` | CC0: Public Domain | Permitted | Permitted | Permitted | **LEGAL BUT CLINICALLY CONTAMINATED:** Do not use. |

---

## 10. Data Quality Concerns

1. **Non-Isotropic Aspect-Ratio Stretching:** The 8,811 images in `bone_cancer_detection_dataset` were forcibly squeezed into $640 \\times 640$ squares. Radiographic diagnostic features (cortical destruction, codman triangles, sunburst periosteal reaction) depend strictly on true spatial aspect ratios. Non-isotropic distortion severely impairs feature extraction.
2. **Clinical Label Noise & Inversion:** In `bone_cancer_detection_dataset`, hundreds of true benign bone tumors were misclassified as normal bone. Ingesting this data would actively destroy classifier sensitivity for benign and normal cases.
3. **Absence of Ground-Truth Biopsy Reports:** Kaggle uploads rely on unverified community folder labels without accompanying histopathology reports or surgical records.
4. **Compression Artifacts & Burned-in Calipers:** Radiopaedia images suffer from lossy multi-generation compression and burned-in radiological annotations (arrows, measurements) that create strong spurious feature shortcuts for convolutional backbones.

---

## 11. Recommended Candidate Status

In accordance with strict OsteoXAI data governance rules, every investigated source is assigned an objective, non-subjective status:

| Dataset | Objective Status | Factual Justification |
| :--- | :--- | :--- |
| **Kaggle Bone Tumor Classification (Mirrors / Çifçi 2026)** | `NOT SUITABLE` | 100% circular duplicate of existing BTXRD data; rare classes unseparated; zero patient identifiers; severe patient leakage risk. |
| **Primary Bone Tumor 884 (Hu et al. / Bone-CNN)** | `NOT DOWNLOADABLE` | Claimed Figshare DOI is 404; public BTXRD pooled Ewing and Chondrosarcoma into 45 aggregate "other mt" images. Requires author unpooling. |
| **Munich / Freiburg Cohort (von Schacky et al., *Radiology* 2021)** | `NOT DOWNLOADABLE` | Restricted institutional clinical research PACS cohort governed by GDPR Art. 89; requires executed bilateral DTA and IRB approval. |
| **Radiopaedia Case Collections** | `VALIDATION ONLY` | Radiopaedia Terms of Use (Sec. 4 & 7) explicitly prohibit automated harvesting and ML model training without an enterprise data license. Non-derivative clause forbids preprocessing. |
| **HIBiSCus / PCDC Ewing Sarcoma Registry** | `NOT SUITABLE` | Non-imaging clinical/genomic registry containing 0 plain radiographs. |
| **Bone Cancer Detection Dataset (Ziya07 / Roboflow)** | `DO NOT USE` | Strictly binary (`cancer` vs `normal`); 0 subtype labels; 2,446 BTXRD duplicates; severe label contamination (benign tumors labeled normal); non-isotropic $640 \\times 640$ distortion. |

---

## Final Governance Directive

**NO DATA MERGING HAS OCCURRED.**
- `data/train/`, `data/val/`, and `data/test/` remain completely untouched.
- `outputs/splits/test_split_LOCKED.csv` remains bitwise invariant (SHA-256: `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b`).
- Production weights (`backend/weights/bone_tumor_efficientnet.pth`) remain frozen and intact.
- Retraining embargo remains strictly ACTIVE.
- All candidate sources are safely isolated in `data/external/`.
- Awaiting user explicit review and decision.
