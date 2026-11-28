# OsteoXAI: Final Technical Methodology Document

> **Freeze Notice:**  
> All results reported here are derived from the frozen OsteoXAI investigational system and authoritative Phase 42 evidence package. No model retraining or sealed-test evaluation was performed during document preparation.

**Authoritative Operational Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Evaluation Date:** September 20, 2026  

---

## 1. Dataset Acquisition & Curation

The OsteoXAI research platform was developed using a curated retrospective cohort of $N = 3,423$ plain digital transmission radiographs representing $3,408$ unique patient groups. The dataset encompasses five primary diagnostic categories conforming to the World Health Organization (WHO) Classification of Bone Tumours:
1. **NORMAL (Class 0):** $1,684$ radiographs ($1,684$ patient groups) of unremarkable skeletal anatomy without focal bone destruction, periosteal reaction, or mineralization defects.
2. **BENIGN (Class 1):** $1,361$ radiographs ($1,361$ patient groups) representing non-malignant bone lesions (e.g., osteochondroma, enchondroma, non-ossifying fibroma, simple bone cyst) displaying well-circumscribed sclerotic margins and intact cortical bone.
3. **OSTEOSARCOMA (Class 2):** $267$ radiographs ($267$ patient groups) exhibiting primary malignant osteoid-producing neoplasia characterized by aggressive cortical permeation, cloud-like tumor osteoid, and aggressive periosteal reactions (sunburst patterns, Codman triangles).
4. **EWING SARCOMA (Class 3):** $54$ radiographs ($47$ patient groups) depicting malignant small round blue cell sarcoma presenting with permeative or "moth-eaten" osteolysis, extensive soft-tissue masses, and multi-layered ("onion-skin") periosteal response.
5. **CHONDROSARCOMA (Class 4):** $57$ radiographs ($49$ patient groups) depicting cartilaginous matrix malignancies characterized by endosteal scalloping, cortical expansion, and classic "rings-and-arcs" chondroid calcifications.

An independent gold-standard split of $N = 390$ radiographs (`test_split_LOCKED.csv`) and corresponding deep feature representations (`features_test_locked.npz`) were cryptographically sealed with SHA-256 hashes in Phase 30. This locked set remained completely sealed with zero read or evaluation accesses throughout all phases of model training, hyperparameter tuning, and XAI auditing.

---

## 2. Patient-Level Splitting & Leakage Prevention

To prevent catastrophic data leakage from multi-view studies or serial examinations, data partitioning was conducted at the patient-cohort level:
- **Algorithm:** `StratifiedGroupKFold` ($K = 5$ folds, fixed random seed = 42).
- **Grouping Unit:** Unique patient identifier. All radiographs belonging to a single patient cohort were strictly confined to a single cross-validation fold.
- **Stratification Target:** Primary 5-class diagnostic label.
- **Verification:** Cross-fold verification confirmed exactly zero patient group overlap between training and validation partitions across all five folds ($\text{Patient Overlap} = 0$).
- **Fold Distribution:**
  - Fold 0: 685 radiographs (681 patient groups)
  - Fold 1: 685 radiographs (682 patient groups)
  - Fold 2: 685 radiographs (683 patient groups)
  - Fold 3: 684 radiographs (681 patient groups)
  - Fold 4: 684 radiographs (681 patient groups)

---

## 3. Image Preprocessing & Standardization

Digital radiographs present wide variations in bit depth, resolution, and exposure. Preprocessing standardizes all inputs through a deterministic pipeline:
1. **Format Decoding:** Ingestion of DICOM or 8-bit/16-bit raster imagery into memory as floating-point tensors via PIL and TorchVision.
2. **Aspect-Ratio Preserving Resizing:** Input images are padded isotropically with black borders to maintain true anatomical proportions, preventing non-physical bone elongation, and downsampled using bilinear anti-aliasing to $224 \times 224$ pixels.
3. **Channel Expansion:** Single-channel grayscale radiographs are replicated across three identical RGB channels ($C = 3$).
4. **Statistical Normalization:** Pixel intensities are scaled to $[0.0, 1.0]$ and standardized using ImageNet channel statistics:
   $$\mu = [0.485, 0.456, 0.406], \quad \sigma = [0.229, 0.224, 0.225]$$
