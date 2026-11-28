# OSTEOXAI — D7 HYBRID INTEGRATION PLAN
**Document ID:** `OAI-PLN-D7-HYBRID-001`  
**Governance Status:** FUTURE PROTOCOL SPECIFICATION — RETRAINING EMBARGO ACTIVE  
**Prerequisite Gate:** Phase 8 Institutional Data Acquisition Gate ($\ge 50$ Verified Unique Patients per Rare Class)  
**System Operating Status:** DESIGN ONLY | NO TRAINING AUTHORIZED | PRODUCTION FROZEN  

---

## Executive Summary

This protocol defines the formal, multi-stage procedure required to integrate the promising architectural representations of the **D7 Head Candidate** into a future **Production Multimodal Hybrid Classifier**.

Because direct parameter insertion into the existing 145D hybrid model is mathematically impossible without retraining, this plan outlines the exact governance, data admission, training, validation, and locked-test confirmation gates required before any production deployment.

---

## 1. Prerequisites & Activation Gate

> **CRITICAL EMBARGO RULE:**  
> This integration protocol is **STRICTLY EMBARGOED** and CANNOT be executed until Stage 1 data gates are reached.
> 
> Current Verified Cohort:
> - Ewing's Sarcoma: 19 unique patients / 30 radiographs
> - Chondrosarcoma: 16 unique patients / 18 radiographs
> 
> Required Gate for Activation:
> - **Ewing's Sarcoma: $\ge 50$ verified unique patients**
> - **Chondrosarcoma: $\ge 50$ verified unique patients**

Executing multimodal retraining prior to reaching this gate guarantees severe overfitting of the 145-dimensional projection weights and perpetuates small-sample validation artifacts ($N=3$ Ewing, $N=2$ Chondro).

---

## 2. Nine-Stage Hybrid Integration Protocol

```
[ STAGE 1: INSTITUTIONAL DATA ACQUISITION ]
  Acquire >=50 verified unique Ewing & >=50 verified unique Chondrosarcoma patients.
                       |
                       v
[ STAGE 2: COMPLETE ADMISSION PROTOCOL ]
  De-identification, pathology confirmation, quality screening, duplicate audit.
                       |
                       v
[ STAGE 3: BLINDED PATIENT-LEVEL SPLIT ]
  Deterministic, stratified patient-level hash split (Zero patient overlap).
                       |
                       v
[ STAGE 4: CANDIDATE ARCHITECTURE TRAINING ]
  Co-train 128D projection manifold + 145D hybrid classifier on frozen D7 backbone.
                       |
                       v
[ STAGE 5: COMPREHENSIVE VALIDATION EVALUATION ]
  Multi-seed validation across 5 folds; calibrate normal gate and consensus weights.
                       |
                       v
[ STAGE 6: COMPARISON AGAINST FROZEN PRODUCTION BASELINE ]
  Verify statistical superiority gates (Sens >= 85.13%, BAcc >= 88.15%, T->N <= 29).
                       |
                       v
[ STAGE 7: FORMAL CANDIDATE FREEZE ]
  Export full state_dict, SHA-256 hash, configuration JSON, reproducibility report.
                       |
                       v
[ STAGE 8: ONE-SHOT LOCKED-TEST CONFIRMATION ]
  Audited single unsealing of test_split_LOCKED.csv and features_test_locked.npz.
                       |
                       v
[ STAGE 9: PRODUCTION INTEGRATION REVIEW ]
  Multidisciplinary Tumor Board, SaMD clinical safety sign-off, atomic deployment.
```

---

### Stage 1: Institutional Rare-Class Expansion
- **Objective:** Reach the minimum statistical sample size required for clinical generalization.
- **Targets:**
  - Minimum: $\ge 50$ unique Ewing's Sarcoma patients, $\ge 50$ unique Chondrosarcoma patients.
  - Preferred: $\ge 100$ unique patients per rare class.
- **Source Governance:** Legitimate institutional transfer agreements (DUAs), open-access medical repositories (TCIA, Zenodo, Figshare), or peer-reviewed literature case series with verified histopathology.

