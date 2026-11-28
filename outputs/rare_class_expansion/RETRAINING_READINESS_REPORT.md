# OsteoXAI — Phase 5 Retraining Readiness & Experiment Design Master Report
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic Decision-Support Workstation  
**Document**: Phase 5 Retraining Readiness Assessment and Experiment Design Specification  
**Target Classes**: Ewing's Sarcoma & Chondrosarcoma  
**Execution Context**: College Academic Capstone / Senior Research Project  
**Date**: September 2026  
**Status**: **NOT READY FOR PRIMARY RARE-CLASS RETRAINING**  
**Retraining Status**: **ABSOLUTE RETRAINING EMBARGO ACTIVE**  

---

## 1. Executive Summary & Authoritative Data Status

The completed investigations across Phases 1 through 4 established that public biomedical literature and open-access repositories have been legitimately exhausted. The verified rare-class cohort stands as follows:

```
========================================================================================
RARE CLASS                VERIFIED RADIOGRAPHS     VERIFIED UNIQUE PATIENTS    GAP TO 50
========================================================================================
Ewing's Sarcoma                    30                         19                   31
Chondrosarcoma                     18                         16                   34
========================================================================================
TOTAL RARE-CLASS COHORT            48                         35                   65
========================================================================================
```

### Readiness Verdict
**NOT READY FOR PRIMARY RARE-CLASS RETRAINING.**  
- Minimum statistical cohort threshold: **$\ge 50$ unique patients per class**.  
- Preferred statistical cohort threshold: **$\ge 100$ unique patients per class**.  
- Current progress toward minimum threshold: **38.0%** for Ewing's Sarcoma (19/50) and **32.0%** for Chondrosarcoma (16/50).  
- **Action:** Under strict scientific integrity, model retraining remains **EMBARGOED**. No training runs, fine-tuning scripts, loss alterations, or threshold adjustments may be executed.

---

## 2. Core Research Questions for Future Retraining

When sufficient institutional data ($\ge 50$ unique patients per class) is acquired under formal Institutional Review Board (IRB) and Data Transfer Agreements (DTA), the future retraining campaign will investigate seven fundamental scientific questions without pre-assuming the answers:

1. **Ewing Representation:** Does expanding unique patient plain radiographs from 19 to $\ge 50$ resolve the external generalization failure observed in unseen clinical cases?
2. **Chondrosarcoma Representation:** Does expanding unique patient plain radiographs from 16 to $\ge 50$ enable the CNN to reliably distinguish subtle cartilaginous matrix calcifications from benign chondroid lesions?
3. **Class Balancing Tradeoffs:** Does re-weighting or balanced mini-batch sampling improve rare-class recall without causing unacceptable false-positive inflation on common classes (e.g. Benign and Normal)?
4. **Fine-Tuning Depth:** Does selective fine-tuning of deeper convolutional blocks in EfficientNet-B0 overcome feature representation bottlenecks without inducing catastrophic forgetting of Osteosarcoma?
5. **Multimodal Fusion Dynamics:** Does multimodal fusion with radiomics and clinical features reinforce or suppress CNN rare-class predictions when visual features are ambiguous?
6. **Probability Calibration:** Does retraining under class-balancing maintain acceptable Expected Calibration Error (ECE $\le 0.150$) and Brier scores?
7. **Production Superiority:** Does any retrained candidate statistically outperform the frozen production baseline across the clinical safety hierarchy?

---

## 3. Historical Production Baseline Comparator (Frozen & Authoritative)

The frozen production model (`backend/weights/bone_tumor_efficientnet.pth` and `backend/hybrid_classifier.py`) serves as the permanent comparator. Its historical performance on the locked evaluation split (`outputs/splits/test_split_LOCKED.csv`, $N=388$) is formally recorded:

| Historical Metric | Production Baseline Value | Clinical Significance |
| :--- | :---: | :--- |
| **Overall Accuracy** | **72.56%** | Overall top-1 multiclass accuracy |
| **Tumor Sensitivity** | **85.13%** | Primary safety metric (detecting any tumor vs. Normal) |
| **Tumor $\to$ Normal Errors** | **29** | Critical false negatives (missed malignancies) |
| **Osteosarcoma Recall** | **90.00%** | Dominant malignant bone cancer sensitivity |
| **Ewing's Sarcoma Recall** | **100.00% (3/3)** | Historical locked test recall (severely underpowered: $N=3$) |
| **Chondrosarcoma Recall** | **100.00% (2/2)** | Historical locked test recall (severely underpowered: $N=2$) |
| **Normal Specificity** | **71.79%** | Correct identification of healthy non-tumor radiographs |
| **Macro-F1 Score** | **0.6695** | Unweighted mean F1 across all 5 classes |
| **Balanced Accuracy** | **86.23%** | Mean of per-class recalls |
| **Expected Calibration Error (ECE)** | **0.1499** | Reliability of predicted posterior probabilities |
| **Brier Score** | **0.4434** | Mean squared probability error |

> [!IMPORTANT]
> The historical locked-test recall of 100% for Ewing (3/3) and Chondrosarcoma (2/2) reflects severe statistical undersampling ($N=5$ total rare-class cases in the locked test split). This high historical point estimate must NOT be mistaken for generalized clinical competence. External testing revealed external Ewing sensitivity of 0% (0/4).

---

## 4. Sequential Activation Protocol (Upon Institutional Data Arrival)

When new plain-radiograph cohorts from orthopedic sarcoma referral centers (e.g. Rizzoli Orthopaedic Institute) arrive, the following sequential protocol must be strictly executed:

```
[Phase 5A: Institutional Ingestion & Anonymization]
   │
   ▼
[Phase 5B: Multi-Reader Histopathology & QA Verification]
   │
   ▼
[Phase 5C: Patient-Level De-Identification & Deduplication (dHash >= 18)]
   │
   ▼
[Phase 5D: Verification Gate Check: Are Verified Unique Patients >= 50 Each?]
   ├── NO  ──► [HALT: Label as Insufficient Cohort for Retraining]
   └── YES ──► [Phase 5E: Patient-Level Split Generation (~70/15/15)]
                 │
                 ▼
               [Phase 5F: Freeze & Cryptographic Hashing of Split Manifests]
                 │
                 ▼
               [Phase 5G: Execute Pre-Defined Experiment Matrix (EXP-A to EXP-K)]
                 │
                 ▼
               [Phase 5H: Patient-Level Bootstrap & Paired Statistical Evaluation]
                 │
                 ▼
               [Phase 5I: Apply Predefined Model Selection & Safety Gates]
```

---

## 5. Summary of Phase 5 Companion Specifications

To ensure complete scientific rigor and reproducibility, six comprehensive governance and protocol documents have been established:

1. [`reports/FUTURE_SPLIT_PROTOCOL.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/reports/FUTURE_SPLIT_PROTOCOL.md): Patient-level partitioning, zero-leakage rules, and statistical power limitations.
2. [`reports/FUTURE_EXPERIMENT_MATRIX.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/reports/FUTURE_EXPERIMENT_MATRIX.md): Detailed specifications for experiments EXP-A through EXP-K.
3. [`reports/FUTURE_METRIC_AND_STATISTICS_PROTOCOL.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/reports/FUTURE_METRIC_AND_STATISTICS_PROTOCOL.md): Metrics, safety hierarchy, bootstrap CIs, McNemar's tests, and fusion transition tracking.
4. [`reports/FUTURE_DATA_GOVERNANCE.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/reports/FUTURE_DATA_GOVERNANCE.md): Standards for modalities, pathology evidence, deduplication, and realistic augmentation.
5. [`reports/FUTURE_MODEL_SELECTION_RULE.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/reports/FUTURE_MODEL_SELECTION_RULE.md): Pre-defined acceptance gates and multi-tiered selection rule.
6. [`FUTURE_RETRAINING_CHECKLIST.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/FUTURE_RETRAINING_CHECKLIST.md): Operational 25-point pre-flight verification checklist.
