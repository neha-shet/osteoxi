# Institutional Research Data Request Specification
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Technical Specification for Plain-Radiograph Sarcoma Cohort Ingestion  
**Date**: September 2026  
**Status**: APPROVED SPECIFICATION  

---

## 1. Image Specification
- **Modality:** Plain Radiography only — Digital Radiography (`DX`) or Computed Radiography (`CR`). Conventional analog radiographs digitized via high-resolution film scanners are acceptable if provenance is verified.
- **Exclusions:** Zero cross-sectional imaging (CT, MRI, PET), zero synthetic or generative radiographs, zero multi-panel composite figures.
- **Format:** DICOM (preferred), or lossless 16-bit / 8-bit PNG / TIFF.
- **Resolution:** Original native acquisition matrix preferred (e.g. $2048 \times 2048$ or higher); minimum acceptable resolution $1024 \times 1024$.
- **Photometric Interpretation:** Original `MONOCHROME1` or `MONOCHROME2` preserved; no destructive contrast clamping.
- **Metadata:** DICOM header tags preserved where legally de-identified (e.g. Pixel Spacing `(0028,0030)`, Window Center `(0028,1050)`, Window Width `(0028,1051)`, Body Part Examined `(0018,0015)`, View Position `(0018,5101)`).

---

## 2. Label & Diagnostic Specification
- **Target Entities:**
  1. **Ewing's Sarcoma** (Ewing sarcoma of bone / peripheral primitive neuroectodermal tumor [PNET]).
  2. **Chondrosarcoma** (Conventional intramedullary, periosteal, clear cell, mesenchymal, or dedifferentiated chondrosarcoma; histologic grade 1, 2, or 3).
- **Control Entities (Optional but preferred):**
  3. Osteosarcoma (conventional intramedullary, telangiectatic, parosteal, periosteal).
  4. Benign Bone Lesions (osteochondroma, enchondroma, non-ossifying fibroma, simple bone cyst, giant cell tumor).
  5. Normal / Non-Tumor Bone Radiographs.

---

## 3. Pathology & Verification Standards
- **Requirement:** 100% of requested cases must have verified diagnosis via:
  - Surgical resection histopathology report, OR
  - Core needle / open biopsy pathology report, OR
  - Molecular / cytogenetic confirmation (e.g. EWSR1 rearrangement detection via FISH or RT-PCR for Ewing Sarcoma).
- **Grading:** For Chondrosarcoma, histologic grade (Grade 1 low-grade, Grade 2 intermediate, Grade 3 high-grade) should be recorded where documented.

---

## 4. Patient-Level Grouping & De-Identification
- **Zero Multi-View Leakage:** Every patient encounter must be assigned a persistent de-identified research identifier (`source_patient_id`, e.g. `INST-PAT001`).
- **Encounters:** Multiple projections (AP, Lateral, Oblique) from the same examination must share the same `patient_id` and `study_id`.
- **Anonymization Compliance:** In accordance with HIPAA Safe Harbor and GDPR Article 89, all 18 direct personal identifiers (patient name, date of birth, medical record number [MRN], accession number, scanning date, institution address) must be fully stripped or replaced with pseudo-anonymized research tokens.

---

## 5. Radiographic Anatomical Metadata
For each requested image, the following tabular fields must accompany the dataset:
- `patient_id`: Pseudo-anonymized patient code.
- `study_id`: Unique examination code.
- `image_id`: Unique image filename.
- `anatomical_site`: Bone involved (e.g. Femur, Tibia, Humerus, Pelvis/Ilium, Sacrum, Cervical Spine, Thoracic Rib, Metacarpal).
- `laterality`: Left, Right, Bilateral, or Midline/Axial.
- `projection`: AP, Lateral, Oblique, Axial, Frog-leg.
- `surgical_status`: **Pre-operative** (mandatory for primary diagnostic cohort). If postoperative surveillance view with metallic implants, must be flagged as `POST_OPERATIVE`.
- `patient_age_group`: Pediatric ($<10$), Adolescent ($10-19$), Young Adult ($20-39$), Adult ($40-64$), Older Adult ($\ge 65$).
- `biological_sex`: Male, Female, or Unknown.
