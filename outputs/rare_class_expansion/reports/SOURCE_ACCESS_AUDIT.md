# OsteoXAI — Comprehensive Source Access & Technical Feasibility Audit
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Phase**: Phase 2 Real Open-Access Rare-Class X-Ray Acquisition  
**Date**: September 2026  
**Status**: Authoritative Forensic Investigation Document  

---

## 1. Executive Summary & Objective

This audit documents the systematic investigation of international public, institutional, and academic research repositories to locate genuine, uncollaged plain radiographs (CR/DX) of **Ewing's Sarcoma** and **Chondrosarcoma**.

In accordance with strict research integrity:
- No web scraping of Google Images or Radiopaedia was conducted.
- No access controls, Cloudflare protections, or robots restrictions were bypassed.
- No CT, MRI, PET, or histopathology micrographs were converted into synthetic X-rays.
- Repackaged copies of BTXRD were identified and rejected to avoid circular test-set contamination.

---

## 2. Exhaustive Audit of Evaluated Repositories

### Repository 1: The Cancer Imaging Archive (TCIA) & NCI Imaging Data Commons (IDC)
- **API Endpoint**: `https://services.cancerimagingarchive.net/nbia-api/services/v1/`
- **Official Portal**: [The Cancer Imaging Archive](https://www.cancerimagingarchive.net/)
- **Audited Collections**:
  - `CPTAC-SAR` (Clinical Proteomic Tumor Analysis Consortium Sarcoma Collection)
  - `TCGA-SARC` (The Cancer Genome Atlas Sarcoma Collection)
  - `QIN-SARCOMA` (Quantitative Imaging Network Sarcoma Collection)
  - `Soft-tissue-Sarcoma`
- **Modality Discovery**:
  - `CPTAC-SAR`: 135 MRI series, 124 CT series, 6 PET series (**0 CR/DX plain radiographs**).
  - `TCGA-SARC`: 20 MRI series, 13 CT series (**0 CR/DX plain radiographs**).
  - `QIN-SARCOMA`: 2,168 MRI series (**0 CR/DX plain radiographs**).
  - `Soft-tissue-Sarcoma`: 204 MRI, 51 CT, 51 PET, 306 RTSTRUCT series (**0 CR/DX plain radiographs**).
- **Global TCIA Radiograph Audit**:
  - An exhaustive query of all 156 TCIA collections for `Modality=CR` (12,660 series) and `Modality=DX` (3,836 series) established that plain radiographs exist exclusively in thoracic chest cohorts (`LIDC-IDRI`, `COVID-19-NY-SBU`, `MIDRC-RICORD-1C`, `VAREPOP-APOLLO`), multiple myeloma spine (`CMB-MML`), and phantom calibration data.
- **Verdict**: **REJECTED_MODALITY_MISMATCH**. TCIA does NOT possess plain radiographs of primary bone sarcomas.

---

### Repository 2: Figshare Public Research Repository
- **API Endpoint**: `https://api.figshare.com/v2/articles/search`
- **Official Portal**: [Figshare](https://figshare.com/)
- **Search Queries Executed**:
  - `Ewing sarcoma radiograph` (1 hit: liquid biopsy supplementary dataset)
  - `chondrosarcoma radiograph` (5 hits: soft tissue leiomyosarcoma, dedifferentiated case report slide)
  - `Ewing sarcoma x-ray` (3 hits: bone lymphoma, chest wall thesis, chemical synthesis)
  - `bone tumor radiograph dataset` (2 hits)
- **Critical Discovery — BTXRD Re-Identification**:
  - Query identified Article ID `27865398`: *"A Radiograph Dataset for the Classification, Localization, and Segmentation of Primary Bone Tumors"* (DOI: `10.6084/m9.figshare.27865398.v1`, CC BY 4.0), containing `BTXRD.zip` (840 MB).
  - Forensic inspection revealed that `BTXRD` is the exact underlying source from which OsteoXAI's legacy baseline dataset was created (`IMG000001.png` ... `ground_truth_annotations.json`).
  - **Compliance Action**: In strict accordance with prompt Rule 1 ("TIER D — REJECT: repackaged BTXRD copies"), this dataset was **REJECTED** from the expansion intake to prevent circular duplication and locked-test contamination.

---

### Repository 3: Dryad Digital Repository
- **API Endpoint**: `https://datadryad.org/api/v2/search`
- **Official Portal**: [Dryad](https://datadryad.org/)
- **Queries Executed**: `Ewing sarcoma radiograph`, `chondrosarcoma radiograph`, `bone tumor x-ray`.
- **Findings**: 0 datasets found. Dryad hosts ecological, evolutionary, and genetic research data; musculoskeletal tumor radiographs are not archived on Dryad.
- **Verdict**: **SOURCE_EXHAUSTED (0 matching records)**.

---

### Repository 4: Hugging Face Hub Datasets
- **API Endpoint**: `https://huggingface.co/api/datasets`
- **Official Portal**: [Hugging Face](https://huggingface.co/)
- **Queries Executed**: `bone-tumor`, `bone-cancer`, `osteosarcoma`, `sarcoma-xray`.
- **Findings**:
  - `salva-u/osteosarcoma-tumor-assessment`, `tatsuyaryu/OsteosarcomaHistopathologyClassification`, `CAIR-M3LLM/OsteosarcomaTumorAssessment`: Contain exclusively **histopathology microscopy slides** from UT Southwestern (rejected under Rule 4).
  - `VibhuRaj01/Bone_Tumor`: Composed of scraped Roboflow images and FracAtlas bone fracture images (rejected under Rule 1 as unverified Tier D scrape).
- **Verdict**: **REJECTED (Histopathology only or unverified scrapings)**.

---

### Repository 5: Zenodo Open Science Repository
- **API Endpoint**: `https://zenodo.org/api/records`
- **Official Portal**: [Zenodo](https://zenodo.org/)
- **Findings**: The automated REST API returned HTTP 403 Forbidden due to automated rate-limiting / bot protection. In accordance with Rule 3 ("NEVER bypass access controls"), no attempts were made to circumvent the restriction.
- **Verdict**: **ACCESS_RESTRICTED (HTTP 403)**.

---

### Repository 6: NCBI / Europe PubMed Central (Europe PMC) Open Access
- **API Endpoints**:
  - E-utilities (`esearch.fcgi`, `efetch.fcgi`)
  - Europe PMC REST API (`https://www.ebi.ac.uk/europepmc/webservices/rest/`)
  - Official Package Endpoint: `/supplementaryFiles`
- **Official Portal**: [Europe PMC](https://europepmc.org/)
- **Status**: **SUCCESSFULLY ACCESSED VIA OFFICIAL REST API**.
- **Access Protocol**:
  - Identified 905 open-access Ewing's Sarcoma and 1,419 Chondrosarcoma peer-reviewed papers under Creative Commons licenses (CC-BY 4.0 and CC-BY-NC 4.0).
  - Utilized the official `supplementaryFiles` REST service to download complete article figure ZIP archives.
  - Successfully downloaded and extracted 5 authentic clinical case assets into `outputs/rare_class_expansion/raw_candidates/PMC_OPEN_ACCESS/`.
- **Verdict**: **OFFICIAL REST PIPELINE OPERATIONAL**.
