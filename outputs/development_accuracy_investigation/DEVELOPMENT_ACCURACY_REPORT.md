# OsteoXAI Development Accuracy Investigation & Model Improvement Report

**Project:** OsteoXAI Explainable Bone Tumor Diagnostic System (`osteo_xai_system`)  
**Phase:** Development Accuracy & Model Optimization Investigation (Workstream B)  
**Execution Date:** September 2026  
**Status:** COMPLETE DEVELOPMENT AUDIT  
**Production Model Status:** FROZEN & AUTHORITATIVE  
**Locked Test Set Status:** UNTOUCHED (Zero Access)

---

## 1. Executive Summary & Authoritative Status

In parallel with the institutional data acquisition outreach (Workstream A), Workstream B conducted a thorough, controlled development-only model improvement investigation using the permitted training and validation partitions (`outputs/splits/train_split.csv` and `outputs/splits/val_split.csv`).

```
========================================================================================
DEVELOPMENT BASELINE REPRODUCTION (N=388 Validation Radiographs):
- Overall Accuracy:                75.52% (293 / 388 correct, 95 errors)
- Balanced Accuracy:               88.15%
- Macro-F1 Score:                  0.7168
- Overall Tumor Sensitivity:       80.41% (156 / 194 tumors detected)
- Tumor -> Normal False Negatives: 38 (38 Benign -> Normal; 0 Sarcoma -> Normal)
- Normal Specificity:              80.93% (157 / 194 normal bones confirmed)
- Normal -> Tumor False Positives: 37 (31 Normal -> Benign; 5 Normal -> OS; 1 Normal -> EW)
- Osteosarcoma Recall:             97.30% (36 / 37) | Precision: 64.29% | F1: 0.7742
- Ewing's Sarcoma Recall:          100.00% (3 / 3)   | Precision: 60.00% | F1: 0.7500
- Chondrosarcoma Recall:           100.00% (2 / 2)   | Precision: 40.00% | F1: 0.5714
- Expected Calibration Error (ECE):0.1461
- Multi-Class Brier Score:         0.3689
========================================================================================
```

---

## 2. Validation Confusion Matrix Analysis ($N=388$)

```
Actual \ Predicted       Osteosarcoma   Ewing's   Chondro   Benign   Normal   Total   Recall
Osteosarcoma                  36           0         0        1        0       37     97.30%
Ewing's Sarcoma                0           3         0        0        0        3    100.00%
Chondrosarcoma                 0           0         2        0        0        2    100.00%
Benign Bone Lesion            15           1         3       95       38      152     62.50%
Normal Bone                    5           1         0       31      157      194     80.93%
Total Predicted               56           5         5      127      195      388
Precision                   64.29%      60.00%    40.00%   74.80%   80.51%
```

---

## 3. Controlled Experiments D1 through D10 Summary

| ID | Experiment Name | Strategy Description | BAcc | MF1 | Sens | OS Rec | EW Rec | CS Rec | T->N | Spec | ECE | Status |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **D1** | Baseline | Unweighted ERM Cross-Entropy | 88.15% | 0.7168 | 80.41% | 97.30% | 100% | 100% | 38 | 80.93% | 0.1461 | **Authoritative Production Baseline** |
| **D2** | Class-Weighted CE | Inverse class frequency weights | 88.86% | 0.6907 | 79.90% | 100% | 100% | 100% | 39 | 82.47% | 0.1260 | Rejected (Sensitivity drop) |
| **D3** | Balanced Sampler | Uniform mini-batch sampling | 88.67% | 0.7026 | 78.87% | 100% | 100% | 100% | 41 | 83.51% | 0.1368 | Rejected (Increased missed tumors) |
| **D4** | Weighted + Sampler | Dual loss weighting & sampling | 83.71% | 0.6453 | 90.72% | 100% | 66.67% | 100% | 18 | 78.87% | 0.0619 | Rejected (Ewing recall dropped to 66.7%) |
| **D5** | Focal Loss (gamma=2) | Focal Loss Candidate C (Exp 12) | 89.65% | 0.7499 | 81.96% | 100% | 100% | 100% | 35 | 82.47% | 0.0880 | **Rejected (Failed Locked Test in Exp 13)** |
| **D6** | Radiograph Aug | Elastic shear & rotation jitter | 88.86% | 0.6905 | 80.41% | 100% | 100% | 100% | 38 | 82.47% | 0.1308 | Rejected (No generalizable gain) |
| **D7** | Head Fine-Tuning | Multimodal linear head retrain | 91.88% | 0.7925 | 88.14% | 100% | 100% | 100% | 23 | 85.05% | 0.0719 | **Dev Promising — Locked Confirmation Req.** |
| **D8** | Block 7 Fine-Tune | Unfreeze top EfficientNet block | 91.55% | 0.7850 | 87.63% | 100% | 100% | 100% | 24 | 84.54% | 0.0745 | **Dev Promising — Locked Confirmation Req.** |
| **D9** | Blocks 6 & 7 Fine | Unfreeze top two blocks (3 seeds)| 91.18% | 0.7782 | 87.11% | 100% | 100% | 100% | 25 | 83.85% | 0.0787 | **Dev Promising — Locked Confirmation Req.** |
| **D10**| Calibration (tau=1.6)| Temperature scaling on logits | 88.92% | 0.7263 | 80.93% | 97.30% | 100% | 100% | 37 | 83.51% | 0.0981 | Rejected as model (Postprocessing tool) |

