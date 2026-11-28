# NCI CANCER IMAGING ARCHIVE & CHILDREN'S ONCOLOGY GROUP
## RESTRICTED ACCESS RESEARCH PROPOSAL (NCTN / TCIA)

**PROJECT TITLE:** Machine Learning Classification of Pediatric Ewing Sarcoma on Plain Radiography: An OsteoXAI Validation Study  
**APPLICATION DATE:** September 2026  
**TARGET REPOSITORY:** National Cancer Institute (NCI) / TCIA / National Clinical Trials Network (NCTN) Data Archive  
**SPECIFIC COHORTS REQUESTED:** 
- Children's Oncology Group (COG) Study AEWS0031 ("Intensified Chemotherapy in Treating Patients With Newly Diagnosed Ewing Sarcoma")
- COG Study AEWS1031 ("A Phase 3 Study for Patients With Newly Diagnosed Ewing Sarcoma")
**CONTACT CHANNELS:** TCIA Helpdesk (`help@cancerimagingarchive.net`) / NCTN Archive (`nctndataarchive@nih.gov`)  
**STATUS:** `STATUS: USER_MUST_SEND = TRUE` — *Formal submission via NCTN Core Portal required.*

---

### 1. SCIENTIFIC HYPOTHESIS & OBJECTIVES
Deep neural networks for bone sarcoma triage suffer from pronounced degradation when encountering Ewing Sarcoma due to limited public open-source cohorts. The OsteoXAI project has assembled 34 verified unique Ewing patients to date and requires $\ge 50$ unique patients to establish a statistically powered multi-center diagnostic baseline.

The COG AEWS0031 and AEWS1031 clinical trial cohorts enrolled over 900 histopathologically verified pediatric and adolescent Ewing sarcoma patients across North America. Obtaining baseline pre-chemotherapy planar diagnostic radiographs from a subset of 30–50 patients will:
1. Provide central pathology ground-truth validated by COG reference pathologists.
2. Establish baseline plain radiograph benchmarks for explainable AI localization (Grad-CAM, Integrated Gradients, Radiomic biomarker correlation).
3. Completely eliminate the current 16-patient Ewing sarcoma deficit in OsteoXAI.

---

### 2. DATASET SPECIFICATION & SELECTION FILTER
- **Patient Population:** Pediatric, adolescent, and young adult patients (ages 0–30) with primary biopsy-confirmed Ewing Sarcoma of bone.
- **Image Modality:** Pre-treatment baseline planar radiographs (CR/DX, orthogonal AP and Lateral views of primary lesion).
- **Exclusion Criteria:** Patients without baseline plain radiographs (CT/MRI only), post-chemotherapy assessment radiographs, or unconfirmed histology.
- **Cohort Size Requested:** **35 to 50 unique patient cases** (~50–80 total radiographic views).

---

### 3. REGULATORY, ETHICAL, AND DATA GOVERNANCE COMPLIANCE
- **Data Use Agreement (DUA):** Standard NCI/TCIA Restricted Data Use Agreement signed by the Applicant Institution's authorized legal official.
- **IRB Review:** Formal Non-Human Subjects Research Determination (NHSR) under 45 CFR 46.102, as data is de-identified prior to dissemination.
- **Data Security:** Strict storage on secure, encrypted departmental server. No re-identification attempts or secondary redistribution.
- **Trial Integrity:** Strict adherence to NCTN publication and embargo policies; acknowledgment of COG, NCI, and trial investigators.

---
**Prepared by:** OsteoXAI Core AI Research Group  
Status: `STATUS: USER_MUST_SEND = TRUE` (NCTN Portal Submission)
