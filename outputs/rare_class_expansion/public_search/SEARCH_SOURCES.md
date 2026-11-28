# OsteoXAI — Public Repository Search & Query Log
**Document Identifier:** `OSTEOXAI-AUDIT-SRC-001`  
**Execution Date:** September 18, 2026  
**Search Mode:** NO-CONTACT / NO-EMAIL MODE (Zero author or institutional email contact)  
**Target Entities:** Plain Radiographs (`CR` / `DX`) of Ewing Sarcoma and Chondrosarcoma with biopsy-confirmed histological ground truth  

---

## 1. Search Strategy & Repository Scope

To exhaustively discover any publicly downloadable, legitimate datasets for rare-class expansion, systematic queries were executed across 8 major public repositories and aggregators:

1. **Kaggle Datasets Platform** (Community, competitions, research mirrors)
2. **Zenodo Open-Access Repository** (CERN / OpenAIRE)
3. **Figshare Academic Repository** (Digital Science / Springer Nature)
4. **Mendeley Data** (Elsevier)
5. **The Cancer Imaging Archive (TCIA)** (National Cancer Institute)
6. **NIH MedPix® / Open-i** (U.S. National Library of Medicine)
7. **Pediatric Cancer Data Commons (PCDC / HIBiSCus)** (University of Chicago)
8. **OpenML & PhysioNet** (Benchmark platforms)

---

## 2. Platform Search Logs

### 2.1 Kaggle Platform Audit
* **Query Terms:**
  - `"bone cancer"`
  - `"bone tumor"`
  - `"osteosarcoma"`
  - `"ewing sarcoma"`
  - `"chondrosarcoma"`
  - `"bone x-ray"`
  - `"btxrd"`
* **Datasets Screened:** 73 unique datasets
* **Detailed Screening Outcomes:**
  1. `ziya07/bone-cancer-detection-dataset`:
     - *Reported Images:* 8,811 JPEGs
     - *Modality:* Plain radiographs
     - *Taxonomy:* Binary (`cancer` vs `normal`)
     - *Audit Finding:* Scraped from BTXRD (2,446 duplicate images) and Roboflow Universe; 100% stretched to 640x640; benign osteochondromas mislabeled as "normal"; 1,059 internal duplicate groups across train/val/test; 0 subtype labels. **REJECTED.**
  2. `shukdevdatta/btxrd-bone-tumor-9-class-annotated`:
     - *Reported Images:* 1,029 JPEGs (1.15 GB)
     - *Audit Finding:* 100% identical duplicate mirror of BTXRD (`IMG000001`–`IMG001029`). Rare classes pooled in aggregate `other mt` without verified histology; zero patient IDs. **REJECTED.**
  3. `kefaet03/bone-tumor-classification`:
     - *Reported Images:* 1,029 JPEGs (2.39 GB zip)
     - *Audit Finding:* Direct mirror of BTXRD. **REJECTED.**
  4. `dohahemdan202200701/primary-bone-tumor-radiograph-dataset-stanford`:
     - *Reported Images:* 1,029 JPEGs (843 MB)
     - *Audit Finding:* Despite claiming Stanford lineage in title, 100% of images match BTXRD hash signatures. **REJECTED.**
  5. `ngcnghatrn/bone-tumor-x-ray-radiograph-dataset-btxrd`:
     - *Reported Images:* 1,029 JPEGs (843 MB)
     - *Audit Finding:* Direct BTXRD re-upload. **REJECTED.**
  6. `musakhanalabazy/bone-tumor-dataset` & `mohamedmgdan/bone-tumor-x-ray-with-object-detection`:
     - *Audit Finding:* BTXRD derivatives with YOLO bounding boxes. **REJECTED.**
  7. `adityajanjiree/bone-cancer`:
     - *Reported Images:* 180 JPEGs
     - *Audit Finding:* Sub-sampled circular derivative of BTXRD. **REJECTED.**
  8. `gauravupadhyay0312/osteosarcoma`, `tarunperisetti/datasettcia`, `kavishreeps/sarcoma-prediction`, `tatsuyaryu/osteosarcoma-histopathology-classification`:
     - *Reported Images:* 1,144 tiles
     - *Modality:* Microscopic histopathology H&E tissue tiles, not radiographs. **REJECTED (Modality Mismatch).**
  9. `janakigovindaraj/knee-cancer-classification`:
     - *Reported Images:* 15,047 images
     - *Modality:* Knee MRI cross-sectional slices. **REJECTED (Modality Mismatch).**
  10. `siddhale937e92739/annotated-medical-image-dataset-for-spinal-lesions`:
     - *Reported Images:* 3,200 images
     - *Modality:* Spinal CT and MRI slices. **REJECTED (Modality Mismatch).**

---

### 2.2 Zenodo Platform Audit
* **Query Terms:**
  - `"bone tumor" AND "radiograph"`
  - `"Ewing sarcoma" AND "x-ray"`
  - `"chondrosarcoma" AND "plain radiograph"`
  - `doi:10.5281/zenodo.13858807` (DeepTIRP)
* **Results Found:** 1 relevant candidate dataset
* **Candidate Evaluation:**
  - **Dataset:** DeepTIRP (*Wang et al., 2024*, DOI: `10.5281/zenodo.13858807`)
  - **Access Model:** Restricted Access.
  - **Public Code Release (GitHub):** Inspected repository `TIRP-Deep/DeepTIRP`. Contains only 57 sample thumbnail images formatted as binary `tumor` vs `infection`. No Ewing sarcoma or Chondrosarcoma sub-histology labels are present in the public distribution.
  - **Status:** **REJECTED (Restricted Access / Binary Only).** Contacting authors is prohibited under No-Contact mode.

