# Research Data Access Request: Ewing Sarcoma Radiograph Cohort
**Project Title:** OsteoXAI — Transparent and Clinically Explainable Deep Learning for Primary Bone Sarcoma Diagnosis  
**Principal Investigator / Research Team:** Academic Musculoskeletal Imaging & Machine Learning Research Consortium  
**Document Type:** Formal Research Data Request Specification (Ewing Sarcoma Cohort)  
**Status:** `USER_MUST_SEND = TRUE` (Manual Researcher Dispatch Only)  

---

### 1. Research Project Summary & Academic Purpose
OsteoXAI is an investigator-initiated academic research project developing interpretable, clinically transparent deep learning models to support radiologists and orthopedic oncology teams in distinguishing primary bone malignancies on initial plain transmission radiographs. 

Ewing sarcoma is a rare, aggressive round-cell malignancy of bone predominantly affecting children, adolescents, and young adults. Due to its relative rarity, publicly accessible machine learning datasets suffer from profound class imbalance, severe under-representation of non-femoral anatomical presentations, and high risks of diagnostic overfitting. Our objective is to evaluate whether prototypical few-shot embedding heads and radiomics feature fusion can achieve clinically robust generalization when trained on a verified, patient-level cohort of primary bone radiographs.

### 2. Specific Data Requirements
We respectfully request access to a retrospective, fully de-identified cohort of plain transmission radiographs meeting the following criteria:

1. **Target Pathology:** Biopsy-proven, histopathologically and/or molecularly confirmed (e.g., *EWSR1* rearrangement via FISH/RT-PCR) Ewing Sarcoma of bone.
2. **Imaging Modality:** Digital plain radiographs (CR / DX transmission radiography). Standard AP, lateral, or orthogonal projection views. (Cross-sectional CT and MRI are not requested for this specific model training).
3. **Clinical Timing:** Pre-treatment, initial diagnostic or pre-chemotherapy baseline radiographs showing the native primary osseous lesion prior to surgical resection or reconstruction.
4. **Cohort Size:** >=16 to 25 unique patients (multiple projection views per patient are welcomed and will be explicitly mapped to the single patient identifier).
5. **Patient-Level Metadata (Minimum Necessary):**
   - De-identified Patient/Study Pseudonym (e.g., `IOR-EW-001`) to ensure strict patient-level split segregation and prevent multi-view test leakage.
   - Anatomical site / bone involved (e.g., pelvis, femur, tibia, clavicle, rib, scapula, fibula).
   - Patient age group / sex if approved under institutional governance.
   - View / projection label (AP, lateral, oblique).

### 3. Patient Privacy & Data Governance Commitments
The OsteoXAI research team guarantees full adherence to international data privacy and ethical standards:
- **De-Identification:** All images must be fully de-identified in compliance with HIPAA Safe Harbor (45 CFR 164.514) / EU GDPR Article 89(1) / NHS Caldicott Principles. All DICOM Protected Health Information (PHI) tags and burnt-in annotations must be scrubbed prior to transmission.
- **Data Use Agreement (DUA):** Our academic institution is prepared to execute your standard institutional Data Transfer Agreement (DTA) / Material Transfer Agreement (MTA).
- **Non-Redistribution:** Requested data will be stored on secure, encrypted academic servers with restricted investigator access. Data will NEVER be redistributed, made publicly downloadable, or used for commercial purposes.
- **No Re-Identification:** Researchers will make no attempt whatsoever to re-identify any patient or link radiographic data to external identifying databases.
- **Academic Attribution & Authorship:** Proper academic credit, citation of institutional registries, and co-authorship opportunities for contributing radiologists and orthopedic oncologists will be strictly honored in all resultant peer-reviewed publications.

### 4. Requested Institutional Pathway
- **Institutional Contact:** Musculoskeletal Radiology / Orthopaedic Oncology Research Director
- **Governance Pathway:** Non-profit academic research DUA / IRB Exemption for de-identified secondary data use.
- **Transfer Method:** Secure institutional SFTP, Globus, or encrypted university transfer portal.
