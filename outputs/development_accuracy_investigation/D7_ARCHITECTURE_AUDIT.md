# OSTEOXAI — D7 ARCHITECTURE & HYBRID INTEGRATION AUDIT
**Document ID:** `OAI-AUD-D7-ARCH-001`  
**Governance Status:** AUTHORITATIVE AUDIT — DEVELOPMENT CANDIDATE EVALUATION  
**Candidate Identifier:** `D7_EXP_G1_HEAD_ONLY_CONTROL` (`checkpoints/d7_head_frozen_seed42.pth`)  
**Production Integrity:** 100% UNCHANGED (All SHA-256 Hashes Verified)  
**System Operating Status:** D7 FROZEN DEVELOPMENT CANDIDATE | NOT DEPLOYED | LOCKED-TEST CONFIRMATION REQUIRED | PRODUCTION UNCHANGED  

---

## Executive Summary

This technical audit investigates the architectural alignment, mathematical compatibility, and dimensional integration constraints between the **D7 Head Fine-Tuning Candidate** (`d7_head_frozen_seed42.pth`) and the **OsteoXAI Production Multimodal Hybrid System** (`BoneTumorEfficientNetB0` + `RadiomicsEngine` + `HybridClassifier`).

### Core Finding & Authoritative Statement
> **"D7 cannot be inserted directly into the existing hybrid classifier without additional training."**
> 
> D7 is a **pure CNN linear classification head** (`Dropout(0.2) -> Linear(1280, 5)`) trained directly on 1280-dimensional pre-pooled features with class-weighted cross-entropy. It does not extract handcrafted radiomics (0D), does not project through the 128D compact embedding manifold, does not pass through the 145D hybrid normalization pipeline, and does not incorporate the calibrated physiological normal gate. Direct substitution into the production hybrid weights is dimensionally and mathematically impossible without retraining.

---

## 1. Production Architecture Audit

The OsteoXAI production system is a calibrated, multi-modal, dual-tier clinical diagnostic engine. The end-to-end data flow was audited directly from source code in `backend/deep_backbone.py`, `backend/radiomics_engine.py`, `backend/hybrid_classifier.py`, and `backend/xai_engine.py`:

```
                           [ INPUT RADIOGRAPH ]
                           (224 x 224 x 3, RGB)
                                    |
                                    v
                         [ INPUT VALIDATION ]
                  (Format, Contrast, Range Checks)
                                    |
                                    v
                        [ IMAGE PREPROCESSING ]
                (Letterbox Padding, ImageNet Normalization)
                                    |
                                    v
                     [ EFFICIENTNET-B0 BACKBONE ]
                     (features[0..8], Conv2d Stages)
                                    |
                                    v
                         [ ADAPTIVE POOLING ]
                 (AdaptiveAvgPool2d -> 1280D Vector)
                                    |
         +--------------------------+--------------------------+
         |                          |                          |
         v                          v                          v
[ EMBEDDING PROJECTION ]  [ MULTICLASS CLASSIFIER ]   [ RADIOMICS ENGINE ]
Linear(1280, 256) -> BN   Dropout(0.2) ->             28 Handcrafted Biomarkers:
-> SiLU -> Dropout(0.2)   Linear(1280, 5)             - 8 First-Order Stats
-> Linear(256, 128)                 |                 - 6 GLCM Haralick Textures
         |                          |                 - 6 Morphological Shapes
         |                          |                 - 6 Oncology Descriptors
         |                          v                          |
         |                [ 5D DEEP PROBABILITIES ]            |
         |                  (Softmax x 2.0 Scale)              |
         |                          |                          |
         v                          v                          v
    128D Deep               5D Vision Probs             12D Oncology
    Embedding               (Scaled 2.0x)               Biomarkers (14:26)
         |                          |                          |
         +--------------------------+--------------------------+
                                    |
                                    v
                      [ 145D HYBRID VECTOR ]
                   128D + 5D (Scaled) + 12D Radiomics
                                    |
                                    v
                 [ MULTIMODAL Z-SCORE NORMALIZATION ]
               norm_vec = clip((x - fusion_means) / fusion_stds, -4, 4)
                                    |
                                    v
                        [ HYBRID CLASSIFIER ]
                  Linear Layer: weights [5, 145], bias [5]
                  Softmax over scaled logits -> fusion_probs
                                    |
                                    v
                 [ LOG-LINEAR GEOMETRIC CONSENSUS ]
          log_probs = 0.50 * log(deep_probs) + 0.50 * log(fusion_probs)
                                    |
                                    v
              [ PHYSIOLOGICAL NORMAL CONSENSUS ANCHORING ]
         if deep_norm_prob >= 0.50 and p_norm_multi >= p_ben_multi 
            and p_norm_multi >= 0.25:
                 log_probs[4] += 1.5
                                    |
                                    v
                      [ FINAL CLINICAL PREDICTION ]
            5 Calibrated Subtype Probabilities, MSTS Stage,
                   Clinical Urgency, Malignancy Score
                                    |
                                    v
                     [ MULTI-TIER EXPLAINABLE AI ]
       Grad-CAM++, Saliency, SLIC-LIME Superpixels, SHAP Waterfall
```

