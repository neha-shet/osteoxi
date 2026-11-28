# RARE-CLASS PATIENT-LEVEL SPLIT PROTOCOL
## Partitioning Methodology for Future Dataset Releases
**Project:** OsteoXAI Diagnostic Decision-Support System  
**Academic Context:** College Capstone / Academic Research Project  
**Status:** Governance Specification — Authoritative Split Architecture

---

## 1. Core Principles & Governance Rules

The historical audit demonstrated that random image-level partitioning produces severe validation set artifacts:
- Validation Ewing: 3 images representing only 2 patients (100% historical recall).
- Validation Chondrosarcoma: 2 images representing 1 single patient (100% historical recall).

To ensure that future evaluations reflect genuine out-of-sample patient generalization:
1. **Patient-Level Grouping:** Partitions are assigned at the **Patient ID** level, never at the image level.
2. **Pre-Training Lock:** The test partition must be created, cryptographically hashed, and sealed **before** any exploratory analysis, model training, or threshold tuning.
3. **Single-Shot Test Protocol:** The locked test set may only be evaluated once for final model confirmation.

---

## 2. Partition Ratios & Architectural Design

When the future expanded dataset is acquired ($N \ge 100$ per rare class), it must be partitioned according to the following ratio:

```
DATASET PARTITIONING (PATIENT LEVEL):
├── TRAIN SET: 70% of Unique Patients
│   └── Purpose: Backbone fine-tuning, linear head training, feature extraction
├── VALIDATION SET: 15% of Unique Patients
│   └── Purpose: Hyperparameter search, early stopping, temperature calibration
└── LOCKED TEST SET: 15% of Unique Patients
    └── Purpose: Single-shot final confirmation; permanently isolated
```

### Proportional Allocation Table (Target Template):

| Diagnosis Subtype | Target Unique Patients | Train (70%) | Validation (15%) | Locked Test (15%) |
| :--- | :---: | :---: | :---: | :---: |
| **Normal Bone** | $\ge 1,000$ | 700 | 150 | 150 |
| **Benign Bone Lesion** | $\ge 800$ | 560 | 120 | 120 |
| **Osteosarcoma** | $\ge 250$ | 175 | 38 | 37 |
| **Ewing's Sarcoma** | $\ge 100$ | 70 | 15 | 15 |
| **Chondrosarcoma** | $\ge 100$ | 70 | 15 | 15 |
| **Total Cohort** | $\ge 2,250$ | 1,575 | 338 | 337 |

---

## 3. Stratified Partitioning Algorithm

To prevent anatomical or demographic skew across splits, patient allocation must follow a **Stratified Group-K-Fold** methodology:

1. **Primary Group Key:** `unique_patient_id` (enforces strict grouping).
2. **Stratification Factors:**
   - Primary Histological Diagnosis (5 classes).
   - Anatomical Subsite (Long bones vs. Flat bones vs. Axial skeleton).
   - Age Group (Pediatric $<18$ vs. Adult $\ge 18$).
3. **Execution Pipeline:**
   - All multi-view images for Patient $P_i$ are assigned the tuple $(D_i, A_i, Y_i)$.
   - Patients are allocated such that each split maintains identical relative distributions of rare subsites (e.g., pelvic Ewing cases distributed $70/15/15$).

---

## 4. Cryptographic Sealing & Verification Protocol

Once the patient-level split is finalized, the following governance procedure is mandatory:

1. **Manifest Generation:**
   Generate `dataset_manifest_v2.csv` containing:
   - `file_sha256`, `image_path`, `patient_id`, `assigned_split`, `class_name`
2. **Split Isolation:**
   - Move test images into `outputs/splits/test_split_LOCKED_v2.csv`.
   - Set file system permissions to **Read-Only**.
3. **Cryptographic Sealing:**
   Compute SHA-256 hash of the manifest file and record it in `PROJECT_GOVERNANCE.md`.
4. **Zero-Access Rule:**
   No training script, hyperparameter optimizer, or validation loop may read or query the locked test manifest during development.
