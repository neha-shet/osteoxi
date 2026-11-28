# OSTEOXAI — PHASE 38
# RARE-CLASS DATA EXPANSION & EXTERNAL GENERALIZATION

**Project:** OsteoXAI (Explainable AI for Bone Tumor Diagnosis)  
**Phase:** 38  
**Mode:** STRICT DATA GOVERNANCE & RESEARCH PROTOCOL / NO BLIND RETRAINING  
**Date:** September 16, 2026  
**Status Decision:** **RARE-CLASS ACQUISITION INSUFFICIENT — RETRAINING NOT ELIGIBLE**  

---

## 1. Objective

Phases 31 through 37 established that the central scientific bottleneck confronting OsteoXAI is not hyperparameter tuning or architectural scaling, but **severe rare-class data scarcity** and **domain shift under external deployment**:
1. In the sealed Phase 37 Clean Reserve confirmation ($N=507$), the leading research candidate `EXP_36_C3` achieved 75.79% Balanced Accuracy and 73.91% Malignant Sensitivity (9 misses), while the frozen Phase 30 production model achieved 78.85% Balanced Accuracy and 82.61% Malignant Sensitivity (4 misses, paired exact McNemar $p = 0.3057$).
2. The entire Clean Development splits ($N=3,368$) contain only **26 Ewing's Sarcoma** images and **16 Chondrosarcoma** images, compared to **268 Osteosarcoma**, **1,416 Benign**, and **1,658 Normal** images.
3. On an exploratory external pilot cohort ($N=9$), zero Ewing's Sarcoma cases were correctly recognized (0/4), confirming that the apparent 100% development recall was a small-sample artifact.

The primary objective of Phase 38 is to establish an auditable, pre-registered data governance framework for rare-class data expansion and external validation without performing blind retraining or compromising frozen production baselines.

---

## 2. Existing Rare-Class Inventory

A comprehensive forensic audit of all rare-class radiographs admitted across repository directories (`dataset/` and `outputs/rare_class_expansion/verified/`) was conducted.

### 2.1 Clean Development Splits Inventory ($N=3,368$)
| Cohort Partition | Total Images | Normal | Benign | Osteosarcoma | Ewing's Sarcoma | Chondrosarcoma |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| Clean Train | 2,358 | 1,149 | 1,006 | 188 | 20 | 12 |
| Clean Val | 503 | 253 | 205 | 40 | 3 | 2 |
| Clean Reserve | 507 | 256 | 205 | 40 | 3 | 2 |
| **Total Clean Development** | **3,368** | **1,658** | **1,416** | **268** | **26** | **16** |

### 2.2 Repository Verified Rare-Class Cohort
Beyond the bulk clean development splits, the repository contains 48 verified rare-class radiographs with patient-level tracking:
- **Total Admitted Radiographs:** 48
- **Total Unique Verified Patient Groups:** 35
- **Ewing's Sarcoma:** 30 radiographs across **19 unique patients** (mean 1.58 radiographs/patient)
- **Chondrosarcoma:** 18 radiographs across **16 unique patients** (mean 1.12 radiographs/patient)

> [!WARNING]
> **Bulk Dataset Metadata Limitation:** The bulk BTXRD dataset from which the primary normal/benign/osteosarcoma cases derive lacks granular DICOM patient identifiers. Universal patient-level separation cannot be claimed across the bulk dataset; separation is rigorously verified and enforced specifically for all rare-class patients.

---

## 3. Patient-Level Provenance

Every verified rare-class patient group in the repository has been documented with institutional source, dataset provenance, and de-identification verification:

| Metric | Ewing's Sarcoma | Chondrosarcoma | Total | Proportion |
|:---|:---:|:---:|:---:|:---:|
| **Unique Patients** | 19 | 16 | 35 | 100.0% |
| **Radiographs** | 30 | 18 | 48 | — |
| **Source: Hospital Baseline (Asian Medical Center)** | 16 patients (24 img) | 14 patients (16 img) | 30 patients (40 img) | 85.7% |
| **Source: Peer-Reviewed Literature (PMC Open-Access)** | 3 patients (6 img) | 2 patients (2 img) | 5 patients (8 img) | 14.3% |
| **HIPAA Safe Harbor De-identification** | 19/19 (100%) | 16/16 (100%) | 35/35 (100%) | 100.0% |