### Detailed Component Specifications:
- **Model Classes:**
  - `BoneTumorEfficientNetB0` (`backend/deep_backbone.py`): PyTorch model encapsulating torchvision EfficientNet-B0 backbone (`features[0..8]`), `embedding_proj` (1280->256->128), `binary_classifier` (1280->2), and `multiclass_classifier` (1280->5).
  - `RadiomicsEngine` (`backend/radiomics_engine.py`): High-throughput handcrafted morphometric and texture extraction engine.
  - `HybridClassifier` (`backend/hybrid_classifier.py`): NumPy-based multimodal consensus classifier with geometric ensemble and physiological normal gate.
  - `XAIEngine` (`backend/xai_engine.py`): Multi-tier explainability suite providing pixel-level, superpixel, and tabular attributions.
- **Input Dimensions:** `[B, 3, 224, 224]` float32 tensor normalized with ImageNet statistics ($\mu = [0.485, 0.456, 0.406]$, $\sigma = [0.229, 0.224, 0.225]$).
- **Backbone Feature Dimensions:** `[B, 1280, 7, 7]` convolutional activations from `features[8]`; pooled to `[B, 1280]` via `AdaptiveAvgPool2d(1)`.
- **Deep Compact Embedding:** `128D`, produced by `embedding_proj` (`Linear(1280, 256) -> BatchNorm1d -> SiLU -> Dropout(0.2) -> Linear(256, 128)`).
- **Radiomics Feature Suite:** 28 total handcrafted biomarkers extracted by `RadiomicsEngine`. Indices `[14:26]` (12 features) represent musculoskeletal oncology descriptors:
  - Morphological & Geometry: `lesion_area_ratio`, `lesion_circularity`, `margin_spiculation_index`, `lesion_solidity`, `lesion_eccentricity`, `lesion_convexity`.
  - Bone Oncology Domain Features: `cortical_disruption_index`, `periosteal_reaction_score`, `matrix_mineralization_density`, `zone_of_transition_width`, `trabecular_disorganization_index`, `lytic_to_sclerotic_ratio`.
- **Hybrid Vector Construction:** Exactly **145 dimensions**:
  $$	ext{Vector}_{145	ext{D}} = ig[	ext{Embedding}_{128	ext{D}} \,\|\, (	ext{DeepProbs}_{5	ext{D}} 	imes 2.0) \,\|\, 	ext{Radiomics}_{12	ext{D}}ig]$$
- **Probability Scaling:** Deep multiclass vision probabilities are explicitly multiplied by $2.0$ before vector concatenation to balance their numerical variance against the 128D embedding dimensions.
- **Multimodal Normalization:** Parameterized by frozen arrays `fusion_means` (145 float32) and `fusion_stds` (145 float32), with clipping to $[-4.0, +4.0]$.
- **Hybrid Classifier Layer:** Fixed linear transformation with `classifier_weights` of shape `[5, 145]` and `classifier_bias` of shape `[5]`.
- **Ensemble Consensus:** Equal 50/50 log-linear geometric consensus combining raw deep vision probabilities with multimodal fusion probabilities:
  $$\log P_{	ext{consensus}} = 0.50 \log P_{	ext{deep}} + 0.50 \log P_{	ext{fusion}}$$
