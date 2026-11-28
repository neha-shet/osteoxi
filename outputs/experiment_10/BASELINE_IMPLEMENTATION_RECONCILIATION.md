# Experiment 10 — Production Baseline Implementation Reconciliation
**Document ID:** `outputs/experiment_10/BASELINE_IMPLEMENTATION_RECONCILIATION.md`  
**Date:** 2026-09-13  
**Status:** VERIFIED & ACTIVE (Production Authoritative)  

---

## 1. Trace of Production Baseline Pipeline

The production baseline pipeline was traced directly from `backend/hybrid_classifier.py` and `backend/weights/bone_tumor_efficientnet.pth`:

$$\text{Raw Image} \to \text{Normalize(ImageNet)} \to \text{EfficientNet-B0} \to \begin{pmatrix} \text{128D Latent} \\ \text{5D Vision Probs} \end{pmatrix} \to \text{Concatenate 12D Radiomics} \to \text{Linear Head} \to \text{Ad-Hoc Rule} \to \hat{y}$$

---

## 2. Production Implementation Verification Table

| Component | Production Baseline Expected Specification | Authoritative Code Location | Match | Verification Details |
| :--- | :--- | :--- | :---: | :--- |
| **Model Weights** | `bone_tumor_efficientnet.pth` | `backend/weights/bone_tumor_efficientnet.pth` | **YES** | Checkpoint SHA-256 `aef6822e...` verified |
| **Deep Backbone** | EfficientNet-B0 feature extractor | `backend/deep_backbone.py` | **YES** | Loads weights from checkpoint strictly |
| **Deep Probabilities** | 5D softmax outputs | `classifier.predict_proba()` | **YES** | Ordering: OS, Ewing, Chondro, Benign, Normal |
| **Radiomics Engine** | 26 numerical descriptors | `backend/radiomics_engine.py` | **YES** | 12 oncology features sliced (`vec[14:26]`) |
| **Feature Normalization** | Production means and stds with clipping $[-4.0, 4.0]$ | `HybridClassifier.fusion_means`, `.fusion_stds` | **YES** | Pre-computed training normalizers loaded |
| **Production Linear Head** | Trained linear weights ($5 \times 145$) and bias ($5$) | `HybridClassifier.classifier_weights`, `.classifier_bias` | **YES** | $128 \text{ latent} + 5 \times 2.0 \text{ deep} + 12 \text{ rad} = 145\text{D}$ |
| **Multimodal Ensemble** | $0.50 \log(p_{deep}) + 0.50 \log(p_{rad})$ | `backend/hybrid_classifier.py` Line 172 | **YES** | Equal geometric consensus |
| **Ad-Hoc Normal Rule** | If $p_{norm} \ge 0.50$ and $p_{norm} \ge p_{ben}$ and $p_{norm} \ge 0.25$: $\log p_4 += 1.5$ | `backend/hybrid_classifier.py` Lines 176-179 | **YES** | Anchors normal bone predictions in production |
| **Final Class Decision** | $\text{argmax}(\text{softmax}(\log p))$ | `backend/hybrid_classifier.py` Line 181 | **YES** | Discrete production output class index |

---

## 3. Production Integrity Confirmation
- The production baseline logic is 100% active, authoritative, and unchanged.
- The evaluation of the Production Baseline on the locked test will execute the exact production equations without any modification or approximation.