### Stage 2: Formal Admission Protocol
Every acquired radiograph must pass the 7-point admission protocol:
1. **Plain Radiograph Modality Verification:** AP/Lateral/Oblique projection confirmed (CT scouts, MR localizers, and 3D volume renderings strictly excluded).
2. **Histopathological Confirmation:** Biopsy-proven diagnosis of primary bone tumor.
3. **Complete De-Identification:** Removal of all DICOM/pixel PHI (HIPAA Safe Harbor / GDPR).
4. **Technical Quality Screening:** Resolution $\ge 224 	imes 224$, adequate contrast, absence of disruptive synthetic artifacts or severe hardware occlusion.
5. **Cross-Cohort Deduplication:** Exact SHA-256 and perceptual hash (pHash) screening against all existing images in `data/` and `external_probes/`.
6. **Patient-Level Grouping:** Multiple radiographs from the same patient grouped under a single immutable `patient_id`.
7. **Governance Registration:** Logging into `outputs/rare_class_audit/VERIFIED_ACQUISITION_REGISTER.csv`.

### Stage 3: Blinded Patient-Level Split
- Partition the expanded dataset into Train (70%), Validation (15%), and Test (15%) splits.
- **Non-Negotiable Rule:** Grouping strictly by `patient_id`. Zero patient overlap across splits.
- Stratified by clinical diagnosis and anatomical acquisition site.
- Hashes recorded and sealed in `outputs/splits/`.

### Stage 4: Multimodal Architecture Retraining (Option D)
- **What is Frozen:**
  - Convolutional backbone stages `features[0..8]` frozen (weights inherited from D7/EfficientNet-B0).
- **What is Retrained:**
  - **128D Embedding Projection Head (`embedding_proj`):**
    `Linear(1280, 256) -> BatchNorm1d -> SiLU -> Dropout(0.2) -> Linear(256, 128)`
    Trained with metric learning or supervised cross-entropy to align latent visual representations.
  - **Multimodal Normalization Statistics:**
    Recalculate `fusion_means [145]` and `fusion_stds [145]` across the new training cohort.
  - **145D Hybrid Classifier Head (`classifier_weights [5, 145]`, `classifier_bias [5]`):**
    Trained on normalized vectors combining 128D deep embeddings, 5D deep probabilities (scaled by 2.0), and 12D oncology radiomics.
- **Training Hyperparameters:**
  - Optimizer: AdamW (`lr=5e-4`, `weight_decay=1e-2`)
  - Batch Size: 32 (with balanced class sampling)
  - Epochs: 50 with EarlyStopping (patience=10 on validation loss)

### Stage 5: Validation Evaluation & Normal-Gate Calibration
- Compute full diagnostic metrics on the held-out validation set.
- **Calibrate Tier 1 Normal Gate:**
  - Determine optimal operating threshold $	au^*$ for binary bone normal/tumor discriminator.
  - Optimize consensus anchoring bonus (baseline: $+1.5$) to ensure normal bone specificity $\ge 85\%$.
- **Calibrate Consensus Ensemble Weights:**
  - Benchmark 50/50 geometric consensus against dynamic Bayesian entropy weighting.

### Stage 6: Benchmark Against Frozen Production Baseline
To proceed beyond Stage 6, the new multimodal hybrid candidate must demonstrate statistically significant superiority over the baseline across ALL primary quality gates:

| Metric Gate | Production Baseline | Minimum Retraining Gate | Target |
|-------------|---------------------|--------------------------|--------|
| **Tumor Sensitivity** | 80.41% | $\ge 85.13\%$ | $\ge 88.00\%$ |
| **Balanced Accuracy** | 88.15% | $\ge 88.15\%$ | $\ge 91.00\%$ |
| **Tumor $	o$ Normal Errors** | 38 cases | $\le 29$ cases | $\le 24$ cases |
| **Normal Specificity** | 80.93% | $\ge 82.00\%$ | $\ge 85.00\%$ |
| **Ewing's Sarcoma Recall** | 100% ($N=3$) | $\ge 85.00\%$ ($N \ge 15$) | $\ge 90.00\%$ |
| **Chondrosarcoma Recall** | 100% ($N=2$) | $\ge 85.00\%$ ($N \ge 15$) | $\ge 90.00\%$ |
| **Calibration Error (ECE)** | 0.1461 | $\le 0.1000$ | $\le 0.0800$ |

