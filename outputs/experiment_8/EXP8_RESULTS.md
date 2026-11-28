# Experiment 8: Lesion Localization & Radiomics Integrity Audit — Comprehensive Results
**Document ID:** `outputs/experiment_8/EXP8_RESULTS.md`  
**Execution Date:** 2026-09-12  
**Dataset:** Musculoskeletal Plain Radiograph Cohort (BTXRD / OsteoXAI Ground Truth)  
**Status:** COMPLETED, SCIENTIFICALLY RECONCILED, & RIGOROUSLY VERIFIED  

---

## Executive Summary

Experiment 8 was authorized as a forensic investigation to interrogate the causal hypothesis:
$$\text{Inaccurate Localization} \longrightarrow \text{Incorrect Lesion ROI} \longrightarrow \text{Unreliable Radiomics} \longrightarrow \text{Misleading Fusion Evidence} \longrightarrow \text{Diagnostic Downgrade}$$

Over an extensive empirical audit comprising 9 analytical phases, 1,867 clinician ground-truth annotations (4,642 shapes), 10 geometric ROI perturbation transforms across 50 tumor cases (550 evaluations), an end-to-end 4-configuration localization ablation across all 388 validation cases, and detailed multi-threshold Grad-CAM++ spatial evaluations, we arrive at a definitive, mathematically grounded conclusion:

> **THE CENTRAL SCIENTIFIC DISCOVERY OF EXPERIMENT 8:**  
> **Inaccurate lesion localization is NOT the primary bottleneck suppressing multimodal classification performance.**  
> While the heuristic segmentation algorithm (`_auto_segment_lesion`) fails comprehensively (Mean IoU 2.04%, 100% failure rate under $\\text{IoU} \\ge 0.25$), providing 100% perfect clinician Ground-Truth lesion ROIs to the radiomics engine (*Configuration B: Ground-Truth ROI Diagnostic Oracle*) **worsens overall accuracy from 75.52% to 72.16% (-3.36%)** and **increases Tumor $\\to$ Normal misclassifications from 38 to 57 (+19 additional missed tumors)**.  
> Conversely, completely removing handcrafted radiomics (*Configuration D: Vision-Only Backbone*) **maximizes overall accuracy at 77.58% (+2.06%)**, achieves **100.0% Osteosarcoma Recall (37/37 cases, 0 misses)**, and achieves the lowest Tumor $\\to$ Normal error rate (30 misses).  
> **The primary root cause of diagnostic suppression is downstream feature degradation and uncalibrated linear fusion weights**, where degenerate handcrafted radiomic features (such as `periosteal_reaction_score` collapsed to a constant 0.1000 floor and `cortical_disruption_index` falsely triggered on intact bone) penalize high-confidence deep visual evidence.

---

## Direct Answers to the 10 Mandated Questions

### Question 1: How accurate is automatic lesion localization across all classes?
- **Finding:** `CONFIRMED SEVERE SYSTEMIC FAILURE`.
- **Empirical Evidence:**
  Across 194 consecutive validation tumor cases benchmarked against clinician ground truth:
  - **Auto-ROI (`_auto_segment_lesion`)**:
    - **Mean IoU:** **2.04%** (Median: **0.24%**, IQR: 2.54%)
    - **IoU $\\ge$ 0.10:** 5.2% (10 / 194 cases)
    - **IoU $\\ge$ 0.25:** **0.0% (0 / 194 cases)**
    - **Failure Rate (IoU < 0.10):** **94.8%** (184 / 194 cases)
  - **Failure Modes Breakdown (IoU < 0.25):**
    - *Mode A (Lesion missed entirely):* 76 cases (39.2%)
    - *Mode C (Excessive normal cortex captured):* 58 cases (29.9%)
    - *Mode B (Lesion partially captured):* 54 cases (27.8%)
    - *Mode H (ROI too large, $>50\\%$ of bone):* 4 cases (2.1%)
    - *Mode F (ROI captures unrelated bone segment):* 2 cases (1.0%)
- **Conclusion:** Heuristic intensity and gradient anomaly filtering cannot reliably delineate musculoskeletal neoplasm margins on 2D projection radiographs.

---

