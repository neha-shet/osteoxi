# Experiment 9 — Phase 1: Repository Forensic Audit & Multimodal Fusion Specification
**Document ID:** `outputs/experiment_9/PHASE1_FUSION_FORENSIC_AUDIT.md`  
**Execution Date:** 2026-09-13  
**Repository Source of Truth:** `backend/hybrid_classifier.py`, `backend/radiomics_engine.py`, `backend/deep_backbone.py`  
**Status:** COMPLETED & VERIFIED  

---

## Executive Summary

This forensic audit documents the exact architectural, tensor-dimensional, and mathematical specifications of the multimodal fusion system in OsteoXAI prior to any Experiment 9 experimental modifications. Every quantity, equation, normalization constant, and ad-hoc rule has been extracted directly from the executable code and cached arrays.

---

## 1. Feature Dimension Reconciliation & Taxonomy

### Deep Vision Feature Dimensions:
- **Backbone Architecture:** Native PyTorch EfficientNet-B0 (`models.efficientnet_b0`) with weights from `backend/weights/bone_tumor_efficientnet.pth`.
- **Pooled Layer 3 Conv Features:** `features[8]` output shape $[1280, 7, 7]$ at 224x224 input.
- **Linear Embedding Projection:** $1280 \to 256 \to \text{BatchNorm} \to \text{SiLU} \to \text{Dropout}(0.2) \to 128$.
- **Deep Embedding Dimension:** Exactly **128D** (`deep_embedding`, float32).
- **Deep Multi-Class Probabilities:** Exactly **5D** (`deep_probs` = $\text{softmax}(\mathbf{z}_{multi})$).
  - Note: Sliced into fusion vector scaled by a factor of 2.0 (`deep_probs * 2.0`).
- **Deep Binary Probabilities:** Exactly **2D** (`[P(Normal), P(Tumor)]`).

### Radiomics Feature Dimension Reconciliation (26 vs. 28 Values):
A crucial repository ambiguity was reconciled between 26 and 28 radiomic values:
1. **`RadiomicsEngine.feature_names`:** Contains exactly **26 numerical feature descriptors**:
   - *First-Order Intensity Statistics (8 features, indices 0..7):*
     - `intensity_mean`, `intensity_std`, `intensity_skewness`, `intensity_kurtosis`,
     - `intensity_entropy`, `intensity_p10`, `intensity_p90`, `intensity_range`
   - *GLCM Haralick Texture (6 features, indices 8..13):*
     - `glcm_contrast`, `glcm_dissimilarity`, `glcm_homogeneity`,
     - `glcm_energy`, `glcm_correlation`, `glcm_asm`
   - *Morphological & Boundary Geometry (6 features, indices 14..19):*
     - `lesion_area_ratio`, `lesion_circularity`, `margin_spiculation_index`,
     - `lesion_solidity`, `lesion_eccentricity`, `lesion_convexity`
   - *Bone Oncology Domain Features (6 features, indices 20..25):*
     - `cortical_disruption_index`, `periosteal_reaction_score`,
     - `matrix_mineralization_density`, `zone_of_transition_width`,
     - `trabecular_disorganization_index`, `lytic_to_sclerotic_ratio`
2. **`RadiomicsEngine.extract_features()`:** Returns a Python dictionary containing **28 items**:
   - The 26 float descriptors above, plus **2 boolean metadata flags**:
     - `"localization_available"`: `bool` (`has_focal_lesion`)
     - `"has_focal_lesion"`: `bool` (True if $\sum \text{mask} \ge 50$ pixels)
   - When unit tests (e.g. in `test_system.py`) report `extracted 28 features`, they are asserting `len(features_dict) == 28`.
3. **`vector_from_features()`:** Returns an ordered numerical vector of exactly **26 float32 values**.
4. **Multimodal Fusion Slicing:**
   - In `backend/hybrid_classifier.py` (line 388), the fusion head slices:
     $$\mathbf{r}_{oncology} = \text{radiomics\_vec}[14:26]$$
   - It selects **exactly 12 features** (the 6 morphological geometry features + the 6 bone oncology domain features).
   - The first 14 features (8 intensity statistics + 6 GLCM texture metrics) are discarded and NOT fed into the baseline multimodal head!

### Complete Fusion Feature Vector Layout (145D Total):
$$\mathbf{x}_{145} = \big[ \underbrace{\mathbf{e}_{0..127}}_{128\text{D Deep Embedding}},\; \underbrace{2 \cdot \mathbf{p}_{128..132}}_{5\text{D Scaled Visual Probs}},\; \underbrace{\mathbf{r}_{133..144}}_{12\text{D Sliced Radiomics}} \big]$$

The 12 radiomic features entering the fusion head map to vector indices as follows:
- Index 133: `lesion_area_ratio`
- Index 134: `lesion_circularity`
- Index 135: `margin_spiculation_index`
- Index 136: `lesion_solidity`
- Index 137: `lesion_eccentricity`
- Index 138: `lesion_convexity`
- Index 139: `cortical_disruption_index`
- Index 140: `periosteal_reaction_score`
- Index 141: `matrix_mineralization_density`
- Index 142: `zone_of_transition_width`
- Index 143: `trabecular_disorganization_index`
- Index 144: `lytic_to_sclerotic_ratio`

---

## 2. Mathematical Pipeline of the Current Production Classifier