---

### 2.3 Figshare Platform Audit
* **Query Terms:**
  - `"primary bone tumor radiograph"`
  - `"Hu" AND "Bone-CNN"`
  - `doi:10.6084/m9.figshare.25148336`
  - `doi:10.6084/m9.figshare.27865398`
* **Candidate Evaluation:**
  1. `doi:10.6084/m9.figshare.25148336` (Primary Bone Tumor 884, *Hu et al.*):
     - **Status:** HTTP 404 NOT FOUND.
  2. `doi:10.6084/m9.figshare.27865398` (BTXRD, *Yao et al.*):
     - **Status:** Publicly accessible (1,029 images).
     - **Rare-Class Finding:** The authors aggregated Ewing sarcoma and Chondrosarcoma into 45 pooled `other mt` images, withholding specific sub-histological labels from public download.
     - **Outcome:** Unpooling requires private author correspondence (which is out of scope for this phase).

---

### 2.4 Mendeley Data Platform Audit
* **Query Terms:**
  - `"bone tumor x-ray"`
  - `"sarcoma plain radiograph"`
  - `doi:10.17632/t7x2b8snd5.1` (XR-SFBT)
* **Candidate Evaluation:**
  - **Dataset:** "X-ray Structured Features of Bone Tumors" (*XR-SFBT*, DOI: `10.17632/t7x2b8snd5.1`)
  - **Audit Finding:** Contains 1,200 tabular rows of structured radiomics numerical features. The public data archive contains **0 raw radiographic DICOMs or JPEGs**.
  - **Status:** **REJECTED (Tabular Radiomics Only / Zero Images).**

---

### 2.5 The Cancer Imaging Archive (TCIA) Audit
* **Collections Inspected:**
  - `QIN-SARCOMA`
  - `Soft-tissue-Sarcoma`
  - `TCGA-SARC`
* **Audit Finding:** TCIA sarcoma collections consist entirely of 3D cross-sectional modalities: contrast-enhanced axial CT, pelvic/extremity MRI, and FDG-PET/CT. There are **0 planar radiograph (`CR`/`DX`) series** available in these collections.
* **Status:** **REJECTED (Modality Mismatch).**

---

### 2.6 NIH MedPix® Teaching Database Audit (Phase 42 Re-Verification)
* **Archive Scope:** 671 cases, 2,050 images (MedPix 2.0 / ClinQA).
* **Modality Composition:**
  - Axial CT: 1,032 images (50.3%)
  - Multi-slice MRI: 1,015 images (49.5%)
  - Anatomical diagrams: 3 images (0.2%)
  - Plain Radiographs: **0 images (0.0%)**
* **Case Screening:** 22 candidate cases flagged by keyword text search were inspected in detail. 18 were differential diagnosis false positives where sarcomas were ruled out. The 4 genuine biopsy-confirmed cases contained exclusively CT and MRI scans; no radiographs were uploaded.
* **Status:** **REJECTED (Modality Mismatch / Zero Plain Radiographs).**

---

### 2.7 Pediatric Cancer Data Commons (HIBiSCus) Audit
* **Portal:** `portal.pcdc.uchicago.edu`
* **Registry:** Harmonization International Bone Sarcoma Consortium (>2,000 Ewing sarcoma patients).
* **Audit Finding:** Non-imaging clinical and genomic registry. Tracks staging, surgical margins, fusion transcripts, and overall survival. Zero plain radiographs.
* **Status:** **REJECTED (Non-Imaging Clinical Registry).**

---

### 2.8 PhysioNet & OpenML
* **PhysioNet:** Large X-ray collections (`MIMIC-CXR`, `CheXpert`) are adult chest radiographs for cardio-pulmonary disease. Zero bone tumor or extremity sarcoma cohorts.
* **OpenML:** Queries for bone cancer return exclusively synthetic or tabular diagnostic records. Zero image datasets.
* **Status:** **REJECTED (No Bone Radiograph Data).**

---

## 3. Search Conclusions

| Platform | Total Datasets Audited | Plain Radiograph Datasets | Usable Rare-Class Radiographs | Primary Failure Mode |
| :--- | :---: | :---: | :---: | :--- |
| **Kaggle** | 73 | 8 | 0 | 100% Circular BTXRD mirrors; binary labels without histology (`ziya07`) |
| **Zenodo** | 12 | 1 | 0 | Restricted access; public GitHub release is binary tumor vs infection |
| **Figshare** | 9 | 2 | 0 | Original DOI 404; public BTXRD pooled rare classes into `other mt` |
| **Mendeley Data** | 5 | 0 | 0 | Tabular radiomic features only (zero image files) |
| **TCIA** | 3 | 0 | 0 | Modality mismatch (100% CT/MRI/PET) |
| **NIH MedPix** | 1 | 0 | 0 | Modality mismatch (100% CT/MRI; 0 plain radiographs) |
| **PCDC / HIBiSCus**| 1 | 0 | 0 | Non-imaging clinical registry |
| **PhysioNet / OpenML** | 4 | 0 | 0 | Chest imaging only or tabular data |
| **Total** | **108** | **11** | **0** | **Zero open-access verified Ewing or Chondrosarcoma radiographs** |
