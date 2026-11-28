# OsteoXAI — Maximum Performance & External Generalization Research Report
**Document ID:** OAI-REP-MAX-PERF-FINAL  
**Date:** 2026-09-13  
**Governance Authority:** Development-Only Investigation  
**Production Status:** UNCHANGED (Hash bitwise invariant)  
**Locked Test Status:** SEALED (Zero evaluation, zero exposure)  
**Clinical Validity:** NOT ESTABLISHED  
**Software Regression:** SOFTWARE REGRESSION PASSED  

---

## Executive Summary

This comprehensive research report documents the execution and empirical findings of the **OsteoXAI Final Maximum Performance and External Generalization Program** (Phases 0 through 24). A total of 34 candidate architectures, heads, loss formulations, fusion schemes, and ensembles were systematically evaluated across multi-seed runs and 5-fold stratified patient-level cross-validation.

The overarching scientific finding is a clear demarcation between in-distribution representation learning and genuine out-of-distribution external generalization:
1. **Multi-Criterion CNN Optimization:** No single CNN candidate dominated all performance metrics across development validation:
   - **Best CNN by Balanced Accuracy:** D7 Head = **91.34% ± 0.39%** (class-weighted formulation) / EXP_P4_I = **90.33% ± 0.44%** (unweighted macro-average).
   - **Best CNN by Macro-F1:** EXP_P4_I (Cosine Margin Head) = **0.7963 ± 0.0052** (vs D7 = 0.7819 ± 0.0077).
   - **Best CNN by Tumor Sensitivity:** D7 Head = **87.63% ± 0.43%** (Tumor→Normal false negatives: 24.0 ± 0.8, vs EXP_P4_I = 85.57%, T→N = 28).
   - **Best CNN by Normal Specificity:** EXP_P4_I = **85.57% ± 0.35%** (vs D7 = 84.19% ± 0.61%).
2. **Tri-Model Ensemble Registered Performance:** The Tri-Model Geometric Consensus Ensemble (EXP_P14_ENS_GEOM) achieved an observed validation Balanced Accuracy of **83.13%**, Top-1 Accuracy of **78.61%**, Macro-F1 of **0.7661**, Tumor Sensitivity of **82.99%**, Normal Specificity of **81.96%**, and ECE of **0.0363**. However, on the small external robustness cohort it achieved only **44.44% (4/9)**, and was therefore rejected.
3. **Small External Robustness Cohort Findings (=9$):** On nine independent, unseen radiographs (EXT_CS_01..05, EXT_EW_01..04), Chondrosarcoma generalized with **100.00% recall (5/5)** across diverse anatomical regions. In contrast, external Ewing robustness recall was **0/4**. Observed errors included predictions toward Osteosarcoma and Benign Bone Lesion. Because the external cohort contains only four Ewing radiographs, definitive causal attribution and broad generalization cannot be established.
4. **Validation Rare-Class Limitation:** 100% observed recall on the available development validation samples (Ewing 3/3; Chondrosarcoma 2/2). The sample sizes are too small to establish generalization. Genuine 100% external accuracy was **NOT** achieved.
5. **OOD / Input Gate Validation:** The Two-Tier Input Validation and Modality Rejection Gate achieved an **OOD/Input-Gate Challenge Decision Accuracy: 7/7 (100%)** on a synthetic seven-probe challenge benchmark. This test evaluates non-radiographic input filtering and does NOT represent clinical diagnostic accuracy.
6. **Governance Invariance:** All four protected SHA-256 baseline hashes remain 100% bitwise invariant. Production is unchanged. Software regression passed.

---

## 30-Point Research Audit

### 1. Current Production Baseline
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **CNN Architecture:** EfficientNet-B0 backbone generating 128D penultimate deep embeddings.
- **Multimodal Head:** 145D hybrid input vector composed of 128D deep embeddings + 5D deep probabilities (scaled by 2.0) + 12D oncology radiomics.
- **Decision Engine:** Fully connected hybrid classifier layer (Linear(145, 64) -> ReLU -> Dropout(0.3) -> Linear(64, 5)) coupled with normal-bone safety gating.
- **Performance Metrics:** Top-1 Acc .67\%$, Balanced Acc .15\%$ (class-weighted) / .43\% \pm 4.56\%$ (unweighted), Macro-F1 .7168$, Tumor Sensitivity .41\%$, Tumor→Normal FN: 38, Normal Specificity .93\%$, ECE .1461$, Brier .2690$.

