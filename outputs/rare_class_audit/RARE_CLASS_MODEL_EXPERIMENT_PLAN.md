# RARE-CLASS MODEL EXPERIMENT PLAN
## Controlled Experimental Protocol & Acceptance Criteria
**Project:** OsteoXAI Diagnostic Decision-Support System  
**Academic Context:** College Capstone / Academic Research Project  
**Status:** Proposed Experimental Protocol Only — No Retraining Executed in Current Phase

---

## 1. Executive Protocol Summary

This document specifies the controlled experimental protocol for future model development once the expanded, curated dataset ($N \ge 100$ unique patients per rare class) is available. 

### Mandatory Governance Rule:
**No single-metric optimization is permitted.** A model candidate that improves Ewing's Sarcoma recall from $80\%$ to $95\%$ cannot be accepted if it degrades Osteosarcoma recall, overall Tumor Sensitivity, or Normal Specificity. Every candidate must be evaluated across the complete safety and calibration hierarchy against the frozen production baseline.

---

## 2. Controlled Experiment Matrix (Experiments A through H)

The following controlled, single-variable experiments are planned:

```
EXPERIMENT PROGRESSION MATRIX:
[Exp A: Production Baseline] (Frozen Reference)
       │
       ├─► [Exp B: Class-Weighted CE] ──► Inverse-frequency loss re-weighting
       ├─► [Exp C: Focal Loss] ─────────► Hard-example mining (gamma = 2.0)
       ├─► [Exp D: Balanced Sampling] ──► WeightedRandomSampler batching
       ├─► [Exp E: Rare Augmentation] ──► Texture-preserving geometric jitter
       │
       ▼ (Best Preprocessing/Loss Selected)
 [Exp F: CNN Backbone Fine-Tuning] ────► Unfreeze EfficientNet stages 6-8
       │
       ▼
 [Exp G: Multimodal Fusion Re-Fit] ────► Retrain 145D linear fusion head
       │
       ▼
 [Exp H: Post-Hoc Calibration] ────────► Temperature & vector scaling (ECE/Brier)
```

### Detailed Experiment Specifications:

#### Experiment A: Production Baseline Reference
- **Architecture:** Frozen EfficientNet-B0 backbone + 145D Log-Linear Geometric Consensus Fusion.
- **Role:** Control group providing authoritative reference metrics on the future dataset.

#### Experiment B: Class-Weighted Cross-Entropy Loss
- **Hypothesis:** Re-weighting the loss function proportional to inverse class frequency ($w_c = N / (C \cdot N_c)$) will counter the $80:1$ majority-class gradient dominance.
- **Control Variable:** Backbone frozen; only the multi-class linear head is trained with weighted cross-entropy.

#### Experiment C: Focal Loss Optimization
- **Hypothesis:** Applying focal loss ($FL(p_t) = -\alpha_t (1 - p_t)^\gamma \log(p_t)$ with $\gamma = 2.0$) will prevent dense easy examples (Normal, Benign) from overwhelming gradient updates while focusing on ambiguous rare cases.
- **Safeguard:** Monitor Osteosarcoma recall closely to prevent the Candidate C regression observed in Experiment 13.

#### Experiment D: Balanced Mini-Batch Sampling
- **Hypothesis:** Constructing training batches using PyTorch `WeightedRandomSampler` such that each 32-image batch contains an expected $\sim 6$ samples of each subtype will stabilize gradient variance.

#### Experiment E: Domain-Specific Rare-Class Augmentation
- **Hypothesis:** Applying targeted, radiologically valid augmentations (subtle trabecular texture jitter, random rotation $\pm 10^\circ$, gentle elastic deformation) exclusively to rare classes will improve spatial invariance.
- **Prohibition:** No synthetic hallucination (GAN/Diffusion) or aggressive distortion.

#### Experiment F: Deep CNN Backbone Fine-Tuning
- **Hypothesis:** Fine-tuning the final two convolutional stages (`features[6]` and `features[7]`, 1280 channels) using a discriminative learning rate ($10^{-5}$ backbone, $10^{-3}$ head) will allow the deep vision model to learn small round cell permeative patterns.

#### Experiment G: Multimodal Fusion Re-Integration
- **Hypothesis:** Re-training the 145D multimodal logistic regression head on the updated deep embeddings and radiomic feature vectors will resolve the external ambiguity suppression observed in `EXT_EW_01`.

