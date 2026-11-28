# RARE-CLASS DATA ACQUISITION SPECIFICATION
## Protocol for Future Dataset Expansion: Ewing's Sarcoma & Chondrosarcoma
**Project:** OsteoXAI Diagnostic Decision-Support System (Academic Research Prototype)  
**Academic Context:** College Capstone / Academic Research Project  
**Notice:** This specification defines a prospective data collection standard. The current OsteoXAI production system remains strictly frozen. No clinical diagnostic claims are made.

---

## 1. Executive Summary & Objective

The OsteoXAI Controlled Ablation Audit established that rare-class diagnostic limitations—specifically for **Ewing's Sarcoma** ($N=23$ train, $N=3$ val) and **Chondrosarcoma** ($N=14$ train, $N=2$ val)—originate primarily from **upstream deep convolutional feature representation limitations and extreme sample scarcity**, rather than an architectural failure of multimodal fusion.

To prepare for scientifically defensible future retraining, this document establishes the formal data acquisition requirements.

### Minimum Cohort Targets:
- **Ewing's Sarcoma:** Minimum target = **100 biopsy-confirmed unique patients**
- **Chondrosarcoma:** Minimum target = **100 biopsy-confirmed unique patients**

---

## 2. Acquisition Quality Tiers

Prospective image sources must be stratified into four rigorous evidence tiers. **Only Tier A and Tier B data may be considered for future model retraining.**

```
DATA ACQUISITION TIERS:
├── [APPROVED FOR RETRAINING]
│   ├── TIER A: Pathology-Confirmed Institutional / Consortial Registries
│   └── TIER B: Academically Sourced Radiographs with Peer-Reviewed Diagnosis
└── [STRICTLY DISQUALIFIED FOR RETRAINING]
    ├── TIER C: Case-Report Figures / Open Educational Thumbnails (Audit Only)
    └── TIER D: Unverified Web Scrapes / Repackaged Aggregator Datasets (Excluded)
```