5. **Zero-Variance Safeguard:** If an image exhibits near-zero variance ($\sigma^2 < 10^{-7}$, such as flat black exposures), tiny numerical jitter ($10^{-7}$) is added to prevent division-by-zero propagation through batch normalization layers.

---

## 4. Deep Convolutional Architecture

The feature extractor is built upon the EfficientNet-B0 architecture:
- **Backbone Selection:** EfficientNet-B0 employs compound coefficient scaling, optimizing network depth, width, and input resolution. It contains $5.3 \times 10^6$ parameters, avoiding the severe overfitting observed in heavier models (e.g., ResNet-50 with 25.6M parameters) on scarce sarcoma classes.
- **Convolutional Stages:** Comprises 8 sequential mobile inverted bottleneck convolution (MBConv) stages with squeeze-and-excitation optimization.
- **Target Activation Layer:** The final convolutional stage before global pooling (`model.features[8]`) outputs a spatial feature map of dimension $7 \times 7 \times 1280$.
- **Custom Classification Head:** The stock 1,000-class head is replaced by `BoneTumorHead5Class`:
  - Adaptive Average Pooling: Spatial reduction from $7 \times 7 \times 1280$ to a 1,280-dimensional feature embedding $\mathbf{z}$.
  - Dropout Layer: Inverted dropout with probability $p = 0.25$ for regularization during training (deactivated during evaluation).
  - Linear Projection: Fully connected layer mapping from $\mathbb{R}^{1280} \to \mathbb{R}^5$, yielding unnormalized class logits $\mathbf{z} \in \mathbb{R}^5$.

---

## 5. Multi-Seed Ensemble Strategy

To mitigate optimization stochasticity and minimize generalization variance on minority classes, OsteoXAI deploys a 25-checkpoint soft-voting ensemble:
- **Seed Diversification:** Five independent random training seeds are evaluated:
  $$\mathcal{S} = \{42, 1337, 2026, 2027, 2028\}$$
- **Fold Cross-Validation:** For each seed, models are trained across all 5 cross-validation folds, producing $5 \text{ seeds} \times 5 \text{ folds} = 25$ distinct frozen checkpoints.
- **Soft-Voting Aggregation:** For any query radiograph $\mathbf{x}$, each checkpoint $m \in \{1, \dots, 25\}$ produces a softmax probability vector $\mathbf{p}_m = \text{Softmax}(\mathbf{z}_m)$. The ensemble probability vector $\mathbf{P}_{\text{ensemble}}$ is computed via uniform soft voting:
  $$\mathbf{P}_{\text{ensemble}}(c) = \frac{1}{25} \sum_{m=1}^{25} \mathbf{p}_m(c), \quad c \in \{0, 1, 2, 3, 4\}$$
- **Predicted Class:** Selected via maximum a posteriori decision rule:
  $$\hat{y} = \arg\max_{c \in \{0, \dots, 4\}} \mathbf{P}_{\text{ensemble}}(c)$$
- **Secondary Research Risk Aggregation:** A secondary screening metric is computed as the arithmetic sum of the three malignant probabilities:
  $$\text{Malignant Risk}_{\text{research}} = \mathbf{P}_{\text{ensemble}}(2) + \mathbf{P}_{\text{ensemble}}(3) + \mathbf{P}_{\text{ensemble}}(4)$$

---

## 6. Model Training Protocol & Hyperparameters

