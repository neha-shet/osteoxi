# OsteoXAI — Rare-Class Expansion v2: Source Discovery Report

**Document Identifier:** `OSTEOXAI-V2-SRC-DISC-001`  
**Execution Date:** September 19, 2026  
**Status:** DISCOVERY & FORENSIC AUDIT COMPLETED  
**Scope:** Genuinely NEW sources (Institutional Repositories, Supplementary Datasets, GitHub Codebases, Benchmarks/Challenges)  
**Excluded Previous Routes:** Kaggle broad search (108 sources), Kaggle multi-class, TCIA, PMC individual case reports, Radiopaedia (reference-only), and the 8 acquired PMC radiographs.

---

## 1. Executive Summary

In **Rare-Class Expansion v2**, a comprehensive investigation was launched across previously unexplored acquisition routes to discover verified plain radiographs of **Ewing sarcoma** and **Chondrosarcoma** to reach the project target of **50 active cases per class** (current deficit: 17 Ewing, 28 Chondrosarcoma).

In strict compliance with the **No-Contact / No-Email / No-DTA Rule** and **Absolute Medical AI Safety Standards**, searches were conducted across five primary channels:
- **Route A:** Institutional, hospital, and university open-data repositories (Zenodo, Figshare, Harvard Dataverse, Dryad, OSF, MedPix, Eurorad, WebPathology, European/US hospital portals).
- **Route B:** Published research supplementary datasets (papers with downloadable image archives).
- **Route C:** GitHub and research-code repositories hosting radiographic image assets.
- **Route D:** Public musculoskeletal imaging challenges and benchmark datasets (Grand-Challenge, MURA, VinDr).
- **Route E:** Data repositories linked from papers and biomedical catalogs (EMBL-EBI BioStudies, NCI CCDC).

### Summary of Discovery Findings:
1. **Pervasive Data Scarcity & Modality Incompatibility:**
   Primary malignant bone sarcomas are exceptionally rare diseases (~1–3 per million annually). Publicly hosted machine-learning repositories for these tumors almost exclusively host **CT scans**, **MRI scans**, or **histopathology whole-slide images** (WSIs). Open-access plain radiograph repositories with separable, biopsy-verified sub-histologies do not exist on open data portals without institutional pooling.
2. **Dataset Pooling in Public Archives:**
   The premier open radiograph benchmark, **BTXRD** (Hu et al. / Figshare 2024-2025, 1,029 radiographs), pooled all rare malignancies into an aggregate class termed `other mt` (45 cases). The earlier **Bone-CNN** endpoint (`10.6084/m9.figshare.25148336`) is 404 dead.
3. **Institutional Data Protection Mandates:**
   University research repositories (such as the Munich/Freiburg Ewing sarcoma cohort associated with GitHub `FlorianH3000/ewing` and the Gitto et al. 2024 chondrosarcoma cohort in *EBioMedicine*) explicitly state that raw radiograph datasets cannot be publicly published due to German (BDSG/DSGVO) and international patient data privacy regulations. Access is legally restricted to formal institutional Data Transfer Agreements (DTA) and ethics committee approvals.
4. **Licensing Constraints on Educational Case Files:**
   Educational portals such as **Eurorad** (European Society of Radiology) and **WebPathology** contain confirmed cases, but their legal terms restrict use to personal/non-commercial education (CC BY-NC-SA 4.0 and All Rights Reserved, respectively), strictly prohibiting commercial/general ML training integration.
5. **Zero Fabrication Policy Enforced:**
   In accordance with the project mandate ("Data quality and provenance are more important than reaching 50 by duplication"), **zero synthetic, duplicate, or unverified images were admitted**.

---

## 2. Detailed Audit by Acquisition Route

### Route A: Institutional & University Repositories

