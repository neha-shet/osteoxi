# OsteoXAI — Phase 27: 3-Class Malignancy-Robust Model Conversion

## Overview
This directory contains the authoritative results, metadata, and evaluation artifacts for **Phase 27: 3-Class Malignancy-Robust Model Conversion** of the OsteoXAI Intelligence Suite.

The system was converted from a 5-class subtype classifier into an isolated 3-class clinical classification architecture (`NORMAL`, `BENIGN`, `MALIGNANT`).

### Primary Clinical Objective
Eliminate the dangerous failure mode wherein primary bone sarcomas (specifically Ewing's Sarcoma and Chondrosarcoma) collapse into `BENIGN` due to severe prior odds penalties in 5-class space.

---

## Deliverables Index

| Filename | Purpose |
| :--- | :--- |
| [`FINAL_MODEL_SELECTION.md`](FINAL_MODEL_SELECTION.md) | Multi-criterion model selection report and statistical justification |
| [`MODEL_CARD.md`](MODEL_CARD.md) | Comprehensive model card with clinical scope and performance |
| [`SAFETY_ERROR_ANALYSIS.md`](SAFETY_ERROR_ANALYSIS.md) | Deep failure mode taxonomy and clinical risk evaluation |
| [`DATA_MANIFEST.md`](DATA_MANIFEST.md) | Remapped class counts, split manifests, and cryptographic audit |
| [`VALIDATION_RESULTS.csv`](VALIDATION_RESULTS.csv) | Full quantitative results across all 8 experimental regimes |
| [`CONFUSION_MATRIX.csv`](CONFUSION_MATRIX.csv) | 3-class confusion matrix on development validation ($N=388$) |
| [`SUBTYPE_MALIGNANCY_AUDIT.csv`](SUBTYPE_MALIGNANCY_AUDIT.csv) | Source subtype malignancy recall and collapse status |
| [`CLASS_MAPPING.json`](CLASS_MAPPING.json) | Deterministic mapping schema from 5 subtypes to 3 clinical classes |
| [`EXPERIMENT_REGISTRY.csv`](EXPERIMENT_REGISTRY.csv) | Detailed logs and metrics for experiments EXP_3C_A through EXP_3C_H |
| [`CROSS_VALIDATION_RESULTS.csv`](CROSS_VALIDATION_RESULTS.csv) | Per-fold metrics for 5-fold stratified cross-validation |

---

## Key Results Summary

- **Selected Candidate:** `EXP_3C_H` (Metric Learning Cosine Margin Head, $s=30, m=0.35$).
- **Malignant $\to$ Benign Rate:** **0.00% (0 / 42 cases)** on development validation.
- **Malignant Sensitivity:** **95.24% (40 / 42 cases)**.
- **Balanced Accuracy:** **83.95%** (Macro-F1: 0.8047).
- **5-Fold Cross-Validation Malignant Sensitivity:** **83.23% ± 3.53%** (vs 74.52% for linear baseline).
- **5-Fold CV Malignant $\to$ Benign Rate:** **10.97% ± 4.76%** (vs 19.68% for linear baseline).
- **Candidate Checkpoint:** `models/3class/checkpoints/final_frozen_3class_candidate.pth`  
  *SHA-256:* `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f`

---

## Verification & Execution

To re-verify governance integrity and software regression:
```bash
# 1. Run 3-Class Integrity & Governance Audit
python scripts/check_3class_integrity.py

# 2. Run Full Software Regression Suite
python test_system.py
```

### Governance Notice
- **Production 5-Class Assets:** Retained and 100% bitwise invariant.
- **Locked Test Set:** Sealed and untouched.
- **Clinical Validity:** Not established. For decision-support & investigational research only.
