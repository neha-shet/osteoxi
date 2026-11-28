# OsteoXAI — Rare-Class Integration & Patient-Level Split Plan

**Document Identifier:** OSTEOXAI-INT-PLAN-001  
**Execution Date:** September 18, 2026  
**Status:** INTEGRATION PLAN COMPLETED (PLANNING ONLY — RETRAINING EMBARGO ACTIVE)  
**Safeguard State:** Production Weights = **FROZEN** | Locked Test Set = **SEALED** | Existing Datasets = **UNTOUCHED**

---

## 1. Executive Overview & Objectives

Following the successful admission review (OSTEOXAI-ADMISSION-REV-001) of the 8 externally acquired, biopsy-confirmed rare-class radiographs (4 Ewing sarcoma, 4 Chondrosarcoma across 6 unique patients), this document establishes the formal integration and patient-level partitioning protocol for the OsteoXAI 5-class system.

### 1.1 Project Taxonomy (Permanently Locked)
The OsteoXAI clinical taxonomy is fixed:
1. **NORMAL**
2. **BENIGN**
3. **OSTEOSARCOMA**
4. **EWING**
5. **CHONDROSARCOMA**

### 1.2 Target Architecture & Explainability
- **Primary Model Architecture:** EfficientNet-B0 (with frozen convolutional backbone during baseline validation).
- **Primary Explainability (XAI):** Grad-CAM++ with High-Resolution Guided Backprop cross-validation.

### 1.3 Governance Directives
- **Zero Training:** No model training or fine-tuning is authorized in this phase.
- **Zero Weight Modification:** Production weights (ackend/weights/bone_tumor_efficientnet.pth, etc.) remain bitwise invariant.
- **Zero Locked Test Alteration:** outputs/splits/test_split_LOCKED.csv is permanently sealed.
- **Zero Direct Merging:** No files are moved or copied into data/train/, data/val/, or data/test/.
- **Dataset Preservation:** The existing 3,758-image dataset remains completely unaltered.

---

## 2. Baseline 5-Class Dataset Audit

A comprehensive forensic audit of the existing dataset partitions (outputs/splits/) and physical image repositories (dataset/) was conducted:

### 2.1 Current Partition Distribution

| Class Name | Locked Class Label | Train (	rain_split.csv) | Validation (al_split.csv) | Test (	est_split_LOCKED.csv) | Total Partitioned | Physical Images in dataset/ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Normal Bone** | NORMAL | 1,499 | 194 | 195 | 1,888 | 1,890* |
| **Benign Bone Lesion** | BENIGN | 1,213 | 152 | 160 | 1,525 | 1,527* |
| **Osteosarcoma** | OSTEOSARCOMA | 231 | 37 | 30 | 298 | 298 |
| **Ewing's Sarcoma** | EWING | 23 | 3 | 3 | 29 | 29 |
| **Chondrosarcoma** | CHONDROSARCOMA | 14 | 2 | 2 | 18 | 18 |
| **TOTAL** | — | **2,980** | **388** | **390** | **3,758** | **3,762** |

*\*Note: 4 images in dataset/ (2 normal, 2 benign) represent historical duplicates purged during Phase 32 deduplication and are excluded from active splits.*

### 2.2 Patient-Level Metadata Audit in Existing Datasets
- **Patient Identifiers in Existing Bulk Data:** **PATIENT-LEVEL GROUPING UNKNOWN**.
- The primary source of the existing 3,758 images (BTXRD and Kaggle derivatives) does not publish patient MRNs, accession numbers, or hospital identifiers.
- While heuristic study/patient clustering was reconstructed in Phase 32/33 (outputs/rare_class_expansion/dedup/patient_groups.csv), absolute clinical patient independence cannot be verified for legacy images.
- **Project Rule:** We explicitly document **\"PATIENT-LEVEL GROUPING UNKNOWN\"** rather than fabricating unverified patient identities.

### 2.3 Existing Representation of Rare Classes
- **Ewing Sarcoma:** Currently represented by 29 legacy images (23 train, 3 val, 3 locked test).
- **Chondrosarcoma:** Currently represented by 18 legacy images (14 train, 2 val, 2 locked test).
- **Clinical Limitation:** The legacy rare-class images suffer from severe class imbalance and lack documented biopsy/immunohistochemical/molecular provenance.

---

## 3. The 8 Admitted Rare-Class Candidates

The 8 candidates verified in data/external/verified_rare_cases/ represent the first fully open-access, biopsy-confirmed, pre-treatment radiographs with documented patient provenance:

