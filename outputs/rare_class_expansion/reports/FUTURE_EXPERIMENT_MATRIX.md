# Future Retraining Experiment Matrix (EXP-A through EXP-K)
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Detailed Technical Specifications for Controlled Retraining Candidates  
**Date**: September 2026  
**Status**: DESIGN COMPLETE — EXECUTION STRICTLY EMBARGOED  

---

## 1. Overview of Controlled Candidates

To prevent uncontrolled hyperparameter exploration, future retraining must execute only from the pre-approved 11-candidate experiment matrix:

```
[EXP-A: Frozen Production Baseline Comparator]
   │
   ├── Data-Level Interventions
   │     ├── EXP-B: Class-Weighted Cross-Entropy Loss
   │     ├── EXP-C: Balanced Sampler (WeightedRandomSampler)
   │     ├── EXP-D: Weighted CE + Balanced Sampler Combined
   │     ├── EXP-E: Focal Loss (gamma = 2.0)
   │     └── EXP-F: Realistic Radiographic Augmentation
   │
   ├── Architecture & Fine-Tuning Interventions
   │     ├── EXP-G: Head-Only Fine-Tuning (Backbone Frozen)
   │     ├── EXP-H: Last Backbone Block Fine-Tuning (Block 6 + Head)
   │     └── EXP-I: Last Two Backbone Blocks Fine-Tuning (Blocks 5-6 + Head)
   │
   └── System-Level Interventions
         ├── EXP-J: Rare-Class CNN Fine-Tuning + Multimodal Fusion Reintegration
         └── EXP-K: Temperature Scaling Calibration Post-Processing
```

---

## 2. Technical Specifications for Each Candidate

### EXP-A: Frozen Production Baseline (Comparator)
- **Role:** Immutable control benchmark.
- **Model:** EfficientNet-B0 backbone + MLP Classifier Head (`backend/weights/bone_tumor_efficientnet.pth`).
- **Weights:** Read-only SHA-256 `aef6822e...`
- **Training:** Zero training. Evaluated across future splits as the baseline comparator.

### EXP-B: Class-Weighted Cross-Entropy Loss
- **Hypothesis:** Penalizing rare-class errors proportionally to their class scarcity forces the gradient updates to prioritize Ewing and Chondrosarcoma without changing sampling frequencies.
- **Weights:** Inverse class frequency $w_c = \frac{N}{K \cdot N_c}$ or effective number of samples $w_c = \frac{1 - \beta}{1 - \beta^{N_c}}$ with $\beta = 0.999$.
- **Backbone:** Frozen feature extractor; trains classification head only.
- **Optimizer:** AdamW, learning rate $1 \times 10^{-3}$, cosine decay, batch size 32, epochs 50.

### EXP-C: Balanced Sampler (WeightedRandomSampler)
- **Hypothesis:** Uniform mini-batch sampling ensures every training batch contains rare-class representations, preventing gradient starvation.
- **Sampling:** Per-sample probability $p_i = \frac{1}{N_{c(i)}}$.
- **Loss:** Standard unweighted Cross-Entropy Loss.
- **Backbone:** Frozen feature extractor; trains classification head only.
- **Optimizer:** AdamW, learning rate $1 \times 10^{-3}$, cosine decay, batch size 32, epochs 50.

### EXP-D: Weighted Cross-Entropy + Balanced Sampler
- **Hypothesis:** Evaluates whether combining sample balancing with loss weighting yields synergistic improvements or excessive variance on rare classes.
- **Configuration:** Combines inverse frequency loss weights with `WeightedRandomSampler`.
- **Backbone:** Frozen feature extractor; trains classification head only.

### EXP-E: Focal Loss ($\gamma = 2.0$)
- **Hypothesis:** Dynamically down-weights the loss assigned to easy examples (e.g. typical Osteosarcoma and obvious Normal cases), focusing learning on hard, ambiguous rare-class boundaries.
- **Formulation:** $\text{FL}(p_t) = -\alpha_t (1 - p_t)^\gamma \log(p_t)$ with $\gamma = 2.0$, $\alpha = [1.0, 1.0, 4.0, 4.0, 1.0]$.
- **Backbone:** Frozen feature extractor; trains classification head only.