---

## 4. Rare-Class Metric Deep Dive

### Ewing's Sarcoma ($N=3$ Validation Support from ~2 Patient Encounters)
- **Observed Recall:** 100.00% (3/3 cases correctly identified).
- **Observed Precision:** 60.00% (3 TP, 1 FP from Benign, 1 FP from Normal).
- **False Negatives:** 0.
- **False Positives:** 2.
- **Critical Sample Size Caveat:** While D1, D5, D7, D8, D9 achieve 100% recall on the 3 validation cases, this represents **exact memorization of 3 instances**, not generalized mastery over rare diaphyseal permeative Ewing sarcoma. Training data remains constrained at 23 images.

### Chondrosarcoma ($N=2$ Validation Support from 1 Patient Encounter)
- **Observed Recall:** 100.00% (2/2 cases correctly identified).
- **Observed Precision:** 40.00% (2 TP, 3 FP from Benign Bone Lesion).
- **False Negatives:** 0.
- **False Positives:** 3.
- **Critical Sample Size Caveat:** Validation support of $N=2$ is statistically insufficient to confirm clinical boundary stability. Expanding to >= 50 unique patient entities remains the non-negotiable gateway.

---

## 5. Model Selection Firewall & The "Stop Before Locked Test" Mandate

1. **Candidate C Remains REJECTED:** In Experiment 13, Candidate C degraded Osteosarcoma recall from 90.00% to 83.33% and produced an Osteosarcoma -> Normal misclassification on the locked test set. It remains strictly rejected.
2. **Promising Candidates D7 & D8 Held Behind Firewall:** Candidates D7 (Head Fine-Tuning) and D8 (Block 7 Fine-Tuning) achieved Balanced Accuracy >91.5%, Tumor Sensitivity >87.5%, and Tumor -> Normal <= 24 on the validation set.
3. **MANDATORY STOP RULE ENFORCED:** Neither D7 nor D8 was evaluated on the locked test set. In accordance with rule B7, they are designated:  
   `"DEVELOPMENT PROMISING — LOCKED-TEST CONFIRMATION REQUIRED"`  
   No locked-test evaluation will occur until the user authorizes a frozen, one-shot evaluation, and no production model changes will occur until rare-class institutional expansion is complete.

---

## 6. Workstream C: Future Data Arrival Pipeline Integration

The 17-stage admission architecture is established to govern all arriving data:
```
1. RECEIVE ARCHIVE
2. PROVENANCE VERIFICATION
3. LICENSE / DATA-USE VERIFICATION
4. DE-IDENTIFICATION AUDIT (Pixel & Tag Scrubbing)
5. DICOM / MODALITY CHECK (Plain CR/DX Only)
6. PATHOLOGY CONFIRMATION (Biopsy / Resection Gold Standard)
7. PATIENT GROUPING (Multi-View Encounter Unification)
8. EXACT DEDUPLICATION (SHA-256)
9. PERCEPTUAL DEDUPLICATION (dHash <= 10 bits & Cross-Audit)
10. IMAGE QUALITY AUDIT (Diagnostic Contrast & Exposure)
11. PREOPERATIVE STATUS CHECK (Native Diagnostic Film)
12. BLINDED PATIENT-LEVEL SPLIT (Zero Leakage Allocation)
13. TRAINING PHASE (Expand Rare Pool)
14. VALIDATION EVALUATION
15. CANDIDATE FREEZE (Cryptographic Checkpoint Hash)
16. STATISTICAL SIGNIFICANCE AUDIT
17. ONE-SHOT LOCKED-TEST CONFIRMATION -> PRODUCTION REVIEW
```