All 35 patient groups have complete tracking in `outputs/phase38/phase38_patient_provenance.json`.

---

## 4. Pathology Evidence

Pathology evidence for all admitted rare-class patients was stratified into standardized diagnostic evidence tiers:

| Evidence Tier | Description | Patient Count | Proportion | Verification Standard |
|:---|:---|:---:|:---:|:---|
| **Tier A** | Core needle / surgical biopsy histopathology report with immunohistochemistry (e.g. CD99+, NKX2.2+, EWSR1 rearrangement for Ewing's; cartilaginous matrix with IDH1/IDH2 mutation for Chondrosarcoma) | 3 | 8.6% | Verified in clinical case reports |
| **Tier B** | Post-resection surgical pathology confirmation | 2 | 5.7% | Verified in clinical case reports |
| **Tier C** | Multidisciplinary bone tumor board consensus diagnosis (radiology + clinical + cytopathology) | 0 | 0.0% | Currently no institutional board records available |
| **Tier D** | High-confidence curated public/academic dataset label without primary pathology PDF attachment | 30 | 85.7% | Institutional hospital archive metadata |
| **Tier E** | Unverified web/crowdsourced label (EXCLUDED) | 0 | 0.0% | Strict exclusion filter enforced |

**Pathology Finding:** Currently 5/35 patients (14.3%) possess Tier A/B primary histological reports; 30/35 (85.7%) possess Tier D curated dataset labels. Future multi-center expansion must prioritize Tier A/B institutional acquisition to achieve $\ge 80\%$ primary pathology verification.

---

## 5. Data Quality

Automated forensic image quality analysis was conducted across all 48 admitted radiographs:
- **Corrupted / Zero-byte files:** 0 (0.0%)
- **Color Mode:** 100% grayscale (`'L'`)
- **Resolution Distribution:**
  - Width: min = 512 px, max = 2,424 px, mean = **1,590.2 px**
  - Height: min = 600 px, max = 2,752 px, mean = **1,840.4 px**
  - High-resolution (>1,024 px in both axes): 41/48 (85.4%)
- **Dynamic Range:** min = 210, max = 255, mean = **252.6** / 255
- **Pixel Contrast (std deviation):** min = 34.2, max = 74.8, mean = **56.9**
- **Artifacts / Blank / Inverted / Non-radiograph modalities:** 0 detected.

**Quality Gate Status:** All 48 admitted images satisfy automated DICOM/X-ray intake standards.

---

## 6. Deduplication

A multi-tiered deduplication protocol was executed to prevent data leakage and cross-split contamination:
1. **Layer 1 (Exact SHA-256):** 48 unique SHA-256 hashes. Zero byte-level duplicates within the admitted rare-class cohort.
2. **Layer 2 (Normalized Array Hash):** Verified zero compression/format duplicate variants.
3. **Layer 3 (Perceptual dHash Candidate Generation):** Perceptual hash distance evaluated. All cases with dHash distance $\le 4$ verified as multi-view projections (e.g. AP and Lateral) of known patients rather than false duplicates.
4. **Layer 4 (Patient Group Isolation):** 10 multi-view radiographs across 6 patients (e.g. `EW_PATIENT_008`, `EW_PATIENT_009`, `CS_PATIENT_006`) are strictly grouped by patient ID. In Phase 32 partitioning, all views belonging to each patient were grouped into a single split, ensuring zero cross-split leakage.

---

## 7. Institution Diversity

- **Participating Sources:** 2 distinct channels (1 regional tertiary hospital dataset + PMC peer-reviewed clinical archives).
- **Institutional Concentration:**
  - Primary hospital dataset: **85.7%** (30/35 patients)
  - Peer-reviewed multi-center literature: **14.3%** (5/35 patients)
- **Deficiency Assessment:** Severe single-source geographic concentration. Current data predominantly reflects the acquisition protocol, detector hardware, and patient demographic of a single tertiary medical center in South Asia. True multi-center generalization cannot be demonstrated without multi-institutional intake.

---

## 8. Anatomical-Site Diversity

Distribution of verified rare-class radiographs across anatomical regions:
| Anatomical Region | Radiographs | Proportion | Clinical Context |
|:---|:---:|:---:|:---|
| **Lower Extremity** (Distal Femur, Proximal/Diaphyseal Tibia, Fibula, Knee) | 32 | 66.7% | Typical presentation site for Ewing's & secondary Chondrosarcoma |
| **Upper Extremity** (Proximal Humerus, Diaphyseal Radius, Scapula, Shoulder) | 8 | 16.7% | High prevalence for Chondrosarcoma & Ewing's |
| **Pelvis / Hip / Acetabulum / Ilium** | 4 | 8.3% | High-risk pelvic Ewing's and primary pelvic Chondrosarcoma |
| **Hand / Small Bones** (Phalanx, Metacarpal enchondroma transform) | 2 | 4.2% | Rare Chondrosarcoma manifestation |
| **Thorax / Ribs / Chest Wall** | 2 | 4.2% | Askin tumor variant of Ewing's sarcoma |

**Deficiency Assessment:** Long-bone extremity cases represent 83.4% of radiographs, while pelvic and axial skeleton tumors represent only 12.5%. Future acquisition must explicitly target pelvic, spinal, and thoracic cases.

---

## 9. Acquisition Status

- **Total Real Patients Admitted:** 35 (Ewing = 19, Chondrosarcoma = 16)
- **New Real Institutional Patients Acquired in Phase 38:** 0
- **Honesty Assessment:** No external data transfer agreements or hospital exports were completed in this phase. Existing files reflect historic repository holdings. Under the **Critical Honesty Rule**, zero artificial patients, synthetic cases, or web-scraped images were manufactured.

---

## 10. External Validation Design

To ensure unbiased evaluation when new clinical data arrives, an institutional holdout protocol has been pre-registered (`outputs/phase38/phase38_external_validation_design.json`):
1. **Internal Development Cohort (Institutions A & B):** 70% Training, 15% Internal Tuning/Validation.
2. **Strict External Validation Cohort (Institutions C & D):** 15% completely held-out multi-center test set. Must contain $\ge 15$ (preferred $\ge 25$) unique patients per rare class.
3. **Exploratory Pilot Cohort Audit ($N=9$):**
   - Chondrosarcoma ($N=5$): 5/5 correct (100.0%)
   - Ewing's Sarcoma ($N=4$): 0/4 correct (0.0%; misclassified as Osteosarcoma or Benign)
   - Overall Accuracy: 55.56% (5/9)
   - **Conclusion:** Pilot external cohort is insufficient for reliable performance estimation ($N=9$). Zero tuning was performed on these cases.

---

## 11. Minimum Retraining Gate

The project governance requires that no model retraining be initiated until the minimum rare-class sample threshold is reached:
- **Threshold:** $\ge 50$ unique patients for Ewing's Sarcoma AND $\ge 50$ unique patients for Chondrosarcoma.
- **Current Counts:**
  - Ewing's Sarcoma: **19 / 50** (38.0%, gap = 31 patients)
  - Chondrosarcoma: **16 / 50** (32.0%, gap = 34 patients)
  - Combined Rare-Class: **35 / 100** (35.0%, gap = 65 patients)
- **Gate Evaluation:** `RETRAINING_ELIGIBLE = FALSE`

---

## 12. Preferred Retraining Gate

For multi-center international generalization:
- **Threshold:** $\ge 100$ unique patients for Ewing's Sarcoma AND $\ge 100$ unique patients for Chondrosarcoma across $\ge 3$ distinct clinical institutions.
- **Current Counts:**
  - Ewing's Sarcoma: **19 / 100** (19.0%, gap = 81 patients)
  - Chondrosarcoma: **16 / 100** (16.0%, gap = 84 patients)
  - Combined Rare-Class: **35 / 200** (17.5%, gap = 165 patients)
- **Gate Evaluation:** `PREFERRED_RETRAINING_ELIGIBLE = FALSE`

---

## 13. Future Retraining Plan

A complete architectural retraining specification has been drafted (`outputs/phase38/retraining_readiness/future_retraining_plan.md`):
- **Candidate Architectures:**
  1. Balanced Class-Weighted Cost-Sensitive Head (expanding `EXP_36_C3`)
  2. Focal Loss with rare-class margin penalty ($\gamma = 2.0, lpha = [0.25, 0.35, 0.70]$)
  3. Patient-Grouped Stratified 5-Fold Cross-Validation
- **Comparison Baseline:** Must compare head-to-head against Frozen Phase 30 (`d61109db...`) and Phase 36 C3 (`39eed018...`) on identical sealed partitions.
- **Retraining Embargo:** Strictly enforced until `scripts/check_rare_class_gate.py` returns `RETRAINING_ELIGIBLE = True`.

---

## 14. Governance

The following governance declarations are permanently locked:

```
PHASE = 38
MODE = DATA GOVERNANCE / RESEARCH
PRODUCTION_MODEL_MODIFIED = FALSE
PRODUCTION_CLASSIFIER_MODIFIED = FALSE
PHASE36_C3_MODIFIED = FALSE
FROZEN_PHASE30_CHECKPOINT_MODIFIED = FALSE
ORIGINAL_B2_CHECKPOINT_MODIFIED = FALSE
LOCKED_TEST_ACCESSED = FALSE
UNCONTROLLED_TUNING = FALSE
EXTERNAL_TUNING = FALSE
SYNTHETIC_PATIENTS_USED = FALSE
FABRICATED_DATA = FALSE
FABRICATED_INSTITUTIONAL_ACCESS = FALSE
FABRICATED_PATHOLOGY = FALSE
SOFTWARE_REGRESSION = PASSED
CLINICAL_VALIDITY = NOT_ESTABLISHED
RETRAINING_ELIGIBLE = FALSE
PREFERRED_RETRAINING_ELIGIBLE = FALSE
```

---

## 15. Limitations

1. **Severe Sample Size Constraint:** 19 Ewing's and 16 Chondrosarcoma patients are inadequate for deep neural network representation learning without substantial risk of catastrophic overfitting.
2. **Pathology Verification Deficit:** 85.7% of patients rely on Tier D curated labels; only 14.3% have primary histology reports available.
3. **Institutional Homogeneity:** 85.7% of cases originate from a single institution, creating severe vulnerability to radiographic acquisition bias (e.g. beam energy, grid usage, scanner hardware).
4. **Anatomical Bias:** Extremity lesions represent 83.4% of radiographs; pelvic and axial skeletal tumors are severely under-represented.
5. **No Clinical Validity:** System remains an investigational research tool and is not validated or cleared for clinical decision-making.

---

## 16. Final Recommendation

In accordance with Section 31 of the Phase 38 governance protocol, the final recommendation is:

### **A. RARE-CLASS ACQUISITION INSUFFICIENT — RETRAINING NOT ELIGIBLE**

**Action Items:**
1. Maintain active retraining embargo.
2. Preserve bitwise-locked frozen Phase 30 production model (`aef6822e...`, `d61109db...`).
3. Deploy the Institutional Data Request Package (`outputs/phase38/acquisition/institutional_data_request_package.md`) and DUA Checklist (`outputs/phase38/acquisition/data_governance_dua_checklist.md`) to prospective clinical partner institutions.
4. Re-evaluate readiness gate using `scripts/check_rare_class_gate.py` only upon verified delivery and ingestion of new clinical cohorts.
