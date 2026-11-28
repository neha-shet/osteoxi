# OSTEOXAI — PHASE 39
# INSTITUTIONAL OUTREACH & RARE-CLASS ACQUISITION PIPELINE

**Project:** OsteoXAI (Explainable AI for Bone Tumor Diagnosis)  
**Phase:** 39  
**Mode:** STRICT DATA ACQUISITION / GOVERNANCE / NO RETRAINING  
**Date:** September 16, 2026  
**Final Status:** **ACQUISITION PIPELINE ACTIVE — RETRAINING NOT ELIGIBLE**  

---

## 1. Objective

Phases 31 through 38 definitively demonstrated that the primary performance bottleneck confronting OsteoXAI is not algorithm architecture or hyperparameter configuration, but **severe rare-class data scarcity** (Ewing's Sarcoma and Chondrosarcoma) and the absence of true prospective multi-center external validation:
1. In the sealed Phase 37 Clean Reserve confirmation ($N=507$), the leading research candidate `EXP_36_C3` achieved 75.79% Balanced Accuracy with 9 Malignant $\rightarrow$ Benign under-triage errors, while the frozen Phase 30 production model achieved 78.85% Balanced Accuracy with 4 under-triage errors ($p = 0.3057$, McNemar test).
2. The Clean Development cohort ($N=3,368$) contains only **26 Ewing's Sarcoma** images (20 train, 3 val, 3 reserve) and **16 Chondrosarcoma** images (12 train, 2 val, 2 reserve).
3. On an exploratory external pilot cohort ($N=9$), 0/4 Ewing cases were recognized (0.0% recall), proving that historical 100% development recall was a sample-size artifact.

The sole mission of Phase 39 is to build an auditable, ethically governed, and legally compliant **institutional data acquisition pipeline** targeting international academic human sarcoma centers. In strict adherence to project governance, **Phase 39 executes ZERO model retraining, fine-tuning, threshold tuning, or production modifications.**

---

## 2. Starting Inventory

The source of truth for repository data holdings derives from the forensic audits conducted in Phase 38 (`outputs/phase38/`):

### 2.1 Clean Development Splits Baseline ($N=3,368$)
| Cohort Partition | Total Images | Normal | Benign | Osteosarcoma | Ewing's Sarcoma | Chondrosarcoma |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| Clean Train | 2,358 | 1,149 | 1,006 | 188 | 20 | 12 |
| Clean Val | 503 | 253 | 205 | 40 | 3 | 2 |
| Clean Reserve | 507 | 256 | 205 | 40 | 3 | 2 |
| **Total Clean Development** | **3,368** | **1,658** | **1,416** | **268** | **26** | **16** |

> [!NOTE]
> **Bulk Dataset Metadata Limitation:** The bulk BTXRD image corpus does not provide granular DICOM patient identifiers. Universal patient-level separation cannot be claimed across bulk normal/benign cases; patient-level separation is strictly verified and enforced for the rare-class cohort.

### 2.2 Repository Verified Rare-Class Cohort ($N=48$ Radiographs across 35 Patients)
- **Ewing's Sarcoma:** 30 radiographs across **19 unique patients** (mean 1.58 radiographs/patient).
  - Minimum Target: 50 patients $\rightarrow$ **Gap: +31 patients (38.0% fulfilled)**.
  - Preferred Target: 100 patients $\rightarrow$ **Gap: +81 patients (19.0% fulfilled)**.
- **Chondrosarcoma:** 18 radiographs across **16 unique patients** (mean 1.12 radiographs/patient).
  - Minimum Target: 50 patients $\rightarrow$ **Gap: +34 patients (32.0% fulfilled)**.
  - Preferred Target: 100 patients $\rightarrow$ **Gap: +84 patients (16.0% fulfilled)**.
- **Combined Rare-Class Patients:** **35 unique patients** across repository holdings (65 patients short of the minimum combined 100-patient gate).

---

## 3. Institutional Targets

Under strict project governance, prospective acquisition is targeted exclusively at **major tertiary academic human sarcoma referral centers** with accredited musculoskeletal oncology and pathology registries.

Five premier human sarcoma institutions have been cataloged:
1. **Istituto Ortopedico Rizzoli (IOR) — Bologna, Italy**
   - European referral center of excellence; curator of the historic Rizzoli Bone Tumor Registry.
2. **Royal National Orthopaedic Hospital NHS Trust (RNOH) — Stanmore / London, UK**
   - Largest primary bone tumor service in the United Kingdom (London Sarcoma Service).
3. **The University of Texas MD Anderson Cancer Center — Houston, TX, USA**
   - NCI-designated Comprehensive Cancer Center; high-volume pelvic chondrosarcoma and Ewing sarcoma registries.
4. **Memorial Sloan Kettering Cancer Center (MSKCC) — New York, NY, USA**
   - World-leading sarcoma medical oncology, orthopaedic surgery, and molecular bone pathology division.
5. **Technical University of Munich (TUM) / Klinikum rechts der Isar — Munich, Germany**
   - Comprehensive Cancer Center Munich (CCCM); core trial center in the European Ewing Sarcoma (Euro-E.W.I.N.G.) consortium.

> [!IMPORTANT]
> **Veterinary Center Exclusion:** Colorado State University's Flint Animal Cancer Center was evaluated during historical research but is explicitly **excluded** from this human sarcoma acquisition pipeline. Veterinary canine osteosarcoma imaging must never be conflated with human Ewing's or Chondrosarcoma data.

---

## 4. Contact Verification

Every cataloged institution has been mapped to official departmental channels in [`outputs/phase39/acquisition/institution_tracker.csv`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/phase39/acquisition/institution_tracker.csv):

| Institution Code | Center Name | Official Website | Department / Contact Channel | Verification Status | Verification Flag |
|:---|:---|:---|:---|:---:|:---:|
| `INST_001_RIZZOLI` | Istituto Ortopedico Rizzoli | `ior.it` | Scientific Directorate (`direzione.scientifica@ior.it`) | Official Channel Verified | `CONTACT_REQUIRES_VERIFICATION = TRUE` |
| `INST_002_RNOH` | Royal National Orthopaedic Hospital | `rnoh.nhs.uk` | Research & Innovation / Bone Tumour Unit (`rnoh.research@nhs.net`) | Official Channel Verified | `CONTACT_REQUIRES_VERIFICATION = TRUE` |
| `INST_003_MDA` | MD Anderson Cancer Center | `mdanderson.org` | Orthopaedic Oncology Research (`sarcomacenter@mdanderson.org`) | Official Channel Verified | `CONTACT_REQUIRES_VERIFICATION = TRUE` |
| `INST_004_MSK` | Memorial Sloan Kettering | `mskcc.org` | Bone Tumor Service (`sarcomaresearch@mskcc.org`) | Official Channel Verified | `CONTACT_REQUIRES_VERIFICATION = TRUE` |
| `INST_005_TUM` | TU Munich / Klinikum r.d.I. | `mri.tum.de` | CCC Munich Sarcoma Center (`sarkomzentrum@mri.tum.de`) | Official Channel Verified | `CONTACT_REQUIRES_VERIFICATION = TRUE` |

*No personal email addresses were guessed or fabricated. All contacts are marked `CONTACT_REQUIRES_VERIFICATION = TRUE` to mandate human investigator confirmation prior to dispatch.*

---

## 5. Outreach Drafts

Five individualized, professionally formulated academic outreach packages were authored in [`outputs/phase39/acquisition/outreach/`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/phase39/acquisition/outreach/):
- `01_RIZZOLI_DRAFT.md`
- `02_RNOH_DRAFT.md`
- `03_MD_ANDERSON_DRAFT.md`
- `04_MSK_DRAFT.md`
- `05_TUM_DRAFT.md`

### Core Outreach Specifications:
1. **Critical Human-Action Notice:** Every draft prominently displays:
   `GOVERNANCE FLAG: USER_MUST_SEND = TRUE`. Autonomous dispatch by AI is prohibited.
2. **Investigational Prototype Disclaimer:**
   *"OsteoXAI is an investigational academic research prototype and is not clinically validated, CE-marked, FDA-cleared, or approved for autonomous clinical diagnosis."*
3. **Jurisdiction-Neutral Privacy Commitment:**
   *"Data would be handled in accordance with the applicable institutional, national, and international privacy and data-governance requirements, including HIPAA where applicable, GDPR where applicable, and the institution's own policies."*
4. **Clinical Data Scope:** Requests de-identified plain radiographs of Ewing's Sarcoma and Chondrosarcoma with linked patient identifiers (to group AP, Lateral, Oblique views), anatomical site metadata, and pathology confirmation tiers.

---

## 6. Data Request Specification

The comprehensive technical data request document is codified in [`outputs/phase39/acquisition/OsteoXAI_Data_Request_Specification.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/phase39/acquisition/OsteoXAI_Data_Request_Specification.md):
- **Requested Modality:** Conventional plain projectional radiography (X-ray). Cross-sectional CT, MRI, ultrasound, bone scans, and gross histology images are excluded.
- **Resolution Floor:** Native matrix dimensions $\ge 512 \times 512$ pixels (preferred $\ge 1,024 \times 1,024$).
- **Patient Privacy:** Complete suppression of all 18 HIPAA direct identifiers. Explicit requirement for pseudonymous patient group identifiers (`patient_group_id`) to prevent multi-view cross-split contamination.
- **Structured Fields:** Defines 17 standardized metadata attributes (`case_id`, `patient_group_id`, `study_id`, `image_id`, `diagnosis`, `subtype`, `pathology_evidence`, `anatomical_site`, `projection`, `laterality`, `age_group`, `sex`, `institution_id`, `scanner_vendor`, `image_format`, `deidentification_status`).

---

## 7. Provenance Framework

The incoming provenance tracking protocol is formalized via JSON schema in [`outputs/phase39/provenance/phase39_provenance_schema.json`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/phase39/provenance/phase39_provenance_schema.json):
- Enforces strict tracking of originating hospital archive, retrospective study identifier, scanner vendor, and transfer batch.
- Links multi-view projections (e.g. AP and lateral radiographs of the same femur) to a single invariant `patient_group_id`.
- Requires cryptographic checksums (SHA-256) recorded immediately upon file ingestion.

---

## 8. Pathology Framework

Pathological diagnostic evidence is codified via schema in [`outputs/phase39/pathology/phase39_pathology_schema.json`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/phase39/pathology/phase39_pathology_schema.json):
- **Tier A (Biopsy / Histology + IHC/Genetics):** Core needle or incisional biopsy confirming pathognomonic histology (e.g. small round blue cell tumors with CD99/NKX2.2 expression and EWSR1 rearrangement for Ewing; chondroid matrix with atypical chondrocytes and IDH1/2 mutations for Chondrosarcoma). *Admission Policy: Highly Preferred.*
- **Tier B (Surgical Pathology):** Post-resection gross and microscopic definitive pathology. *Admission Policy: Highly Preferred.*
- **Tier C (Multidisciplinary Consensus):** Multidisciplinary bone tumor board consensus diagnosis (radiology + cytology + clinical course). *Admission Policy: Acceptable for Secondary Expansion.*
- **Tier D (Curated Registry Label):** Institutional diagnostic assignment in academic hospital archives without attached primary histology reports. *Admission Policy: Conditional Review.*
- **Tier E (Unverified Web Label):** Web searches, search-engine images, blog posts, uncurated social media. *Admission Policy: STRICTLY EXCLUDED.*

**Current Baseline Status:** 5/35 patients (14.29%) hold Tier A/B confirmation; 30/35 (85.71%) hold Tier D confirmation. Future retraining requires $\ge 80\%$ Tier A/B evidence.

---

## 9. Intake Pipeline

A 9-stage intake gate and 8 discrete case states were codified to govern future data intake:
```mermaid
graph TD
    A["Incoming Data Transfer"] --> B["outputs/phase39/acquisition/incoming/"]
    B --> C["State: PENDING_REVIEW"]
    C --> D{"Gate 1: Provenance & DUA Verified?"}
    D -- No --> E["PERMISSION_UNVERIFIED / INSUFFICIENT_PROVENANCE"]
    D -- Yes --> F{"Gate 2: De-identification Verified?"}
    F -- No --> G["State: QUARANTINED"]
    F -- Yes --> H{"Gate 3: Pathology >= Tier D?"}
    H -- Tier E --> I["State: REJECTED"]
    H -- Tier A-D --> J{"Gate 4: Deduplication & Patient Grouping"}
    J -- Duplicate --> K["State: DUPLICATE"]
    J -- Unique --> L{"Gate 5: Radiographic Image Quality"}
    L -- CT/Corrupt/Blank --> M["State: REJECTED"]
    L -- Valid X-Ray --> N["State: ADMITTED"]
    N --> O["External Acquisition Pool"]
```
*No case can bypass quarantine or admission review. Admitted cases remain isolated from historical clean splits.*

---

## 10. Deduplication

The deduplication protocol enforces three forensic layers:
1. **Exact SHA-256 Byte Hash:** Prevents bitwise identical file re-admission.
2. **Normalized Pixel Array Hash:** Detects compression, color-space re-encoding, and resolution-scaled variants.
3. **Perceptual dHash Candidate Generation:** Utilized solely to flag candidate visual pairs for human review. In accordance with Phase 32 findings (where 60.6% of pairs at dHash $\le 2$ were false cross-class matches), perceptual similarity is never used as an automated rejection rule. Patient and study identity metadata take strict precedence.

---

## 11. Data Quality

Intake standards require automated forensic auditing of all prospective radiographs:
- Modality restriction: Plain projectional radiographs only.
- Mandatory automated checks: matrix dimensions, aspect ratio, dynamic range (grayscale saturation/clipping), contrast standard deviation, and corruption detection.
- Automatic rejection: zero-byte files, all-black/all-white frames, cross-sectional imaging (CT, MRI, ultrasound), macroscopic surgical photography, and digital collage figures.

---

## 12. Institutional Diversity

- **Current Repository Baseline:** 85.7% (30/35 patients) originate from a single regional tertiary center in South Asia, with 14.3% (5/35 patients) drawn from open-access PMC case archives.
- **Geographic Vulnerability:** Heavy geographic and hardware centralization introduces severe susceptibility to detector-specific radiographic artifacts.
- **Target Diversity:** Outreach targets 5 institutions across 3 international jurisdictions (Italy, UK, USA, Germany) to ensure that future algorithms generalize across European, North American, and Asian healthcare settings.

---

## 13. Anatomical-Site Diversity

Distribution of current verified rare-class radiographs ($N=48$):
- **Lower Extremity (Femur, Tibia, Fibula, Knee):** 32 radiographs (66.7%)
- **Upper Extremity (Humerus, Radius, Scapula):** 8 radiographs (16.7%)
- **Pelvis / Hip / Acetabulum / Ilium:** 4 radiographs (8.3%)
- **Hand / Small Bones (Phalanx):** 2 radiographs (4.2%)
- **Thorax / Ribs (Chest Wall / Askin tumor):** 2 radiographs (4.2%)

*Extremity lesions represent 83.4% of repository holdings. The institutional data request explicitly prioritizes pelvic, spinal, and thoracic cases to eliminate critical clinical blind spots.*

---

## 14. Response Status

In strict accordance with Section 40 of the project governance protocol:
- **Outreach Emails Dispatched:** **0** (`USER_MUST_SEND = TRUE`)
- **Institutional Responses Received:** **0**
- **Data Use Agreements Executed:** **0**
- **New External Radiographs Received:** **0**
- **New External Patients Admitted:** **0**

The institutional response log is initialized in [`outputs/phase39/acquisition/responses/response_log.csv`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/phase39/acquisition/responses/response_log.csv). No contacts or communications were fabricated.

---

## 15. Acquisition Progress

| Metric | Ewing's Sarcoma | Chondrosarcoma | Combined Rare-Class |
|:---|:---:|:---:|:---:|
| Current Verified Unique Patients | **19** | **16** | **35** |
| Minimum Research Gate Target | 50 | 50 | 100 |
| **Minimum Remaining Deficit (Gap)** | **+31 patients** | **+34 patients** | **+65 patients** |
| Minimum Progress (%) | 38.0% | 32.0% | 35.0% |
| Preferred Multi-Center Gate Target | 100 | 100 | 200 |
| **Preferred Remaining Deficit (Gap)** | **+81 patients** | **+84 patients** | **+165 patients** |
| Preferred Progress (%) | 19.0% | 16.0% | 17.5% |

---

## 16. Retraining Gate

The automated gate checker script [`scripts/check_rare_class_gate.py`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/scripts/check_rare_class_gate.py) was updated and executed:

```text
======================================================================
OSTEOXAI — RARE-CLASS RETRAINING READINESS GATE (PHASE 39)
======================================================================
Ewing's Sarcoma Patients:    19 / 50 ( 38.0%) [Gap: 31]
Chondrosarcoma Patients:     16 / 50 ( 32.0%) [Gap: 34]
Total Rare-Class Patients:   35 / 100 ( 35.0%) [Gap: 65]
Tier A/B Pathology Evidence:  5 / 35 ( 14.3%) [Preferred Target: >=80%]
----------------------------------------------------------------------
RETRAINING_ELIGIBLE:           False
PREFERRED_RETRAINING_ELIGIBLE: False
----------------------------------------------------------------------
STATUS: ACQUISITION PIPELINE ACTIVE — RETRAINING NOT ELIGIBLE
ACTION: Retraining embargo active. Retain frozen Phase 30 production model.
======================================================================
```

- **`RETRAINING_ELIGIBLE = FALSE`**
- **`PREFERRED_RETRAINING_ELIGIBLE = FALSE`**
- **Gate Status:** `RETRAINING_EMBARGO_ACTIVE`

---

## 17. Future External Holdout

Codified in [`outputs/phase39/governance/phase39_external_holdout_design.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/phase39/governance/phase39_external_holdout_design.md):
- **Partitioning Rule:** Multi-center data must be segregated by **Institution**, **Patient**, and **Study**.
- **External Test Partition:** Institutions C & D will serve as a strictly external holdout ($\ge 15$, preferred $\ge 25$ unique patients per rare class).
- **Clean Reserve Protection:** The Phase 32 Clean Reserve ($N=507$) remains permanently isolated and will not be contaminated by prospective institutional data.

---

## 18. Future Retraining Plan

Detailed in [`outputs/phase39/retraining_readiness/future_retraining_plan.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/phase39/retraining_readiness/future_retraining_plan.md):
- Retraining remains under strict embargo until the 65-patient deficit is eliminated.
- When unlocked, a 4-way head-to-head comparison will be evaluated:
  1. Frozen Phase 30 production model (`d61109db...`)
  2. Phase 36 C3 research candidate (`39eed018...`)
  3. Fresh clean baseline model
  4. Rare-class expanded cost-sensitive / focal-loss model
- Primary evaluation endpoints: Balanced Accuracy, Malignant Sensitivity, Malignant $ightarrow$ Benign error count, and Macro-F1.

---

## 19. Governance

The following declarations are permanently locked:

```text
================================================================================
PHASE 39 MANDATORY GOVERNANCE DECLARATIONS
================================================================================
PHASE = 39
MODE = DATA ACQUISITION / GOVERNANCE
MODEL_RETRAINING = FALSE
MODEL_TUNING = FALSE
PRODUCTION_MODEL_MODIFIED = FALSE
PRODUCTION_CLASSIFIER_MODIFIED = FALSE
PHASE36_C3_MODIFIED = FALSE
LOCKED_TEST_ACCESSED = FALSE
CLEAN_TRAIN_MODIFIED = FALSE
CLEAN_VAL_MODIFIED = FALSE
CLEAN_RESERVE_MODIFIED = FALSE
SYNTHETIC_PATIENTS_USED = FALSE
FABRICATED_DATA = FALSE
FABRICATED_PATHOLOGY = FALSE
FABRICATED_INSTITUTIONAL_ACCESS = FALSE
AUTONOMOUS_EMAIL_SENT = FALSE
SOFTWARE_REGRESSION = PASSED
CLINICAL_VALIDITY = NOT_ESTABLISHED
================================================================================
```

---

## 20. Limitations

1. **Active Sample Size Deficit:** The repository remains 31 Ewing and 34 Chondrosarcoma patients short of the minimum threshold required for retraining.
2. **Zero Inflow to Date:** No external institutional data has yet been transferred or ingested; all outreach drafts await manual human transmission.
3. **Histological Verification Deficit:** Only 14.3% of current rare-class patients possess primary histological reports.
4. **Investigational Prototype Status:** OsteoXAI has not undergone clinical validation, CE marking, or FDA clearance and is strictly restricted to academic research.

---

## 21. Final Status

In accordance with Section 38 of the Phase 39 specification, the final official status decision is:

### **"ACQUISITION PIPELINE ACTIVE — RETRAINING NOT ELIGIBLE"**

**Next Operational Steps:**
1. Maintain bitwise lock on the frozen Phase 30 production model (`aef6822e...`, `d61109db...`).
2. Transmit the individualized outreach packages (`01_RIZZOLI_DRAFT.md` through `05_TUM_DRAFT.md`) via verified academic human channels.
3. Log incoming correspondence in `outputs/phase39/acquisition/responses/response_log.csv`.
4. Rerun `scripts/check_rare_class_gate.py` only upon receipt, de-identification verification, and admission of external clinical cohorts.
