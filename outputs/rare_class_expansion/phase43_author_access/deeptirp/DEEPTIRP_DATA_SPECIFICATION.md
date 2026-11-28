# DEEPTIRP TECHNICAL DATA SPECIFICATION & SCHEMA
## Required Ingestion Format for Rare Sarcoma Plain Radiographs

**Project:** OsteoXAI Rare-Class Expansion  
**Target Source:** DeepTIRP Multicenter Repository (Second Xiangya Hospital / Zenodo `10.5281/zenodo.13858807`)  
**Status:** SPECIFICATION LOCKED  

---

### 1. IMAGE ASSET REQUIREMENTS
- **Modality:** Conventional Planar Radiography (X-Ray / DX / CR) only.
  - *Strict Exclusion:* Cross-sectional CT, MRI, PET, ultrasound, fluoroscopic video loops, pathology photomicrographs, gross resection photography.
- **File Format:**
  - *Preferred:* 16-bit or 12-bit uncompressed DICOM (.dcm).
  - *Acceptable Alternative:* Lossless 8-bit or 16-bit PNG / TIFF, or high-resolution uncompressed JPEG (as curated in DeepTIRP).
- **Matrix Dimension:** Native acquisition resolution ($\ge 1024 	imes 1024$ pixels preferred; minimum acceptable dimension: 512 pixels along shortest axis).
- **Visual Purity:**
  - Diagnostic anatomy intact (entire tumor margin, periosteal reaction zone, transition zone to normal bone visible).
  - Pre-treatment presentation (no postoperative resection margins, no intramedullary rods, plates, screws, or bone cement).
  - Burned-in clinical text markers (e.g. anatomical laterality markers 'L'/'R') acceptable if outside lesion field; patient name/MRN burned-in text strictly prohibited.

---

### 2. METADATA DICTIONARY SCHEMA

| Column Name | Type | Description | Permitted Values / Format |
| :--- | :--- | :--- | :--- |
| `patient_id` | String | Unique anonymized subject identifier | e.g., `DEEPTIRP_PT_001` |
| `study_id` | String | Unique examination / encounter ID | e.g., `DEEPTIRP_ST_001` |
| `image_id` | String | Individual radiograph file name | e.g., `DEEPTIRP_EW_001_AP.png` |
| `diagnosis` | String | Gold-standard histopathologic entity | `Ewing Sarcoma` or `Chondrosarcoma` |
| `histologic_subtype` | String | WHO 2020 histological sub-classification | e.g., `Conventional Central`, `Dedifferentiated`, `Mesenchymal`, `Clear Cell`, `Classic Ewing` |
| `pathology_confirmation` | String | Diagnostic verification modality | `BIOPSY_CONFIRMED` or `SURGICAL_RESECTION_CONFIRMED` |
| `anatomical_site` | String | Primary skeletal bone involved | `Femur`, `Tibia`, `Fibula`, `Humerus`, `Radius`, `Ulna`, `Pelvis/Ilium`, `Scapula`, `Clavicle`, `Other` |
| `laterality` | String | Body side | `Left`, `Right`, `Midline/Axial`, `Unspecified` |
| `projection` | String | Radiographic projection / beam angle | `Frontal (AP)`, `Frontal (PA)`, `Lateral`, `Oblique` |
| `pre_treatment_status` | String | Clinical timing of radiograph | `PRE_TREATMENT_BASELINE` (Mandatory) |
| `hardware_present` | Boolean | Presence of orthopedic hardware | `FALSE` (Mandatory) |
| `center_id` | String | Contributing hospital center | Center anonymization code |
| `patient_age` | Integer | Patient age at imaging encounter | In years (or age group) |
| `patient_sex` | String | Biological sex | `M`, `F`, `Unknown` |

---

### 3. ANTI-LEAKAGE PATIENT GROUPING RULE
- **Mandatory Linkage:** All radiographs from the same patient must share an identical `patient_id`.
- **Enforcement:** In OsteoXAI splitting protocol (`outputs/splits/`), splitting is strictly executed at the **`patient_id`** level. Zero images from the same patient can ever cross between training and validation/test splits.