#### Experiment H: Post-Hoc Diagnostic Probability Calibration
- **Hypothesis:** Applying temperature scaling ($T^*$) optimized via negative log-likelihood on the validation set will correct the overconfident misclassifications identified in the audit.

---

## 3. Required Multi-Dimensional Evaluation Metrics

Every candidate model must report metrics across five distinct axes:

### Axis 1: Overall Classification Metrics
- Top-1 Accuracy
- Balanced Accuracy (Macro-averaged recall across all 5 classes)
- Macro-F1 Score

### Axis 2: Subtype-Specific Metrics
- Precision, Recall, and F1-score for each class:
  - **Ewing's Sarcoma Recall** (Primary Target)
  - **Chondrosarcoma Recall** (Primary Target)
  - **Osteosarcoma Recall** (Critical Majority Malignancy)
  - **Benign Bone Lesion Recall**
  - **Normal Bone Specificity**

### Axis 3: Clinical Safety Metrics
- **Overall Tumor Sensitivity:** Combined detection of any tumor (Osteo + Ewing + Chondro + Benign vs. Normal).
- **Malignancy Sensitivity:** Detection of high-grade sarcoma (Osteo + Ewing + Chondro vs. Benign + Normal).
- **Catastrophic False Negatives:** Count of Malignant $\to$ Normal Bone predictions.
- **Unnecessary Biopsy Burden:** Count of Normal $\to$ Malignant false alarms.

### Axis 4: Epistemic Calibration & Uncertainty
- **Expected Calibration Error (ECE):** 15-bin reliability diagram calibration error.
- **Brier Score:** Mean squared probability error.
- **Entropy vs. Correctness:** Verification that misclassified cases exhibit higher entropy than correct cases.

### Axis 5: Subgroup Robustness & Generalization
- External unseen robustness cohort recall ($N \ge 50$ per rare class).
- Anatomical site performance (Long bone vs. Flat bone vs. Axial skeleton).
- Patient age performance ($<18$ pediatric vs. $\ge 18$ adult).

---

## 4. Future Acceptance Criteria (Non-Single-Metric Governance)

A model candidate may **ONLY** be accepted into production if it satisfies all of the following hierarchical conditions simultaneously:

```
ACCEPTANCE GATE:
├── 1. Rare-Class Improvement Gate:
│   ├── Ewing's Sarcoma Recall: ≥ 85.0% (on expanded test set N ≥ 15)
│   └── Chondrosarcoma Recall: ≥ 85.0% (on expanded test set N ≥ 15)
│
├── 2. Primary Clinical Safety Gate (Zero-Regression Mandate):
│   ├── Overall Tumor Sensitivity: ≥ 85.13% (Historical locked baseline)
│   ├── Osteosarcoma Recall: ≥ 90.0% (Zero compromise on dominant cancer)
│   └── Catastrophic False Negatives (Tumor → Normal): ≤ 29 cases
│
├── 3. Systemic Diagnostic Gate:
│   ├── Normal Bone Specificity: ≥ 70.0% (Prevent clinical alarm fatigue)
│   ├── Balanced Accuracy: ≥ 85.0%
│   └── Macro-F1 Score: ≥ 0.670
│
└── 4. Calibration & Robustness Gate:
    ├── ECE: ≤ 0.150
    └── External Robustness Set: Must show balanced improvement without collapse
```

> [!WARNING]
> **Prohibited Optimization Behavior:**
> A model candidate that achieves $95\%$ Ewing recall by lowering the malignancy threshold will cause Osteosarcoma recall to drop or normal specificity to collapse to $50\%$. Such candidates must be **immediately rejected**.

---

## 5. External Robustness Cohort Design (Task 8)

In parallel with the future training set, an independent **External Robustness Evaluation Cohort** must be assembled:
- **Sample Target:** $\ge 50$ unique patients per rare class (50 Ewing, 50 Chondrosarcoma, 50 Osteosarcoma, 50 Benign, 50 Normal).
- **Source Isolation:** Procured from completely distinct institutions not present in the training consortium.
- **Absolute Sealing:** This cohort is **never** used for loss calculation, validation early stopping, or threshold calibration. It serves as an uncompromised measure of real-world domain transfer.