### Question 2: Is inaccurate localization the root cause of radiomics instability?
- **Finding:** `REFUTED (PARTIALLY CONTRIBUTORY, BUT NOT ROOT CAUSE)`.
- **Empirical Evidence:**
  1. **Phase 6 Perturbation Sensitivity Audit:** Applying 10 geometric perturbations ($\pm 10\\%$ shifts, rotations, dilation, erosion, bounding box jitter) to true ground-truth tumor boundaries revealed that key radiomic features are inherently degenerate regardless of localization:
     - `periosteal_reaction_score`: Collapsed to an absolute floor of **0.1000** (Variance = 0.000000, CV = 0.00%, Spearman $\\rho = 0.0000$) across 100% of cases and perturbations because it measures intra-tumoral Gabor energy rather than subperiosteal cortical expansion.
     - `cortical_disruption_index`: Exhibits a Mean Relative Shift of 17.66% under boundary perturbations, but averages **0.898 in healthy Normal Bone** due to high edge gradient standard deviation along intact normal cortex, compared to 0.833 in Osteosarcoma.
  2. **Phase 7 Correlation Analysis:**
     - Spearman correlation between Auto-ROI IoU and classification accuracy: $\\rho = -0.0650$ ($p = 0.3679$, not statistically significant).
     - Pearson correlation between Auto-ROI IoU and true-class probability: $r = -0.1156$ ($p = 0.1084$, not statistically significant).
     - Failed localization cases ($<0.10$ IoU) actually demonstrated **70.65% classification accuracy**, whereas modest localization cases ($0.10$–$0.25$ IoU) achieved only **60.00% accuracy**.
- **Conclusion:** Radiomics instability is primarily driven by algorithmic formulation flaws inside the mathematical feature extractors themselves, not simply by ROI placement error.

---

### Question 3: Did poor localization cause the 3 Osteosarcoma misclassifications in Experiment 6?
- **Finding:** `REFUTED (CONFIRMED ROOT CAUSE IS MULTIMODAL FUSION WEIGHTING)`.
- **Empirical Evidence:**
  Detailed single-case forensic trace of all 4 transition cases (`IMG001458`, `IMG000099`, `IMG000226`, `IMG000231`):
  1. **`IMG001458` (The Primary Lost Osteosarcoma Case):**
     - Auto IoU = 0.1983, CAM IoU = 0.3210 (Pointing Game Hit = TRUE).
     - Deep Vision Backbone predicts **Osteosarcoma with 94.87% probability**.
     - When evaluated under **Ground-Truth ROI Diagnostic Oracle**, the baseline model STILL predicted Osteosarcoma ($>99.7\\%$ probability).
     - In Experiment 6, the candidate model misclassified this case as Benign Bone Lesion because the candidate fusion weights placed excessive negative weight on uninformative radiomic texture features, suppressing deep visual evidence.
  2. **`IMG000099` (Baseline-Correct OS $\\to$ Exp 6 Miss):**
     - Deep Vision itself predicted Normal Bone (13.75% OS prob). Under Ground-Truth ROI Oracle, the classifier STILL predicted Normal Bone. Poor localization was NOT the cause.
  3. **`IMG000226` (Baseline Miss $\\to$ Exp 6 Correct):**
     - Auto IoU was 0.0102. However, under Ground-Truth ROI Oracle, the model predicted Benign Bone Lesion (0.47% OS prob) because the radiomic features inside the genuine tumor lacked cortical disruption cues.
  4. **`IMG000231` (Baseline Miss $\\to$ Exp 6 Miss):**
     - Auto IoU was 0.0000. Under Ground-Truth ROI Oracle, the model STILL predicted Normal Bone (1.80% OS prob).
- **Conclusion:** In none of the 4 cases did switching between Auto-ROI and Ground-Truth ROI restore a missed Osteosarcoma diagnosis. The bottleneck is the fusion head and feature definitions.

---

### Question 4: Can CAM replace automatic heuristic localization?
- **Finding:** `STRONGLY SUGGESTED AS AN ATTENTION GUIDE, BUT NOT A STANDALONE SEGMENTER`.
- **Empirical Evidence:**
  - Grad-CAM++ achieves significantly superior spatial focus compared to Auto-ROI:
    - **Mean IoU:** **10.38%** ($\\tau = 0.75$) vs **2.04%** (Auto-ROI).
    - **Success Rate ($\\text{IoU} \\ge 0.10$):** **37.1%** ($\\tau = 0.50$) vs **5.2%** (Auto-ROI).
    - **Success Rate ($\\text{IoU} \\ge 0.25$):** **14.9%** ($\\tau = 0.75$) vs **0.0%** (Auto-ROI).
  - However, Grad-CAM++ is derived from the final $7 \\times 7$ convolutional feature map (`features[8]`). When upsampled to original $2000 \\times 2000$ radiographs, the activation contours remain diffuse and lack sharp anatomical boundary precision.
- **Conclusion:** CAM provides valuable visual explainability and can serve as an attention prior to suppress background air/soft tissue, but cannot replace a fully supervised dense segmentation head (e.g., nnU-Net / Mask2Former) if pixel-exact ROI boundaries are clinically required.