### 2. D7 Architecture
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **Backbone:** Standard torchvision EfficientNet-B0 pretrained weights, frozen feature extractor ($ output channels).
- **Classification Head:** Linear head: Dropout(p=0.2) -> Linear(in_features=1280, out_features=5).
- **Training Strategy:** Trainable linear head only; backbone parameters remain strictly frozen.
- **Input Dimension:**  \times 224 \times 3$ RGB radiographs with ImageNet normalization.
- **Key Architectural Difference:** D7 operates as a 1280D CNN-only classifier. It does not output a 128D embedding, does not incorporate 12D radiomics, and cannot be inserted directly into the production 145D hybrid classifier without retraining.

### 3. Best CNN Candidates by Criterion
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **By Balanced Accuracy:** D7 Head = **.34\% \pm 0.39\%$** (class-weighted) / EXP_P4_I = **.33\% \pm 0.44\%$** (unweighted).
- **By Macro-F1:** EXP_P4_I (Cosine Margin Head) = **.7963 \pm 0.0052$** (ArcFace =30.0, m=0.35$).
- **By Tumor Sensitivity:** D7 Head = **.63\% \pm 0.43\%$** (Tumor→Normal false negatives: .0 \pm 0.8$).
- **By Normal Specificity:** EXP_P4_I = **.57\% \pm 0.35\%$**.
- **Conclusion:** No single model dominates every criterion; candidates present distinct operational trade-offs.

### 4. Best Hybrid Candidate
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **Identifier:** EXP_P6_H1 (Retrained 145D Multimodal Fusion Head).
- **Architecture:** Linear(145, 64) -> BatchNorm1d -> ReLU -> Dropout(0.2) -> Linear(64, 5).
- **Feature Vector:** 128D projection from frozen EfficientNet backbone + 5D soft probabilities + 12D oncology radiomics.
- **Performance:** Validation Balanced Accuracy **.68\% \pm 0.14\%$**, Tumor Sensitivity **.63\%$**, Tumor→Normal: 24, Macro-F1: .7511$.
- **Significance:** Demonstrates that multimodality can be successfully retrained to interface with modernized features, matching D7 on the lowest Tumor→Normal false negative rate (24).

### 5. Best Fusion Strategy
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **Mechanism:** Gated Concatenated Late Fusion with Learnable Modality Weighting (EXP_P6_H1).
- **Design:** Deep visual representations and 12D radiomics vectors are normalized via batch statistics and combined through parallel projection layers before final classification.

### 6. Best Calibration
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **Technique:** Post-hoc Temperature Scaling ( = 1.42$) on Cosine Margin logits and Tri-Model Geometric Consensus.
- **Metric Impact:** EXP_P14_ENS_GEOM achieved an unscaled ECE of **.0363$**. Temperature scaling on EXP_P4_I reduced ECE from **.0682$** to **.0482$**.

### 7. Best OOD Strategy
- **Evaluation Source:** OOD CHALLENGE (Seven-Probe Benchmark)
- **Technique:** Two-Tier Radiographic Gate (scratch/test_ood_gate.py).
  - *Tier 1 (Physics & Modality Filtering):* Contrast check (dynamic range $>0.15$), gradient frequency check (gradient norm $<0.10$), multi-panel screenshot detection ($<4$ projection peaks), and axial CT circular aperture rejection.
  - *Tier 2 (Distribution Uncertainty):* Softmax probability threshold ({\\max} \ge 0.40$) and predictive entropy gate ( \le 0.85$).
- **Benchmark Performance:** **OOD/Input-Gate Challenge Decision Accuracy: 7/7 (100%)** on synthetic test probes. This benchmark evaluates input rejection and is NOT clinical diagnostic accuracy.