| Repository / Portal | Primary Focus | Rare Sarcoma Content Found | Modality Found | License / Terms | Audit Status | Forensic Rationale |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Zenodo** | Open research data | 0 unpooled radiograph sets | N/A (Algorithm code / EDS) | Various | **REJECTED** | Only hosts algorithm descriptions (Adaptive Hierarchy Segmentation) or nanomaterial crystallography. Bone-CNN is 404. |
| **Harvard Dataverse** | Academic dataverse | 0 radiograph sets | N/A (Genomics/Policy) | CC0 / Custom | **REJECTED** | 0 clinical bone tumor radiograph collections found. |
| **Dryad** (`datadryad.org`) | Curated scientific data | 0 bone tumor radiograph sets | N/A | CC0 | **REJECTED** | No primary bone tumor radiograph datasets indexed. |
| **Open Science Framework (OSF)** | Open science projects | 0 radiograph datasets | N/A (Text / PROSPERO) | Various | **REJECTED** | Hosts systematic review protocols and study registrations; zero image files. |
| **Figshare** | Academic data portal | BTXRD (1,029 images) | Plain Radiograph | CC BY 4.0 | **REJECTED** | Rare classes are pooled into aggregate `other mt` (45 images). Unpooled labels withheld. |
| **MedPix 2.0 (NLM/NIH)** | Medical teaching database | 22 candidate sarcoma cases | **100% CT / MRI** | US Gov / Mixed | **REJECTED** | Comprehensive audit of 671 cases / 2,050 images revealed **0 plain radiographs** (1,032 CT, 1,015 MRI, 3 diagrams). |
| **Eurorad (ESR)** | European radiology teaching file | Confirmed Ewing & Chondrosarcoma cases | Plain Radiograph + CT/MRI | **CC BY-NC-SA 4.0** | **REFERENCE_ONLY** | High diagnostic quality, but NonCommercial-ShareAlike license prohibits commercial/general ML training redistribution. |
| **WebPathology** | Visual index of pathology | Confirmed Ewing & Chondrosarcoma cases | Plain Radiographs | **All Rights Reserved** / Radiopaedia CC BY-NC-ND | **REJECTED / REFERENCE_ONLY** | Copyrighted by D. Ramnani, MD; personal educational use only. Sourced from Radiopaedia. |
| **Rizzoli & RNOH Institutional Portals** | Orthopedic oncology centers | Clinical case archives (BoSTT app) | Multi-modal | Proprietary / Institutional | **REJECTED** | No downloadable raw datasets. Require formal hospital DTA and IRB approval. |

---

### Route B: Published Research Supplementary Datasets