All 25 ensemble checkpoints were trained under identical, audited hyperparameter contracts:
- **Optimizer:** AdamW with decoupled weight decay ($\lambda = 5 \times 10^{-4}$) and initial learning rate $\eta = 10^{-3}$.
- **Learning Rate Schedule:** CosineAnnealingWarmRestarts ($T_0 = 10$, $T_{\text{mult}} = 2$, $\eta_{\min} = 10^{-6}$).
- **Loss Function:** `SubtypeWeightedCrossEntropy` incorporating inverse frequency class damping and label smoothing ($\alpha = 0.05$):
  $$\mathcal{L}(\mathbf{y}, \hat{\mathbf{y}}) = -\sum_{c=0}^4 w_c y_c^{\text{smooth}} \log(\hat{y}_c)$$
- **Data Augmentation:** Random horizontal flipping ($p = 0.5$), mild affine rotation ($\pm 10^\circ$), and photometric brightness/contrast adjustment ($\pm 15\%$).
- **Rare-Class Augmentation Safeguard:** Ewing Sarcoma and Chondrosarcoma samples were strictly excluded from MixUp and CutMix convex blending to preserve true, unadulterated lesion morphology.

---

## 7. Explainable AI (XAI) Framework & Algorithmic Modules

OsteoXAI incorporates three foundational XAI paradigms. To preserve computational tractability and local surrogate interpretability, explanations are evaluated on a canonical single model (Seed 42 Fold 0), while predictions leverage the 25-checkpoint ensemble.

### 7.1 Standard Grad-CAM (Gradient-Weighted Class Activation Mapping)
- **Target Conv Layer:** `model.features[8]`.
- **Mathematical Formulation:** For target class $c$, the gradient of logit $y^c$ with respect to feature activation map $A^k$ is pooled across spatial dimensions $i, j$:
  $$\alpha_k^c = \frac{1}{Z} \sum_{i=1}^U \sum_{j=1}^V \frac{\partial y^c}{\partial A_{i, j}^k}$$
- **Negative Gradient Preservation:** Crucially, negative gradients are preserved during spatial summation; $\alpha_k^c$ accurately reflects inhibitory feature channels.
- **Rectified Linear Combination:**
  $$L_{\text{Grad-CAM}}^c = \text{ReLU}\left(\sum_k \alpha_k^c A^k\right)$$
- **Interpolation:** The coarse $7 \times 7$ map is projected to $224 \times 224$ via pure bilinear interpolation without Gaussian smoothing.

### 7.2 Image LIME (Local Interpretable Model-Agnostic Explanations)
- **Superpixel Partitioning:** Uses Simple Linear Iterative Clustering (SLIC) to segment the radiograph into $K \approx 32$ contiguous regions ($n_{\text{segments}} = 32$, compactness = 10.0).
- **Perturbation Generation:** Generates $N = 120$ binary perturbation vectors $\mathbf{z}' \in \{0, 1\}^K$. Masked superpixels are replaced by a localized Gaussian blurred baseline ($\sigma = 8.0$).
- **Distance Weighting:** Evaluates perturbation distance in cosine space:
  $$\pi(\mathbf{z}') = \exp\left(-\frac{D_{\text{cosine}}(\mathbf{z}', \mathbf{1})^2}{\sigma^2}\right)$$
