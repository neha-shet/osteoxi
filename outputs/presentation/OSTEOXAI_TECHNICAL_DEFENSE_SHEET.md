# OSTEOXAI: TECHNICAL DEFENSE SHEET
## Concise, Evidence-Based Justifications for Core Engineering Decisions
**Project:** OsteoXAI Diagnostic Decision-Support Prototype  
**Audience:** Technical Viva Examiners, Project Reviewers, Capstone Evaluators  

---

### 1. Why EfficientNet-B0?
- **Justification:** EfficientNet-B0 achieves high representation fidelity on medical images with only 5.3 million parameters. Its compound scaling method simultaneously balances network depth, width, and resolution, capturing subtle bone textures (trabeculae, periosteal reactions) without parameter bloat.

### 2. Why not ResNet-50 or VGG-16?
- **Justification:** ResNet-50 has 25.6M parameters and VGG-16 has 138M parameters. In a dataset with only 23 training images for Ewing's Sarcoma and 14 for Chondrosarcoma, larger architectures rapidly overfit and memorize background noise rather than generalizable bone pathology.

### 3. Why Radiomics?
- **Justification:** Radiomics extracts explicit, handcrafted mathematical descriptors (Haralick texture, margin spiculation, cortical disruption) that directly reflect clinical radiological vocabulary. They provide an orthogonal, non-latent source of quantitative evidence that grounds deep embeddings in clinical reality.

### 4. Why Hybrid Fusion?
- **Justification:** Neither deep convolutional embeddings nor handcrafted radiomic features are complete on their own. Deep features excel at overall shape context; radiomics excels at quantified spatial grey-level co-occurrences. Multimodal fusion synthesizes complementary visual and statistical domains.

### 5. Why exactly 145 Dimensions?
- **Justification:** The 145D vector is composed of:
  - 128 dimensions from the deep vision embedding (`features[8]` projection).
  - 5 dimensions from scaled CNN class probabilities ($2.0 \times \mathbf{p}_{\text{cnn}}$).
  - 12 dimensions from engineered musculoskeletal oncology biomarkers (radiomic indices 14 to 25).
  - Total: $128 + 5 + 12 = 145$.

### 6. Why Grad-CAM?
- **Justification:** Grad-CAM provides coarse 2D spatial localization by computing gradient-weighted activations of the final convolutional layer (`features[8]`). It gives an immediate visual audit of whether the network attended to the bone shaft or irrelevant background markers.

### 7. Why Grad-CAM++?
- **Justification:** Standard Grad-CAM computes uniform global pooling of gradients, which can wash out multi-focal lesions or small bone breaches. Grad-CAM++ incorporates positive higher-order partial derivatives to provide sharper, pixel-weighted attention over multi-focal lesions.

### 8. Why LIME?
- **Justification:** LIME offers model-agnostic local interpretability by segmenting the radiograph into superpixels and perturbing them to identify which anatomical bone segments positively or negatively contributed to the classification score.

### 9. Why SHAP?
- **Justification:** SHAP applies game-theoretic Shapley values across the 26 radiomic features to mathematically attribute marginal credit, revealing to the clinician exactly which clinical descriptors (e.g., cortical disruption vs. matrix density) pushed the prediction.

### 10. Why a Validation Set?
- **Justification:** The validation set ($N=388$) is strictly for iterative engineering: early stopping, learning rate scheduling, threshold calibration, and hyperparameter tuning, preventing optimization bias from corrupting the test partition.

### 11. Why a Locked Test Set?
- **Justification:** The locked test set ($N=390$) was cryptographically isolated and frozen before model development. It was never accessed during training, tuning, or threshold adjustment, ensuring that final performance metrics reflect unbiased, single-shot evaluation.

### 12. Why a Patient-Level Split?
- **Justification:** Multiple radiographic projections (AP, Lateral, Oblique) of the same patient share identical bone morphology and tumor genetics. If Patient X's AP view is in Train and Lateral view is in Test, the model simply memorizes the patient's individual anatomy, producing false "data leakage" accuracy.

### 13. Why not use Google Images for Training?
- **Justification:** Uncurated web images lack biopsy confirmation, contain non-radiographic content, feature burned-in clinical annotations, and include dual-modality collages (like `EXT_CS_02`). Training on noisy web images corrupts feature representations and violates medical dataset integrity.

### 14. Why is Ewing's Sarcoma difficult to classify?
- **Justification:** Ewing's Sarcoma presents as an aggressive, permeative "small round cell" osteolytic process that lacks dense matrix calcification. Its radiographic appearance closely mimics acute osteomyelitis, eosinophilic granuloma, and osteolytic osteosarcoma. With only 23 training images, the CNN cannot capture its full anatomical variability.

### 15. Why is Chondrosarcoma difficult to classify?
- **Justification:** Low-grade Chondrosarcoma shares near-identical radiographic features (punctate cartilaginous calcification, endosteal scalloping) with benign enchondroma. Even specialized MSK radiologists frequently require histopathological correlation to distinguish them on plain radiographs.

### 16. Why not simply add a hardcoded rule for rare classes?
- **Justification:** Hardcoded heuristic rules (e.g., "If periosteal reaction $> 0.8$, classify as Ewing") create brittle software that fails catastrophically on edge cases. In medicine, heuristic rules introduce uncalibrated false positives and break probability distribution validity.

### 17. Why was Candidate C permanently rejected?
- **Justification:** Candidate C (focal loss $\gamma=2.0$) increased catastrophic tumor false negatives from 29 to 34 cases and caused Osteosarcoma recall to drop from 90% to 83.3%. In oncology decision-support, sacrificing majority cancer detection to artificially boost an under-sampled rare class is clinically unacceptable.

### 18. Why does the Production Baseline remain Frozen?
- **Justification:** In medical AI, models must be frozen once evaluated to preserve regulatory auditability and prevent silent regression. Our ablation audit proved that rare-class failure is an upstream data scarcity issue, which cannot be solved by re-tuning weights without new clinical data.
