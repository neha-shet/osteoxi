# Pipeline Trace — OsteoXAI Multi-Modal Architecture (Experiment 8 Forensic Trace)

**Execution Date:** 2026-09-12  
**Target Codebase:** `osteo_xai_system`  
**Purpose:** Precise mathematical and architectural audit of the end-to-end dataflow from raw input image to final diagnostic classification and explainability heatmaps, verifying code implementation against documentation.

---

## 1. End-to-End Pipeline Overview

The OsteoXAI system processes musculoskeletal radiographs through a dual-stream architecture combining Deep Convolutional Vision (EfficientNet-B0) with Musculoskeletal Oncology Radiomics (handcrafted morphology, texture, and clinical biomarkers) fused via a geometric consensus ensemble.

```mermaid
flowchart TD
    A["Input X-Ray Image"] --> B["Preprocessing & Letterboxing (224x224)"]
    B --> C["Input Gate Validation"]
    B --> D["Deep Vision Backbone (EfficientNet-B0)"]
    A --> E["Lesion ROI Localization (_auto_segment_lesion)"]
    E --> F["26D Handcrafted Radiomics Extraction"]
    D --> G["128D Deep Embedding"]
    D --> H["5D Multi-Class Probabilities"]
    D --> I["2D Binary Tumor/Normal Probabilities"]
    F --> J["12D Oncology Features (Indices 14..25)"]
    G & H & J --> K["145D Multi-Modal Fusion Head"]
    K --> L["Fusion Head Softmax Probabilities"]
    H & L & I --> M["Geometric Consensus Ensemble (50/50 + Normal Anchor)"]
    M --> N["Final Diagnostic Prediction (5 Classes)"]
    N & D & E --> O["XAI Engine: Grad-CAM++ Gated by Auto-Lesion Mask, SHAP, LIME"]
```

---

## 2. Stage-by-Stage Mathematical & Implementation Specification

### Stage 1: Input & Image Preprocessing
- **Source File:** `backend/preprocessing.py:preprocess_xray_tensor`, `letterbox_image`, `unpad_cam_to_original`
- **Input:** Grayscale or RGB image array $I \in [0, 255]^{H \times W \times C}$ or $[0, 1]^{H \times W}$.
- **Transformations:**
  1. Conversion to single-channel luminance:
     $$I_{gray} = 0.2989 R + 0.5870 G + 0.1140 B$$
  2. Letterbox Resizing with aspect-ratio preservation:
     - Scale factor $s = \min(224 / H, 224 / W)$
     - Unpadded resized dimensions: $(h_{new}, w_{new}) = (\text{round}(H \cdot s), \text{round}(W \cdot s))$
     - Bilinear interpolation to $(h_{new}, w_{new})$.
     - Center padding into canvas $224 \times 224$ with constant zero-padding.
     - Pad offsets: $pad_y = \lfloor (224 - h_{new}) / 2 \rfloor$, $pad_x = \lfloor (224 - w_{new}) / 2 \rfloor$.
  3. Channel replication: 1-channel grayscale copied across 3 channels to match ImageNet pre-training.
  4. Normalization:
     $$I_{norm}(c, y, x) = \frac{I_{letterbox}(c, y, x) - \mu_c}{\sigma_c}$$
     where $\mu = [0.485, 0.456, 0.406]$, $\sigma = [0.229, 0.224, 0.225]$.

---

### Stage 2: Input Gate Validation
- **Source File:** `backend/input_validator.py:InputValidator.validate`
- **Criteria Evaluated:**
  1. Minimum resolution: $\min(H, W) \ge 128$.
  2. Aspect ratio: $0.2 \le H/W \le 5.0$.
  3. Dynamic range: $(p_{99} - p_1) \ge 0.15$ in $[0, 1]$ scale.
  4. Laplacian variance: $\text{Var}(\nabla^2 I) \ge 15.0$ (blur filter).
  5. Bone histogram check: Tissue area $> 5\%$, bone intensity distribution consistent with osseous density.

---

### Stage 3: Bone Silhouette Detection
- **Source File:** `backend/deep_backbone.py:extract_bone_mask`
- **Algorithm:**
  1. Tissue mask: $M_{tissue} = (I_{gray} > 0.04)$.
  2. Otsu thresholding on tissue pixels: $\tau_{otsu} = \text{Otsu}(I_{gray}[M_{tissue}])$.
  3. Adaptive bone threshold: $\tau_{bone} = \max(0.18, 0.75 \cdot \tau_{otsu})$.
  4. Binary hole filling: $\text{ndimage.binary\_fill\_holes}(I_{gray} \ge \tau_{bone})$.
  5. Morphological closing with disk structuring element of radius $r = \max(2, \lfloor 0.015 \cdot \min(H, W) \rfloor)$.
  6. Outer 4% border suppression (to mask radiopaque orientation markers, collimator borders, text).
  7. Gaussian edge smoothing ($\sigma = 2.0$).
  8. Output: Soft continuous bone envelope $M_{bone} \in [0, 1]^{H \times W}$.

