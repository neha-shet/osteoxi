# OsteoXAI — Phase 3 Source Exhaustion & Technical Feasibility Audit
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Phase**: Phase 3 Acquisition Escalation  
**Date**: September 2026  
**Status**: Authoritative Scientific Feasibility Audit  

---

## 1. Scope & Objective

Phase 3 executed an aggressive, multi-repository search escalation to determine whether the Phase 1 target ($\\ge 50$ unique patients per class) or Phase 2 target ($\\ge 100$ unique patients per class) could be achieved through public, open-access biomedical repositories without violating data integrity rules.

In strict compliance with project directives:
- Zero web scraping of Google Images, Bing, or Radiopaedia.
- Zero bypassing of Cloudflare, rate limits, robots.txt, or paywalls.
- Zero conversion of 3D CT/MRI scans into synthetic 2D X-rays.
- Zero admission of repackaged BTXRD copies.
- Zero fabrication of cases or artificial padding of patient counts.

---

## 2. Comprehensive Repository Audit & Exhaustion Analysis

| Repository / Source | Protocols & Endpoints Queried | Target Relevance | Findings & Technical Barriers | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **The Cancer Imaging Archive (TCIA) / NCI IDC** | NBIA REST API v1 (`getCollectionValues`, `getModalityValues`, `getSeries`) across all 156 collections | High initial priority | Sarcoma collections (`CPTAC-SAR`, `TCGA-SARC`, `QIN-SARCOMA`, `Soft-tissue-Sarcoma`) contain **0 CR/DX plain radiographs** (100% CT, MRI, PET, RTSTRUCT). CR/DX series in TCIA exist exclusively in chest and phantom cohorts. | **EXHAUSTED (0 Plain Bone Radiographs)** |
| **Figshare Research Repository** | REST Search API (`/v2/articles/search`) | High | Identified Article `27865398` (`BTXRD.zip`, 840 MB). Forensic analysis confirmed it is the parent source of OsteoXAI's legacy baseline dataset. Other sarcoma hits were text slides, chemical liquid biopsies, or soft-tissue leiomyosarcomas. | **REJECTED_DUPLICATE (BTXRD Re-Identification)** |
| **Dryad Digital Repository** | REST API (`/api/v2/search`) | Medium | 0 bone sarcoma radiograph datasets found. Repository archives ecological and genomic data. | **EXHAUSTED (0 Hits)** |
| **Hugging Face Hub** | REST Hub API (`/api/datasets`) | Medium | Datasets matching sarcoma/bone tumor contain exclusively histopathology microscopy slides (UT Southwestern) or unverified Roboflow/FracAtlas scrapes. | **REJECTED_MODALITY_MISMATCH** |
| **Zenodo Open Science** | REST Records API (`/api/records`) | Medium | REST API returned HTTP 403 Forbidden due to bot-detection / lack of institutional tokens. In compliance with Rule 3, no circumvention was attempted. | **ACCESS_RESTRICTED (HTTP 403)** |
| **NCBI / Europe PMC Open Access** | E-utilities (`esearch`, `efetch`) & Europe PMC REST (`/supplementaryFiles`) | High | Indexed 109 unique candidate case studies. Exhaustive screening of 60 studies confirmed that ~85% of literature figures are **multi-panel composite collages**, postoperative hardware reconstructions, or benign differential mimics. Successfully downloaded 5 case packages, resulting in **+3 verified Ewing patients** and **+1 verified Chondrosarcoma patient**. | **PARTIALLY SUCCESSFUL / INDIVIDUAL CAPACITY EXHAUSTED** |

---

## 3. Why Automated Open-Web APIs Have Reached Their Ceiling

1. **Epidemiological Rarity of Primary Bone Sarcomas**:
   - Ewing's Sarcoma has an annual incidence of $\\approx 1$ per $1,000,000$ (primarily pediatric/adolescent).
   - Conventional Chondrosarcoma has an annual incidence of $\\approx 2$ to $3$ per $1,000,000$ (primarily older adults).
   - Consequently, open-access medical journals publish single-case reports of rare anatomical presentations, not large uncompressed imaging cohorts.
2. **Composition of Literature Figures**:
   - Modern medical journal guidelines mandate multi-modality case reporting (e.g. Figure 1 combining AP radiograph, lateral radiograph, T2 MRI, CT coronal reformat, and gross pathology).
   - Extracting sub-panels without compromising spatial boundaries or introducing letter artifacts requires complex computer vision segmentation.
3. **The Institutional PACS Imperative**:
   - Accumulating $\\ge 50$ to $100$ verified unique patients cannot be achieved through public web endpoints.
   - It fundamentally requires **formal multi-center institutional collaborations** with dedicated orthopedic oncology referral centers (e.g., Rizzoli Orthopaedic Institute in Bologna, Royal Orthopaedic Hospital in Birmingham, or Memorial Sloan Kettering Cancer Center) under formal Institutional Review Board (IRB) research protocols and Data Transfer Agreements (DTAs).