### Stage 7: Formal Candidate Freeze
- Export checkpoint to `outputs/future_retraining/checkpoints/hybrid_candidate_v2.pth`.
- Compute and record SHA-256 checksums for weights, normalization arrays, and validation prediction arrays.
- Register checkpoint in `outputs/future_retraining/FROZEN_CANDIDATE_REGISTER.csv`.

### Stage 8: One-Shot Locked-Test Confirmation
- **Strictly Audited Single Execution:** The sealed files `outputs/splits/test_split_LOCKED.csv` and `outputs/cache/features_test_locked.npz` are unsealed exactly ONCE.
- Evaluate both the Frozen Baseline and the Retrained Candidate under identical test inference conditions.
- **Stopping Rule:** If the candidate fails any locked-test metric gate, it is IMMEDIATELY REJECTED. Tuning on locked-test results is strictly prohibited.

### Stage 9: Production Integration Review
- If locked-test performance satisfies all clinical criteria:
  1. Multidisciplinary Clinical AI Review (Orthopedic Oncology, Musculoskeletal Radiology).
  2. Software as a Medical Device (SaMD) Risk Management File update (ISO 14971 compliance).
  3. Atomic update of `backend/weights/bone_tumor_efficientnet.pth` and `backend/hybrid_classifier.py`.
  4. System regression verification (`python test_system.py`).

---

## 3. Component Architecture Matrix for Integration

| Component | Future Action | Training Strategy | Verification Metric |
|-----------|---------------|-------------------|---------------------|
| **EfficientNet-B0 Backbone** | **FROZEN** | Inherited from D7 / ImageNet pretraining | Feature stability |
| **Multiclass Head (1280->5)** | **FROZEN (D7)** | Trained with class-weighted CE | 100% OS/EW/CS recall |
| **Embedding Proj (1280->128)** | **RETRAINED** | Supervised metric learning on 1280D features | Cluster separation |
| **Radiomics Engine (28D)** | **FROZEN** | Handcrafted deterministic algorithms | Bitwise invariance |
| **145D Vector Assembly** | **ADAPTED** | Concatenate new 128D + 5D D7 + 12D Radiomics | Shape `[145]` float32 |
| **Multimodal Normalization** | **RECALCULATED** | Fit new means and stds on expanded cohort | Normalized variance |
| **Hybrid Classifier (5x145)** | **RETRAINED** | Linear classifier trained on 145D vector | Cross-Entropy Loss |
| **Normal Gate ($	au^*=0.500$)** | **RE-CALIBRATED** | Optimized on expanded normal validation cohort | Normal Spec $\ge 85\%$ |
| **XAI Suite (CAM, SHAP, LIME)** | **PRESERVED** | Full multi-tier explainability retained | All tests passing |

---

## 4. Quality Gates & Stopping Criteria

```
+----------------------------------------------------------------------------------+
| STOPPING CRITERIA: HALT INTEGRATION IMMEDIATELY IF:                              |
| 1. Ewing unique patients < 50 or Chondrosarcoma unique patients < 50.            |
| 2. Any patient overlap is detected between training, validation, or test splits. |
| 3. Retrained model Tumor Sensitivity on validation drops below 85.13%.           |
| 4. Retrained model Tumor -> Normal misclassifications exceed 29 cases.           |
| 5. Standalone locked-test files are accessed prior to Stage 8 formal unsealing.  |
+----------------------------------------------------------------------------------+
```

---

## 5. Summary Declaration

The D7 candidate represents a validated step forward in deep visual representation for bone tumors, but **requires a retrained multimodal bridge before it can interface safely with the clinical hybrid pipeline**. This plan provides the complete, auditable roadmap to achieve that integration once institutional data acquisition is complete.