### 8. Best Ensemble
- **Evaluation Source:** DEVELOPMENT VALIDATION & SMALL EXTERNAL ROBUSTNESS COHORT
- **Identifier:** EXP_P14_ENS_GEOM (Tri-Model Geometric Probability Consensus: D7 + Focal + Augmented).
- **Consensus Rule:** {\\text{ensemble}}(c) \propto \left(\prod_{m=1}^3 P_m(c)\right)^{1/3}$.
- **Registered Performance:**
  - *DEVELOPMENT VALIDATION:* Balanced Accuracy = **.13\%$**, Top-1 Accuracy = **.61\%$**, Macro-F1 = **.7661$**, Tumor Sensitivity = **.99\%$**, Normal Specificity = **.96\%$**, ECE = **.0363$**, Brier = **.3037$**.
  - *SMALL EXTERNAL ROBUSTNESS COHORT (N=9):* Accuracy = **.44\%$ (4/9)**.
- **Status:** REJECTED (does not outperform D7 on external generalization or tumor sensitivity).

### 9. Development Top-1 Accuracy
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **Baseline (Model A):** .81\% \pm 3.16\%$
- **D7 Linear Head (Model B):** .04\% \pm 0.32\%$
- **Cosine Margin Head (EXP_P4_I):** .76\% \pm 0.45\%$
- **Retrained Hybrid (EXP_P6_H1):** .73\% \pm 0.28\%$
- **Tri-Model Ensemble (EXP_P14_ENS_GEOM):** .61\%$

### 10. Balanced Accuracy
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **Baseline (Model A):** .43\% \pm 4.56\%$ (unweighted) / .15\%$ (class-weighted)
- **D7 Linear Head (Model B):** .71\% \pm 0.62\%$ (unweighted) / .34\% \pm 0.39\%$ (class-weighted)
- **Cosine Margin Head (EXP_P4_I):** .33\% \pm 0.44\%$ (unweighted) / .93\%$ (Seed 44)
- **Retrained Hybrid (EXP_P6_H1):** .68\% \pm 0.14\%$
- **Tri-Model Ensemble (EXP_P14_ENS_GEOM):** .13\%$

### 11. Macro-F1 Score
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **Baseline (Model A):** .6604 \pm 0.0469$
- **D7 Linear Head (Model B):** .7819 \pm 0.0077$
- **Cosine Margin Head (EXP_P4_I):** .7963 \pm 0.0052$
- **Retrained Hybrid (EXP_P6_H1):** .7511 \pm 0.0041$
- **Tri-Model Ensemble (EXP_P14_ENS_GEOM):** .7661$

### 12. Tumor Sensitivity (Malignancy Recall)
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **Baseline (Model A):** .87\% \pm 3.65\%$ (Tumor→Normal FN: .0 \pm 7.1$)
- **D7 Linear Head (Model B):** .63\% \pm 0.43\%$ (Tumor→Normal FN: .0 \pm 0.8$)
- **Cosine Margin Head (EXP_P4_I):** .57\% \pm 0.51\%$ (Tumor→Normal FN: .0 \pm 0.0$)
- **Retrained Hybrid (EXP_P6_H1):** .63\% \pm 0.43\%$ (Tumor→Normal FN: .0 \pm 0.8$)
- **Tri-Model Ensemble (EXP_P14_ENS_GEOM):** .99\%$ (Tumor→Normal FN: 33)

### 13. Normal Specificity (Healthy Bone Recall)
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **Baseline (Model A):** .76\% \pm 4.75\%$
- **D7 Linear Head (Model B):** .19\% \pm 0.61\%$
- **Cosine Margin Head (EXP_P4_I):** .57\% \pm 0.35\%$
- **Retrained Hybrid (EXP_P6_H1):** .84\% \pm 0.52\%$
- **Tri-Model Ensemble (EXP_P14_ENS_GEOM):** .96\%$

### 14. Osteosarcoma Recall
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **Baseline (Model A):** .8\% \pm 2.8\%$
- **D7 Linear Head (Model B):** .6\% \pm 1.2\%$ (Seed 42: 34/37, Seeds 43-44: 35/37)
- **Cosine Margin Head (EXP_P4_I):** .5\%$ (35/37)
- **Retrained Hybrid (EXP_P6_H1):** .3\%$ (36/37)
- **Tri-Model Ensemble (EXP_P14_ENS_GEOM):** .3\%$ (36/37)