### EXP-F: Realistic Radiographic Augmentation
- **Hypothesis:** Domain-constrained affine and photometric perturbations expand sample diversity while preserving native skeletal pathology.
- **Augmentation Transforms:**
  - Random Rotation: $\pm 7^\circ$ (maximum anatomical projection variation)
  - Random Translation: $\pm 5\%$ along horizontal/vertical axes
  - Random Scaling: $0.95$ to $1.05$
  - Contrast Adjustment: $\pm 10\%$
  - Brightness Adjustment: $\pm 10\%$
  - Gaussian Noise: $\sigma \le 0.01$
  - **Prohibited:** Horizontal flips on asymmetric lateral views; shearing $> 3^\circ$; color jitter; CutMix/MixUp; elastic distortions.

### EXP-G: Head-Only Fine-Tuning
- **Hypothesis:** Retraining the 128-dimensional dense classifier head on the expanded dataset without modifying backbone weights prevents feature drift on common classes.
- **Frozen Layers:** All EfficientNet-B0 convolutional blocks (Blocks 0 through 6).
- **Trainable Layers:** Linear projection, BatchNorm, Dropout (0.3), final classification head.
- **Optimizer:** AdamW, learning rate $1 \times 10^{-3}$, weight decay $1 \times 10^{-4}$.

### EXP-H: Last Backbone Block Fine-Tuning (Block 6 + Head)
- **Hypothesis:** Adapting the highest-level semantic feature representations in Block 6 allows the network to learn subtle rare-class textures without destroying low-level edge detectors.
- **Frozen Layers:** Blocks 0 through 5.
- **Trainable Layers:** Block 6 (MBConv layers 15-16) + Classification Head.
- **Optimizer:** AdamW with differential learning rates:
  - Backbone Block 6: lr $= 1 \times 10^{-4}$
  - Classification Head: lr $= 1 \times 10^{-3}$
- **Epochs:** 40 epochs with linear warmup (5 epochs).

### EXP-I: Last Two Backbone Blocks Fine-Tuning (Blocks 5-6 + Head)
- **Hypothesis:** Deeper feature adaptation captures multi-scale osteolytic and chondroid matrix patterns.
- **Frozen Layers:** Blocks 0 through 4.
- **Trainable Layers:** Blocks 5 and 6 + Classification Head.
- **Optimizer:** AdamW:
  - Backbone Blocks 5-6: lr $= 5 \times 10^{-5}$
  - Classification Head: lr $= 1 \times 10^{-3}$
- **Early Stopping:** Patience $= 7$ epochs on validation macro-F1.

### EXP-J: Rare-Class Fine-Tuning + Multimodal Fusion Reintegration
- **Hypothesis:** Re-extracting radiomics features and training the fusion gating network on rare-class representations prevents the hybrid layer from suppressing rare-class CNN probabilities.
- **Pipeline:**
  1. Fine-tune CNN backbone and head via the best performing candidate among EXP-B through EXP-I.
  2. Extract 128D deep embeddings for all training cases.
  3. Re-extract 28 clinical/radiomics features.
  4. Retrain Random Forest and Gradient Boosted fusion meta-classifiers.
  5. Calibrate the fusion arbitration gate to ensure CNN rare-class predictions above $0.60$ cannot be overridden by benign radiomics priors.

### EXP-K: Temperature Scaling Calibration Post-Processing
- **Hypothesis:** Class-balanced retraining often distorts logit scales, leading to overconfident misclassifications. Temperature scaling restores probabilistic calibration without altering accuracy.
- **Method:** Optimize scalar temperature $T > 0$ on validation logits: $\hat{p}_i = \text{softmax}(z_i / T)$.
- **Governance:** Parameter $T$ must be fit strictly on validation data; zero access to test or external data.

---

## 3. Sample Size-Dependent Execution Gate

| Available Cohort Size | Permitted Experiments | Prohibited Experiments | Rationale |
| :--- | :--- | :--- | :--- |
| **$N < 50$ unique patients** | **NONE (Retraining Embargo)** | All Experiments | Statistically underpowered; high risk of catastrophic overfitting. |
| **$N = 50$ to $99$ patients** | `EXP-A`, `EXP-B`, `EXP-C`, `EXP-D`, `EXP-E`, `EXP-F`, `EXP-G`, `EXP-K` | `EXP-H`, `EXP-I`, `EXP-J` | Backbone unfreezing on $<100$ cases risks severe feature degradation on Osteosarcoma and Benign. |
| **$N \ge 100$ unique patients** | **ALL CANDIDATES (EXP-A through EXP-K)** | None | Sufficient statistical power to support differential backbone fine-tuning and fusion retraining. |
