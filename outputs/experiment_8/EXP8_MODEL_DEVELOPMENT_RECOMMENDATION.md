# Experiment 8: Model Development Recommendation & Strategic Roadmap
**Document ID:** `outputs/experiment_8/EXP8_MODEL_DEVELOPMENT_RECOMMENDATION.md`  
**Execution Date:** 2026-09-12  
**Decision Status:** PRODUCTION DECISION = KEEP BASELINE (LOCKED & ACTIVE)  
**Formal Architecture Recommendation:** STRICTLY OPTION C (BAYESIAN MULTIMODAL FUSION REDESIGN & FEATURE RELIABILITY GATING)  

---

## Executive Production Decision

$$\mathbf{PRODUCTION\;DECISION\;=\;KEEP\;BASELINE}$$

1. **Production Checkpoint Preserved:**
   `backend/weights/bone_tumor_efficientnet.pth` remains the active production model. It will NOT be replaced, overwritten, or modified.
2. **Locked Test Split Preserved:**
   `outputs/splits/test_split_LOCKED.csv` remains strictly untouched. No locked-test data was or will be used for model selection, threshold tuning, or hyperparameter derivation.
3. **Feature Suite Intact:**
   All 26 numerical radiomics features and the entire explainability suite (Grad-CAM, Grad-CAM++, Saliency, SHAP, LIME, counterfactuals) remain active and unpruned in production.

---

## 1. Formal Architectural Recommendation

We formally recommend **strictly ONE** highest-impact technical direction:

$$\mathbf{OPTION\;C:\;IMPROVE\;RADIOMIC\;RELIABILITY\;HANDLING\;\&\;BAYESIAN\;FUSION\;REDESIGN}$$

### Comparative Analysis of Candidate Directions:

| Candidate Architecture Option | Empirical Evidence & Viability | Strategic Assessment |
| :--- | :--- | :--- |
| **Option A: Fix Lesion Localization Alone** *(Supervised YOLO/nnU-Net)* | **EMPIRICALLY REFUTED BY PHASE 9 ABLATION**<br>The Ground-Truth ROI Diagnostic Oracle (Configuration B) demonstrated that feeding 100% perfect clinician lesion contours to the current radiomics/fusion head **drops overall accuracy by 3.36%** (75.52% $\\to$ 72.16%) and **increases Tumor $\\to$ Normal misclassifications from 38 to 57 (+19 missed tumors)**. Perfect localization with flawed feature extractors and uncalibrated linear fusion actively harms clinical diagnosis. | **REJECTED AS A PRIMARY SOLUTION** |
| **Option B: Pure Deep Learning** *(Discard Radiomics Completely)* | **SACRIFICES CLINICAL XAI & REGULATORY COMPLIANCE**<br>While Configuration D (Vision-Only) achieved the highest accuracy (77.58%) and 100% Osteosarcoma Recall (37/37 cases), discarding handcrafted radiomics eliminates quantitative Lodwick/Mirra grading, cortical disruption quantification, and mineralization metrics demanded by orthopedic oncology teams and regulatory audit standards. | **REJECTED AS A PRIMARY SOLUTION** |
| **Option C: Bayesian Reliability-Gated Multimodal Fusion** | **DIRECTLY RESOLVES THE ROOT CAUSE IDENTIFIED IN EXPS 6, 7, & 8**<br>Forensic analysis proved that Osteosarcoma suppression occurs when uninformative or degenerate radiomics features (such as `periosteal_reaction_score` pinned at 0.1000 or spurious `cortical_disruption`) penalize high-confidence deep visual evidence through uncalibrated linear fusion weights. Redesigning the fusion head to dynamically weight evidence by feature reliability preserves full clinical explainability while guaranteeing that vision recall cannot be degraded. | **FORMALLY RECOMMENDED (WINNER)** |
| **Option D: Uncontrolled Hybrid** *(Ad-hoc rules & patches)* | **REJECTED FOR LACK OF GENERALIZATION**<br>Ad-hoc overrides (such as `log_probs[4] += 1.5`) create severe threshold brittleness and fail to address underlying mathematical pathologies. | **REJECTED** |

---

## 2. Technical Blueprint for Option C Remediation

The future model training pass under Option C must follow four non-negotiable architectural mandates:

### Mandate 1: Algorithmic Redefinition of Degenerate Feature Extractors
- **`periosteal_reaction_score` Fix:**
  - *Current Flaw:* Samples Gabor energy *inside* the lesion mask, collapsing to a constant $0.1000$ floor across 100% of cases.
  - *Required Fix:* Must evaluate radial gradient divergence and laminated intensity bands in the **subperiosteal zone outside the cortical bone silhouette** (within a 15-pixel dilated exterior ring).
- **`cortical_disruption_index` Fix:**
  - *Current Flaw:* Uses gradient variance along a dilated contour, falsely flagging healthy intact cortex as disrupted (averaging 0.898 in Normal Bone vs 0.833 in Osteosarcoma).
  - *Required Fix:* Must measure **tangential boundary contour continuity** and detect step-off discontinuities along the outer cortex.

### Mandate 2: Anatomical Prior Gating
- If the deep vision binary head predicts Normal Bone with probability $\\ge 0.50$, the radiomics engine must NOT force an arbitrary ROI onto normal bone.
- In healthy anatomy, lesion radiomics must be mathematically zeroed out or routed through a dedicated normal bone reference template, preventing false-positive cortical disruption evidence from polluting the classifier.

### Mandate 3: Uncertainty-Weighted / Bayesian Multimodal Fusion Head
- Replace the uncalibrated linear concatenation layer:
  $$\\mathbf{z} = \\mathbf{W} [\\mathbf{v}_{128}, \\mathbf{p}_{5}, \\mathbf{p}_{2}, \\mathbf{r}_{26}] + \\mathbf{b}$$
- Implement a **Gated Multimodal Unit (GMU)** with reliability attention:
  $$\\mathbf{h}_{fusion} = \\mathbf{z}_{vision} \\odot \\sigma(\\mathbf{W}_{gate} \\mathbf{z}_{vision}) + \\mathbf{z}_{rad} \\odot [\\mathbf{r}_{reliability} \\odot \\sigma(\\mathbf{W}_{rad} \\mathbf{z}_{rad})]$$
  where $\\mathbf{r}_{reliability} \\in [0, 1]^{26}$ is derived strictly from training set signal-to-noise ratio.
- **Safety Invariant:** When $\\text{Prob}_{vision}(\\text{Malignant}) > 0.80$, the gating mechanism must clamp the maximum negative penalty from radiomics to $\\le 0.05$, guaranteeing that deep visual malignancy evidence cannot be catastrophically vetoed.

### Mandate 4: Training & Validation Separation
- All feature normalizers, reliability weights, and fusion gating parameters must be derived **strictly from `train_split.csv`**.
- The locked test split (`outputs/splits/test_split_LOCKED.csv`) remains locked and un-evaluated until the candidate model architecture is completely frozen.

---

## 3. Summary of Experiment 8 Milestones

```mermaid
flowchart TD
    E8[Experiment 8: Lesion Localization & Radiomics Integrity Audit] --> P1[Phase 1: Mathematical Pipeline & Dataflow Trace]
    E8 --> P2[Phases 2-4: Quantitative Benchmark against 1,867 Clinician Annotations]
    E8 --> P3[Phase 5: Forensic Trace of Lost Osteosarcoma Cases]
    E8 --> P4[Phase 6: 10-Transform Radiomics ROI Sensitivity Audit]
    E8 --> P5[Phase 7: Localization vs Classification Correlation]
    E8 --> P6[Phase 9: 4-Configuration Localization Ablation Study]

    P2 --> R1[Auto ROI: 2.04% Mean IoU, 94.8% Failure Rate]
    P4 --> R2[Periosteal Score Floor Collapse & Cortical Disruption Artifact]
    P5 --> R3[IoU vs Accuracy Correlation Not Statistically Significant]
    P6 --> R4[GT Oracle Drops Accuracy by 3.36% / Vision-Only Achieves 100% OS Recall]

    R1 & R2 & R3 & R4 --> DEC[FINAL RECOMMENDATION: OPTION C - Bayesian Multimodal Fusion Redesign]
    DEC --> PROD[PRODUCTION DECISION: KEEP BASELINE LOCKED]
```

---

## Final Certification
- **Production Baseline Status:** ACTIVE & LOCKED (`backend/weights/bone_tumor_efficientnet.pth`)
- **Locked Test Split Status:** UNTOUCHED (`outputs/splits/test_split_LOCKED.csv`)
- **Scientific Conclusion:** Confirmed that lesion localization is not the primary bottleneck; multimodal fusion reliability gating is the mandated path forward.
