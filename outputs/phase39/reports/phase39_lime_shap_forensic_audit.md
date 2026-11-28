# Phase 39: LIME & SHAP Explainability Forensic Audit Report
**OsteoXAI Research System — Investigational 5-Class Vision Module**  
*Date: September 2026*  
*Status: INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY*  
*Target Taxonomy:* `[0: NORMAL, 1: BENIGN, 2: OSTEOSARCOMA, 3: EWING, 4: CHONDROSARCOMA]`  

---

## 1. Executive Summary

During earlier phases of the OsteoXAI project, LIME and SHAP explainability were reported as having "0% accuracy" and were marked as non-viable or broken. This forensic audit was conducted to investigate the root causes of this failure, audit the existing code in `backend/xai_engine.py`, and establish a rigorous scientific foundation for rebuilding and validating image-level LIME and SHAP explainability attached to the frozen 5-class EfficientNet-B0 vision classifier.

### Key Forensic Findings:
1. **Methodological Category Error ("0% Accuracy"):** LIME and SHAP are post-hoc local attribution methods designed to quantify input feature contributions to a model's prediction. They are **not** predictive classifiers. Evaluating an explainer by scoring whether its heatmap or coefficient directly matches a ground-truth class label is a fundamental categorical mistake.
2. **Attribution Disconnection in Legacy SHAP:** Legacy SHAP (`_compute_shap_attributions` in `backend/xai_engine.py`) was an analytical closed-form linear formula computed exclusively on **28 hand-crafted tabular radiomic scalar features** for a 3-class cosine head (`NORMAL`, `BENIGN`, `MALIGNANT`). It did **not** perform pixel-level image SHAP and had zero connection to the 5-class EfficientNet-B0 vision backbone.
3. **Synthetic Perturbation Bypass in Legacy LIME:** Legacy LIME (`_compute_lime_superpixels` in `backend/xai_engine.py`) segmenting images into SLIC superpixels bypassed actual model re-evaluation on perturbed images. Specifically, line 357 computed:
   $$\text{score} = \text{base\_prob} \times \text{mean}(\text{mask\_2d})$$
   Because $\text{mean}(\text{mask\_2d})$ is merely the proportion of active pixels, the regression target was purely proportional to the superpixel's geometric surface area, completely independent of the neural network's visual feature activations.
