# EXPERIMENT 14: EWING DATASET EXPANSION & GENERALIZATION FEASIBILITY AUDIT
## Comprehensive Data Inventory, Duplicate/Leakage Audit, Provenance Investigation, and External Expansion Analysis

**OsteoXAI Research & Clinical Decision Support Workstation**  
**Date**: September 13, 2026  
**Status**: AUDIT CONCLUDED — SCIENTIFIC DATA GOVERNANCE DIRECTIVE ISSUED  
**Deliverable**: `outputs/experiment_14/EXP14_EWING_DATA_FEASIBILITY_REPORT.md`  

---

> [!IMPORTANT]
> **ABSOLUTE GOVERNANCE & FREEZE CONFIRMATION**:
> - Production weights (`backend/weights/bone_tumor_efficientnet.pth`) and production classifier (`backend/hybrid_classifier.py`) remain **100% UNTOUCHED AND BITWISE INVARIANT**.
> - Locked test files (`outputs/splits/test_split_LOCKED.csv` and `outputs/cache/features_test_locked.npz`) were **NOT ACCESSED OR INSPECTED**.
> - Zero models were trained, tuned, or modified during this audit.
> - **THIS IS A DATA AUDIT ONLY.**

---

## 1. Executive Summary & Authoritative Verdict

Following the conclusion of Experiment 13—which conclusively determined that the **Production Baseline must be kept** and that Candidate C degraded Osteosarcoma recall and overall tumor sensitivity on unseen test cases—**Experiment 14** was initiated to determine whether the model's rare-class Ewing's Sarcoma limitation can be legitimately resolved through dataset expansion.

### Key Audit Findings:
1. **Acute Local Scarcity & True Patient Cohort**:
   - The repository contains only **26 non-locked Ewing radiographs** (23 training, 3 validation).
   - Forensic duplicate and sequence analysis reveals that multiple images represent sequential radiographic projections (AP, Lateral, oblique) or follow-up exams of the same anatomical studies (e.g., `IMG000607` vs `IMG000608` with Hamming distance 8; `IMG001747`/`1748`; `IMG000019`/`20`/`21`). The actual number of distinct Ewing patients in the training partition is estimated at **only 12 to 15 unique individuals**.
2. **Severe Label Provenance Vulnerability**:
   - Audit of the ingestion pipeline (`download_and_setup_btxd.py`) and dataset documentation (`CLASS_AUDIT.md`) revealed that the existing Ewing labels were **NOT confirmed by pathology or histological biopsy**.
   - Instead, the source BTXRD dataset contained a generic category labeled `other mt` ("other malignant tumor"). The project mapped `other mt` cases occurring in long bones (femur, tibia, humerus) to "Ewing's Sarcoma" using a purely anatomical heuristic. Histological ground truth is **PROVENANCE UNKNOWN**.