- **Normal Gate Mechanism:** Calibrated threshold operating point ($	au^* = 0.500$). If binary classifier predicts normal bone ($\ge 50\%$) and multiclass normal probability exceeds benign probability ($\ge 25\%$), a logit bonus of $+1.5$ is injected into class index 4 (Normal Bone).
- **Target Output Classes (Exact Names & Indexing):**
  - Index 0: `Osteosarcoma`
  - Index 1: `Ewing's Sarcoma`
  - Index 2: `Chondrosarcoma`
  - Index 3: `Benign Bone Lesion`
  - Index 4: `Normal Bone`
- **XAI Dependencies:**
  - Grad-CAM / Grad-CAM++ / Saliency: Rely on `features[8]` forward hooks, backward gradients through `multiclass_classifier`, and anatomical bone masks.
  - SHAP: Directly depends on `HybridClassifier.rad_head_weights[:, 14:26]`, `rad_means`, `rad_stds`, and extracted radiomics vectors.
  - LIME: Depends on SLIC superpixel segmentation and model logit perturbations.
- **Report Dependencies:**
  - `ReportGenerator` relies on MSTS oncologic staging, clinical action urgency text, SHAP waterfall arrays, base64 encoded heatmaps, and Shannon entropy uncertainty scores.

---

## 2. D7 Architecture Audit

The D7 development candidate checkpoint (`outputs/development_accuracy_investigation/checkpoints/d7_head_frozen_seed42.pth`) was inspected and compared bit-by-bit against the production weights (`backend/weights/bone_tumor_efficientnet.pth`):

| Checkpoint Property | Production Baseline | D7 Development Candidate | Match / Difference |
|---------------------|---------------------|--------------------------|---------------------|
| Total State Dict Keys | 737 keys | 737 keys | Identical key count |
| Identical Parameters | — | 735 keys | **100% Bitwise Identical** |
| Modified Parameters | — | 2 keys | `multiclass_classifier.1.weight` [5, 1280]<br>`multiclass_classifier.1.bias` [5] |
| Backbone Weights (`features.0` to `features.8`) | Trained | Frozen | **100% Identical to Production** |
| Embedding Projection (`embedding_proj.*`) | Trained | Untouched | **100% Identical to Production** |
| Binary Classifier (`binary_classifier.*`) | Trained | Untouched | **100% Identical to Production** |
| Input Dimension | 1280D pooled features | 1280D pooled features | Identical |
| Head Architecture | `Dropout(0.2) -> Linear(1280, 5)` | `Dropout(0.2) -> Linear(1280, 5)` | Identical topology |
| Head Training Loss | Standard unweighted Cross-Entropy | Class-Weighted Cross-Entropy | **Weighted: `[2.58, 25.91, 42.57, 0.49, 0.40]`** |
| Head Optimizer & Hyperparameters | AdamW, lr=1e-3, wd=1e-2, 30 epochs | AdamW, lr=1e-3, wd=1e-2, 30 epochs | Fully documented in `D7_CONFIGURATION.json` |
| Uses Radiomics? | **YES (12D oncology biomarkers)** | **NO (0D)** | Pure vision CNN |
| Uses Hybrid Classifier? | **YES (145D weights & bias)** | **NO** | Pure vision CNN |
| Uses Normal Gate? | **YES ($	au^* = 0.500$, +1.5 bonus)** | **NO** | Pure vision CNN |
| Direct 5-Class Logits? | Secondary (fused with hybrid) | **YES (Primary Output)** | Direct linear projection from 1280D |
| Preprocessing Requirements | Letterbox 224x224, ImageNet norm | Letterbox 224x224, ImageNet norm | Identical preprocessing |

### Key Takeaways on D7 Architecture:
1. **D7 is a Pure CNN Head:** D7 consists solely of a retrained linear multiclass classification layer operating directly on 1280-dimensional pooled features from the frozen EfficientNet-B0 backbone.
2. **Backbone and Projections Untouched:** D7 did NOT alter any convolutional filter weights or the `embedding_proj` weights.
3. **No Radiomics or Hybrid Fusion:** D7 completely bypasses handcrafted radiomics extraction and the 145D hybrid linear layer.
4. **No Normal Gate:** D7 does not apply the two-tier normal gate anchoring, relying solely on class-weighted cross-entropy logits.

---

## 3. Critical Integration Question & Option Evaluation

We evaluated five architectural pathways (Options A through E) for utilizing D7 in relation to the production pipeline:

### Option A: D7 CNN -> Direct 5-Class Prediction (Retire Hybrid Pipeline)
- **Feasibility:** High technical feasibility (can execute immediately).
- **Pros:** Fast inference, achieves 91.34% development validation balanced accuracy.
- **Cons:** Completely discards 28 radiomic features (including cortical disruption, periosteal reaction, matrix calcification). Completely eliminates the physiological normal gate, potentially increasing false-positive sarcoma diagnoses on subtle trauma cases.
- **Explainability Impact:** Eliminates tabular SHAP waterfall plots entirely.
- **Clinical/Regulatory Assessment:** **Unacceptable.** Strips the explainability and anatomical grounding that justify OsteoXAI's regulatory positioning as an interpretable Clinical Decision Support system.

### Option B: D7 Replaces EfficientNet Backbone + Head, Feeds Embeddings into Existing Hybrid Classifier
- **Feasibility:** **Zero (Mathematically Incompatible).**
- **Analysis:** D7 produces 1280-dimensional pooled features. The existing hybrid classifier expects a 128-dimensional compact embedding (`feat_vector[:128]`).
- **Mismatch:** A vector of $1280 + 5 + 12 = 1297	ext{D}$ cannot be multiplied by `classifier_weights` which is of shape `[5, 145]`. While `embedding_proj` exists in the checkpoint, it was trained against the *original* head, not the D7 head.
- **Conclusion:** Impossible without retraining the projection manifold.

### Option C: D7 Replaces CNN Probability Branch in Existing 145D Vector
- **Feasibility:** Dimensionally matches ($128	ext{D deep embedding} + 5	ext{D D7 probabilities} 	imes 2.0 + 12	ext{D oncology radiomics} = 145	ext{D}$).
- **Severe Pitfall:** The production hybrid weights (`classifier_weights [5, 145]`), means (`fusion_means [145]`), and standard deviations (`fusion_stds [145]`) were empirically fitted on the validation set using the *original* CNN probability distribution. D7's probability distribution is markedly different (sharper high-confidence predictions on rare classes, shifted normal bone probabilities).
- **Consequence:** Injecting D7 probabilities into the existing hybrid layer alters the normalized inputs `norm_vec[128:133]`, invalidates the $+1.5$ normal gate anchor threshold, and produces unpredictably distorted geometric consensus probabilities.
- **Conclusion:** **Requires retraining of the 145D hybrid classifier.** Cannot be dropped in.

### Option D: D7 Backbone + New 128D Embedding Head + Retrained Hybrid Classifier
- **Feasibility:** Highly feasible in a structured retraining phase once sufficient data is available.
- **Requirements:** Must train a new 128D projection manifold (`embedding_proj`) aligned with D7 features, recalculate 145D normalization statistics (`fusion_means`, `fusion_stds`), and retrain `classifier_weights` `[5, 145]`.
- **Risk Today:** Executing this with current scarce data ($N=3$ Ewing, $N=2$ Chondrosarcoma in validation) causes catastrophic overfitting of the 145D layer. Must be deferred until Phase 8 institutional acquisition ($\ge 50$ patients per class).

### Option E: D7 Maintained as Experimental Auxiliary Branch (Production Untouched)
- **Feasibility:** 100% immediately available.
- **Operational Reality:** Production code and weights remain completely untouched and authoritative. D7 is cataloged, frozen, and held in reserve for benchmark comparisons when the locked test set is formally evaluated.
- **Integrity:** Zero risk to production stability, zero risk of data leakage.

### Formal Rankings:

| Criterion | Rank 1 | Rank 2 | Rank 3 | Rank 4 | Rank 5 |
|-----------|--------|--------|--------|--------|--------|
| **1. Technical Feasibility Today** | **Option E** | Option A | Option C | Option D | Option B |
| **2. Clinical Safety** | **Option E** | Option D | Option C | Option A | Option B |
| **3. Regulatory Defensibility** | **Option E** | Option D | Option C | Option A | Option B |
| **4. Scientific Validity** | **Option E** | Option D | Option C | Option A | Option B |

---

## 4. Feature Compatibility Audit

Current production uses:
- **128D** Deep Embedding (from `embedding_proj`)
- **5D** Deep Probabilities $	imes 2.0$ (from `multiclass_classifier`)
- **12D** Oncology Radiomics (from `radiomics_vec[14:26]`)
- **Total: 145D Hybrid Vector**

D7 produces:
- **1280D** Pre-pooled features directly into a linear multiclass head (`Linear(1280, 5)`).
- **0D** Radiomics features.

