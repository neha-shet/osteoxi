# OsteoXAI — Rare-Class Integration Decision Report

**Document Identifier:** `OSTEOXAI-INT-DECISION-001`  
**Execution Date:** September 18, 2026  
**Status:** FORMAL INTEGRATION DECISION RECORDED  
**Final Governance Outcome:** **ADMISSION VERIFIED — SPLIT PLANNING COMPLETE (RETRAINING EMBARGO MAINTAINED)**

---

## Executive Summary & Core Scientific Distinction

This document formalizes the integration decision for the 8 externally acquired rare-class radiographs (4 Ewing sarcoma, 4 Chondrosarcoma across 6 unique patients) currently held in staging under `data/external/verified_rare_cases/`.

> [!IMPORTANT]
> ### The Critical Distinction: "ADMISSION VERIFIED" vs. "SUFFICIENT DATA FOR TRAINING"
> - **ADMISSION VERIFIED:** Every one of the 8 candidates has passed rigorous forensic, clinical, anatomical, and licensing admission audits. Each image is a biopsy-confirmed, pre-treatment, hardware-free plain radiograph with verified open-access CC BY 4.0 provenance.
> - **SUFFICIENT DATA FOR TRAINING:** A cohort of only 3 independent patients for Ewing sarcoma and 3 independent patients for Chondrosarcoma is **COMPLETELY INSUFFICIENT** to train or fine-tune a deep neural network (EfficientNet-B0) via standard supervised learning. Doing so would produce catastrophic overfitting to patient-specific anatomical idiosyncrasies and yield clinically misleading evaluation metrics.

---

## Answers to Mandatory Integration Review Questions

### 1. Were all 8 candidates successfully verified?
**YES.** All 8 physical image files exist in `data/external/verified_rare_cases/`, are fully readable, match their published journal figures, possess bitwise invariant SHA-256 signatures matching the manifest, have confirmed CC BY 4.0 licenses, represent 100% pre-treatment diagnostic baselines, have 0% surgical hardware, and have definitive histopathological/immunohistochemical/molecular confirmation (*EWSR1* FISH/RT-PCR for Ewing; resection pathology for Chondrosarcoma).

### 2. Are there any exact duplicates?
**NO.** Exact SHA-256 hashing across all 3,762 physical files in `dataset/`, all external datasets, and all partition files revealed **0 cryptographic collisions**.

### 3. Are there any near duplicates?
**NO.** Multi-tier perceptual hashing (8×8, 16×16, 32×32 dHash) and normalized cross-correlation confirmed **0 true near-duplicates**. An 8×8 coarse hash collision on bilateral knee candidate `CAND_CS_CCBY_004` (Pres 1) was investigated forensically and proven to be a false-positive projection artifact (bilateral knee symmetry across distinct patients and decades, diverging by 33.7% at 32×32 resolution).

### 4. Is there any train/val/test overlap?
**NO.** Active split overlap is **0.00%**. None of the 8 candidates exist in `outputs/splits/train_split.csv` (2,980 images), `outputs/splits/val_split.csv` (388 images), or `dataset/`. All 8 images remain strictly isolated in staging.

### 5. Is there any locked-test overlap?
**NO.** Collision count with `outputs/splits/test_split_LOCKED.csv` (390 images) is **0 (0.00%)**. The locked test set remains 100% sealed, untouched, and bitwise invariant.

### 6. How many independent patients exist per rare class?
- **Ewing Sarcoma:** **3 independent patients** (`PMC13136729-PAT01`, `PMC13381017-PAT01`, `PMC12648448-PAT01`) providing 4 radiographs.
- **Chondrosarcoma:** **3 independent patients** (`PMC12867468-PAT01`, `PMC12996726-PAT01`, `PMC12508602-PAT01`) providing 4 radiographs.
- **Total:** **6 independent patients** providing 8 radiographs.

### 7. Can Ewing support a statistically defensible train/val/test split?
**NO.** With only 3 unique patients, a 3-way split would assign $N=1$ patient to training, $N=1$ patient to validation, and $N=1$ patient to testing. This is mathematically and clinically degenerate:
- Training on $N=1$ patient teaches the model individual patient anatomy rather than tumor morphology.
- Validating on $N=1$ patient produces binary metric volatility (accuracy is either 0% or 100%).
- Testing on $N=1$ violates the permanent lock on `test_split_LOCKED.csv`.
- **Designation:** **`INSUFFICIENT_PATIENT_COUNT_FOR_ROBUST_3WAY_SPLIT`**.

### 8. Can Chondrosarcoma support a statistically defensible train/val/test split?
**NO.** Like Ewing sarcoma, 3 unique patients cannot support an independent 3-way partition without severe overfitting and metric instability.
- **Designation:** **`INSUFFICIENT_PATIENT_COUNT_FOR_ROBUST_3WAY_SPLIT`**.

### 9. Which candidates should remain external holdout if necessary?
**ALL 8 CANDIDATES (100%)** should remain designated as **`PROPOSED_EXTERNAL_HOLDOUT`**.
- Reserving all 6 patient groups as an independent external holdout benchmark prevents contamination of the training data while providing an unbiased, out-of-distribution evaluation set to benchmark the system's zero-shot or few-shot diagnostic generalization.

### 10. What is the safest next step before retraining?
The safest next step is to **MAINTAIN THE RETRAINING EMBARGO** and avoid retraining or fine-tuning until:
1. The integration plan and holdout designations are reviewed and approved by the project lead.
2. If rare-class model training is pursued, larger cohorts (minimum 20–30 independent patients per class) are acquired via institutional data transfer or formal BTXRD rare-class unpooling.
3. If an immediate 5-class evaluation is desired, evaluate the frozen baseline model in inference-only mode against this 8-image external holdout without updating model weights or modifying existing partitions.

---

## Summary Governance Table

| Patient Group | Subtype | Images | Clinical Presentation | Atomic Unit Rule | Proposed Split | Governance Status |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| `PMC13136729-PAT01` | EWING | 1 | 1st metacarpal AP | Indivisible patient | `PROPOSED_EXTERNAL_HOLDOUT` | ADMITTED_STAGING |
| `PMC13381017-PAT01` | EWING | 2 | Calcaneus Lateral + AP | Multi-view bound | `PROPOSED_EXTERNAL_HOLDOUT` | ADMITTED_STAGING |
| `PMC12648448-PAT01` | EWING | 1 | Calcaneus Lateral | Indivisible patient | `PROPOSED_EXTERNAL_HOLDOUT` | ADMITTED_STAGING |
| `PMC12867468-PAT01` | CHONDROSARCOMA | 1 | Proximal humerus AP | Indivisible patient | `PROPOSED_EXTERNAL_HOLDOUT` | ADMITTED_STAGING |
| `PMC12996726-PAT01` | CHONDROSARCOMA | 1 | Pelvis AP | Indivisible patient | `PROPOSED_EXTERNAL_HOLDOUT` | ADMITTED_STAGING |
| `PMC12508602-PAT01` | CHONDROSARCOMA | 2 | Proximal tibia + Metatarsal AP | Multicentric bound | `PROPOSED_EXTERNAL_HOLDOUT` | ADMITTED_STAGING |
