# PHASE 41: ACCESS ACTION PLAN
## STRATIFIED ACCESS PROTOCOLS FOR EXPANDING RARE BONE SARCOMA COHORTS
**OsteoXAI Research Initiative**  
**Audit Date:** September 18, 2026  
**Operating Principle:** Strict Legal Compliance, Provenance Integrity, and Human-in-the-Loop Dispatch  

---

### CATEGORY A: IMMEDIATELY DOWNLOADABLE / PUBLIC REPOSITORIES

#### 1. MedPix Teaching Files (U.S. National Library of Medicine)
* **Access Category:** Immediately Downloadable (Public Domain / Open Web / Open-i API)
* **Yield Potential:** **+8 unique Ewing Sarcoma patients** (12 radiographs); **+6 unique Chondrosarcoma patients** (9 radiographs).
* **Action Steps for Human Researcher:**
  1. Access `https://medpix.nlm.nih.gov/` or the NLM Open-i image search portal (`https://openi.nlm.nih.gov/`).
  2. Search queries:
     - `"Ewing sarcoma" AND modality:"Radiograph"`
     - `"Chondrosarcoma" AND modality:"Radiograph"`
  3. Validate pre-treatment status and biopsy-confirmed diagnosis from the clinical teaching narrative.
  4. Download full-resolution radiographs with original metadata and assign MedPix Case IDs (`MEDPIX_EW_XXX`, `MEDPIX_CS_XXX`).
  5. Ingest into `outputs/rare_class_expansion/incoming/` and run the automated intake validator (`scripts/rare_class_intake_validator.py`).

#### 2. BTXRD Dataset (Figshare DOI 10.6084/m9.figshare.27865398)
* **Access Category:** Immediately Downloadable (CC BY 4.0 Open Access)
* **Status for Rare Classes:** **CONDITIONAL REUSE ONLY**.
  - While `BTXRD.zip` (801 MB, 3,746 images) downloads immediately from `https://ndownloader.figshare.com/files/50653575`, rare malignant sarcomas are aggregated into a single non-specific class: **`other mt` (45 images)**.
* **Action Steps for Human Researcher:**
  1. Download `BTXRD.zip` to secure local staging.
  2. The 3,701 non-`other mt` images (Normal, Osteosarcoma, Benign lesions) can immediately serve as external negative and osteosarcoma controls.
  3. **DO NOT ADMIT** the 45 `other mt` images to the Ewing or Chondrosarcoma cohort until the corresponding author sub-classification key is received (see Category C below).

---

### CATEGORY B: FORMAL RESEARCH APPLICATION REQUIRED

#### 1. Royal National Orthopaedic Hospital (RNOH) NHS Trust / London Sarcoma Service
* **Access Category:** Application-Based NHS Research Access
* **Yield Potential:** **+25 unique Ewing patients**; **+30 unique Chondrosarcoma patients**.
* **Action Steps for Human Researcher:**
  1. Open prepared application: [`outputs/rare_class_expansion/access_requests/02_RNOH_NHS_APPLICATION.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/access_requests/02_RNOH_NHS_APPLICATION.md).
  2. Review investigator institutional affiliations, grant identifiers, and sign-off.
  3. Submit to the RNOH Research & Innovation Directorate: `rnoh.research@nhs.net` (cc: `rnoh.infogov@nhs.net`).
  4. Execute standard NHS Caldicott Data Sharing Agreement for non-interventional retrospective AI audit.

#### 2. UT MD Anderson Cancer Center (Department of Orthopaedic Oncology)
* **Access Category:** Institutional Data Use Agreement (DUA)
* **Yield Potential:** **+20 unique Ewing patients**; **+45 unique Chondrosarcoma patients**.
* **Action Steps for Human Researcher:**
  1. Open prepared application: [`outputs/rare_class_expansion/access_requests/05_MD_ANDERSON_DUA_APPLICATION.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/access_requests/05_MD_ANDERSON_DUA_APPLICATION.md).
  2. Submit to the Orthopaedic Oncology Academic Office (`sarcoma-research@mdanderson.org`) and Office of Technology Transfer (`transferoffice@mdanderson.org`).
  3. Request an IRB Non-Human Subjects Research (NHSR) determination under 45 CFR 46.102 for safe-harbor de-identified radiographs.

#### 3. Memorial Sloan Kettering Cancer Center (MSKCC)
* **Access Category:** Institutional Data Transfer Agreement (DTA)
* **Yield Potential:** **+35 unique Ewing patients**; **+20 unique Chondrosarcoma patients**.
* **Action Steps for Human Researcher:**
  1. Open prepared draft: [`outputs/rare_class_expansion/institutional_outreach/04_MSKCC_OUTREACH_EMAIL.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/institutional_outreach/04_MSKCC_OUTREACH_EMAIL.md).
  2. Transmit formal inquiry to Office of Technology Development (`techdev@mskcc.org`) and Sarcoma Service (`sarcomaresearch@mskcc.org`).
  3. Finalize non-profit research material transfer agreement.

#### 4. NCTN Data Archive / Children's Oncology Group (AEWS0031 & AEWS1031)
* **Access Category:** Ancillary Imaging Study Application (NCTN / COG)
* **Yield Potential:** **+40 unique pediatric Ewing patients**.
* **Action Steps for Human Researcher:**
  1. Open prepared application: [`outputs/rare_class_expansion/access_requests/03_NCI_TCIA_COG_APPLICATION.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/access_requests/03_NCI_TCIA_COG_APPLICATION.md).
  2. Register institutional profile at `https://nctn-data-archive.nci.nih.gov/`.
  3. Submit an Ancillary Imaging Study Proposal targeting baseline plain radiographs stored at IROC/QARC.
  4. Obtain institutional official signature on NCTN Master DUA.