---

### Stage 4: Lesion Localization & ROI Generation
- **Source File:** `backend/radiomics_engine.py:_auto_segment_lesion`
- **Input:** $I_{gray} \in [0, 1]^{H \times W}$
- **Execution Logic:**
  1. **Bone Column Isolation:**
     - Identical Otsu thresholding as Stage 3: $\tau_{bone} = \max(0.18, 0.75 \cdot \tau_{otsu})$.
     - Small object removal: threshold $= \lfloor 0.005 \cdot H \cdot W \rfloor$.
     - Inner border mask: Outer 5% perimeter zeroed out.
     - Bone pixels: Non-bone pixels replaced with bone median intensity.
  2. **Anisotropic Bone Envelope:**
     $$I_{bg\_bone} = \text{GaussianFilter}(I_{bone\_clean}, \sigma_y = \max(6, 0.04 H), \sigma_x = \max(3, 0.02 W))$$
  3. **Multi-Scale Musculoskeletal Anomaly Filters:**
     - **Focal Lytic Cavity:**
       $$R_{lytic} = \max(0, I_{bg\_bone} - I_{bone}) \cdot M_{bone}$$
     - **Focal Blastic Matrix:**
       $$R_{blastic} = \max(0, I_{bone} - I_{bg\_bone}) \cdot M_{bone}$$
     - **Local Texture Variance:**
       $$R_{var} = \max(0, \text{UniformFilter}(I_{bone}^2, s) - (\text{UniformFilter}(I_{bone}, s))^2) \cdot M_{bone}$$
       where $s = \max(5, \lfloor 0.035 \cdot \min(H, W) \rfloor)$.
     - **Cortical Margin Gradient:**
       $$R_{grad} = \text{GaussianGradientMagnitude}(I_{bone}, \sigma = 1.8) \cdot M_{bone}$$
  4. **Composite Lesion Response:**
     $$R_{composite} = 4.5 \cdot R_{lytic} + 3.0 \cdot R_{blastic} + 2.5 \cdot R_{var} + 2.0 \cdot R_{grad}$$
     $$R_{smooth} = \text{GaussianFilter}(R_{composite}, \sigma = \max(3, \lfloor 0.015 \cdot \min(H, W) \rfloor)) \cdot M_{bone}$$
  5. **Binarization & Morphological Refinement:**
     - Peak response check: $p_{max} = \max(R_{smooth})$. If $p_{max} < 0.25$, returns all-zero mask.
     - Binarization threshold: $\tau_{lesion} = 0.50 \cdot p_{max}$.
     - Candidate mask: $M_{cand} = (R_{smooth} \ge \tau_{lesion}) \cap M_{bone}$.
     - If $\sum M_{cand} < 80$ pixels, returns all-zero mask.
     - Morphological dilation with disk radius $\max(2, \lfloor 0.012 \cdot \min(H, W) \rfloor)$.
     - Small object filter: objects $< 100$ px removed.
     - Morphological closing with disk radius $\max(3, \lfloor 0.018 \cdot \min(H, W) \rfloor)$.
  6. **Focal Lesion Assertion:**
     - If $\sum M_{lesion} \ge 50$, `has_focal_lesion = True`.
     - If $\sum M_{lesion} < 50$, `has_focal_lesion = False`.

---

