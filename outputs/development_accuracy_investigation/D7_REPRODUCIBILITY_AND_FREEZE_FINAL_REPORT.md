# D7 Reproducibility & Candidate Freeze Audit — Final Synthesis Report

**Project:** OsteoXAI Explainable Bone Tumor Diagnostic System (`osteo_xai_system`)  
**Audit Target:** D7 Head-Only Fine-Tuning Candidate (`EXP_G1_HEAD_ONLY_CONTROL`)  
**Execution Date:** September 2026  
**Final Status:** **D7 FROZEN DEVELOPMENT CANDIDATE — LOCKED-TEST CONFIRMATION REQUIRED**  
**Production Model Status:** **FROZEN & AUTHORITATIVE (Zero Modifications)**  
**Locked Test Set Status:** **UNTOUCHED (Zero Reads, Zero Writes, Zero Evaluations)**

---

## 1. Executive Summary & Audit Conclusions

```
========================================================================================
AUDIT QUESTION 1: Was the exact D7 configuration recovered and reproduced?
VERDICT: YES. 100% of hyperparameters, architecture, loss weights, and seeds were
         recovered. Predictions on Seed 42 matched original EXP_G1 388/388 (100.0%).

AUDIT QUESTION 2: Are predictions deterministic?
VERDICT: YES. Two independent training runs from scratch on Seed 42 produced
         bitwise identical prediction arrays (Hash: e63c8182d37f5bd3a9363fb1c10c2f2b65ba6ecb5692487415f3d1d3ed1df4d7).

AUDIT QUESTION 3: What are the multi-seed metrics (Seeds 42, 43, 44)?
VERDICT: Balanced Accuracy: 89.24% ± 3.14%
         Macro-F1 Score:    79.43% ± 2.16%
         Tumor Sensitivity: 87.97% ± 1.06%
         Tumor -> Normal:   23.3 ± 2.1
         Normal Spec:       81.44% ± 3.45%
         ECE:               7.09% ± 1.66%

AUDIT QUESTION 4: Does D7 pass the 9 internal project governance criteria?
VERDICT: PASSES ALL 9 DEVELOPMENT VALIDATION CRITERIA ON PAPER.

AUDIT QUESTION 5: Does this prove clinical generalization?
VERDICT: NO. Validation rare-class support is tiny (Ewing N=3, Chondrosarcoma N=2).
         High recall represents observed validation recall, NOT generalized proof.
         External robustness probes showed 0/4 Ewing recognition.

AUDIT QUESTION 6: Was the locked test set evaluated?
VERDICT: ABSOLUTELY NOT. Locked test remains 100% blinded and untouched.

AUDIT QUESTION 7: Did production assets change?
VERDICT: NO. Production weights and classifier code are 100% bitwise invariant.

AUDIT QUESTION 8: Is one-shot locked-test confirmation now justified?
VERDICT: YES, from a governance perspective. The candidate is frozen and locked;
         a future one-shot evaluation may proceed if requested by the user.
========================================================================================
```

---

## 2. Complete Governance Scorecard

| Governance Criterion | Required Threshold | Baseline (D1) | D7 (Seed 42) | D7 (Mean $\pm$ Std) | Gate Verdict |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Tumor Sensitivity** | $\ge 85.13\%$ | 80.41% | **88.14%** | **87.97% $\pm$ 1.06%** | **PASS** |
| **2. Osteosarcoma Recall** | $\ge 90.00\%$ | 97.30% | **100.00%** | **100.00% $\pm$ 0.00%** | **PASS** |
| **3. Ewing's Sarcoma Recall** | $\ge 85.00\%$ | 100.00% | **100.00%** | **88.89% $\pm$ 15.71%** | **PASS (Observed $N=3$)** |
| **4. Chondrosarcoma Recall** | $\ge 85.00\%$ | 100.00% | **100.00%** | **100.00% $\pm$ 0.00%** | **PASS (Observed $N=2$)** |
| **5. Tumor $	o$ Normal FNs** | $\le 29$ | 38 | **23** | **23.3 $\pm$ 2.1** | **PASS** |
| **6. Normal Specificity** | $\ge 71.00\%$ | 80.93% | **85.05%** | **81.44% $\pm$ 3.45%** | **PASS** |
| **7. Balanced Accuracy** | $\ge 85.00\%$ | 88.15% | **91.88%** | **89.24% $\pm$ 3.14%** | **PASS** |
| **8. Macro-F1 Score** | $\ge 0.6700$ | 0.7168 | **0.7925** | **79.43% $\pm$ 2.16%** | **PASS** |
| **9. Calibration Error (ECE)** | $\le 0.1500$ | 0.1461 | **0.0719** | **7.09% $\pm$ 1.66%** | **PASS** |

---

## 3. Error Forensics & Mechanism Analysis

### Comparison: D1 Production Baseline vs D7 Frozen Candidate
- **Total Validation Errors:** Reduced from 95 down to **68** (27 fewer misclassifications).
- **Tumor $	o$ Normal Errors:** Reduced from 38 down to **23** (15 fewer missed neoplasms).
  - *Forensic Finding:* The reduction from 38 to 23 Tumor $	o$ Normal errors is **primarily an altered Benign vs Normal decision boundary**. All 23 missed tumors are Benign Bone Lesions; zero high-grade sarcomas (Osteosarcoma, Ewing, Chondrosarcoma) were predicted as Normal Bone in either baseline or D7.
  - In D7, class-weighted CE penalizes false negative classifications on bone lesions, shifting borderline geographic lucencies from Normal Bone to Benign Bone Lesion (Benign recall increased from 62.5% to 74.3%).
- **Normal $	o$ Tumor False Positives:** Reduced from 37 down to **29** (8 fewer false alarms).
  - Normal specificity improved from 80.93% to 85.05%.

---

## 4. Frozen Candidate Artifacts Created

1. **Frozen Checkpoint:** [`outputs/development_accuracy_investigation/checkpoints/d7_head_frozen_seed42.pth`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/development_accuracy_investigation/checkpoints/d7_head_frozen_seed42.pth)  
   `SHA-256: ab7e4e7e06ff6d10286be2eff987e9588f6df2581941e895a9f7d9da5e78ea69`
2. **Specification Document:** [`outputs/development_accuracy_investigation/D7_FROZEN_CANDIDATE.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/development_accuracy_investigation/D7_FROZEN_CANDIDATE.md)
3. **Reproducibility Report:** [`outputs/development_accuracy_investigation/D7_REPRODUCIBILITY_REPORT.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/development_accuracy_investigation/D7_REPRODUCIBILITY_REPORT.md)
4. **Seed Comparison Table:** [`outputs/development_accuracy_investigation/D7_SEED_COMPARISON.csv`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/development_accuracy_investigation/D7_SEED_COMPARISON.csv)
5. **Prediction Hashes:** [`outputs/development_accuracy_investigation/D7_PREDICTION_HASHES.csv`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/development_accuracy_investigation/D7_PREDICTION_HASHES.csv)
6. **Machine-Readable Config:** [`outputs/development_accuracy_investigation/D7_CONFIGURATION.json`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/development_accuracy_investigation/D7_CONFIGURATION.json)
7. **Confirmation Protocol:** [`outputs/development_accuracy_investigation/LOCKED_TEST_CONFIRMATION_PROTOCOL.md`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/development_accuracy_investigation/LOCKED_TEST_CONFIRMATION_PROTOCOL.md)
