# OSTEOXAI — DATA REQUEST SPECIFICATION
## Rare-Class Musculoskeletal Oncology Imaging Cohorts

**Document ID:** OsteoXAI-DRS-P39  
**Version:** 1.0  
**Effective Date:** September 16, 2026  
**Governance Scope:** Multi-Center Retrospective Academic Imaging Data Acquisition  

---

### 1. Purpose & Scope
This document specifies the clinical, technical, and regulatory requirements for retrospective radiographic data transfers to the OsteoXAI Research Consortium. The initiative aims to develop open-access, explainable, cost-sensitive diagnostic support tools for primary bone malignancies, addressing severe rare-class data scarcity in Ewing's Sarcoma and Chondrosarcoma.

---

### 2. Regulatory & Compliance Notice
> [!IMPORTANT]
> **INVESTIGATIONAL RESEARCH USE ONLY:** OsteoXAI is an investigational academic research prototype and is not clinically validated, FDA-cleared, CE-marked, or authorized for autonomous clinical decision-making.

Data transfers must comply with applicable institutional, national, and international privacy regulations (including HIPAA Safe Harbor 45 CFR § 164.514 in the USA, Regulation (EU) 2016/679 (GDPR) in the European Economic Area, and UK Data Protection Act 2018).

---

### 3. Required Data Dictionary

Where institutionally and ethically permitted, the participating institution is requested to provide a structured manifest (CSV/JSON) mapping to the transmitted radiographic files:

| Field Name | Type | Mandatory? | Description & Allowed Values |
|:---|:---:|:---:|:---|
| `case_id` | String | Yes | Unique institution-assigned retrospective case code (e.g. `INSTA-EW-001`). |
| `patient_group_id` | String | Yes | Irreversible pseudonymous patient encounter identifier. Crucial for linking multiple projections (AP + Lat) from the same patient. |
| `study_id` | String | Optional | Radiographic examination/session identifier. |
| `image_id` | String | Yes | Unique identifier corresponding exactly to the image file name. |
| `diagnosis` | String | Yes | Primary pathological diagnosis: `Ewing_Sarcoma`, `Chondrosarcoma`, `Osteosarcoma`, or `Benign_Bone_Lesion`. |
| `subtype` | String | Optional | Histological subtype (e.g. Conventional Chondrosarcoma, Dedifferentiated, Clear Cell, Mesenchymal, Askin tumor). |
| `pathology_evidence` | String | Yes | Standardized tier: `Tier_A` (biopsy histopathology + IHC/genetics), `Tier_B` (surgical excision pathology), `Tier_C` (multidisciplinary consensus), `Tier_D` (curated institutional registry label). |
| `pathology_details` | String | Optional | Specific molecular/immunohistochemical markers (e.g. `CD99+`, `EWSR1-FLI1+`, `IDH1-R132C+`). |
| `anatomical_site` | String | Yes | Primary tumor location (e.g. Distal Femur, Proximal Tibia, Ilium, Scapula, Humerus, Rib, Vertebra). |
| `projection` | String | Yes | Radiographic view: `AP`, `Lateral`, `Oblique`, `Axial`, `Other`. |
| `laterality` | String | Optional | `Left`, `Right`, `Bilateral`, `Midline`. |
| `age_group` | String | Optional | Coarse demographic bracket: `Pediatric (<10)`, `Adolescent (10-19)`, `Young Adult (20-39)`, `Adult (40-59)`, `Geriatric (>=60)`. Direct birthdates strictly excluded. |
| `sex` | String | Optional | Biological sex: `M`, `F`, `Unknown`. |
| `institution_id` | String | Yes | Unique institutional identifier (e.g. `INST_001_RIZZOLI`). |
| `scanner_vendor` | String | Optional | Detector manufacturer/model (e.g. GE Healthcare, Siemens Healthineers, Philips, Canon). |
| `image_format` | String | Yes | File encapsulation: `DICOM`, `16-bit PNG`, `8-bit PNG`, or `TIFF`. |
| `deidentification_status` | String | Yes | Confirmation code: `VERIFIED_DEIDENTIFIED_NO_DIRECT_IDENTIFIERS`. |

---

### 4. Technical Quality Standards
1. **Permitted Modality:** Plain projectional radiography (X-ray). Cross-sectional modalities (CT, MRI, PET, Bone Scans, Ultrasound) and non-radiographic clinical photographs or histological slide images are **excluded** from this protocol.
2. **Resolution:** Native matrix dimensions $\ge 512 	imes 512$ pixels (preferred $\ge 1,024 	imes 1,024$).
3. **Integrity:** Native uncropped bone margins with minimal post-processing compression. Burned-in text annotations, clinical markers with patient names, or hospital accession stamps must be electronically masked prior to transmission.
