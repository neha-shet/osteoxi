import os

outreach_dir = "outputs/rare_class_expansion/institutional_outreach"
os.makedirs(outreach_dir, exist_ok=True)

# 1. Ewing Sarcoma Template
ew_template = """# Research Data Access Request: Ewing Sarcoma Radiograph Cohort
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
"""

# 2. Chondrosarcoma Template
cs_template = """# Research Data Access Request: Chondrosarcoma Radiograph Cohort
**Project Title:** OsteoXAI — Transparent and Clinically Explainable Deep Learning for Primary Bone Sarcoma Diagnosis  
**Principal Investigator / Research Team:** Academic Musculoskeletal Imaging & Machine Learning Research Consortium  
**Document Type:** Formal Research Data Request Specification (Chondrosarcoma Cohort)  
**Status:** `USER_MUST_SEND = TRUE` (Manual Researcher Dispatch Only)  

---

### 1. Research Project Summary & Academic Purpose
OsteoXAI is an academic musculoskeletal artificial intelligence project investigating explainable machine learning architectures for the diagnostic stratification of primary bone tumors on conventional plain radiographs.

Chondrosarcoma is the second most frequent primary malignant bone tumor, characterized by cartilage matrix production and resistance to conventional chemotherapy and radiation. Because chondrosarcomas range across a broad spectrum of histological grades (Atypical Cartilaginous Tumor / Grade 1, Grade 2, Grade 3, and Dedifferentiated variants), differentiating chondrosarcoma from benign enchondroma and high-grade osteosarcoma on plain radiography represents a major clinical challenge. Deep learning systems require representative cohorts covering both long-bone and axial/pelvic/thoracic sites to prevent systematic diagnostic failures.

### 2. Specific Data Requirements
We respectfully request retrospective access to a de-identified plain radiograph cohort meeting the following clinical criteria:

1. **Target Pathology:** Histopathologically confirmed Chondrosarcoma of bone (including Central Conventional Grades 1–3, Periosteal, Clear Cell, Mesenchymal, or Dedifferentiated chondrosarcoma; Atypical Cartilaginous Tumors of extremities).
2. **Imaging Modality:** Planar bone radiographs (CR / DX plain transmission radiography). Standard AP, lateral, oblique, or pelvis/chest frontal projections.
3. **Clinical Stage:** Pre-treatment, initial diagnostic presentation prior to curettage, wide en bloc resection, or endoprosthetic reconstruction. Native chondroid mineralization (stippled, ring-and-arc calcifications) intact.
4. **Cohort Size:** >=18 to 30 unique patients.
5. **Patient-Level Metadata (Minimum Necessary):**
   - De-identified Patient Pseudonym (e.g., `RNOH-CS-001`) to support rigid patient-level cross-validation and avoid multi-view cross-contamination.
   - Histological subtype and tumor grade (ACT, Grade 1, Grade 2, Grade 3, Dedifferentiated, Mesenchymal).
   - Anatomical location (e.g., proximal humerus, proximal femur, ilium, acetabulum, ribs, scapula).
   - Radiographic projection (AP, lateral).

### 3. Patient Privacy & Data Governance Commitments
- **De-Identification:** Full DICOM de-identification removing all 18 HIPAA Safe Harbor identifiers and conforming to EU GDPR / UK Data Protection Act requirements.
- **Data Transfer Agreement:** Complete willingness to execute your institution's approved DTA / DUA governing secondary retrospective research.
- **Strictly Non-Commercial:** Dedicated exclusively to non-profit academic research on explainable artificial intelligence.
- **Data Security:** Multi-factor authenticated, encrypted institutional storage; zero public redistribution of source DICOMs.
- **Collaborative Recognition:** Formal acknowledgement and/or academic collaboration/co-authorship in scholarly outputs.

### 4. Requested Institutional Pathway
- **Institutional Contact:** Sarcoma Service Research Office / Musculoskeletal Radiology Chair
- **Transfer Method:** Encrypted institutional portal or secure institutional cloud storage.
"""

# 3. Combined Bone Sarcoma Template
comb_template = """# Research Data Access Request: Combined Rare Bone Sarcoma Radiograph Cohort
**Project Title:** OsteoXAI — Transparent and Clinically Explainable Deep Learning for Primary Bone Sarcoma Diagnosis  
**Principal Investigator / Research Team:** Academic Musculoskeletal Imaging & Machine Learning Research Consortium  
**Document Type:** Comprehensive Institutional Data Collaboration & Access Specification  
**Status:** `USER_MUST_SEND = TRUE` (Manual Researcher Dispatch Only)  

---

### 1. Executive Summary & Scientific Purpose
OsteoXAI is an investigator-initiated academic research project aimed at developing transparent, clinically explainable artificial intelligence systems to aid in the radiographic differentiation of primary bone tumors. While common bone tumors such as Osteosarcoma have achieved moderate representation in initial public datasets, rare malignancies—specifically **Ewing's Sarcoma** and **Chondrosarcoma**—remain severely under-represented in planar radiographic research cohorts.

To bridge this critical clinical deficit without compromising epidemiological rigor or patient-level deduplication, OsteoXAI seeks collaborative data-sharing partnerships with leading international orthopedic oncology centers and registries.

### 2. Multi-Class Cohort Request
We seek de-identified plain radiographs representing the following diagnostic groups:
1. **Ewing Sarcoma of Bone:** >=16 to 25 unique patients with biopsy-confirmed round-cell bone sarcoma (*EWSR1* status documented where available).
2. **Chondrosarcoma:** >=18 to 30 unique patients with biopsy- or resection-confirmed chondrosarcoma (Grades 1–3, Atypical Cartilaginous Tumor, Dedifferentiated, or Mesenchymal).
3. **Control Cohort (Optional):** Benign cartilaginous/bone lesions (e.g., Enchondroma, Osteochondroma) if available for diagnostic specificity benchmarking.

### 3. Imaging Modality & Timing
- **Modality:** Digital plain radiographs (CR / DX transmission radiography) in DICOM or lossless 16-bit/8-bit formats.
- **Timing:** Pre-treatment, initial diagnostic imaging prior to chemotherapy, radiation, or surgical hardware placement.
- **Anatomical Breadth:** Extremity (femur, tibia, humerus, radius/ulna, fibula, foot/hand) and axial (pelvis, scapula, ribs, clavicle, spine).

### 4. Regulatory, Privacy & Ethical Guarantees
- **Institutional Review Board (IRB):** Request is structured for expedited review or exemption as secondary research on existing, de-identified clinical imaging.
- **Data Transfer Agreement (DTA):** We are ready to immediately review, sign, and execute institutional DTA / DUA agreements.
- **Security:** Data maintained in encrypted, isolated storage with role-based access controls.
- **Zero Redistribution:** Raw radiographs will never be redistributed, open-sourced, or transferred to third parties.
- **Academic Partnership:** Co-authorship and collaborative review welcomed for contributing orthopedic oncology and radiology faculty.
"""

with open(os.path.join(outreach_dir, "EWING_SARCOMA_DATA_REQUEST_TEMPLATE.md"), "w", encoding="utf-8") as f:
    f.write(ew_template)

with open(os.path.join(outreach_dir, "CHONDROSARCOMA_DATA_REQUEST_TEMPLATE.md"), "w", encoding="utf-8") as f:
    f.write(cs_template)

with open(os.path.join(outreach_dir, "COMBINED_BONE_SARCOMA_DATA_REQUEST_TEMPLATE.md"), "w", encoding="utf-8") as f:
    f.write(comb_template)

print("Created 3 research-data request templates in outputs/rare_class_expansion/institutional_outreach/")
