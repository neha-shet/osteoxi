# RESEARCH COLLABORATION APPLICATION & DATA ACCESS PROPOSAL
## IRCCS Istituto Ortopedico Rizzoli — Scientific Directorate & Sarcoma Biobank / Registry

**PROJECT TITLE:** OsteoXAI: Enhancing Diagnostic Generalization and Explainable Multimodal AI for Rare Primary Bone Sarcomas (Ewing Sarcoma & Chondrosarcoma)  
**APPLICATION DATE:** September 2026  
**SUBMISSION TARGET:** Direzione Scientifica, IRCCS Istituto Ortopedico Rizzoli, Via di Barbiano, 1/10, 40136 Bologna, Italy (`direzione.scientifica@ior.it`)  
**ETHICAL & LEGAL COMPLIANCE:** GDPR Art. 89 (Scientific Research Derogations), Italian Data Protection Code (D.Lgs 196/2003 as amended), Bilateral Academic Data Transfer Agreement (DTA)  
**STATUS:** `STATUS: USER_MUST_SEND = TRUE` — *Human Principal Investigator review and institutional signature required prior to dispatch.*

---

### 1. EXECUTIVE SUMMARY & RESEARCH RATIONALE
Primary malignant bone sarcomas, specifically **Ewing Sarcoma** (EW) and **Chondrosarcoma** (CS), represent rare, clinically challenging musculoskeletal malignancies with severe diagnostic latency. Computer-Aided Diagnostic (CAD) systems and Deep Learning models routinely underperform on these entities due to acute data scarcity in public biomedical repositories. 

The **OsteoXAI Research Initiative** has engineered an explainable, multi-tiered deep learning architecture combining convolutional feature extraction, Grad-CAM/Integrated Gradients spatial heatmaps, radiomic texture quantification, and prototypical few-shot embedding heads. While the system exhibits robust validation performance on prevalent bone tumors (osteosarcoma), our rare-class cohorts remain gated by rigorous sample size constraints:
* Current verified Ewing Sarcoma research cohort: **34 unique patients** (Target: $\ge 50$ unique patients; Deficit: **16 patients**).
* Current verified Chondrosarcoma research cohort: **32 unique patients** (Target: $\ge 50$ unique patients; Deficit: **18 patients**).

As the global epicenter of musculoskeletal oncology and custodian of the historic **Campanacci Bone Tumor Registry** (>40,000 cases), the Istituto Ortopedico Rizzoli possesses the world's most definitive repository of histopathologically validated, longitudinal bone tumor imaging. We formally propose a bilateral non-commercial academic collaboration to acquire a curated, fully pseudonymized cohort of plain radiographs.

---

### 2. DETAILED COHORT SPECIFICATION REQUESTED

| Category | Requirement Specification | Justification |
| :--- | :--- | :--- |
| **Primary Cohort 1: Ewing Sarcoma** | **25 to 40 unique patients** (1 to 2 diagnostic planar radiographs per patient; total ~40–60 images) | Fulfills remaining deficit (+16) and provides statistical safety buffer for stratified cross-validation. |
| **Primary Cohort 2: Chondrosarcoma** | **25 to 45 unique patients** (1 to 2 diagnostic planar radiographs per patient; total ~40–70 images) | Fulfills remaining deficit (+18) across Conventional (Grades 1–3), Dedifferentiated, and Mesenchymal variants. |
| **Imaging Modality** | Digital Radiography (DX) or Computed Radiography (CR) plain radiographs in standard 16-bit DICOM format. Lossless TIFF/PNG format acceptable if DICOM conversion is prohibited. | Initial plain radiography represents the universally accessible first-line triage imaging in 98% of primary clinical encounters. |
| **Projections / Views** | Anteroposterior (AP), Lateral, and/or Axial orthogonal projections. | Multi-view diagnostic completeness ensures accurate lesion boundary evaluation. |
| **Clinical Timing** | **Pre-treatment diagnostic presentation** (strictly prior to neoadjuvant chemotherapy, radiation therapy, or surgical curettage/resection). | Precludes post-biopsy hemorrhage artifacts, metal hardware scatter, or chemo-induced tumor necrosis from biasing baseline pattern learning. |
| **Pathological Gold Standard** | Mandatory central histopathological verification from Rizzoli Laboratory of Oncologic Pathology. Molecular/cytogenetic confirmation (EWSR1 rearrangement via FISH or RT-PCR) requested for Ewing sarcoma cases. | Ensures zero ground-truth label noise. |
| **Minimal Clinical Annotations** | Pseudonymized Patient ID, Patient Age at Presentation, Biological Sex, Anatomical Bone Site, Histopathologic Grade/Subtype. | Enables clinical stratification and age-adjusted generalization assessment without compromising privacy. |

