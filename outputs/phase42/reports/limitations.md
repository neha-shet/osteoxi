# OsteoXAI: Master Limitations & Scientific Constraints

**Project:** OsteoXAI — Explainable Bone Tumor Diagnostic Intelligence System  
**Document Type:** Comprehensive Research Limitations Disclosure  
**Operational Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Evaluation Date:** September 20, 2026  

---

## Overview

Scientific integrity requires complete transparency regarding the boundaries, failure modes, data constraints, and mathematical approximations inherent in the OsteoXAI system. This document provides an exhaustive record of all recognized limitations across clinical, data, model, and explanatory dimensions.

---

### 1. Investigational Research System
OsteoXAI is strictly an academic and laboratory research prototype. It has not undergone formal regulatory review, clearance, or approval under the United States Food and Drug Administration (FDA 510(k)/PMA), the European Union Medical Device Regulation (EU MDR 2017/745), or any equivalent global regulatory framework. It is legally and clinically prohibited from being deployed in active patient management.

### 2. Lack of Prospective Clinical Validation
The system has not been evaluated prospectively in clinical workflows, hospital radiology reading rooms, or real-time clinical consultations. All evaluations were performed retrospectively on curated image archives. Prospective diagnostic accuracy, clinician-AI interaction dynamics, diagnostic impact, and clinical utility remain entirely unproven.

### 3. Retrospective Dataset Constraints vs. Clinical Practice
The development pool ($N = 3,423$ radiographs) consists of retrospective plain film collections. Retrospective archives suffer from selection bias, variable scanner calibration, differences in film digitizer resolution, inconsistent cropping, and hospital-specific radiographic markers. They do not mirror the unselected, heterogeneous, and often ambiguous presentations encountered in routine clinical practice.

### 4. Rare Neoplasm Sample Scarcity
Bone sarcomas are extraordinarily rare malignancies. In the development pool, Ewing Sarcoma accounts for only 54 radiographs (1.58%) and Chondrosarcoma accounts for only 57 radiographs (1.66%), compared to 1,684 Normal (49.20%) and 1,361 Benign (39.76%) cases. Despite patient-aware stratification and class-weighted loss functions, these small sample sizes limit statistical power and increase the variance of generalization estimates.

### 5. Ewing Sarcoma Sensitivity Disparity
Reflecting severe sample scarcity and variable permeative radiographic presentation, Ewing Sarcoma recall is $50.00\%$ in pooled out-of-fold validation (27 of 54 detected). While 0 Ewing cases were misclassified as Normal, 8 were misclassified as Benign, 5 as Osteosarcoma, and 14 as Chondrosarcoma. Ewing sensitivity remains substantially lower than common-class performance (Osteosarcoma recall $90.26\%$, Normal recall $81.06\%$).

### 6. XAI Saliency Maps Do Not Establish Tumor Localization
Saliency and attribution maps (Grad-CAM, LIME, KernelSHAP) represent gradient-weighted neural feature correlations and input sensitivity heuristics. They highlight image pixels that influenced the network's internal logits. They do **NOT** delineate anatomical tumor margins, true pathological boundaries, or histology-confirmed viable tumor versus peri-tumoral edema, osteolysis, or soft-tissue swelling.

### 7. Absence of Ground-Truth Lesion Reference Standards
No radiologist-annotated region of interest (ROI) masks, manual tumor contours, or bounding-box coordinates were available across the development cohort. Consequently, pointing-game evaluation, bounding-box intersection over union (IoU), and spatial overlap accuracy against a human expert reference standard were strictly **not** computed.

### 8. LIME Perturbation & Stochastic Sensitivity
Image LIME relies on Monte Carlo perturbation sampling across superpixels. Empirical audits demonstrate that when the random seed varies (Seed 42 vs. Seed 1337), inter-seed spatial explanation correlation drops to $r = 0.3194$ (Top-20% IoU = $0.2389$). LIME attributions must therefore be interpreted as stochastic local linear approximations rather than deterministic explanations.

### 9. Sampled KernelSHAP Approximative Nature
Evaluating exact Shapley values for $M = 30\text{--}36$ superpixels requires enumerating $2^M > 10^9$ coalition states. OsteoXAI evaluates $N = 120$ sampled coalitions ($< 10^{-7}\%$ of the combinatorial space). Although deterministic extreme boundary sampling guarantees rapid convergence ($r = 1.0000$ from $N=60$ to $N=480$), the output is an approximation solved via weighted linear regression, not exact cooperative game-theoretic enumeration.

### 10. SHAP Attribution Sensitivity to Superpixel Segmentation
Attribution boundaries in KernelSHAP depend directly on the spatial tessellation produced by the upstream SLIC algorithm. Comparing $M \approx 30$ against $M \approx 45$ superpixels on identical radiographs yields an attribution correlation of $r = 0.5372$ and Top-20% mask IoU of $0.3328$. Saliency contours shift according to the unsupervised geometric clustering of pixel intensities.

### 11. SHAP Attribution Sensitivity to Baseline Reference Choice
Shapley values calculate the marginal importance of features relative to an uninformative reference image $x_{\text{baseline}}$. Comparing a Gaussian blurred baseline ($\sigma = 6.0$) against a pure black baseline ($0$) yielded an attribution correlation of only $r = 0.2969$ (IoU = $0.2199$). Black baselines create sharp artificial borders that alter convolutional activations. Saliency distributions are conditioned on baseline assumptions.

### 12. Model Scope Asymmetry (Prediction vs. Explanation)
The diagnostic classification decision is generated by pooling softmax distributions across all 25 checkpoints of the 5-seed $\times$ 5-fold ensemble. In contrast, post-hoc explanations (Grad-CAM Mode A, LIME, KernelSHAP) explain a single canonical model (Seed 42 Fold 0) to preserve computational tractability and surrogate interpretability. Saliency maps explain the reasoning of an individual representative network, not the full 25-model ensemble.

### 13. Secondary Malignant Risk Sum Caveats
The secondary malignant risk aggregation:
$$\text{Malignant Risk}_{\text{research}} = P(\text{Osteosarcoma}) + P(\text{Ewing}) + P(\text{Chondrosarcoma})$$
is an uncalibrated mathematical sum of model probabilities designed for exploratory screening research. It is **not** a calibrated clinical risk score, a Bayesian posterior probability of malignancy, or a validated indicator of patient prognosis.

### 14. Lack of Multi-Center External Validation
The system has not been validated across multiple hospital sites, geographic regions, or differing patient demographics. Performance in external institutions with different radiographic hardware, patient age distributions, and disease staging has not been established.

### 15. Technical Defense Governance
Any future clinical translation would require:
- Prospective multi-center clinical trials with pre-registered primary endpoints.
- Independent validation against histopathology-confirmed biopsy reference standards.
- Real-time workflow latency optimization and formal human-factors evaluation.
- Full regulatory software lifecycle compliance (IEC 62304, ISO 14971, ISO 13485).
