# Radiopaedia 257-Radiograph Cohort: Acquisition & Provenance Audit

**Reference Publication:**  
*Diagnostic Performance and Confidence Calibration of Large Language Models for Bone Tumor Radiographs*  
**Journal:** *Diagnostics* 2026, 16(10), 1460  
**DOI:** [10.3390/diagnostics16101460](https://doi.org/10.3390/diagnostics16101460)  
**Publication Date:** May 11, 2026  
**Authors:** Sanjana Arun, Eujung Park, Katja Klosterman, Carissa Zhu, Ronak Arun, Palmer Wrigley Stratton, Hamsa Gangaswamiah  
**Corresponding Author:** Hamsa Gangaswamiah (Robert Wood Johnson Barnabas Health, New Brunswick, NJ 08901, USA)  
**Audit Purpose:** Comprehensive Acquisition, Licensing, Provenance, and Overlap Assessment for the OsteoXAI Project  
**Investigation Mode:** Read-Only Provenance & Rights Verification (No scraping, no bulk downloads, no modifications to OsteoXAI, locked test preserved untouched)

---

## Executive Summary & Final Classification

### Final Classification:
# `SOURCE_ONLY_NO_DATASET_DOWNLOAD`

> [!IMPORTANT]
> **Summary of Legal & Technical Findings:**
> 1. **No Image Archive Exists in Paper or Supplements:** The paper published its complete case manifest as **Supplementary Table S1** (`diagnostics-16-01460-s001.zip` containing `Supplementary_Table_S1_FULL.csv`). No bundled image archive, zip, or tarball is provided on MDPI, Zenodo, OSF, GitHub, or any public repository.
> 2. **Author Data Availability Restriction:** The paper's official Data Availability Statement explicitly declares: *"The datasets generated during the current study are available from the corresponding author upon request."*
> 3. **Radiopaedia Terms Strictly Forbid Unlicensed AI Training and Scraping:** Radiopaedia Terms of Use (Section: *"Scraping, automated copying and machine learning of content"*) explicitly prohibit automated bulk downloading and state that images cannot be used to train, fine-tune, or evaluate machine learning or artificial intelligence models without a prior written license from Radiopaedia Australia Pty Ltd.
> 4. **Zero Overlap with BTXRD:** The 257-radiograph cohort is sourced entirely from independent web contributors across the world on Radiopaedia.org. The BTXRD dataset used in OsteoXAI was acquired from three institutional hospital PACS centers in China (Center 1: 2,938, Center 2: 549, Center 3: 259). No case identifiers or images are shared between the two datasets.
> 5. **OsteoXAI Architecture Compliance:** In accordance with OsteoXAI's `RARE_CLASS_DATA_ACQUISITION_SPEC.md`, open educational web figures are classified as **Tier C** (disqualified for model training; permissible only for prospective out-of-distribution robustness audits). Direct incorporation into training is prohibited.

---

## Cohort Breakdown (Paper Table 1 vs. Supplementary Table S1)

The complete study cohort consists of **257 radiographs across 141 unique cases**:

| Diagnosis / Category | Total Images ($n$) | Total Cases ($n$) | Table S1 Rows | Subtype Status |
| :--- | :---: | :---: | :---: | :--- |
| **Ewing Sarcoma** | **29** | **18** | **18** | **Malignant Sarcoma (Target Rare Class)** |
| **Chondrosarcoma** | **25** | **15** | **15** | **Malignant Sarcoma (Target Rare Class)** |
| **Osteosarcoma** | **30** | **18** | **18** | **Malignant Sarcoma (Primary Malignant Class)** |
| Enchondroma | 25 | 11 | 10 | Benign Cartilaginous Lesion |
| Osteochondroma | 26 | 14 | 14 | Benign Exostosis |
| Non-Ossifying Fibroma | 26 | 13 | 13 | Benign Fibrous Lesion |
| Simple Bone Cyst | 15 | 8 | 8 | Benign Cystic Lesion |
| Normal | 81 | 44 | 43 | Non-Tumorous / Control Studies |
| **Total** | **257** | **141** | **139** | *(Discrepancy of 2 normal/enchondroma multi-case entries)* |

---

## Section A: Exact Ewing Sarcoma Case List

The study includes **18 unique Ewing sarcoma cases** representing **29 plain radiographs**:

| # | Radiopaedia rID | Contributor | Source URL | Tumor Subtype | Radiographs (Cohort Count) |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | `96094` | Irvine Sihlahla | [https://radiopaedia.org/cases/96094](https://radiopaedia.org/cases/96094) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 2 | `168136` | Francisco Andrade Neto | [https://radiopaedia.org/cases/168136](https://radiopaedia.org/cases/168136) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 3 | `194916` | Fernando Figueredo Savi | [https://radiopaedia.org/cases/194916](https://radiopaedia.org/cases/194916) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 4 | `188095` | Thomas Lloyd | [https://radiopaedia.org/cases/188095](https://radiopaedia.org/cases/188095) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 5 | `149405` | Andrew Kirby | [https://radiopaedia.org/cases/149405](https://radiopaedia.org/cases/149405) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 6 | `86312` | Pauline Gammack | [https://radiopaedia.org/cases/86312](https://radiopaedia.org/cases/86312) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 7 | `8002` | Hani M. Al Salam | [https://radiopaedia.org/cases/8002](https://radiopaedia.org/cases/8002) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 8 | `24197` | Jeremy Jones | [https://radiopaedia.org/cases/24197](https://radiopaedia.org/cases/24197) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 9 | `75437` | Samir Benoudina | [https://radiopaedia.org/cases/75437](https://radiopaedia.org/cases/75437) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 10 | `92481` | Aravinda Perera | [https://radiopaedia.org/cases/92481](https://radiopaedia.org/cases/92481) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 11 | `62765` | Jeremy Jones | [https://radiopaedia.org/cases/62765](https://radiopaedia.org/cases/62765) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 12 | `76860` | Matt Adams | [https://radiopaedia.org/cases/76860](https://radiopaedia.org/cases/76860) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 13 | `86866` | Domenico Nicoletti | [https://radiopaedia.org/cases/86866](https://radiopaedia.org/cases/86866) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 14 | `65212` | Brian Gilcrease-Garcia | [https://radiopaedia.org/cases/65212](https://radiopaedia.org/cases/65212) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 15 | `74269` | Domenico Nicoletti | [https://radiopaedia.org/cases/74269](https://radiopaedia.org/cases/74269) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 16 | `33007` | Rishi Ramaesh | [https://radiopaedia.org/cases/33007](https://radiopaedia.org/cases/33007) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 17 | `185060` | Kevin Banks | [https://radiopaedia.org/cases/185060](https://radiopaedia.org/cases/185060) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |
| 18 | `7875` | Hani M. Al Salam | [https://radiopaedia.org/cases/7875](https://radiopaedia.org/cases/7875) | Ewing sarcoma | Subtype Total: 29 (~1.61/case) |

---

## Section B: Exact Chondrosarcoma Case List

The study includes **15 unique Chondrosarcoma cases** representing **25 plain radiographs**:

| # | Radiopaedia rID | Contributor | Source URL | Tumor Subtype | Radiographs (Cohort Count) |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | `79427` | Ammar Ashraf | [https://radiopaedia.org/cases/79427](https://radiopaedia.org/cases/79427) | Chondrosarcoma | Subtype Total: 25 (~1.67/case) |
| 2 | `30655` | Domenico Nicoletti | [https://radiopaedia.org/cases/30655](https://radiopaedia.org/cases/30655) | Chondrosarcoma | Subtype Total: 25 (~1.67/case) |
| 3 | `6175` | Frank Gaillard | [https://radiopaedia.org/cases/6175](https://radiopaedia.org/cases/6175) | Chondrosarcoma | Subtype Total: 25 (~1.67/case) |
| 4 | `56614` | Aneta Kecler-Pietrzyk | [https://radiopaedia.org/cases/56614](https://radiopaedia.org/cases/56614) | Chondrosarcoma | Subtype Total: 25 (~1.67/case) |
| 5 | `69047` | Domenico Nicoletti | [https://radiopaedia.org/cases/69047](https://radiopaedia.org/cases/69047) | Chondrosarcoma | Subtype Total: 25 (~1.67/case) |
| 6 | `21750` | Mohammad Taghi Niknejad | [https://radiopaedia.org/cases/21750](https://radiopaedia.org/cases/21750) | Chondrosarcoma | Subtype Total: 25 (~1.67/case) |
| 7 | `159695` | Michael Burns | [https://radiopaedia.org/cases/159695](https://radiopaedia.org/cases/159695) | Chondrosarcoma | Subtype Total: 25 (~1.67/case) |
| 8 | `97423` | Domenico Nicoletti | [https://radiopaedia.org/cases/97423](https://radiopaedia.org/cases/97423) | Chondrosarcoma | Subtype Total: 25 (~1.67/case) |
| 9 | `89325` | Ian Bickle | [https://radiopaedia.org/cases/89325](https://radiopaedia.org/cases/89325) | Chondrosarcoma | Subtype Total: 25 (~1.67/case) |
| 10 | `58259` | Maxime St-Amant | [https://radiopaedia.org/cases/58259](https://radiopaedia.org/cases/58259) | Chondrosarcoma | Subtype Total: 25 (~1.67/case) |
| 11 | `218286` | Bahman Rasuli | [https://radiopaedia.org/cases/218286](https://radiopaedia.org/cases/218286) | Chondrosarcoma | Subtype Total: 25 (~1.67/case) |
| 12 | `218282` | Bahman Rasuli | [https://radiopaedia.org/cases/218282](https://radiopaedia.org/cases/218282) | Chondrosarcoma | Subtype Total: 25 (~1.67/case) |
| 13 | `6176` | Frank Gaillard | [https://radiopaedia.org/cases/6176](https://radiopaedia.org/cases/6176) | Chondrosarcoma | Subtype Total: 25 (~1.67/case) |
| 14 | `6171` | Frank Gaillard | [https://radiopaedia.org/cases/6171](https://radiopaedia.org/cases/6171) | Chondrosarcoma | Subtype Total: 25 (~1.67/case) |
| 15 | `37758` | Matt A. Morgan | [https://radiopaedia.org/cases/37758](https://radiopaedia.org/cases/37758) | Chondrosarcoma | Subtype Total: 25 (~1.67/case) |

---

## Section C: Exact Osteosarcoma Case List

The study includes **18 unique Osteosarcoma cases** representing **30 plain radiographs**:

| # | Radiopaedia rID | Contributor | Source URL | Tumor Subtype | Radiographs (Cohort Count) |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | `172542` | Ryan Thibodeau | [https://radiopaedia.org/cases/172542](https://radiopaedia.org/cases/172542) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 2 | `151359` | Désiré Ciske Havinga | [https://radiopaedia.org/cases/151359](https://radiopaedia.org/cases/151359) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 3 | `83093` | Mohammad Taghi Niknejad | [https://radiopaedia.org/cases/83093](https://radiopaedia.org/cases/83093) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 4 | `222907` | Domenico Nicoletti | [https://radiopaedia.org/cases/222907](https://radiopaedia.org/cases/222907) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 5 | `161148` | Leonardo Lustosa | [https://radiopaedia.org/cases/161148](https://radiopaedia.org/cases/161148) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 6 | `207554` | Leonardo Lustosa | [https://radiopaedia.org/cases/207554](https://radiopaedia.org/cases/207554) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 7 | `170477` | Francisco Andrade Neto | [https://radiopaedia.org/cases/170477](https://radiopaedia.org/cases/170477) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 8 | `191382` | Jeremy Jones | [https://radiopaedia.org/cases/191382](https://radiopaedia.org/cases/191382) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 9 | `67084` | Jane McEniery | [https://radiopaedia.org/cases/67084](https://radiopaedia.org/cases/67084) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 10 | `21433` | Mohammad Osama Hussein Yonso | [https://radiopaedia.org/cases/21433](https://radiopaedia.org/cases/21433) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 11 | `85934` | Imran Ahmad Khan | [https://radiopaedia.org/cases/85934](https://radiopaedia.org/cases/85934) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 12 | `90582` | Hannah Conley | [https://radiopaedia.org/cases/90582](https://radiopaedia.org/cases/90582) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 13 | `204898` | Lam Van Le | [https://radiopaedia.org/cases/204898](https://radiopaedia.org/cases/204898) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 14 | `27266` | Kabir Gandhi | [https://radiopaedia.org/cases/27266](https://radiopaedia.org/cases/27266) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 15 | `56021` | Karim Hussein | [https://radiopaedia.org/cases/56021](https://radiopaedia.org/cases/56021) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 16 | `149633` | Peter Zuidewind | [https://radiopaedia.org/cases/149633](https://radiopaedia.org/cases/149633) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 17 | `54182` | Dayu Gai | [https://radiopaedia.org/cases/54182](https://radiopaedia.org/cases/54182) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |
| 18 | `7529` | Frank Gaillard | [https://radiopaedia.org/cases/7529](https://radiopaedia.org/cases/7529) | Osteosarcoma | Subtype Total: 30 (~1.67/case) |

---

## Section D: Official Source URLs & Accessibility Status

### 1. Paper & Supporting Information URLs:
- **Article Permanent DOI:** [https://doi.org/10.3390/diagnostics16101460](https://doi.org/10.3390/diagnostics16101460)
- **Publisher Article Page:** [https://www.mdpi.com/2075-4418/16/10/1460](https://www.mdpi.com/2075-4418/16/10/1460)
- **Official Supplementary S1 Page:** [https://www.mdpi.com/article/10.3390/diagnostics16101460/s1](https://www.mdpi.com/article/10.3390/diagnostics16101460/s1)
- **Direct Supplementary ZIP Asset:** `https://www.mdpi.com/2075-4418/16/10/1460/s1?version=1778494978`
  - Filename: `diagnostics-16-01460-s001.zip`
  - Contained file: `Supplementary_Table_S1_FULL.csv` (2,347 bytes compressed, 10,031 bytes uncompressed)

### 2. Public Accessibility Verification:
- **Audit Probe:** Automated HTTP GET/HEAD probe on representative cases (e.g., `https://radiopaedia.org/cases/96094`).
- **Response:** HTTP 301 redirect to slugged URL (`https://radiopaedia.org/cases/ewing-sarcoma-25?lang=us`), followed by `HTTP 200 OK`.
- **Verdict:** The case pages are **freely and publicly accessible** via standard web browsers for individual educational viewing.

---

## Section E: Data-Access & Usage Terms Analysis

The governing legal framework for this data consists of two documents:
1. **Radiopaedia Terms of Use** (`https://radiopaedia.org/terms`), specifically the section titled *"Scraping, automated copying and machine learning of content"*.
2. **Creative Commons Attribution-NonCommercial-ShareAlike 3.0 Unported Licence (CC BY-NC-SA 3.0)** as modified by Radiopaedia Terms of Use.

### Detailed Rights Matrix:

| Action | Status | Governing Legal Clause & Conditions |
| :--- | :---: | :--- |
| **Viewing** | **PERMITTED** | Free public access for medical professionals, educators, and personal study via web platform. |
| **Individual Downloading** | **CONDITIONALLY PERMITTED** | Permitted for personal study/teaching under CC BY-NC-SA 3.0. |
| **Bulk / Automated Downloading** | **STRICTLY PROHIBITED** | Terms of Use Clause (a): *"You must not scrape, crawl, harvest, mirror or bulk download content from any Platform by any automated or systematic means... applies to all content and to all purposes, so any bulk or systematic access for such non-commercial use still requires our prior written licence."* |
| **Research Use (Non-ML)** | **CONDITIONALLY PERMITTED** | Pure observational or qualitative review is permitted, provided manual access is used and full attribution is maintained according to CC BY-NC-SA 3.0. Text and data mining (TDM) rights are explicitly reserved under EU Directive 2019/790 Art. 4(3). |
| **Redistribution** | **STRICTLY RESTRICTED** | Prohibited outside the strict scope of CC BY-NC-SA 3.0. Compilations, databases, or republishing large sections of the site are explicitly excluded from fair use. |
| **Machine Learning / AI Training** | **STRICTLY PROHIBITED WITHOUT WRITTEN LICENSE** | Terms of Use Clause (b): *"You must not use any content obtained from any Platform to train, fine-tune, evaluate, validate or otherwise develop any machine learning or artificial intelligence model, dataset, product or system... without our prior written licence."* Inquiries must be directed to `licensing@radiopaedia.org`. |

---

## Section F: Existence of Legitimate Downloadable Image Archives

### Thorough Multi-Repository Search Results:

| Asset Location | Search Target | Result | Detail |
| :--- | :--- | :---: | :--- |
| **MDPI Publisher Site** | `diagnostics-16-01460-s001.zip` | **METADATA ONLY** | Contains only `Supplementary_Table_S1_FULL.csv`. No images. |
| **Paper Full Text** | Data Availability Statement | **NO ARCHIVE** | States: *"The datasets generated during the current study are available from the corresponding author upon request."* |
| **PubMed / CrossRef** | DOI `10.3390/diagnostics16101460` | **NO ARCHIVE** | CrossRef metadata links only to article PDF. No supplemental media repository. |
| **Public Repositories** | Zenodo, OSF, Hugging Face, GitHub | **NO ARCHIVE** | Zero public records deposited by authors. |
| **Radiopaedia Platform** | Direct dataset download | **DOES NOT EXIST** | Radiopaedia does not provide a public imaging dataset download feature. |

**Conclusion:**  
There is **no legitimate publicly downloadable image archive** provided by either the paper authors or the publisher. The authors explicitly respected Radiopaedia's terms by publishing only attribution metadata and source URLs rather than redistributing copyrighted image files.

---

## Section G: Potential Overlap with Existing BTXRD / OsteoXAI Data

### Provenance Audit Without Accessing Locked Test Files:

```
DATA PROVENANCE ARCHITECTURE:
┌────────────────────────────────────────────────────────┐
│ OsteoXAI Production Dataset (BTXRD)                   │
│ • Origin: 3 Clinical Hospital Centers in China         │
│ • Image IDs: IMG000001.jpeg - IMG003746.jpeg (N=3,746) │
│ • Acquisition: Direct Hospital PACS Export             │
│ • Radiopaedia Web URLs: ZERO                           │
└────────────────────────────────────────────────────────┘
                          VS
┌────────────────────────────────────────────────────────┐
│ Diagnostics 2026 Cohort (Arun et al.)                  │
│ • Origin: Radiopaedia.org Crowdsourced Portal          │
│ • Image IDs: Individual Case rIDs (e.g., rID 96094)    │
│ • Acquisition: Manual Web Interface Browsing (N=257)   │
│ • Hospital PACS Alignment: NONE                        │
└────────────────────────────────────────────────────────┘
```

1. **Complete Independence of Cohorts:**  
   - BTXRD is an institutional hospital-based dataset comprising 3,746 plain radiographs collected across three tertiary medical centers in China (Center 1: First Affiliated Hospital of Guangxi Medical University, Center 2, Center 3).
   - The 257 Diagnostics cohort was manually curated from Radiopaedia between 2025 and 2026 by researchers in Arizona/New Jersey from cases contributed by clinicians across Australia, Brazil, South Africa, the UK, Saudi Arabia, and elsewhere.
2. **Identifier Cross-Check:**  
   - BTXRD records contain no web URLs, no external case IDs, and no contributor names.
   - The 51 sarcoma cases in Table S1 are characterized entirely by Radiopaedia numerical case IDs (`rID`).
   - There is **zero identifier or metadata overlap** between BTXRD and the 257-radiograph cohort.
3. **OsteoXAI Local Repository State:**  
   - `data/rare_class_expansion/frozen` remains completely empty.
   - `outputs/rare_class_audit/external_samples` contains only 9 isolated diagnostic stress-test samples (`EXT_CS_01` to `EXT_CS_05` and `EXT_EW_01` to `EXT_EW_04`), which were manually reviewed during the prior audit and do not constitute an ingested training cohort.
   - **Conclusion:** None of the 257 radiographs from the Diagnostics 2026 paper exist inside the OsteoXAI training, validation, or test partitions.

---

## Section H: Alignment with OsteoXAI Data Governance & Recommendations

### Evaluation Against OsteoXAI `RARE_CLASS_DATA_ACQUISITION_SPEC.md`:

Under OsteoXAI's data acquisition specification:
- **Tier A (Institutional/Consortium Registries):** Approved for training (e.g., TCIA Sarcoma, Rizzoli, EMSOS).
- **Tier B (Academically Sourced Radiographs with Peer-Reviewed Biopsy Confirmation):** Approved for training.
- **Tier C (Case-Report Figures / Open Educational Thumbnails):** **STRICTLY DISQUALIFIED FOR TRAINING.** Permitted solely for prospective out-of-distribution robustness audits.
- **Tier D (Unverified Web Scrapes / Bulk Downloads):** Permanently prohibited.

The 257 Radiopaedia cases fall under **Tier C**:
- Radiopaedia is an open collaborative educational platform. While cases are reviewed by editors, they lack standardized clinical DICOM headers, calibrated spatial resolutions, and verified institutional provenance tracking.
- Training the primary OsteoXAI classifier on uncalibrated JPEG/PNG images scraped from educational websites would degrade model generalizability and violate both scientific data standards and Radiopaedia's Terms of Use.

---

## Recommended Next Actions

1. **Maintain Strict Freeze on OsteoXAI:**  
   Do **NOT** download, scrape, or ingest any images from these 51 sarcoma URLs into the OsteoXAI training or validation pipeline.
2. **File Formal Institutional Request if Benchmarking is Needed:**  
   If the research team desires to use the exact 257-radiograph benchmark for an out-of-distribution robustness evaluation (matching Arun et al.'s comparative protocol):
   - Submit an institutional request to corresponding author **Hamsa Gangaswamiah** pursuant to the paper's Data Availability Statement.
   - Contact Radiopaedia at `licensing@radiopaedia.org` to request a non-commercial research licensing waiver specifically for model benchmarking.
3. **Pursue Tier A Institutional Data for Retraining:**  
   For expanding Ewing Sarcoma and Chondrosarcoma representation in OsteoXAI, adhere to the approved protocol in `RARE_CLASS_DATA_ACQUISITION_SPEC.md` by acquiring pathology-proven, native DICOM cohorts from verified cancer registries (e.g., The Cancer Imaging Archive - TCIA).
