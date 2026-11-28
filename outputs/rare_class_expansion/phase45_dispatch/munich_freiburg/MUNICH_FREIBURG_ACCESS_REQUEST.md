# Formal Academic Research Data Access Request: Munich / Freiburg Bone Tumor Radiograph Cohort
**Target Institutions:**  
1. Department of Diagnostic and Interventional Radiology, Klinikum rechts der Isar, Technical University of Munich (TUM), Munich, Germany  
2. Department of Radiology, Medical Center – University of Freiburg, Freiburg, Germany  
**Target Principal Investigators:** Dr. med. Florian G. von Schacky & Prof. Dr. med. Marcus R. Makowski  
**Reference Publication:** von Schacky et al., *Radiology* 2021; 300(3):655–666. DOI: `10.1148/radiol.2021204025`  

---

## 1. Project Title & Executive Summary
**Project Title:** OsteoXAI — Transparent, Explainable Prototypical Metric Learning and Concept Bottleneck Models for Rare Primary Bone Malignancies on Conventional Digital Radiographs.  
**Requesting Entity:** OsteoXAI Core Academic Research Consortium.  
**Research Purpose:** Development, benchmarking, and multi-center validation of explainable machine learning architectures designed to overcome diagnostic degradation on ultra-rare bone tumors (**Ewing Sarcoma** and **Chondrosarcoma**).

---

## 2. Source Study & Cohort Verification
The seminal study by von Schacky et al. (*Radiology* 2021) established the largest histopathologically confirmed primary bone tumor radiograph benchmark in Europe, comprising:
- **Total Cohort:** 880 unique patients across TUM (730 patients) and Freiburg (150 patients), totaling 1,185 radiographs.
- **Chondrosarcoma:** 87 unique patients (118 radiographs), confirmed by histopathology.
- **Ewing Sarcoma:** 32 unique patients (45 radiographs), confirmed by histopathology.
- **Osteosarcoma:** 34 unique patients (48 radiographs), confirmed by histopathology.
- **Benign & Intermediate Lesions:** 727 patients (974 radiographs).

---

## 3. Specific Requested Cohort & Scope
We respectfully request formal academic research access to a de-identified subset of baseline radiographs:
1. **Ewing Sarcoma:** Conventional planar radiographs from **≥16 unique patients** (or the maximum available institutional cohort).
2. **Chondrosarcoma:** Conventional planar radiographs from **≥18 unique patients** (or the maximum available institutional cohort).
3. **Flexible Cohort Clause:** If institutional governance restricts the full deficit count, we respectfully request whatever partial cohort the ethics board permits.

---

## 4. Technical Specifications & Metadata Requirements
- **Modality:** Conventional planar digital projection radiographs (DICOM or lossless 16-bit / 8-bit image formats; AP, lateral, oblique views). Cross-sectional CT and MRI are not requested.
- **Clinical Phase:** Baseline diagnostic radiographs acquired prior to tumor resection, radiotherapy, or chemotherapy (hardware-free).
- **Required De-Identified Variables:**
  * `de_identified_case_id`: Anonymized subject identifier linking multi-view projections of the same patient encounter.
  * `image_id`: Unique image filename.
  * `tumor_subtype`: Detailed histological diagnosis (e.g. Conventional Chondrosarcoma, Dedifferentiated Chondrosarcoma, Ewing Sarcoma).
  * `anatomical_site`: Bone and skeletal segment (e.g. distal femur, proximal tibia, pelvis, humerus).
  * `projection_view`: AP, Lateral, Oblique.
  * `diagnostic_confirmation`: Confirmation tier (`histopathologically confirmed` via surgical pathology or biopsy).
- **Direct Identifiers Clause:** **NO direct personal identifiers (names, dates of birth, hospital accession numbers, MRNs, addresses) are required or accepted.**

---

## 5. Model Training & Transparency Disclosure
In strict accordance with academic integrity and ethical transparency, we disclose that the requested radiographic images will be utilized for:
1. **Machine Learning Model Development & Training:** Feature extraction, prototypical metric space training, and concept bottleneck optimization.
2. **Evaluation & Cross-Institutional Generalization:** Blinded testing and cross-dataset robustness evaluation.
3. **Explainability & Localization Research:** Grad-CAM, Guided Backprop, and anatomical segmentation explainability verification.
4. **Academic Peer-Reviewed Publication:** Dissemination of methodological results in scientific literature. No raw images will be redistributed.

---

## 6. License, Regulatory & DTA Compliance Analysis

| Requirement | Status | Regulatory / Legal Evidence | Action |
| :--- | :--- | :--- | :--- |
| **Academic Use** | PERMITTED | Pure non-commercial university research | Documented in research protocol |
| **ML Training** | EXPLICITLY DISCLOSED | Fully stated in Section 5 of this application | Requires institutional confirmation |
| **Commercial Use** | STRICTLY FORBIDDEN | Commercial exploitation explicitly waived | Codified in bilateral DTA |
| **Redistribution** | STRICTLY PROHIBITED | Raw PACS images will never be publicly uploaded | Secure local isolated storage |
| **Derivative Models** | PERMITTED | Mathematical model weights retain no patient pixels | Covered under academic research |
| **Publication** | PERMITTED | Aggregated statistical results and anonymized crops | Attribution and co-authorship |
| **Patient-Level Metadata** | DE-IDENTIFIED ONLY | Non-identifying random hash links multi-view scans | Enforces patient-level split |
| **DTA Required** | YES (MANDATORY) | EU GDPR Art. 89, German BDSG, BayKrG | Bilateral Inter-University DTA |
| **Ethics Approval** | YES (MANDATORY) | Institutional Review Board / Ethikkommission | Ethikkommission TUM approval |

---

## 7. Collaborative Terms & Attribution
- Full citation of von Schacky et al. (*Radiology* 2021; 300:655-666).
- Invitation to formal academic co-authorship for participating TUM and Freiburg investigators on all resulting publications.