```mermaid
flowchart LR
    img[Input X-ray] --> effnet[EfficientNet-B0 Backbone]
    img --> rad_eng[Radiomics Engine]

    effnet --> emb[128D Embedding]
    effnet --> deep_p[5D Multi Probs]
    effnet --> deep_b[2D Binary Probs]

    rad_eng --> rad12[12D Oncology Features]

    emb & deep_p & rad12 --> concat[145D Concat Vector]
    concat --> zscore[Z-Score Norm & Clip -4, +4]
    zscore --> f_head[Linear Head W 5x145 + b]
    f_head --> f_probs[Fusion Softmax Probs]

    deep_p & f_probs --> geom[Log-Linear Geometric Ensemble 50/50]
    geom --> anchor{Ad-hoc Normal Anchor?}
    anchor -- Yes --> boost[log_probs 4 += 1.5]
    anchor -- No --> norm[Softmax Renormalize]
    boost --> norm
    norm --> final_pred[Final Class & MSTS Stage]
```

### Mathematical Formulation:
1. **Z-Score Normalization with Outlier Clamping:**
   $$\tilde{\mathbf{x}} = \text{clip}\left( \frac{\mathbf{x}_{145} - \boldsymbol{\mu}_{fusion}}{\boldsymbol{\sigma}_{fusion} + 10^{-6}},\; -4.0,\; 4.0 \right)$$
   where $\boldsymbol{\mu}_{fusion}$ and $\boldsymbol{\sigma}_{fusion}$ are static 145D arrays stored in `HybridClassifier.__init__`.
2. **Linear Fusion Classification Head:**
   $$\mathbf{z}_{fusion} = \mathbf{W}_{5 \times 145} \tilde{\mathbf{x}} + \mathbf{b}_5$$
   $$\mathbf{p}_{fusion} = \text{softmax}\left(\frac{\mathbf{z}_{fusion}}{T}\right),\quad T = 1.0$$
3. **Log-Linear Geometric Consensus Ensemble:**
   $$\ln \mathbf{p}_{consensus} = 0.50 \ln\left(\max(\mathbf{p}_{deep}, 10^{-7})\right) + 0.50 \ln\left(\max(\mathbf{p}_{fusion}, 10^{-7})\right)$$
4. **Ad-Hoc Normal Bone Anchoring Rule:**
   $$\text{If } P_{deep}(\text{Normal}) \ge 0.50 \;\text{ AND }\; P_{deep, 4} \ge P_{deep, 3} \;\text{ AND }\; P_{deep, 4} \ge 0.25:$$
   $$\ln p_{consensus, 4} \longleftarrow \ln p_{consensus, 4} + 1.5$$
5. **Final Diagnostic Probabilities:**
   $$\mathbf{p}_{final} = \frac{\exp(\ln \mathbf{p}_{consensus} - \max(\ln \mathbf{p}_{consensus}))}{\sum_{i=0}^4 \exp(\ln p_{consensus, i} - \max(\ln \mathbf{p}_{consensus}))}$$

---

## 3. Project Class Taxonomy & Verified Malignancy Definition

The exact verified class ordering across the repository is:
- **Class Index 0:** `Osteosarcoma` (Malignant primary bone sarcoma)
- **Class Index 1:** `Ewing's Sarcoma` (Malignant small round cell tumor)
- **Class Index 2:** `Chondrosarcoma` (Malignant cartilage-forming tumor)
- **Class Index 3:** `Benign Bone Lesion` (Non-malignant tumor: Osteochondroma, Enchondroma, NOF, GCT, UBC)
- **Class Index 4:** `Normal Bone` (Healthy physiological bone architecture)

### Verified Clinical Malignancy Definition:
In compliance with orthopedic oncology classification standards (MSTS staging):
$$P_{vision}(\text{Malignant}) \equiv P(\text{Osteosarcoma}) + P(\text{Ewing's Sarcoma}) + P(\text{Chondrosarcoma}) = p_0 + p_1 + p_2$$
- Benign Bone Lesion ($p_3$) is non-malignant neoplasm.
- Normal Bone ($p_4$) is non-neoplastic tissue.

---

## 4. Pathologies & Vulnerabilities in Current Baseline Fusion

1. **Vulnerability 1: Uncalibrated Linear Negative Weights Override Deep Vision**
   - The linear head $\mathbf{W}_{5 \times 145}$ assigns uncalibrated weights to radiomic features.
   - For example, if `cortical_disruption_index` (col 139) is low because the ROI missed the cortex, the negative weight contribution directly depresses the logit for Osteosarcoma ($z_0$), allowing the fusion head to downgrade a 95% deep visual Osteosarcoma prediction to Benign or Normal.
2. **Vulnerability 2: No Feature Reliability Masking**
   - Degenerate features with zero information (e.g. `periosteal_reaction_score` stuck at 0.1000) are normalized and multiplied by linear weights as if they were genuine signals.
3. **Vulnerability 3: Mask Invariance Failure on Normal Bone**
   - In healthy normal bone, `RadiomicsEngine` forces an ROI on the highest-gradient normal cortical edge. Intact normal cortex produces high gradient variance, yielding `cortical_disruption_index = 0.898`, which injects false-positive malignancy evidence into normal scans.
4. **Vulnerability 4: Reliance on the Ad-Hoc Rule (`log_probs[4] += 1.5`)**
   - To counteract the false-positive radiomics on normal bone, the baseline pipeline hardcodes `log_probs[4] += 1.5` (an empirical $e^{1.5} \approx 4.48\times$ odds multiplier).
   - This rule masks the underlying radiomics defect but creates threshold brittleness and risks suppressing subtle true tumors.