- **Local Surrogate:** Fits a weighted Ridge regression model ($\alpha = 1.0$) with intercept targeting CNN predicted probability $P(Y=c|\mathbf{z}')$:
  $$\min_{\mathbf{w}} \sum_{j=1}^N \pi(\mathbf{z}'_j) \left( f(\mathbf{x}'_j) - (\mathbf{w}^T \mathbf{z}'_j + b) \right)^2 + \alpha \|\mathbf{w}\|_2^2$$
- **Surrogate Fidelity:** Reports the coefficient of determination $R^2$ as an explicit indicator of local linear approximation quality.

### 7.3 Sampled KernelSHAP-Style Superpixel Attribution
- **Coalition Formulation:** Defines a cooperative game over $M \approx 30\text{--}36$ SLIC superpixels.
- **Sampling Budget:** Evaluates $N = 120$ coalitions, deterministically including the base state ($\mathbf{z} = \mathbf{0}$), full state ($\mathbf{z} = \mathbf{1}$), leave-one-in ($|z|=1$), and leave-one-out ($|z|=M-1$) configurations.
- **Shapley Kernel Weights:** Assigns theoretical game-theoretic weights:
  $$\Omega(\mathbf{z}') = \frac{M - 1}{\binom{M}{|\mathbf{z}'|} |\mathbf{z}'| (M - |\mathbf{z}'|)}$$
  Boundary coalitions ($\mathbf{z}=\mathbf{0}, \mathbf{1}$) receive asymptotic weights ($10^6$).
- **Efficiency Property Enforcement:** In unconstrained weighted Ridge regression, the sum of raw Shapley values differs slightly from $\Delta f = f(\mathbf{x}) - f(\mathbf{x}_{\text{baseline}})$. OsteoXAI explicitly distributes the residual post-hoc:
  $$\phi_{c, i} = \text{raw\_phi}_i + \frac{\Delta f - \sum_{j=1}^M \text{raw\_phi}_j}{M}$$
  Residual efficiency error is verified to be $< 10^{-16}$.

---

## 8. Target Class Decoupling & Counterfactual Routing

OsteoXAI decouples the forward prediction decision from post-hoc attribution queries:
- **Default Routing:** Saliency maps are initially generated for the predicted class $\hat{y} = \arg\max \mathbf{P}_{\text{ensemble}}$.
- **Counterfactual Routing:** An investigator can select any target class $c_{\text{target}} \in \{0, 1, 2, 3, 4\}$. The XAI engine routes backpropagation or perturbation evaluation to logit $y^{c_{\text{target}}}$. The resulting visualization highlights image features supporting or detracting from that alternative diagnostic hypothesis.

---

## 9. PACS-Style Web Research Workstation Integration

The software workstation is delivered via an isolated FastAPI service (port 8001) connected to a dark-themed, 4-quadrant web interface:
- **Quadrant 1 (Top-Left):** Case manifest loader, radiograph file selector, and metadata inspector.
- **Quadrant 2 (Top-Right):** Primary viewport with client-side DICOM tools (window/level contrast, color inversion, pan, and zoom).
- **Quadrant 3 (Bottom-Left):** XAI overlay viewport with alpha blending slider, crosshair synchronization with Quadrant 2, and method selection tabs (`Grad-CAM`, `LIME`, `KernelSHAP`).
- **Quadrant 4 (Bottom-Right):** Quantitative 5-class probability distribution bars, Secondary Research Risk gauge, and dynamic explainer telemetry ($R^2$ fidelity for LIME, efficiency residual for SHAP).
- **Comparison Modal:** Synchronized 3-panel modal executing all three explainers consecutively for side-by-side comparative inspection.
- **Privacy & Security:** All images are processed strictly in volatile RAM as `io.BytesIO` streams; zero radiograph files are cached to disk, and no third-party telemetry scripts are embedded.

---

## 10. Automated Software & Verification Protocol

The platform underwent automated testing across five test suites:
- `test_end_to_end_validation.py` (Phase 41): 16 tests covering numerical parity, target semantics, risk aggregation, zero-variance handling, and production firewall.
- `run_multi_xai_browser_qa.py` (Phase 40): 21 Playwright browser checks across Desktop (1920x1080), Laptop (1366x768), and Tablet (768x1024) viewports.
- `test_lime_shap.py` (Phase 39): 15 algorithmic and mathematical tests.
- `test_pacs_frontend.py` (Phase 37): 10 frontend contract and endpoint tests.
- `verify_phase31_integrity.py` (Phase 31): 5 cryptographic hash and split leakage tests.
All 67 tests passed with 100% success rate, verifying software engineering stability.