### Stage 5: Radiomics Feature Extraction
- **Source File:** `backend/radiomics_engine.py:extract_features`
- **Output:** 26-dimensional numerical vector:
  - **First-Order Intensity (8 features):** `intensity_mean`, `intensity_std`, `intensity_skewness`, `intensity_kurtosis`, `intensity_entropy`, `intensity_p10`, `intensity_p90`, `intensity_range` computed on $I_{gray}[M_{lesion} > 0]$ (or $I_{gray} > 0.15$ if no focal lesion).
  - **GLCM Texture (6 features):** Quantized to 32 discrete gray levels, offsets $[1, 2, 4]$, angles $[0, \pi/4, \pi/2, 3\pi/4]$: `glcm_contrast`, `glcm_dissimilarity`, `glcm_homogeneity`, `glcm_energy`, `glcm_correlation`, `glcm_asm`.
  - **Morphology & Geometry (6 features):** `lesion_area_ratio` ($\frac{\text{area}}{H \cdot W}$), `lesion_circularity` ($\frac{4\pi \cdot \text{area}}{\text{perimeter}^2}$), `margin_spiculation_index` ($\frac{\text{perimeter}}{3.54 \cdot \sqrt{\text{convex\_area}}}$), `lesion_solidity`, `lesion_eccentricity`, `lesion_convexity`.
  - **Bone Oncology Descriptors (6 features):**
    - `cortical_disruption_index`: Standard deviation of Sobel gradient on boundary dilated ring $M_{boundary} = (M_{lesion} \oplus D_5) \setminus M_{lesion}$, scaled: $\text{clip}(\sigma_{grad} \cdot 6.5, 0.15, 0.98)$.
    - `periosteal_reaction_score`: Maximum of mean squared Gabor filter responses inside mask across 5 orientations ($\theta \in [0, \pi/6, \pi/4, \pi/3, \pi/2]$, freq $= 0.28$): $\text{clip}(\max(E) \cdot 35.0, 0.10, 0.95)$.
    - `matrix_mineralization_density`: Linear combination of dense osteoid fraction ($I > 0.72$) and pixel standard deviation: $\text{clip}(1.5 \cdot \text{mean}(I > 0.72) + 0.8 \cdot (2.5 \cdot \sigma), 0.10, 0.95)$.
    - `zone_of_transition_width`: $\text{clip}(1.0 - 4.0 \cdot \mu_{boundary\_grad}, 0.15, 0.95)$.
    - `trabecular_disorganization_index`: Standard deviation of uniform Local Binary Patterns ($P=8, R=1$) inside mask: $\text{clip}(\sigma_{LBP} / 3.0, 0.15, 0.95)$.
    - `lytic_to_sclerotic_ratio`: Ratio of pixels $< 0.35$ to pixels $> 0.65$ within mask: $\text{clip}\left(\frac{N_{lytic}}{N_{sclerotic} + 10^{-4}}, 0.1, 5.0\right)$.
  - **Hardcoded Fallbacks if $\sum M_{lesion} \le 100$:**
    `cortical_disruption_index` $= 0.05$, `periosteal_reaction_score` $= 0.04$, `matrix_mineralization_density` $= 0.05$, `zone_of_transition_width` $= 0.05$, `trabecular_disorganization_index` $= 0.06$, `lytic_to_sclerotic_ratio` $= 1.0$.

---

### Stage 6: Deep Convolutional Backbone
- **Source File:** `backend/deep_backbone.py:DeepBackbone.forward_full`
- **Architecture:** PyTorch EfficientNet-B0 pretrained on ImageNet, fine-tuned on musculoskeletal radiograph dataset:
  - Feature extractor: `model.features` yields tensor $[B, 1280, 7, 7]$.
  - Global average pooling: $\text{AdaptiveAvgPool2d}((1, 1)) \to [B, 1280]$.
  - Multi-class diagnostic branch:
    $$\text{FC}(1280 \to 512) \to \text{ReLU} \to \text{Dropout}(0.3) \to \text{FC}(512 \to 128) \to \text{FC}(128 \to 5)$$
    - Intermediate projection at 128D layer: $z_{deep} \in \mathbb{R}^{128}$ (`embedding`).
    - Final multi-class probability vector: $p_{deep} = \text{Softmax}(\text{logits}_5) \in \mathbb{R}^5$ (classes: OS, EW, CS, Benign, Normal).
  - Binary tumor screening branch:
    $$\text{FC}(1280 \to 256) \to \text{ReLU} \to \text{FC}(256 \to 2)$$
    - Binary probability vector: $p_{binary} = \text{Softmax}(\text{logits}_2) \in \mathbb{R}^2$ ($[p_{normal}, p_{tumor}]$).

---

### Stage 7: Multi-Modal Fusion Head
- **Source File:** `backend/hybrid_classifier.py:HybridClassifier.predict`
- **Feature Vector Assembly:**
  - Extracts 12 oncology features: $x_{onc} = x_{radiomics}[14:26]$.
  - Concatenation:
    $$x_{fusion} = [z_{deep} \in \mathbb{R}^{128}, 2.0 \cdot p_{deep} \in \mathbb{R}^5, x_{onc} \in \mathbb{R}^{12}] \in \mathbb{R}^{145}$$