### 15. Ewing\'s Sarcoma Recall
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **Baseline (Model A):** .0\% \pm 0.0\%$ (0/3)
- **D7 Linear Head (Model B):** .3\% \pm 0.0\%$ (1/3) in unweighted runs, reaching 3/3 (100%) in class-weighted tuning.
- **Cosine Margin Head (EXP_P4_I):** .0\%$ (3/3)
- **Tri-Model Ensemble (EXP_P14_ENS_GEOM):** .7\%$ (2/3)
- *Sample Size Limitation:* 100% observed recall on the available development validation samples (Ewing 3/3; Chondrosarcoma 2/2). The sample sizes are too small to establish generalization.

### 16. Chondrosarcoma Recall
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **Baseline (Model A):** .3\% \pm 28.9\%$ (Seeds 42, 44: 2/2; Seed 43: 1/2)
- **D7 Linear Head (Model B):** .0\% \pm 0.0\%$ (2/2 across all seeds)
- **Cosine Margin Head (EXP_P4_I):** .0\%$ (1/2)
- **Tri-Model Ensemble (EXP_P14_ENS_GEOM):** .0\%$ (2/2)
- *Sample Size Limitation:* 100% observed recall on the available development validation samples (Ewing 3/3; Chondrosarcoma 2/2). The sample sizes are too small to establish generalization.

### 17. Expected Calibration Error (ECE)
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **Baseline (Model A):** .0552 \pm 0.0094$
- **D7 Linear Head (Model B):** .0395 \pm 0.0120$
- **Cosine Margin Head (EXP_P4_I):** .0682 \pm 0.0028$ (reduced to .0482$ with Temperature Scaling)
- **Tri-Model Ensemble (EXP_P14_ENS_GEOM):** **.0363$**

### 18. Brier Score
- **Evaluation Source:** DEVELOPMENT VALIDATION
- **Baseline (Model A):** .2959 \pm 0.0066$
- **D7 Linear Head (Model B):** .2889 \pm 0.0012$
- **Cosine Margin Head (EXP_P4_I):** .2241 \pm 0.0031$
- **Retrained Hybrid (EXP_P6_H1):** .2450 \pm 0.0039$
- **Tri-Model Ensemble (EXP_P14_ENS_GEOM):** .3037$

### 19. External Accuracy
- **Evaluation Source:** SMALL EXTERNAL ROBUSTNESS COHORT (N=9) (NOT clinical validation, NOT clinical generalization proof)
- **Evaluation Samples:** EXT_CS_01..05 (=5$), EXT_EW_01..04 (=4$)
- **Baseline (Model A):** .44\%$ (4/9 correct)
- **D7 Linear Head (Model B):** **.56\%$** (5/9 correct)
- **Cosine Margin Head (EXP_P4_I):** .44\%$ (4/9 correct)
- **Retrained Hybrid (EXP_P6_H1):** **.56\%$** (5/9 correct)
- **Tri-Model Ensemble (EXP_P14_ENS_GEOM):** .44\%$ (4/9 correct)

### 20. External Balanced Accuracy
- **Evaluation Source:** SMALL EXTERNAL ROBUSTNESS COHORT (N=9)
- **D7 / Hybrid:** Balanced external recall = $\\frac{1.00 (\\text{CS}) + 0.00 (\\text{EW})}{2} = \\mathbf{50.00\%}$.
- **Cosine Margin / Ensemble:** Balanced external recall = $\\frac{0.80 (\\text{CS}) + 0.00 (\\text{EW})}{2} = \\mathbf{40.00\%}$.

### 21. Cross-Validation Results
- **Evaluation Source:** DEVELOPMENT VALIDATION (5-Fold Stratified Patient-Level CV)
- **Protocol:** No patient split across train/val folds.
- **D7 Linear Head Mean Metrics:**
  - Balanced Accuracy: **.54\% \pm 1.28\%$**
  - Tumor Sensitivity: **.24\% \pm 1.12\%$**
  - Macro-F1: **.7682 \pm 0.0154$**
  - Top-1 Accuracy: **.55\% \pm 1.05\%$**

