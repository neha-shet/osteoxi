# NHS HEALTH RESEARCH AUTHORITY & INSTITUTIONAL DATA ACCESS APPLICATION
## Royal National Orthopaedic Hospital (RNOH) NHS Trust & London Sarcoma Service

**PROJECT TITLE:** OsteoXAI: Explainable Multi-Task Deep Learning Framework for Rare Bone Sarcomas in Plain Radiography  
**APPLICATION DATE:** September 2026  
**SUBMISSION TARGET:** Research & Innovation Directorate, Royal National Orthopaedic Hospital NHS Trust, Brockley Hill, Stanmore, HA7 4LP, UK (`rnoh.research@nhs.net` / `rnoh.infogov@nhs.net`)  
**REGULATORY FRAMEWORK:** NHS Health Research Authority (HRA), Caldicott Principles, Data Protection Act 2018 / UK GDPR, Non-Interventional Retrospective Research Exemption  
**STATUS:** `STATUS: USER_MUST_SEND = TRUE` — *Manual clinician/investigator submission required.*

---

### 1. PROJECT BACKGROUND & CLINICAL NEED
The Royal National Orthopaedic Hospital (RNOH) NHS Trust hosts the London Sarcoma Service, managing one of the largest clinical sarcoma volumes in Europe. In the UK, bone sarcoma patients experience an average diagnostic delay of up to 16 weeks, predominantly due to the rarity of the conditions and atypical appearances on initial non-specialist plain radiographs.

The **OsteoXAI Project** is developing an AI-driven clinical decision support system designed specifically for primary care and district general hospital emergency departments to accurately detect and classify rare malignant bone tumors at presentation.

To achieve robust diagnostic generalization without overfitting, OsteoXAI requires expansion of its verified rare-class cohort:
- Current verified Ewing Sarcoma research cohort: **34 unique patients** (Deficit: **16 patients**).
- Current verified Chondrosarcoma research cohort: **32 unique patients** (Deficit: **18 patients**).

RNOH’s historic PACS and central pathology database represent the optimal validation cohort to bridge this deficit.

---

### 2. REQUESTED COHORT CRITERIA

| Parameter | Criteria |
| :--- | :--- |
| **Pathology / Diagnosis** | Group A: Ewing Sarcoma of bone (histologically confirmed via core needle biopsy / resection, with EWSR1 translocation if available).<br>Group B: Chondrosarcoma of bone (Grades 1, 2, 3, or Dedifferentiated; central histopathology confirmed). |
| **Cohort Size Requested** | Group A (Ewing): **20–30 unique patients** (approx. 30–45 radiographs).<br>Group B (Chondrosarcoma): **25–35 unique patients** (approx. 35–50 radiographs). |
| **Modality & Format** | Planar Digital Radiographs (CR/DX) in uncompressed DICOM format. |
| **Timing of Radiographs** | Initial presentation radiographs taken at primary diagnosis before initiation of any systemic chemotherapy, radiotherapy, or surgical intervention. |
| **Views / Projections** | Standard AP and Lateral views of the involved anatomical site. |
| **Metadata Requested** | Pseudonymized Study ID, Patient Age (binned by decade if required for privacy), Biological Sex, Primary Tumor Anatomical Site, Histological Subtype. |

---

### 3. NHS INFORMATION GOVERNANCE & DATA PRIVACY
1. **Caldicott Principles Compliance:**
   - Principle 1 & 2 (Justify purpose & use only when necessary): Data is strictly restricted to diagnostic radiographs necessary for machine learning feature convergence.
   - Principle 3 (Minimum necessary data): No NHS numbers, hospital numbers, names, or addresses will be collected or transferred.
   - Principle 4 & 5 (Access on strict need-to-know & understand duty): Data accessed solely by named researchers under institutional custody.
2. **De-Identification Protocol:**
   - Complete scrubbing of DICOM headers (Tags: PatientName `(0010,0010)`, PatientID `(0010,0020)`, PatientBirthDate `(0010,0030)`, InstitutionName `(0008,0080)`, AccessionNumber `(0008,0050)`).
   - Automated and visual check for burned-in patient annotations or hospital demographic stamps.
   - Random alphanumeric pseudonyms assigned by RNOH Trust R&I team (`RNOH-EW-XXX`, `RNOH-CS-XXX`).
3. **Data Storage & Destruction:**
   - Secure encrypted institutional server storage. Retained strictly for model validation duration with scheduled post-study audit.

---

### 4. COLLABORATIVE VALUE & NHS BENEFIT
- **Joint Academic Publication:** Co-authorship offered to participating RNOH musculoskeletal radiologists and sarcoma pathologists.
- **NHS CAD Deployment:** OsteoXAI containerized inference engine will be made freely available to RNOH / London Sarcoma Service for retrospective audit and internal clinical evaluation.

---
**Institutional Submission Authorization:**  
Lead Musculoskeletal AI Researcher, OsteoXAI Consortium  
Status: `STATUS: USER_MUST_SEND = TRUE`