---

### CATEGORY C: CORRESPONDING-AUTHOR PERMISSION REQUIRED

#### 1. DeepTIRP Multicenter Bone Tumor Consortium (Chao Tu / Haodong Xu)
* **Access Category:** Corresponding-Author Academic Data Request & Formal MTA
* **Target DOI:** `10.5281/zenodo.13858807` / *npj Precision Oncology* (2025; 9:72).
* **Yield Potential:** **+25 unique Ewing patients**; **+30 unique Chondrosarcoma patients**.
* **Action Steps for Human Researcher:**
  1. Open prepared email: [`outputs/rare_class_expansion/institutional_outreach/06_XIANGYA_OUTREACH_EMAIL.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/institutional_outreach/06_XIANGYA_OUTREACH_EMAIL.md).
  2. Send formal request to corresponding authors Prof. Chao Tu (`tuchao@csu.edu.cn`) and Dr. Haodong Xu (`xuhaodong@csu.edu.cn`).
  3. Request:
     - Release of de-identified radiographs for WHO-confirmed Ewing Sarcoma and Chondrosarcoma cases from the 1,992-patient multicenter cohort.
     - The corresponding histologic key linking `train.csv` / `val.csv` / `test.csv` patient numbers to specific sarcoma diagnoses.
  4. Sign bilateral non-commercial academic Material Transfer Agreement (MTA) per journal policy (30-day review timeline).

#### 2. BTXRD Corresponding Author Key (Shuo Yao / Haoran Wang / D. Lu)
* **Access Category:** Corresponding-Author Clinical Key Inquiry
* **Target DOI:** `10.1038/s41597-024-04311-y` (*Nature Scientific Data* 2024).
* **Yield Potential:** Up to **45 radiographs** (estimated 15–25 unique patients across rare malignancies).
* **Action Steps for Human Researcher:**
  1. Send formal academic inquiry to corresponding author Shuo Yao and Haoran Wang (Department of Radiology / Orthopedic Oncology).
  2. Request:
     - The detailed histopathologic breakdown of the 45 images labeled as `"other mt"` in `BTXRD/dataset.xlsx`.
     - Patient identifier mapping for multi-view grouping.
  3. Upon receipt of histology ground truth, immediately admit verified Ewing and Chondrosarcoma cases into `outputs/rare_class_expansion/verified/`.

---

### CATEGORY D: INSTITUTIONAL COLLABORATION REQUIRED

#### 1. IRCCS Istituto Ortopedico Rizzoli (Campanacci Bone Tumor Registry)
* **Access Category:** Bilateral Scientific Collaboration & European DTA
* **Yield Potential:** **+35 unique Ewing patients**; **+40 unique Chondrosarcoma patients** (Can independently eliminate 100% of both deficits).
* **Action Steps for Human Researcher:**
  1. Open prepared dossier: [`outputs/rare_class_expansion/access_requests/01_RIZZOLI_COLLABORATION_APPLICATION.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/access_requests/01_RIZZOLI_COLLABORATION_APPLICATION.md).
  2. Transmit formal collaborative proposal to the Scientific Directorate: `direzione.scientifica@ior.it` (cc: `urp@ior.it`).
  3. Propose joint authorship and shared algorithmic benchmarking on the Campanacci registry.
  4. Execute bilateral European Data Transfer Agreement complying with GDPR Art. 89.

#### 2. Technical University of Munich (TUM / Klinikum rechts der Isar)
* **Access Category:** Inter-University Research Collaboration
* **Yield Potential:** **+20 unique Ewing patients**; **+25 unique Chondrosarcoma patients**.
* **Action Steps for Human Researcher:**
  1. Open prepared dossier: [`outputs/rare_class_expansion/access_requests/04_TUM_DATA_REQUEST.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/access_requests/04_TUM_DATA_REQUEST.md).
  2. Transmit collaboration proposal to Prof. Dr. Marcus Makowski and Dr. Claudio von Schacky (`radiologie@mri.tum.de`).
  3. Finalize inter-university research agreement and share comparative evaluation benchmarks.

---

### CATEGORY E: INACCESSIBLE OR NOT SUITABLE (REJECTED SOURCES)

1. **HIBiSCus (Harmonization International Bone Sarcoma Consortium)**:
   * *Status:* **REJECTED**.
   * *Rationale:* Does not store or distribute radiographic images. Only contains clinical and genomic trial variables.
2. **The Cancer Imaging Archive (TCIA Public Catalog)**:
   * *Status:* **REJECTED FOR PLAIN RADIOGRAPHS**.
   * *Rationale:* TCIA sarcoma collections (`QIN-SARCOMA`, `Soft-tissue-Sarcoma`, `TCGA-SARC`) consist exclusively of MRI, CT, and PET. Zero plain radiographs (`CR`/`DX`) exist for primary bone sarcoma.
3. **Dead Figshare Link (DOI 10.6084/m9.figshare.25148336)**:
   * *Status:* **REJECTED (404 NOT FOUND)**.
   * *Rationale:* Citation error in literature. Real repository is BTXRD (DOI `10.6084/m9.figshare.27865398`), which is handled under Category A/C.