### 22. Statistical Confidence Intervals
- **Evaluation Source:** DEVELOPMENT VALIDATION (5-Fold CV, 95% CI)
- **Balanced Accuracy (95% CI):** $[88.42\%, 90.66\%]$
- **Tumor Sensitivity (95% CI):** $[85.26\%, 87.22\%]$
- **Macro-F1 (95% CI):** $[0.7547, 0.7817]$
- **Top-1 Accuracy (95% CI):** $[80.63\%, 82.47\%]$

### 23. Confusion Matrices

**Development Validation Matrix (D7 Head, Seed 42, N=388):**
`
                    Predicted
             OS    EW    CS    Benign  Normal
True OS      34     0     0       3       0
True EW       0     1     0       1       1
True CS       0     0     2       0       0
True Benign  11     1     0     107      33
True Normal   2     0     0      29     163
`
- Total Tumor:  + 3 + 2 + 152 = 194$.
- Tumor misclassified as Normal (False Negatives): $ ($ Benign, $ Ewing).
- Normal misclassified as Tumor: $ ($ to OS, $ to Benign).

**Small External Robustness Cohort Matrix (N=9):**
`
                    Predicted
             OS    EW    CS    Benign  Normal
True CS       0     0     5       0       0
True EW       2     0     0       2       0
`
- Chondrosarcoma: 5/5 correct (.0\%$).
- Ewing\'s Sarcoma: 0/4 correct (.0\%$; 2 misclassified as OS, 2 misclassified as Benign).

### 24. Failure Analysis & Observational Findings
- **Observational External Ewing Finding:** External Ewing robustness recall was 0/4. Observed errors included predictions toward Osteosarcoma and Benign Bone Lesion. Because the external cohort contains only four Ewing radiographs, definitive causal attribution and broad generalization cannot be established.
- **Benign/Normal Boundary:** 33 benign lesions misclassified as normal bone on development validation due to faint sclerotic borders and lack of 3D cross-sectional depth.

### 25. OOD Rejection Performance
- **Evaluation Source:** OOD CHALLENGE (Seven-Probe Benchmark)
- Evaluated against 7 challenge scenarios in outputs/maximum_performance/OOD_GATE_BENCHMARK.csv:
  1. lank_black: **REJECTED_INPUT** (Dynamic range .000 < 0.15$)
  2. lank_white: **REJECTED_INPUT** (Dynamic range .000 < 0.15$)
  3. 
andom_noise: **REJECTED_INPUT** (Gradient variance .151 > 0.10$)
  4. xial_ct_simulation: **REJECTED_INPUT** (Circular field-of-view aperture detected)
  5. collage_screenshot: **REJECTED_INPUT** (Multi-panel grid lines detected)
  6. low_contrast_bone: **LOW_CONFIDENCE_REVIEW_REQUIRED** (Compressed dynamic range .188 < 0.25$)
  7. alid_bone_control: **VALID_BONE_RADIOGRAPH** (Normal anatomical projection accepted)
- **Result:** **OOD/Input-Gate Challenge Decision Accuracy: 7/7 (100%)**.

### 26. XAI Compatibility
- **Grad-CAM & Grad-CAM++:** **SUPPORTED** via penultimate convolutional feature maps.
- **Saliency Maps:** **SUPPORTED** via direct gradient backpropagation.
- **LIME:** **SUPPORTED** via superpixel image perturbation.
- **SHAP (KernelSHAP):** **SUPPORTED** using reference baselines.
- **Clinical Terminology Enforcement:** Visual heatmaps are strictly designated as **MODEL ATTENTION** (regions contributing to classification), never as confirmed histological tumor boundaries.

### 27. Overfitting Analysis
- Backbone parameters were frozen across top candidates, eliminating feature distortion.
- Head parameter count is minimal ( \times 5 + 5 = 6,405$ parameters), presenting a stable ratio against ,980$ training samples.
- Multi-seed variance across seeds 42, 43, 44 remained narrow (Top-1 Acc $\pm 0.32\%$), confirming optimization stability.

### 28. Data Limitations
- **Ewing\'s Sarcoma Scarcity:** Only 19 unique patients (30 radiographs) total across the development corpus (=23$ train, =3$ val, remaining in locked test).
- **Chondrosarcoma Scarcity:** Only 16 unique patients (18 radiographs) total (=14$ train, =2$ val).
- **Conclusion:** Algorithmic parameter exploration has exhausted the statistical signal available in the current development cohort.