---

### 3. PATIENT PRIVACY & ETHICAL COMPLIANCE FRAMEWORK
1. **Full Pseudonymization / De-Identification:**
   - All DICOM image headers will undergo comprehensive de-identification according to **DICOM Supplement 142 / PS 3.15 Profile (Clean Pixel Data and Clean Descriptors)** prior to transfer.
   - All Protected Health Information (PHI)—including direct patient names, hospital record numbers (Cartella Clinica), birth dates, acquisition timestamps, and radiographer initials—will be irreversibly stripped.
   - Pixel data will be inspected to ensure zero burned-in text containing identifying data.
   - A single-direction cryptographic research pseudonym (e.g., `RIZZOLI-EW-001`, `RIZZOLI-CS-001`) will be assigned by the Rizzoli Data Custodian. The re-identification key will remain exclusively within the firewall of IRCCS Istituto Ortopedico Rizzoli.
2. **Regulatory Jurisdiction:**
   - Compliance with European General Data Protection Regulation (EU) 2016/679 (GDPR), specifically **Article 9(2)(j)** and **Article 89(1)** governing scientific research processing of special category personal data.
   - Project review and protocol endorsement by the Ethics Committee of IRCCS Istituto Ortopedico Rizzoli (Comitato Etico di Area Vasta Emilia Centro).
3. **Data Security & Custody:**
   - Transferred datasets will reside in an isolated, access-controlled, air-gapped server environment with full disk encryption (AES-256).
   - Strict prohibition against re-identification attempts, secondary distribution, or public online mirroring.

---

### 4. SCIENTIFIC COLLABORATION & INTELLECTUAL RECIPROCITY
In recognition of Rizzoli's institutional contribution, we propose:
1. **Co-Authorship & Academic Credit:** Key clinical, radiological, and pathology investigators from IRCCS Istituto Ortopedico Rizzoli will be invited to participate as co-authors on all peer-reviewed scientific publications, conference proceedings, and validation reports resulting from this cohort.
2. **Model & Code Reciprocity:** Full, unrestricted research access to the trained OsteoXAI deep learning weights, radiomic feature extraction pipelines, and interpretability visualizers will be transferred back to Rizzoli investigators for independent internal validation on the Campanacci registry.
3. **Open-Source Governance:** All non-commercial scientific outputs will clearly acknowledge the Rizzoli Campanacci Bone Tumor Registry as the primary reference repository.

---

### 5. PROPOSED IMPLEMENTATION TIMELINE & ACTION ITEMS
- **Milestone 1:** Review and execution of Bilateral Academic Data Transfer Agreement (DTA).
- **Milestone 2:** Query and cohort extraction from Rizzoli PACS / Campanacci Database (Target: ~35 EW, ~40 CS).
- **Milestone 3:** Automated batch de-identification and DICOM pixel scrubbing at Rizzoli workstation.
- **Milestone 4:** Secure encrypted SFTP / institutional transfer of verified dataset.
- **Milestone 5:** Patient-level deduplication against OsteoXAI candidate register and admission into verified research cohort.

---
**Institutional Contact for Review:**  
Principal Investigator / Corresponding Researcher, OsteoXAI Project  
Status Flag: `STATUS: USER_MUST_SEND = TRUE` (Manual transmission required).