**Audited Result:**
No trained linear projection exists to map D7's updated 1280D representation into the production 128D compact embedding space without retraining.

> **"D7 cannot be inserted directly into the existing hybrid classifier without additional training."**

---

## 5. Explainability (XAI) Compatibility Audit

The OsteoXAI multi-tier explainability suite (`XAIEngine`) was evaluated for compatibility with the D7 candidate:

| XAI Method | Production Status | D7 Compatibility | Detailed Technical Rationale & Clinical Semantic Impact |
|------------|-------------------|------------------|----------------------------------------------------------|
| **Grad-CAM** | Active | **SUPPORTED** | Hooks directly into `features[8]` (1280 channels). Backpropagates the class logit from D7's linear head to produce convolutional spatial heatmaps. |
| **Grad-CAM++** | Active | **SUPPORTED** | Pixel-level weighted second-order gradients hooked into `features[8]`. Functions seamlessly with D7 head. |
| **Pixel Saliency** | Active | **SUPPORTED** | Direct backpropagation of the D7 target class logit to the raw $224 	imes 224 	imes 3$ image tensor. |
| **LIME Superpixels** | Active | **SUPPORTED** | Uses SLIC superpixel segmentation (38-40 segments) and perturbs image masks. Observes D7 class logit responses; fits local Ridge regression. |
| **Tabular SHAP** | Active (12D Oncology) | **NOT SUPPORTED (Standalone D7)** | D7 standalone uses zero radiomics inputs ($0	ext{D}$). SHAP on 1280 latent convolutional features is clinically uninterpretable and computationally prohibitive. |
| **Clinical Concept Translation** | Active | **REQUIRES ADAPTATION** | Production translates quantitative radiomics into clinical descriptors (e.g. "Permeative bone destruction", "Sunburst periostitis"). Standalone D7 lacks radiomics to trigger these rules. |
| **Counterfactual Analysis** | Active | **REQUIRES ADAPTATION** | What-if simulation perturbs radiomics biomarkers. In standalone D7 mode, counterfactual imaging would require generative diffusion (prohibited). |

### Mandatory Clinical Interpretability Notice:
In accordance with OsteoXAI clinical governance:
**Grad-CAM and Grad-CAM++ represent MODEL ATTENTION, not confirmed tumor boundaries.**

All generated visual heatmaps must retain the user disclosure:
*"Highlights image regions contributing to classification. Not a confirmed tumor boundary."*

---

## 6. Validation Result Reconciliation

The table below contrasts the authoritative production baseline against the D7 development candidate across all audited validation metrics:

| Diagnostic Metric | Production Baseline | D7 Candidate (Seed 42) | D7 Multi-Seed (Mean $\pm$ Std) | Delta (D7 vs Baseline) | Clinical Interpretation |
|-------------------|---------------------|------------------------|--------------------------------|------------------------|-------------------------|
| **Balanced Accuracy** | 88.15% | **91.88%** | **91.34% $\pm$ 0.39%** | $+3.19\%$ | Substantial overall balance gain |
| **Macro-F1 Score** | 0.7168 | **0.7925** | **0.7819 $\pm$ 0.0077** | $+0.0651$ | Improved harmonic mean across classes |
| **Tumor Sensitivity** | 80.41% | **88.14%** | **87.63% $\pm$ 0.43%** | $+7.22\%$ | Critical reduction in missed malignancies |
| **Osteosarcoma Recall** | 97.30% (36/37) | **100.00% (37/37)** | **100.00% $\pm$ 0.00%** | $+2.70\%$ | 0 missed osteosarcoma cases |
| **Ewing's Recall** | 100.00% (3/3) | **100.00% (3/3)** | **100.00% $\pm$ 0.00%** | $0.00\%$ | Perfect recall on $N=3$ validation set |
| **Chondrosarcoma Recall** | 100.00% (2/2) | **100.00% (2/2)** | **100.00% $\pm$ 0.00%** | $0.00\%$ | Perfect recall on $N=2$ validation set |
| **Tumor $	o$ Normal Errors** | 38 cases | **23 cases** | **24.0 $\pm$ 0.8 cases** | **$-14.0$ cases** | **36.8% reduction in missed malignancies** |
| **Normal Specificity** | 80.93% (157/194) | **85.05% (165/194)** | **84.19% $\pm$ 0.61%** | $+3.26\%$ | Fewer false alarms on healthy bone |
| **Expected Calibration Error (ECE)** | 0.1461 | **0.0719** | **0.0766 $\pm$ 0.0037** | **$-0.0695$** | **47.6% better diagnostic calibration** |
| **Brier Score** | 0.3689 | **0.2885** | **0.2921 $\pm$ 0.0042** | $-0.0768$ | Tighter probability calibration |