---

### Question 5: How sensitive are radiomic features to ROI perturbations?
- **Finding:** `CONFIRMED HIGH TO DEGENERATE HETEROGENEITY`.
- **Empirical Evidence:**
  Evaluating 50 validated tumors across 10 geometric transforms yielded 4 distinct stability tiers:
  1. **Degenerate Tier (Zero Sensitivity / Collapsed Floor):**
     - `periosteal_reaction_score`: CV = 0.00%, Variance = 0.000000, Spearman $\\rho = 0.0000$. Unconditionally stuck at $0.1000$.
  2. **Highly Unstable Tier (Severe Perturbation Sensitivity):**
     - `lytic_to_sclerotic_ratio`: CV = 50.32%, Mean Relative $\\Delta = 296.87\\%$, Spearman $\\rho = 0.7297$.
     - `matrix_mineralization_density`: CV = 25.68%, Mean Relative $\\Delta = 30.00\\%$, Spearman $\\rho = 0.7963$.
  3. **Moderately Sensitive Tier:**
     - `cortical_disruption_index`: CV = 20.01%, Mean Relative $\\Delta = 17.66\\%$, Spearman $\\rho = 0.7583$.
     - `zone_of_transition_width`: CV = 16.21%, Mean Relative $\\Delta = 22.03\\%$, Spearman $\\rho = 0.8014$.
  4. **Stable Geometric Tier:**
     - `lesion_solidity`: CV = 1.31%, Mean Relative $\\Delta = 1.05\\%$, Spearman $\\rho = 0.9025$.
     - `lesion_convexity`: CV = 1.31%, Mean Relative $\\Delta = 1.05\\%$, Spearman $\\rho = 0.9025$.
     - `lesion_circularity`: CV = 4.11%, Mean Relative $\\Delta = 3.65\\%$, Spearman $\\rho = 0.8402$.

---

### Question 6: Which radiomic features are stable vs unstable under ROI shifts?
- **Finding:** `CONFIRMED EMPIRICAL TAXONOMY`.
- **Stable Features (Safe for Multimodal Fusion):**
  - Geometric shape descriptors: `lesion_solidity`, `lesion_convexity`, `lesion_circularity`.
  - Boundary texture descriptors: `margin_spiculation_index` (CV 1.51%), `trabecular_disorganization_index` (CV 3.40%).
- **Unstable / Misleading Features (Require Redesign or Reliability Gating):**
  - `periosteal_reaction_score` (completely uninformative, constant floor).
  - `cortical_disruption_index` (falsely fires on normal bone, sensitive to dilated boundary alignment).
  - `lytic_to_sclerotic_ratio` (extreme variance when ROI boundaries clip intramedullary compartments).
  - `matrix_mineralization_density` (fluctuates wildly based on how much dense cortex is included in the ROI).

---

### Question 7: Does classification performance improve when given ground-truth lesion ROIs?
- **Finding:** `REFUTED — CLASSIFICATION PERFORMANCE ACTUALLY DEGRADES`.
- **Empirical Evidence (Phase 9 Ablation Study on all 388 Validation Cases):**
  - **Config A (Current Pipeline / Auto ROI):**
    - Overall Accuracy: **75.52%**
    - Macro-F1: **0.7168**
    - Balanced Accuracy: **88.15%**
    - Osteosarcoma Recall: **97.30% (36/37)**
    - Normal Specificity: **80.93%**
    - Tumor $\\to$ Normal Misses: **38**
  - **Config B (Ground-Truth ROI Diagnostic Oracle):**
    - Overall Accuracy: **72.16% (-3.36% degradation)**
    - Macro-F1: **0.7070 (-0.0098 degradation)**
    - Balanced Accuracy: **86.43% (-1.72% degradation)**
    - Osteosarcoma Recall: **97.30% (36/37, identical)**
    - Normal Specificity: **80.93% (identical)**
    - Tumor $\\to$ Normal Misses: **57 (+19 MORE missed tumors!)**
  - **Config C (Perturbed Ground-Truth ROI $\\pm 10\\%$):**
    - Overall Accuracy: **71.91%** | Macro-F1: **0.6917** | Tumor $\\to$ Normal Misses: **57**
- **Causal Mechanism:**
  When clinician ground-truth polygons tightly enclose solely the osteolytic nidus, they exclude the surrounding cortical margins. The radiomics engine then computes low `cortical_disruption_index` and near-zero `matrix_mineralization_density`. The uncalibrated linear fusion head misinterprets these low values as evidence of absence of malignancy, downgrading true tumors into Normal Bone!