### Tier A: Institutional & Consortium Registries (Gold Standard)
- **Definition:** Formal musculoskeletal oncology repositories from tertiary sarcoma centers or established imaging biobanks (e.g., The Cancer Imaging Archive - TCIA Sarcoma collections, European Musculo-Skeletal Oncology Society - EMSOS, Rizzoli Orthopaedic Institute repositories).
- **Mandatory Requirements:**
  - Histopathologically or cytogenetically confirmed diagnosis (e.g., EWSR1-FLI1 fusion transcript for Ewing's Sarcoma; cartilaginous histology grading for Chondrosarcoma).
  - De-identified patient-level master key to enforce strict patient separation.
  - Native DICOM format or lossless export with complete geometric metadata.
  - Documented acquisition parameters (kVp, exposure, detector type).

### Tier B: Academically Sourced Radiographs with Documented Diagnosis
- **Definition:** Plain radiographs published in indexed peer-reviewed musculoskeletal radiology journals (e.g., *Skeletal Radiology*, *Radiographics*, *Journal of Bone and Joint Surgery*) with detailed clinical histories.
- **Mandatory Requirements:**
  - Definitive histopathological or surgical biopsy confirmation documented in publication text.
  - Verifiable patient case identifier within the publication.
  - High-resolution uncompressed raster reproduction ($\ge 512 \times 512$ effective matrix).
  - Explicit projection documentation (AP, lateral, oblique).

### Tier C: Case-Report Figures & Open Educational Thumbnails (Robustness Audit Only)
- **Definition:** Figures extracted from open medical educational portals (e.g., Radiopaedia, Orthobullets, Eurorad) or open-access case reports.
- **Limitation:** **STRICTLY PROHIBITED FOR TRAINING.**
- **Permitted Role:** May be utilized solely as external out-of-distribution robustness evaluation sets, provided they are curated according to the Data Quality Protocol.

### Tier D: Repackaged Aggregator Datasets & Web Scrapes (Strictly Prohibited)
- **Definition:** Generic automated Google image scrapes, uncurated Kaggle uploads, Roboflow exports, or blog posts.
- **Status:** **PERMANENTLY DISQUALIFIED.** Downloading random Google images or executing automated web crawlers without clinical oversight is strictly forbidden.

---

## 3. Clinical & Anatomical Representation Requirements

To overcome the demographic and spatial biases uncovered during the audit, future acquisitions must satisfy explicit diversity criteria:

### Ewing's Sarcoma Acquisition Criteria:
1. **Age Distribution:** Must encompass both pediatric ($<10$ years), adolescent ($10–19$ years), and young adult ($20–35$ years) cohorts to reflect true epidemiological incidence.
2. **Anatomical Subsites:**
   - Long bone diaphysis/metaphysis (femur, tibia, humerus, fibula): Target $\ge 60\%$.
   - Pelvic flat bones (ilium, ischium, pubis): Target $\ge 25\%$.
   - Axial skeleton / chest wall (ribs - Askin tumor, spine): Target $\ge 15\%$.
3. **Radiographic Features:** Must include diverse presentations: permeative osteolytic destruction, multi-laminated "onion-skin" periosteal reaction, and prominent soft-tissue masses.
4. **Projections:** Paired orthogonal views (Anteroposterior [AP] + Lateral) required for at least $70\%$ of patients.

### Chondrosarcoma Acquisition Criteria:
1. **Histological Subtypes & Grades:**
   - Conventional intramedullary chondrosarcoma (Grade 1, 2, 3): Target $\ge 70\%$.
   - Dedifferentiated chondrosarcoma: Target $\ge 15\%$.
   - Periosteal / clear-cell / mesenchymal chondrosarcoma: Target $\ge 15\%$.
2. **Anatomical Subsites:**
   - Pelvis and shoulder girdle: Target $\ge 45\%$.
   - Proximal long bones (femur, humerus): Target $\ge 40\%$.
   - Small tubular bones of hand/foot (critical differential against benign enchondroma): Target $\ge 15\%$.
3. **Radiographic Features:** Classic cartilaginous matrix ("rings-and-arcs" / pop-corn calcification), endosteal scalloping $>2/3$ cortical thickness, and cortical breakthrough.

---

## 4. Metadata Governance Schema

Every prospective image candidate must be ingested alongside a standardized metadata record:

```json
{
  "unique_patient_id": "STRING (e.g., INST_EW_001)",
  "source_tier": "TIER_A | TIER_B",
  "institutional_source": "STRING (De-identified institution code)",
  "histological_confirmation": "BIOPSY_PROVEN | SURGICAL_PATHOLOGY",
  "genetic_markers": "STRING (e.g., EWSR1_REARRANGEMENT_POSITIVE | NOT_PERFORMED)",
  "patient_age_years": "INTEGER",
  "biological_sex": "MALE | FEMALE | UNRECORDED",
  "anatomical_site": "TIBIA_DIAPHYSIS | PELVIS_ILIUM | FEMUR_DISTAL | ...",
  "radiographic_projection": "AP | LATERAL | OBLIQUE",
  "original_modality": "PLAIN_CONVENTIONAL_RADIOGRAPH",
  "matrix_resolution": [3000, 2400],
  "bit_depth": 16,
  "has_paired_orthogonal_view": true
}
```

---

## 5. Prohibited Actions & Absolute Boundaries

- **NO AUTOMATED WEB SCRAPING:** Scraping search engines produces noisy, corrupted, and non-radiographic images.
- **NO SYNTHETIC HALLUCINATION:** Do not generate synthetic training radiographs with generative models (e.g., Diffusion / GANs) for clinical cancer diagnosis.
- **NO ANNOTATION BURNING:** Exclude radiographs with burned-in text across the lesion bed.
- **NO COMPOSITE PANELS:** Exclude images containing multi-modality collages (CT + X-ray).
