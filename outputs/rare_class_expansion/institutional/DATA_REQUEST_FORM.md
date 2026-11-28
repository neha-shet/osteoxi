# Institutional Research Data Request Form
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Technical Intake & Data Request Form  
**Date**: September 2026  
**Status**: APPROVED DATA REQUEST FORM  

---

## 1. Requesting Institution & Research Team
- **Project Title:** OsteoXAI: Multimodal Explainable AI for Primary Musculoskeletal Neoplasms
- **Affiliation:** Department of Computer Science & Biomedical Engineering
- **Principal Contact:** [User / Lead Investigator Name]
- **Contact Email:** [Academic Email]
- **Faculty Advisor / PI:** [Senior Faculty / Department Advisor Name]

---

## 2. Requested Cohort Scope & Target Volumes

| Diagnostic Entity | Histological Criteria | Minimum Requested Unique Patients | Preferred Requested Unique Patients |
| :--- | :--- | :---: | :---: |
| **Ewing's Sarcoma** | Biopsy / Resection confirmed; EWSR1 rearrangement documented where available | **35 patients** | **100+ patients** |
| **Chondrosarcoma** | Biopsy / Resection confirmed; Histologic Grade 1, 2, 3, dedifferentiated, or periosteal | **35 patients** | **100+ patients** |
| **Osteosarcoma (Control)** | High-grade conventional, telangiectatic, or fibroblastic | Optional control | 50+ patients |
| **Benign Bone Lesion (Control)**| Enchondroma, osteochondroma, fibrous dysplasia, non-ossifying fibroma | Optional control | 50+ patients |
| **Normal Bone (Control)** | Healthy skeletal radiographs without neoplastic involvement | Optional control | 50+ patients |

---

## 3. Technical Image Specifications
- **Modality:** Plain Radiography (`CR` / `DX`). Conventional digitized radiographs accepted if scanning resolution is verified.
- **Exclusions:** Zero CT volumes, zero MRI series, zero synthetic generative images.
- **Resolution:** Native matrix preferred ($\ge 2048 \times 2048$); minimum acceptable $1024 \times 1024$.
- **File Format:** Native DICOM (`.dcm`), 16-bit unsigned PNG, or lossless TIFF.
- **Surgical Timing:** Native **pre-operative** diagnostic imaging (prior to surgical resection or metallic hardware fixation).

---

## 4. Associated Clinical & Radiographic Fields (CSV / Tabular Manifest)
For each requested image, please provide an accompanying de-identified manifest with:
1. `patient_group_id`: Unique de-identified patient token linking multi-view series.
2. `study_id`: Unique examination token.
3. `image_filename`: Corresponding image file name.
4. `primary_diagnosis`: Pathologically confirmed tumor subtype.
5. `histologic_grade`: Grade 1, 2, 3 (for Chondrosarcoma).
6. `pathology_evidence`: Biopsy, surgical resection, or molecular/cytogenetics.
7. `anatomical_site`: Bone involved (e.g., Femur, Tibia, Humerus, Pelvis, Spine, Rib, Hand).
8. `projection`: AP, Lateral, Oblique, Axial.
9. `age_bracket`: Pediatric ($<10$), Adolescent ($10-19$), Young Adult ($20-39$), Adult ($40-64$), Senior ($65+$).
10. `biological_sex`: Male, Female, Unknown.

---

## 5. De-Identification & Data Security Attestation
- Data must be de-identified in compliance with **HIPAA Safe Harbor** (45 CFR § 164.514(b)) and **GDPR Article 89**.
- Pixel arrays must be free of burned-in patient names, hospital record numbers (MRNs), or accession codes.
- Data will be received into an isolated, password-protected, encrypted staging directory (`data/rare_class_expansion/institutional_quarantine/`).