---

### Question 8: How much diagnostic value does the deep vision backbone contribute vs radiomics?
- **Finding:** `DEEP VISION DOMINATES ENTIRE DIAGNOSTIC PIPELINE`.
- **Empirical Evidence (Phase 9 Configuration D):**
  - **Config D (Vision-Only Backbone / No Radiomics):**
    - Overall Accuracy: **77.58% (+2.06% higher than Current Pipeline, +5.42% higher than GT Oracle)**
    - Macro-F1: **0.6952**
    - Balanced Accuracy: **89.64% (+1.49% highest of all configurations)**
    - Osteosarcoma Recall: **100.00% (37/37 cases! ZERO Osteosarcoma misses!)**
    - Normal Specificity: **80.41%**
    - Tumor $\\to$ Normal Misses: **30 (LOWEST miss rate of all configurations, 8 fewer misses than Auto-ROI, 27 fewer misses than GT Oracle!)**
- **Conclusion:** The PyTorch EfficientNet-B0 backbone learns robust representations of aggressive osteolytic patterns, cortical breakthrough, and periosteal codman triangles natively from image pixels. Radiomics currently acts as an uncalibrated noise injection into the fusion head that *damages* deep visual recall.

---

### Question 9: Does the current pipeline meet standards for clinical deployment?
- **Finding:** `CONFIRMED: NO (NOT READY FOR UNMONITORED CLINICAL DEPLOYMENT)`.
- **Defects Precluding Autonomous Deployment:**
  1. **Localization Heuristic Failure:** 94.8% failure rate of `_auto_segment_lesion` against clinician annotations.
  2. **Radiomics Degeneracy:** `periosteal_reaction_score` is non-functional (variance 0.0); `cortical_disruption_index` produces false-positive malignancy signals on normal bone.
  3. **Ad-Hoc Rule Brittleness:** The production pipeline relies on an empirical override rule (`if p_norm >= 0.50: log_probs[4] += 1.5`) to prevent Normal Bone from being overwhelmed by spurious radiomics noise.
  4. **Sub-optimal Fusion:** Multimodal fusion underperforms the standalone vision backbone by 2.06% in accuracy and suppresses Osteosarcoma recall from 100% to 97.3%.
- **Current Role:** Suitable strictly as an investigational research decision-support tool with mandatory radiologist oversight.

---

### Question 10: What is the single highest-impact path forward for OsteoXAI?
- **Finding:** `OPTION C: IMPROVE RADIOMIC RELIABILITY HANDLING & REDESIGN MULTIMODAL FUSION`.
- **Rationale:**
  - Fixing localization alone (Option A) is empirically proven by the Ground-Truth Oracle to *decrease* accuracy by 3.36% and *increase* tumor misses by 19.
  - Dropping radiomics entirely (Option B) maximizes vision recall (100% OS recall), but sacrifices the explainable clinical feature suite (margins, mineralization, transition zone) required by orthopedic oncologists.
  - Therefore, the highest-impact architectural advance is **Option C**:
    1. Redefine the failed feature extractors (`periosteal_reaction` must sample subperiosteal margins outside the cortex; `cortical_disruption` must use bone edge discontinuity rather than internal gradient variance).
    2. Replace the uncalibrated linear concatenation fusion head with a **Bayesian Reliability-Gated Fusion Architecture** that dynamically discounts radiomic features with low signal-to-noise ratio, ensuring that strong deep visual malignancy predictions can NEVER be suppressed by missing or degenerate radiomics.

---

## Final Verification Checklist

| Protocol Requirement | Compliance Status | Empirical Verification |
| :--- | :---: | :--- |
| **Production Baseline Locked** | **COMPLETED & ENFORCED** | Checkpoint `backend/weights/bone_tumor_efficientnet.pth` untouched. |
| **Locked Test Protection** | **COMPLETED & ENFORCED** | `test_split_LOCKED.csv` was NOT modified and NOT evaluated during Experiment 8. |
| **No Fabricated Annotations** | **COMPLETED & ENFORCED** | Genuine ground truth strictly from `dataset/ground_truth_annotations.json`. |
| **Normal Bone No-Lesion Rule** | **COMPLETED & ENFORCED** | Normal scans verified as `ground_truth_lesion = NONE` (IoU/Dice N/A). |
| **Ground-Truth Oracle Designated** | **COMPLETED & ENFORCED** | Configuration B explicitly designated as experimental upper-bound diagnostic oracle. |
| **Production Decision** | **KEEP BASELINE** | Baseline remains active and production locked. |