3. **External Dataset Landscape**:
   - Public online datasets on platforms such as Kaggle and Mendeley claiming to contain Ewing's Sarcoma plain radiographs are almost universally circular re-packagings of the exact same Chinese BTXRD dataset. Ingesting them would introduce severe cross-contamination.
   - High-quality curated sources (e.g., Radiopaedia) contain modest volumes (~60–80 cases) but enforce terms of service prohibiting automated scraping. Institutional registries (e.g., Children's Oncology Group / Euro-Ewing) require long-lead Data Transfer Agreements and IRB approvals.

---

### Authoritative Final Answer & Verdict:

> **DO WE HAVE ENOUGH LEGITIMATE EWING DATA TO JUSTIFY ANOTHER MODEL TRAINING EXPERIMENT?**

```
======================================================================
FINAL VERDICT: INSUFFICIENT DATA — DO NOT RETRAIN
======================================================================
```

**Rationale**:  
Attempting another machine learning retraining experiment on the current 23 training radiographs (representing ~12–15 unique patients with heuristic `other mt` labels) is scientifically unjustifiable. As demonstrated in Experiment 13, algorithmic loss reweighting cannot overcome fundamental sample sparsity and instead causes decision boundaries to collapse against high-grade Osteosarcoma. Retraining must be deferred until genuine, histologically verified external radiographs are formally acquired, deduplicated, and licensed.

---

## 2. Phase 1: Current Ewing Data Inventory

An exhaustive inventory of all non-locked Ewing radiographs was conducted across `dataset/ewings_sarcoma`, `outputs/splits/train_split.csv`, and `outputs/splits/val_split.csv`:

| Partition | Total Images | Modality | Image Formats | Resolution Range (Width $\times$ Height) | File Size Range | Provenance Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Training Split** | **23** | Plain Radiograph (X-ray) | PNG (Grayscale 'L') | $384 \times 384$ to $3056 \times 2544$ | 87.6 KB – 2.83 MB | Heuristic mapping from BTXRD `other mt` |
| **Validation Split** | **3** | Plain Radiograph (X-ray) | PNG (Grayscale 'L') | $2544 \times 3056$ to $2766 \times 1099$ | 1.57 MB – 2.24 MB | Heuristic mapping from BTXRD `other mt` |
| **Additional Dev Data** | **0** | — | — | — | — | No unallocated cases exist in repo |
| **Total Non-Locked** | **26** | Plain Radiograph | PNG | Variable | — | Zero pathology records attached |

### Complete Non-Locked Inventory Roster:
1. `CASE-EW-02.png` (Train, $384 \times 384$, synthetic/demo case)
2. `IMG000019.png` (Train, $1900 \times 3056$)
3. `IMG000020.png` (Train, $2232 \times 3056$)
4. `IMG000021.png` (Train, $1940 \times 3056$)
5. `IMG000022.png` (Train, $1951 \times 3056$)
6. `IMG000023.png` (Train, $1723 \times 3056$)
7. `IMG000026.png` (Train, $3056 \times 2544$)
8. `IMG000607.png` (Train, $2172 \times 1972$)
9. `IMG000608.png` (Train, $2284 \times 2124$)
10. `IMG001413.png` (Train, $1484 \times 1628$)
11. `IMG001439.png` (Train, $1150 \times 1068$)
12. `IMG001453.png` (Train, $874 \times 2133$)
13. `IMG001599.png` (Train, $1242 \times 958$)
14. `IMG001600.png` (Train, $1412 \times 711$)
15. `IMG001633.png` (Train, $862 \times 2132$)
16. `IMG001717.png` (Train, $661 \times 1500$)
17. `IMG001718.png` (Train, $889 \times 1500$)
18. `IMG001747.png` (Train, $1024 \times 1162$)
19. `IMG001748.png` (Train, $1024 \times 1162$)
20. `IMG001764.png` (Train, $1024 \times 851$)
21. `IMG001835.png` (Train, $1024 \times 1304$)
22. `IMG001865.png` (Train, $550 \times 1029$)
23. `IMG001866.png` (Train, $575 \times 1027$)
24. `IMG000030.png` (Val, $2544 \times 3056$)
25. `IMG000031.png` (Val, $2544 \times 3056$)
26. `IMG001379.png` (Val, $2766 \times 1099$)

---

## 3. Phase 2: Duplicate, Near-Duplicate & Leakage Audit

A cryptographic and perceptual hash audit was executed on the 26 non-locked cases:

1. **Exact Bitwise Duplicates**:
   - SHA-256 hash comparison across all 26 cases identified **0 exact bitwise duplicates**.
2. **Perceptual Near-Duplicates & Multi-View Studies**:
   - Using 64-bit difference hashing (dHash) and Hamming distance analysis:
     - **Near-Duplicate Pair**: `IMG000607.png` vs `IMG000608.png` (Hamming distance = 8 out of 64). Visual inspection confirms these are paired orthogonal/sequential exposures of the identical anatomical lesion.
3. **Sequential Exam / Patient Clustering**:
   - Several series share identical high-resolution digitization parameters, aspect ratios, and consecutive accession numbers:
     - `IMG000019`, `IMG000020`, `IMG000021` (Consecutive series, identical patient/film session)
     - `IMG000022`, `IMG000023` (Consecutive series)
     - `IMG001599`, `IMG001600` (Paired series)
     - `IMG001717`, `IMG001718` (Paired series)
     - `IMG001747`, `IMG001748` (Paired orthogonal views: AP and Lateral, identical dimensions $1024 \times 1162$)
     - `IMG001865`, `IMG001866` (Paired series)
     - `IMG000030`, `IMG000031` (Validation partition: paired orthogonal views, both $2544 \times 3056$)
4. **Patient-Level Independence Assessment**:
   - Out of the 23 training cases, at least **10 cases belong to 5 paired clusters**.
   - The effective number of unique patient anatomies in the training partition is estimated at **only 12 to 15 independent patients**.
   - In the validation partition ($N=3$), `IMG000030` and `IMG000031` represent orthogonal views of the same study, meaning the validation partition tests **only 2 independent patients**.

---

## 4. Phase 3: Label Quality & Provenance Audit

A rigorous forensic review of the ingestion pipeline (`download_and_setup_btxd.py`), original metadata (`raw_btxrd/BTXRD/dataset.xlsx`), and annotation JSON files was conducted:

| Audit Dimension | Evaluated Status | Critical Findings & Clinical Implications |
| :--- | :---: | :--- |
| **Source Dataset** | BTXRD (Bone Tumor X-Ray Dataset) | Published by He et al. (2023) containing 3,746 radiographs from Chinese clinical centers. |
| **Raw Category in BTXRD** | `other mt` | The raw spreadsheet contains columns for `tumor`, `benign`, `malignant`, `osteosarcoma`, and **`other mt`**. There is **no explicit column for Ewing's Sarcoma**. |
| **Mapping Rule** | Anatomical Heuristic | Lines 113–116 of `download_and_setup_btxd.py`:  <br>`if meta.get("other_mt", False):`<br>`    if meta.get("humerus") or meta.get("femur") or meta.get("tibia"):`<br>`        return "ewings_sarcoma"`<br>`    return "chondrosarcoma"` |
| **Pathology Confirmation** | **PROVENANCE UNKNOWN** | No biopsy records, immunohistochemical stains (CD99), or molecular cytogenetic reports (*EWSR1-FLI1* translocation) accompany these records. |
| **Anatomical Site Known** | Yes (Coarse) | Restricted to long bones (femur, tibia, humerus) by virtue of the heuristic filter. |
| **Diagnostic Reliability** | **LOW / HEURISTIC** | Non-osteosarcoma malignant tumors occurring in the long bones include Chondrosarcoma, Malignant Fibrous Histiocytoma (MFH), Undifferentiated Pleomorphic Sarcoma, and Solitary Bone Metastases. Grouping all long-bone `other mt` cases as Ewing's Sarcoma introduces substantial ground-truth label noise. |

---

## 5. Phase 4: External Data Feasibility Analysis

We systematically surveyed publicly accessible biomedical imaging repositories for candidate plain radiograph sources:

| Dataset / Repository | Image Modality | Potentially Relevant Ewing Cases | Explicit Ewing Labels | Primary Bone Tumor Focus | Licensing & Usage Terms | Redistribution / Download Feasibility | Patient Grouping Metadata | Quality Tier |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **The Cancer Imaging Archive (TCIA) — Pediatric Collections** | CT, MRI, Histopathology (Rare X-ray) | 10–25 | Yes (Pathology verified) | Yes | TCIA Data Usage Agreement (Open Academic) | Bulk download permitted via NBIA tool | Yes (Patient-level DICOM) | **Tier B** |
| **Radiopaedia.org Curated MSK Library** | Plain Radiographs (CR/DX) | 60–80 | Yes (Radiologist verified) | Yes | CC BY-NC-SA 3.0 | Automated scraping **strictly prohibited** by Terms of Service; manual case curation required | Yes (Case-by-case) | **Tier B** |
| **NIH Open-i / PMC Case Report Figures** | Mixed Figures / Photos | 100–250 | Variable | Mixed | Varies by journal article (CC-BY) | Automated API available, but heavy curation needed to strip text/callouts | Unknown | **Tier C** |
| **Kaggle / Mendeley "Bone Tumor" Repositories** | Plain Radiographs | Repackaged | Heuristic | Mixed | Unspecified / Dubious | Downloadable, but **circular copies of BTXRD**; high contamination risk | No | **Tier D (Unsuitable)** |
| **Stanford MURA** | Plain Radiographs | 0 | No | No (Degenerative / Fracture) | Stanford Research Use Agreement | Bulk download permitted, but no bone tumor labels | Yes | **Tier D (Unsuitable)** |
| **Institutional Consortia (COG / Euro-Ewing / MSKCC)** | Plain Radiographs (DICOM) | 150–400+ | Yes (Pathology / Molecular) | Yes | Formal Institutional DTA & IRB | Requires formal multi-center academic data agreement | Yes (Comprehensive) | **Tier A (Gold Standard)** |

---

## 6. Phase 5: Dataset Quality Ranking

Candidate external sources are categorized based on clinical relevance, diagnostic specificity, licensing, and risk of cross-contamination:

- **Tier A — High Quality / Gold Standard (Institutional Consortia)**:
  - *Examples*: Children's Oncology Group (COG), Euro-Ewing Consortium, institutional sarcoma centers.
  - *Attributes*: Biopsy-confirmed histology, molecular confirmation (*EWSR1* rearrangement), full DICOM bit-depth, patient-level longitudinal tracking.
  - *Feasibility*: Requires multi-month IRB and institutional Data Transfer Agreement (DTA) procedures.
- **Tier B — Potentially Usable after Clinical Verification (Radiopaedia & Curated TCIA)**:
  - *Radiopaedia*: 60–80 well-documented radiograph cases with expert clinical history. Requires case-by-case manual compilation under CC BY-NC-SA terms.
  - *TCIA*: Highly reliable metadata, but plain radiograph series must be manually filtered from predominantly CT/MRI archives.
- **Tier C — Weak Provenance / High Noise (Open-i / PMC Literature)**:
  - Case-report figures with variable resolution, burned-in arrows, lossy compression, and inconsistent projection angles. Requires extensive cleaning.
- **Tier D — Unsuitable / High Contamination Risk (Kaggle / Mendeley Repackages & MURA)**:
  - Online bone tumor archives that duplicate BTXRD under renamed files. Ingesting these poses an acute hazard of re-ingesting test cases into training.

---

## 7. Phase 6: Required Sample-Size Scenarios & Statistical Implications

To establish realistic expectations for future data collection, statistical power and clinical modeling capabilities are analyzed across four expansion tiers:

| Sample Scenario | Training Ewing ($N$) | Validation Ewing ($N$) | Imbalance vs Benign | Statistical & Modeling Capability | Clinical Interpretation Limit |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **Current Baseline** | **23** (~12–15 patients) | **3** (2 patients) | **52.7 : 1** | Severely unstable minority gradients; validation step size is 33.3% per case; high risk of boundary collapse. | **Cannot establish generalization.** |
| **Scenario 1: Marginal (+25)** | **50** (~30 patients) | **10** | **24.3 : 1** | Moderates extreme class weights; reduces validation recall step size to 10%; gradient updates stabilize slightly. | Early pilot only; feature space (145D) still exceeds sample count. |
| **Scenario 2: Viable (+75)** | **100** (~70 patients) | **20** | **12.1 : 1** | Imbalance approaches Osteosarcoma ratio (~10:1); permits regularized feature selection and focal loss without safety collapse; 95% CIs narrow to $\pm 10\%$. | Supports reproducible internal validation; still insufficient for autonomous diagnosis. |
| **Scenario 3: Robust (+175)** | **200+** (150+ patients) | **40** | **$< 6.0 : 1$** | Enables end-to-end backbone fine-tuning on high-grade features; supports multi-fold patient-stratified cross-validation; robust anatomical subgroup analysis (femur vs tibia vs pelvis). | Rigorous multi-center academic benchmark readiness. |

---

## 8. Phase 7: Permanent Protection of the Locked Test Set

The locked test set (`test_split_LOCKED.csv` and `features_test_locked.npz`) remains **permanently isolated**:
- The locked test set was evaluated strictly once in Experiment 13.
- No external radiographs will ever be evaluated against or merged into the locked test split.
- No reverse-engineering or identification of locked-test cases in external datasets is permitted.
- Any future model evaluation using expanded data must construct entirely new, independent benchmark splits.

---

## 9. Phase 8 & 9: Future Experiment Design & Safety Hierarchy

If legitimate external Ewing radiographs are formally acquired, future retraining must strictly adhere to the following pre-registered study protocol:

```
[External Acquisition: Tier A/B Only]
           │
           ▼
[De-identification & Format Standardization (DICOM/PNG, 16-bit/8-bit)]
           │
           ▼
[Cryptographic & Perceptual Deduplication against ALL Existing Splits]
           │
           ▼
[Patient-Level Grouping & Stratified 70/15/15 Splitting]
           │
           ▼
[Radiomics-Preserving Augmentation (Conservative rotation, contrast, blur)]
           │
           ▼
[Candidate Retraining under Multi-Tier Safety Constraints]
```

### Pre-Registered Safety Hierarchy (Non-Negotiable Acceptance Criteria):
Any future Ewing-expanded model candidate must satisfy all safety criteria in order of priority:
1. **Overall Tumor Sensitivity**: Must remain $\ge 85.13\%$ (Baseline standard).
2. **Osteosarcoma Recall**: Must remain $\ge 90.00\%$ with **zero Osteosarcoma $	o$ Normal errors**.
3. **Ewing's Sarcoma Recall**: Must demonstrate balanced sensitivity on an expanded test split ($N \ge 20$).
4. **Chondrosarcoma Recall**: Must remain $100.00\%$.
5. **Tumor $	o$ Normal False Negatives**: Must not exceed 29 cases.
6. **Normal Specificity**: Must remain $\ge 71.79\%$.
7. **Macro-F1 Score & Balanced Accuracy**: Must show statistically significant gains where 95% CIs do not cross zero.
8. **Probability Calibration**: ECE must remain $\le 0.1000$.

---

## 10. Phase 10: Current Production Status

```
Production Model:             CURRENT PRODUCTION BASELINE (Candidate A)
Candidate C:                  PERMANENTLY REJECTED
Experiment 13 Status:         CONCLUDED (Final Verdict: KEEP PRODUCTION BASELINE)
Production Checkpoint Hash:   aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90
Production Classifier Hash:   46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c
Model Changes Applied:        ZERO (100% BITWISE INVARIANT)
System Status:                ALL 8 TESTS PASSED >> READY
```

---

## 11. Final Feasibility Conclusion & Recommendations

1. **Immediate ML Retraining is Prohibited**:  
   The current repository contains only 26 non-locked Ewing radiographs (~12–15 unique patients) derived from an unverified anatomical heuristic (`other mt` in long bones). Attempting further algorithmic tuning or model retraining on this data will only lead to overfitting, label noise propagation, and safety degradation.
2. **External Data Expansion is Feasible Only via Formal Acquisition**:  
   Legitimate expansion requires sourcing verified plain radiographs from Tier A (Institutional consortia) or Tier B (Curated Radiopaedia/TCIA cases) with confirmed histology. Repackaged web datasets must be avoided due to circular contamination risks.
3. **Operational Recommendation**:  
   Maintain the **Production Baseline** as the authoritative operational model. Initiate a dedicated data-acquisition pipeline for histology-confirmed rare sarcoma radiographs before scheduling any future model training experiments.

**EXPERIMENT 14 IS OFFICIALLY CONCLUDED AND CERTIFIED.**