| Study / Publication | Stated Cohort | Modality | Raw Image Availability | License / Data Policy | Audit Status | Forensic Rationale |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Gitto et al. (2024)**  <br>*EBioMedicine* (DOI: [10.1016/j.ebiom.2024.105018](https://doi.org/10.1016/j.ebiom.2024.105018)) | Atypical cartilaginous tumors & high-grade Chondrosarcoma | Plain Radiograph | NOT DOWNLOADABLE | Institutional Data Transfer Agreement (DTA) required | **REJECTED** | Data Availability Statement explicitly states data cannot be publicly shared due to patient privacy laws; available only upon reasonable request with IRB approval. |
| **Arun et al. (2026)**  <br>*Diagnostics* (DOI: [10.3390/diagnostics16141460](https://doi.org/10.3390/diagnostics16141460)) | 257 bone tumor radiographs | Plain Radiograph | Sourced from Radiopaedia | Sourced from Radiopaedia (CC BY-NC-SA) | **REJECTED** | Duplicate of Radiopaedia cases; non-commercial restriction; no novel open cohort. |
| **General Sarcoma Supplementary Files** | Various open-access sarcoma studies | Spreadsheets / tables | Tabular only (`.csv`, `.xlsx`) | Open Access | **REJECTED** | Supplementary files contain clinical metadata tables or R/Python scripts, but zero downloadable image archives due to publisher file-size limits and de-identification policies. |

---

### Route C: GitHub & Research-Code Repositories

| Repository | Focus | Image Files Present? | Modality | Ground-Truth Subtype | Audit Status | Forensic Rationale |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| `FlorianH3000/ewing` | Ewing sarcoma vs osteomyelitis | **NO** | Plain Radiograph (in paper) | Ewing sarcoma | **REJECTED** | Author README explicitly states: *"The dataset cannot be published due to local data privacy regulations."* Code-only repository. |
| `rcuocolo/csa_ct` | Chondrosarcoma classification | NO (Features only) | Computed Tomography (CT) | Chondrosarcoma | **REJECTED** | Modality mismatch: CT radiomics, not plain radiography. |
| `rcuocolo/mri_act_cs2` | Atypical cartilaginous vs G2 CS | NO (Features only) | Magnetic Resonance (MRI) | Chondrosarcoma | **REJECTED** | Modality mismatch: MRI radiomics, not plain radiography. |
| `WIS-MICC-CellObservatory` | Ewing sarcoma immune landscape | YES (Microscopy) | Confocal microscopy | Ewing sarcoma cell lines | **REJECTED** | Modality mismatch: In vitro spheroid microscopy. |
| `SHUNHANYAO/BTXRD` | Primary bone tumor detection | NO (Links to Figshare) | Plain Radiographs | Pooled "other mt" | **REJECTED** | Code repository for BTXRD where rare classes are pooled. |

---

### Route D: Public Research Challenges & Benchmarks

| Benchmark / Challenge | Host Organization | Cohort Size | Modality | Labels Provided | Audit Status | Forensic Rationale |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Grand-Challenge.org MSK** | MICCAI / Various | Various | CT / MRI / X-ray | Fracture / Cartilage / Trauma | **REJECTED** | Zero challenges focused on bone tumor sub-histologies. |
| **MURA** | Stanford ML Group | 40,561 radiographs | Plain Radiographs | Binary (Normal vs Abnormal) | **REJECTED** | Abnormalities comprise fractures, degenerative arthritis, and orthopedic hardware. Zero histological tumor subtype labels. |
| **VinDr-SpineXR** | VinBrain / PhysioNet | 10,453 radiographs | Plain Radiographs | Structural / Degenerative | **REJECTED** | Annotations cover fractures, spondylolisthesis, and surgical hardware; zero bone tumor subtype ground truth. |

---

### Route E: Citation Chaining & Biomedical Repositories

| Repository / Source | Accession / Link | Content | Modality | Audit Status | Forensic Rationale |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **EMBL-EBI BioStudies** | `S-BIAD1597` | 168 Ewing sarcoma tumors | Mass spectrometry / Whole-slide tissue | **REJECTED** | Modality mismatch: Tissue histology / proteomics. |
| **EMBL-EBI BioStudies** | `S-BIAD2130` | 3D Paediatric tumouroids | Live/Dead fluorescence microscopy | **REJECTED** | Modality mismatch: In vitro cellular microscopy. |
| **Childhood Cancer Data Catalog (CCDC)** | NCI / NIH | Pediatric oncology data | Genomics / Transcriptomics / Proteomics | **REJECTED** | Curates genomic datasets (TARGET, St. Jude Cloud); no radiograph archives. |

---

## 3. Discovery Conclusion & Path Forward

Every public open-data route was evaluated forensically:
1. **Available Candidates Identified:** 0 unpooled, openly licensed CC BY 4.0 plain radiographs were found on open data repositories.
2. **Reference-Only Candidates:** Educational archives (Eurorad, WebPathology) offer diagnostic plain radiographs under restrictive non-commercial licenses (CC BY-NC-SA 4.0 / All Rights Reserved). These are cataloged for reference only and quarantined from model training.
3. **Institutional Cohorts Require Formal DTA:** The largest verified collections of plain radiographs (Munich/Freiburg Ewing sarcoma cohort; Gitto et al. Chondrosarcoma cohort; Rizzoli Institute archives; Stanmore RNOH archives) are strictly withheld behind institutional data privacy laws and require formal multi-institution Data Transfer Agreements.
