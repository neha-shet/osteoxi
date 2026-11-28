# TECHNICAL DATA REQUIREMENTS: TECHNICAL UNIVERSITY OF MUNICH / KLINIKUM RECHTS DER ISAR (MUNICH, GERMANY)
## Required File Formats, Modalities, and Clinical Metadata Schema

**Source:** Technical University of Munich / Klinikum rechts der Isar (Munich, Germany)  
**Governance Standard:** OsteoXAI Rare-Class Expansion Protocol  
**Status:** SPECIFICATION LOCKED  

---

### 1. ACCEPTABLE MODALITY & PRESENTATION
- **Modality:** Conventional Planar Radiography (X-Ray / DX / CR) only.
  - *Strictly Disqualified:* CT axial slices, CT scouts, MRI sequences, PET scans, ultrasound, nuclear medicine scintigraphy, histological photomicrographs, gross resection photographs.
- **Presentation:** Pre-treatment diagnostic baseline imaging.
  - *Disqualified:* Post-operative studies, surgical resection beds, intramedullary nails, plates, screws, surgical cement, or dense metallic packing.
- **File Types:**
  - *Preferred:* Uncompressed or lossless compressed DICOM (.dcm).
  - *Acceptable Alternative:* 16-bit or 8-bit lossless PNG, TIFF, or high-quality uncompressed JPEG.
- **Image Quality:** Native diagnostic matrix ($\ge 1024 	imes 1024$ preferred; minimum acceptable dimension: 512 pixels). Diagnostic bone anatomy and tumor transition zone must be clearly visible.

---

### 2. REQUIRED METADATA SCHEMA
All incoming image files must be paired with an anonymized mapping table containing:

| Field Name | Type | Requirement | Description |
| :--- | :--- | :--- | :--- |
| `patient_id` | String | **Mandatory** | Anonymized subject link to group multi-view projections |
| `image_id` | String | **Mandatory** | Corresponding radiograph file name |
| `diagnosis` | String | **Mandatory** | Ewing Sarcoma or Chondrosarcoma (or specific subtype) |
| `pathology_confirmed` | String | **Mandatory** | Biopsy or surgical resection histology confirmed (`YES`/`NO`) |
| `pre_treatment` | String | **Mandatory** | Confirmed baseline diagnostic study (`YES`/`NO`) |
| `anatomical_site` | String | **Mandatory** | Skeletal site (Femur, Tibia, Humerus, Pelvis, etc.) |
| `projection` | String | Highly Desirable | Frontal (AP/PA), Lateral, Oblique |
| `patient_age` | Numeric | Desirable | Age at examination (in years or age group) |
| `patient_sex` | String | Desirable | Biological sex (`M`/`F`/`Unknown`) |

---

### 3. ANTI-LEAKAGE PATIENT GROUPING
- **Core Principle:** `IMAGE COUNT != PATIENT COUNT`.
- Multiple radiographs depicting the same patient (e.g., AP and lateral knee views) must be explicitly tied to a single `patient_id`.
- Splitting into training and validation sets is performed strictly at the patient level to eliminate data contamination.