- **Normalization:**
  $$x_{norm} = \text{clip}\left(\frac{x_{fusion} - \mu_{fusion}}{\sigma_{fusion} + 10^{-6}}, -4.0, 4.0\right)$$
  where $\mu_{fusion} \in \mathbb{R}^{145}$ and $\sigma_{fusion} \in \mathbb{R}^{145}$ are precomputed training split statistics.
- **Fusion Logits & Softmax:**
  $$\text{logits}_{fusion} = W_{classifier} x_{norm} + b_{classifier} \in \mathbb{R}^5$$
  $$p_{fusion} = \text{Softmax}\left(\frac{\text{logits}_{fusion}}{T}\right) \quad (\text{default } T = 1.0)$$

---

### Stage 8: Geometric Consensus Diagnostic Ensemble
- **Source File:** `backend/hybrid_classifier.py:HybridClassifier.predict` (lines 399–412)
- **Consensus Combination (50% Deep Vision + 50% Multi-Modal Fusion):**
  $$\log p_{consensus}(c) = 0.50 \cdot \log(\text{clip}(p_{deep}(c), 10^{-7}, 1.0)) + 0.50 \cdot \log(\text{clip}(p_{fusion}(c), 10^{-7}, 1.0))$$
- **Physiological Normal Consensus Anchoring:**
  $$\text{If } p_{binary}[0] \ge 0.50 \text{ and } p_{deep}[\text{Normal}] \ge p_{deep}[\text{Benign}] \text{ and } p_{deep}[\text{Normal}] \ge 0.25:$$
  $$\log p_{consensus}[\text{Normal}] \leftarrow \log p_{consensus}[\text{Normal}] + 1.5$$
- **Final Normalized Probabilities & Class Output:**
  $$p_{final} = \text{Softmax}(\log p_{consensus})$$
  $$\hat{y} = \arg\max_c p_{final}(c)$$

---

### Stage 9: Explainability (XAI) Post-Processing & Lesion CAM Gating
- **Source File:** `backend/xai_engine.py:compute_full_xai`, `backend/deep_backbone.py:compute_saliency_and_cam`
- **Execution Logic:**
  1. Grad-CAM and Grad-CAM++ are computed from `features[8]` targeting class $\hat{y}$.
  2. Inverse letterbox mapping unpads $224 \times 224$ heatmap back to original image geometry $(H, W)$.
  3. Modulated by soft bone mask: $\text{CAM} \leftarrow \text{CAM} \cdot (0.15 + 0.85 \cdot M_{bone})$.
  4. **Lesion Guidance Gate (Critical Structural Interaction):**
     If $\hat{y} \ne \text{Normal}$ and `has_focal_lesion`:
     - $M_{lesion}$ is smoothed via Gaussian filter ($\sigma = 0.035 \cdot \min(H, W)$) and normalized to $[0, 1]$.
     - The CAM heatmap is multiplied by the smoothed lesion mask:
       $$\text{CAM}_{guided} = \text{CAM} \cdot (0.05 + 0.95 \cdot M_{lesion\_smooth})$$
     - Heatmap is min-max re-normalized to $[0, 1]$.
     - **Architectural Impact:** If `_auto_segment_lesion` segments the wrong anatomical region, it directly suppresses the true deep visual attention of the neural network!

---

## 3. Discrepancies Between Code Implementation and Documentation

1. **Periosteal Reaction Location:**
   - **Documentation:** States that periosteal reaction measures "Gabor & directional edge energy outside normal shaft".
   - **Code (`backend/radiomics_engine.py:304`):** Evaluates `filt_real[mask > 0] ** 2` — inside the lesion mask, NOT in the subperiosteal soft tissue envelope outside the cortical shaft.
2. **Periosteal Reaction Energy Scale:**
   - **Implementation:** Multiplies by 35.0 and clips to $[0.10, 0.95]$. Because raw Gabor energy of normalized pixel intensities is typically $10^{-3}$ to $10^{-4}$, the product is almost always $< 0.10$, forcing 99.9% of all cases to hit the $0.1000$ floor.
3. **Radiomics Extraction in `server.py`:**
   - `server.py:169` calls `radiomics_engine.extract_features(image_np)` without supplying a `mask_np`. As a result, the production backend ALWAYS relies on `_auto_segment_lesion`.
4. **Cam Guidance Coupling:**
   - In `xai_engine.py:46`, Grad-CAM++ is multiplied by the radiomics `_auto_segment_lesion` mask. Localization errors in radiomics directly propagate into the explainability visual artifacts.