| Candidate ID | Patient Group | Subtype | Staging Filename | Dimensions | Biopsy / Molecular Evidence | View / Anatomy |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| CAND_EW_CCBY_001 | PMC13136729-PAT01 | EWING | ewing/EW_PMC13136729_Fig1.jpg | 755 × 1269 | Biopsy; CD99+; *EWSR1* FISH+ | AP; Left 1st metacarpal |
| CAND_EW_CCBY_002 | PMC13381017-PAT01 | EWING | ewing/EW_PMC13381017_Fig1A_Lateral.jpg | 405 × 415 | Open biopsy; CD99+; *EWSR1-FLI1* PCR+ | Lateral; Left calcaneus |
| CAND_EW_CCBY_002 | PMC13381017-PAT01 | EWING | ewing/EW_PMC13381017_Fig1B_AP.jpg | 265 × 415 | Open biopsy; CD99+; *EWSR1-FLI1* PCR+ | AP; Left calcaneus |
| CAND_EW_CCBY_003 | PMC12648448-PAT01 | EWING | ewing/EW_PMC12648448_Fig1.jpg | 750 × 492 | Core needle biopsy; CD99+ | Lateral; Right calcaneus |
| CAND_CS_CCBY_001 | PMC12867468-PAT01 | CHONDROSARCOMA | chondrosarcoma/CS_PMC12867468_Fig1B.jpg | 327 × 488 | En bloc resection; Grade 2 CS | AP; Proximal humerus |
| CAND_CS_CCBY_002 | PMC12996726-PAT01 | CHONDROSARCOMA | chondrosarcoma/CS_PMC12996726_Fig1a.jpg | 373 × 256 | Hemipelvectomy; Grade 2 CS | AP; Left pelvis |
| CAND_CS_CCBY_004 | PMC12508602-PAT01 | CHONDROSARCOMA | chondrosarcoma/CS_PMC12508602_Fig1A.jpg | 375 × 351 | Resection pathology; Grade 2 CS | AP; Left proximal tibia |
| CAND_CS_CCBY_004 | PMC12508602-PAT01 | CHONDROSARCOMA | chondrosarcoma/CS_PMC12508602_Fig2A.jpg | 125 × 309 | Metatarsal excision; Grade 2 CS | AP; Left 1st metatarsal |

---

## 4. Patient-Level Grouping & Atomic Unit Principle

### 4.1 Strict Grouping Rules
In medical imaging, multiple projections (e.g., AP and Lateral) or metachronous lesions from the same patient share identical constitutional genetics, bone density, soft-tissue habitus, and subtle institutional scanner signatures.
- **Rule 1:** patient_group is the **atomic, indivisible unit** of data partitioning.
- **Rule 2:** All radiographs from a single patient must reside in the same partition.
- **Rule 3:** Under no circumstances may orthogonal or metachronous views of the same patient span train, validation, or test sets.

### 4.2 Group Inventory
- **Ewing Sarcoma (3 patients / 4 images):**
  - PMC13136729-PAT01: 1 radiograph
  - PMC13381017-PAT01: 2 radiographs (orthogonal AP + Lateral) — **BOUND TOGETHER**
  - PMC12648448-PAT01: 1 radiograph
- **Chondrosarcoma (3 patients / 4 images):**
  - PMC12867468-PAT01: 1 radiograph
  - PMC12996726-PAT01: 1 radiograph
  - PMC12508602-PAT01: 2 radiographs (tibia AP + foot AP) — **BOUND TOGETHER**

---

## 5. Patient-Level Split Feasibility Analysis

### 5.1 The 3-Way Split Fallacy for Small N
Attempting to create a conventional 3-way train/validation/test split with only 3 patients per class yields:
\text{Split Distribution: } 1 \text{ patient Train} \quad|\quad 1 \text{ patient Val} \quad|\quad 1 \text{ patient Test}

This configuration is statistically indefensible and clinically invalid:
1. **Sample Degeneracy:** A training set containing =1$ patient forces the deep learning model to memorize patient-specific idiosyncrasies (e.g., patient positioning, bone mineralization, specific trabecular architecture) rather than generalizable pathological biomarkers.
2. **Evaluation Instability:** A validation set containing =1$ patient has a binary metric resolution (accuracy is either 0% or 100%). Any single prediction error alters the metric by 100 percentage points.
3. **Locked Test Set Invariance:** The locked test set (	est_split_LOCKED.csv) is permanently sealed and will never be modified. Admitting external cases into the locked test set would destroy longitudinal benchmark reproducibility.

### 5.2 Official Feasibility Determination
**Status:** **INSUFFICIENT_PATIENT_COUNT_FOR_ROBUST_3WAY_SPLIT**

### 5.3 Scientific Recommendation: External Generalization Holdout
Rather than diluting training integrity or manufacturing an unstable 3-way split, the optimal scientific and clinical role for these 8 high-fidelity cases is:
**PROPOSED_EXTERNAL_HOLDOUT**

These cases will serve as an **Independent External Generalization Benchmark** to assess whether an OsteoXAI model trained on institutional/BTXRD cohorts can successfully generalize to unseen external clinical cases from independent medical centers.

---

## 6. 5-Class Label Mapping Specification

The label mapping is permanently fixed to prevent class drift:
- EWING SARCOMA $\rightarrow$ EWING (Class Index 3)
- CHONDROSARCOMA $\rightarrow$ CHONDROSARCOMA (Class Index 4)

Prohibitions:
- Under no circumstances shall Ewing or Chondrosarcoma be collapsed into OSTEOSARCOMA, BENIGN, or NORMAL.
- No auxiliary or sub-classes shall be introduced.