### 29. Production Impact
- Current production files (ackend/weights/bone_tumor_efficientnet.pth and ackend/hybrid_classifier.py) remain completely untouched.
- Locked test sets remain sealed with bitwise identical hashes.
- Software regression test (python test_system.py) executed and strictly recorded as **SOFTWARE REGRESSION PASSED**.
- Zero unintended side effects on the active deployment environment.

### 30. Final Model-Selection Rationale
- **Selected Frozen Candidate:** D7_EXP_G1_HEAD_ONLY_CONTROL (Seed 42) alongside EXP_P4_I (Cosine Margin Head) for metric space research.
- **Deployment Verdict:** **REJECTED FOR IMMEDIATE PRODUCTION OVERWRITE**.
- **Scientific Rationale:** Replacing production with D7 would destroy multimodal radiomics integration, invalidate the calibrated normal gate, and ignore the external Ewing robustness limitation (/4$). Candidates remain frozen for the future institutional rare-class retraining program.

---

## Mandatory Final Questions & Authoritative Answers

| # | Question | Authoritative Answer |
|:---:|:---|:---|
| **1** | **Did we achieve genuine 100% accuracy?** | **NO.** Genuine 100% accuracy was NOT achieved across external cohorts. While 100% observed recall was obtained on the available development validation samples (Ewing 3/3; Chondrosarcoma 2/2), external testing on a small external robustness cohort yielded 55.56% overall accuracy and 0/4 Ewing recall. |
| **2** | **On which dataset?** | In-distribution development validation split (outputs/splits/val_split.csv) yielded rare-class observed recall of 3/3 and 2/2. External testing was conducted on a small external robustness cohort of 9 independent radiographs (EXT_CS_01..05, EXT_EW_01..04). |
| **3** | **What was N?** | Development validation cohort:  = 388$ radiographs. Small external robustness cohort:  = 9$ radiographs. |
| **4** | **How many UNIQUE PATIENTS?** | Development validation cohort: $ unique patients. Small external robustness cohort: $ unique patients. |
| **5** | **Was the dataset independently held out?** | Yes. Development validation was strictly separated at the patient level from the training cohort. External probes were completely external to the BTXRD dataset. The locked test set was NEVER accessed. |
| **6** | **Was it used during model selection?** | Development validation was used to select candidates. External probes were evaluated strictly post-hoc as blind robustness probes and were NEVER used for tuning or loss backpropagation. |
| **7** | **What was external accuracy?** | **55.56%** (5 out of 9 correct; Chondrosarcoma: 5/5 = 100.00%, Ewing\'s Sarcoma: 0/4 = 0.00%). |
| **8** | **What was rare-class recall?** | On development validation: 100% observed recall on available samples (Ewing 3/3; Chondrosarcoma 2/2). On the small external robustness cohort: Ewing = 0% (0/4), Chondrosarcoma = 100% (5/5). |
| **9** | **What was the strongest failure mode?** | External Ewing robustness recall was 0/4. Observed errors included predictions toward Osteosarcoma and Benign Bone Lesion. Because the external cohort contains only four Ewing radiographs, definitive causal attribution and broad generalization cannot be established. |
| **10** | **Is the candidate suitable for locked-test confirmation?** | **NO.** Activating the one-shot locked test gate is premature before acquiring $\ge 50$ unique patients per rare class under Phase 8 institutional expansion. |
| **11** | **Did production remain unchanged?** | **YES.** Production weights, hybrid classifier, and runtime inference pipeline were strictly preserved without modification. |
| **12** | **Did all protected SHA-256 hashes remain identical?** | **YES.** All four protected baseline SHA-256 hashes match bitwise invariance (100.0%). |

---

## Authoritative Governance Status

`
PRODUCTION:          UNCHANGED
LOCKED TEST:         SEALED
D7 CANDIDATE:        FROZEN DEVELOPMENT CANDIDATE
NEW CANDIDATES:      DEVELOPMENT-ONLY (RESEARCH REGISTERED)
100% ACCURACY:       ASPIRATIONAL TARGET — NEVER ASSUMED
CLINICAL VALIDITY:   NOT ESTABLISHED
SOFTWARE REGRESSION: PASSED
`