4. **Taxonomic Incompatibility:** Legacy XAI operated on a 3-class space (`0: NORMAL, 1: BENIGN, 2: MALIGNANT`). When tested against the 5-class histological taxonomy (`0: NORMAL, 1: BENIGN, 2: OSTEOSARCOMA, 3: EWING, 4: CHONDROSARCOMA`), class indices 3 (Ewing's) and 4 (Chondrosarcoma) did not exist in the 3-class head, leading to immediate evaluation collapse.

---

## 2. Forensic Code Audit: Legacy `backend/xai_engine.py`

### 2.1 Audit of Legacy SHAP
In `backend/xai_engine.py`, lines 289–302:
```python
def _compute_shap_attributions(self, radiomics_vec: np.ndarray, target_class_idx: int) -> dict:
    target_idx = int(np.clip(target_class_idx, 0, 2))
    weights = self.rad_weights_3c[target_idx]
    means = self.rad_means
    stds = self.rad_stds
    shap_values = weights * ((radiomics_vec - means) / (stds + 1e-6)) * 0.55
```
**Forensic Assessment:**
- This is a linear feature-attribution formula: $\phi_i = w_i \cdot \frac{x_i - \mu_i}{\sigma_i}$.
- It applies solely to the 28 handcrafted texture and morphology features extracted by the radiomics module.
- It operates strictly on the 3-class model.
- It provides **no visual spatial attribution** on the radiograph itself.
- When evaluating image-level explainability for the 5-class CNN ensemble, this function was entirely non-functional.

### 2.2 Audit of Legacy LIME
In `backend/xai_engine.py`, lines 343–365:
```python
num_samples = 36
rng = np.random.RandomState(42)
binary_masks = rng.randint(0, 2, size=(num_samples, n_segs))
binary_masks[0, :] = 1

tensor, meta = self.deep_backbone.preprocess_image(gray)
with torch.no_grad():
    fwd_logits = self.e2e_3class(tensor)
    base_prob = float(F.softmax(fwd_logits, dim=1)[0, target_idx].cpu().item())

scores = []
for s in range(num_samples):
    active_segs = np.where(binary_masks[s] == 1)[0]
    mask_2d = np.isin(segments, active_segs).astype(np.float32)
    # CRITICAL FLAW:
    score = base_prob * float(np.mean(mask_2d)) if np.sum(mask_2d) > 0 else 0.02
    scores.append(score)

distances = np.sum((binary_masks - 1)**2, axis=1)
weights = np.exp(-distances / (n_segs * 0.5))
ridge = Ridge(alpha=1.0)
ridge.fit(binary_masks, scores, sample_weight=weights)
superpixel_weights = ridge.coef_
```
**Forensic Assessment:**
- Notice that the forward pass `self.e2e_3class(tensor)` was executed **only once** for the unperturbed image (`base_prob`).
- The loop over the 36 perturbed masks never constructed perturbed image tensors or queried the model!
- `score` was calculated simply as $\text{base\_prob} \times \frac{\sum \text{pixels in active superpixels}}{\text{total pixels}}$.
- Fitting Ridge regression on this target means the resulting superpixel weight $w_i$ was essentially an estimator of the area of superpixel $i$.
- This was an artificial placeholder heuristic rather than true model-agnostic local surrogate explanation.

---

## 3. Mathematical Foundations for Rebuilt Explainability

To provide authentic, mathematically sound explainability for the 5-class EfficientNet-B0 vision classifier, both LIME and SHAP must be rebuilt from first principles and directly attached to the model.

### 3.1 Model Wrapper Formulation
Let $f: \mathcal{X} \to \Delta^4$ be the frozen 5-class classifier mapping an input image $X \in \mathbb{R}^{3 \times 224 \times 224}$ to class probabilities:
$$f(X) = [p_0(X), p_1(X), p_2(X), p_3(X), p_4(X)], \quad \sum_{c=0}^4 p_c(X) = 1.0$$
where:
- $c=0$: NORMAL
- $c=1$: BENIGN
- $c=2$: OSTEOSARCOMA
- $c=3$: EWING
- $c=4$: CHONDROSARCOMA

The wrapper must handle ImageNet normalization ($\mu = [0.485, 0.456, 0.406], \sigma = [0.229, 0.224, 0.225]$), deterministic evaluation mode (`model.eval()`), and batch forwarding.

### 3.2 True Image LIME (Local Interpretable Model-agnostic Explanations)
1. **Superpixel Partitioning:** Partition the input image into $M$ contiguous superpixels using SLIC (e.g., $M \in [35, 50]$):
   $$S = \{s_1, s_2, \dots, s_M\}$$
2. **Perturbation Generation:** Sample $N$ binary vectors $z_k' \in \{0, 1\}^M$ ($k=1, \dots, N$). For each $z_k'$, synthesize perturbed image $X(z_k')$ where inactive superpixels ($z_{k,i}' = 0$) are replaced by a neutral baseline (e.g., mean gray or localized Gaussian blur).
3. **Model Re-Querying:** Evaluate the batch $\{X(z_k')\}_{k=1}^N$ through the frozen model wrapper:
   $$y_k = f(X(z_k'))_c$$
   where $c$ is the target class of interest.
4. **Distance Metric & Kernel Weighting:** Compute Euclidean or cosine distance in perturbation space:
   $$D(z_k', \mathbf{1}) = \|z_k' - \mathbf{1}\|_2, \quad \pi(z_k') = \exp\left(-\frac{D(z_k', \mathbf{1})^2}{\sigma^2}\right)$$
5. **Weighted Surrogate Fitting:** Solve weighted Ridge regression:
   $$\min_{w, b} \sum_{k=1}^N \pi(z_k') \left( y_k - (w^T z_k' + b) \right)^2 + \alpha \|w\|_2^2$$
6. **Spatial Projection:** Project superpixel weights $w_i$ back to the pixel domain:
   $$A_{\text{LIME}}(u, v) = w_i \quad \forall (u, v) \in s_i$$

### 3.3 True Image SHAP (Kernel SHAP for Superpixels)
1. **Shapley Value Definition:** For superpixel coalitions $S \subseteq M \setminus \{i\}$:
   $$\phi_i(f, c) = \sum_{S \subseteq M \setminus \{i\}} \frac{|S|! (M - |S| - 1)!}{M!} \left[ f(X(S \cup \{i\}))_c - f(X(S))_c \right]$$
2. **Kernel SHAP Linear System:** Lundberg & Lee proved that Shapley values are the exact unique solution to weighted linear regression under the Shapley kernel:
   $$\pi_{\text{SHAP}}(z') = \frac{M - 1}{\binom{M}{|z'|} |z'| (M - |z'|)}$$
   with boundary conditions enforcing the base rate at $z' = \mathbf{0}$ and full prediction at $z' = \mathbf{1}$.
3. **Superpixel Kernel SHAP Implementation:**
   - Sample coalitions $z' \in \{0, 1\}^M$.
   - Evaluate model on composite images $X(z')$.
   - Solve constrained weighted least squares with Shapley kernel weights.
   - Project resulting Shapley values $\phi_i$ to pixel space:
     $$A_{\text{SHAP}}(u, v) = \phi_i \quad \forall (u, v) \in s_i$$

---

## 4. Scientific Validation Protocol

Because LIME and SHAP are explanatory attributions, their validity must be assessed through rigorous scientific benchmarks rather than classification accuracy:

1. **Prediction Consistency:**
   - High attribution superpixels should strongly affect model probability when masked.
   - Low/negative attribution superpixels should have minimal or contrary impact when masked.
2. **Deletion Test (Faithfulness / Occlusion Curve):**
   - Progressively delete top positive attribution superpixels/pixels in increments (10%, 20%, 30%, 40%, 50%).
   - Compute Area Under the Deletion Curve (Deletion AUC). A steeper drop (lower AUC) demonstrates that the explainer correctly identified the features driving the model's prediction.
3. **Insertion Test (Sufficiency Curve):**
   - Starting from a blank/neutral image, progressively insert top attribution features.
   - Compute Area Under the Insertion Curve (Insertion AUC). A faster rise (higher AUC) demonstrates that the explainer identified features sufficient to trigger the classification.
4. **Target-Class Sensitivity:**
   - Explanations must be class-discriminative: $\text{corr}(A_c, A_{c'}) < 1.0$ for $c \neq c'$.
   - Generating an explanation for Osteosarcoma ($c=2$) must produce a different attribution pattern than for Chondrosarcoma ($c=4$).
5. **Model Randomization Sanity Test (Adebayo et al.):**
   - Randomize the classifier head weights while keeping the convolutional backbone fixed.
   - The attribution map must collapse or substantially decorrelate ($\text{corr}(A_{\text{trained}}, A_{\text{random}}) < 0.5$). An explainer that is invariant to model weights is an edge detector, not a model explanation.
6. **Input Perturbation Stability:**
   - Small, label-preserving input perturbations (Gaussian noise $\sigma = 0.02$, small brightness adjustment) must yield stable attributions ($\text{Rank-Correlation} > 0.65$).

---

## 5. Conclusion & Action Plan

The legacy claim of "0% accuracy" for LIME and SHAP was the artifact of a catastrophic methodological flaw (treating an attribution engine as a classifier) combined with a synthetic implementation shortcut that never evaluated perturbed images through the vision model.

In Phase 39, we:
1. Build an authoritative 5-class model wrapper (`backend/investigational_5class/xai_model_wrapper.py`).
2. Build an authentic Image LIME explainer with true perturbed model re-evaluations (`backend/investigational_5class/xai_lime.py`).
3. Build an authentic Image Kernel SHAP explainer with exact Shapley kernel weighting (`backend/investigational_5class/xai_shap.py`).
4. Execute quantitative deletion/insertion tests, class sensitivity tests, model randomization sanity checks, and input perturbation stability tests on the development cohort.
5. Provide side-by-side visual comparisons against Corrected Standard Grad-CAM at `model.features[8]`.