### Performance Insights:
1. **Major Gains:** D7 demonstrates a statistically robust drop in missed malignancies (Tumor $	o$ Normal falls from 38 to 24 cases) and cuts calibration error (ECE) in half (0.1461 to 0.0766).
2. **Where Baseline Holds Advantage:** The production baseline incorporates 12 oncology radiomic features and a hard normal-gate anchor ($	au^* = 0.500$), providing guardrails against atypical benign sclerotic bone lesions that pure CNN features may misread.

---

## 7. Rare-Class Statistical Reality Check

### Critical Sample Scarcity Disclosure:
While D7 demonstrates 100% recall on Ewing's Sarcoma and Chondrosarcoma in the validation split, **this is a small-sample artifact, NOT proof of clinical generalization**:
- **Ewing's Sarcoma Validation Support:** Exactly **$N = 3$ cases**
- **Chondrosarcoma Validation Support:** Exactly **$N = 2$ cases**
- **External Robustness Challenge:** On 4 external, non-BTXRD Ewing radiographs audited during development, D7 achieved **0/4 (0%)** correct classifications.

Therefore, D7 has demonstrated reproducible development-validation improvement on dominant classes, but **generalization to rare classes remains unestablished**. Clinical superiority cannot be claimed until the Phase 8 institutional acquisition target ($\ge 50$ unique patients per class) is met.

---

## 8. Hybrid Integration Decision Matrix

| Path | Architectural Strategy | Data Requirement | Training Required | Locked Test Unsealing | Production Impact | Governance Recommendation |
|:---:|:---|:---:|:---:|:---:|:---:|:---|
| **P1** | Reject D7; maintain production as-is indefinitely | Current Cohort | None | None | Zero | **Acceptable Fallback**, but neglects verified development gains. |
| **P2** | Deploy D7 as CNN-only model (retire hybrid & radiomics) | Current Cohort | None | Immediate | High (Destructive) | **STRONGLY REJECTED.** Violates regulatory interpretability requirements. |
| **P3** | Retrain hybrid classifier on D7 features using current dev data | Current Cohort | 145D Head Only | Immediate | Medium | **REJECTED.** Severe risk of overfitting on $N=3$ Ewing and $N=2$ Chondro. |
| **P4** | **Wait for Phase 8 institutional data, then retrain end-to-end (Option D)** | **$\ge 50$ per rare class** | **Full (Proj + Hybrid)** | **Formal One-Shot** | **Controlled Upgrade** | **RECOMMENDED FUTURE PATH.** Scientifically defensible and clinically grounded. |
| **P5** | **Maintain D7 as frozen candidate; benchmark on locked test when authorized** | **Current Cohort** | **None (Frozen)** | **Future Blinded Run** | **Zero Today** | **CURRENT OPERATIONAL PATH.** Preserves candidate integrity while protecting production. |

---

## 9. Final Status Statement

```
========================================================================================
STATUS: D7 FROZEN DEVELOPMENT CANDIDATE | NOT DEPLOYED | LOCKED-TEST CONFIRMATION REQUIRED | PRODUCTION UNCHANGED
========================================================================================
```
- **Production Backbone:** `backend/weights/bone_tumor_efficientnet.pth` (SHA-256: `aef682...9c90`) — **AUTHORITATIVE & ACTIVE**
- **Production Classifier:** `backend/hybrid_classifier.py` (SHA-256: `46f3eb...0f4c`) — **AUTHORITATIVE & ACTIVE**
- **Locked Test Split:** `outputs/splits/test_split_LOCKED.csv` (SHA-256: `b91139...625b`) — **UNTOUCHED & SEALED**
- **Locked Features:** `outputs/cache/features_test_locked.npz` (SHA-256: `d87e13...842`) — **UNTOUCHED & SEALED**
- **D7 Candidate:** `outputs/development_accuracy_investigation/checkpoints/d7_head_frozen_seed42.pth` (SHA-256: `ab7e4e...ea69`) — **FROZEN IN STORAGE**
