# OsteoXAI: Master Viva Voce & Technical Defense Question Bank

**Target:** Thesis Defense, Technical Viva, Oral Examination, Peer Review  
**Authoritative Operational Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Evaluation Date:** September 20, 2026  

---

### Q1: Why was EfficientNet-B0 chosen as the convolutional backbone rather than larger architectures like ResNet-50 or ViT?
**Answer:** EfficientNet-B0 balances parameter efficiency (5.3M parameters) with high feature expressiveness using compound coefficient scaling. On radiographic bone tumor datasets with limited rare-class cohorts ($N = 54$ Ewing, $N = 57$ Chondrosarcoma), heavier backbones (ResNet-50 with 25.6M parameters or Vision Transformers) suffer from severe overfitting, high gradient variance, and extreme computational overhead during 25-checkpoint ensemble inference and post-hoc perturbation loops. EfficientNet-B0 provides an optimal inductive bias, rapid CPU/GPU inference ($< 55$ ms per image), and high feature map resolution at `features[8]`.

### Q2: Why did the research transition from a 3-class system to a 5-class taxonomy?
**Answer:** The legacy 3-class formulation (`NORMAL`, `BENIGN`, `MALIGNANT`) collapsed fundamentally distinct oncological diseases into a single "malignant" label. Osteosarcoma, Ewing Sarcoma, and Chondrosarcoma have completely different biological origins (osteoid matrix vs. neuroectodermal small round blue cells vs. chondroid cartilaginous matrix), peak age demographics, radiographic manifestations (lytic, sclerotic, periosteal onion-skinning vs. rings and arcs calcification), and clinical management paths. Expanding to the standardized 5-class taxonomy (`NORMAL`, `BENIGN`, `OSTEOSARCOMA`, `EWING`, `CHONDROSARCOMA`) provides clinically meaningful subtype differentiation essential for research, while preserving the legacy 3-class production classifier behind an isolated cryptographic firewall.

### Q3: Why does the system utilize a 25-checkpoint soft-voting ensemble for prediction?
**Answer:** The 25-checkpoint ensemble combines 5 independent random training seeds ($42, 1337, 2026, 2027, 2028$) across 5 stratified patient-level cross-validation folds ($5 \times 5 = 25$ models). Deep neural networks exhibit seed-dependent optimization trajectories, particularly on minority classes. Averaging softmax distributions across all 25 checkpoints reduces predictive variance, dampens miscalibration, and achieves a balanced accuracy of $72.15\%$ and malignant sensitivity of $90.21\%$, outperforming any individual single-seed model.

### Q4: Why is patient-level grouping strictly required during dataset splitting?
**Answer:** Multiple radiographic projections (e.g., anteroposterior, lateral, oblique) or serial follow-up studies are frequently obtained for a single patient. If images from the same patient are allowed to span both training and validation/test folds, the network memorizes patient-specific bone anatomy, hardware artifacts, and digitizer noise rather than generalizable pathology markers. Using `StratifiedGroupKFold` on 3,408 unique patient groups guarantees zero patient leakage ($\text{Leakage} = 0$), ensuring genuine out-of-patient generalizability estimates.

### Q5: Why is Ewing Sarcoma classification performance ($50.00\%$ recall) noticeably lower than other classes?
**Answer:** Ewing Sarcoma presents profound machine learning challenges:
1. **Severe Scarcity:** Only 54 radiographs exist in the development pool (1.58% of data).
2. **Radiographic Mimicry:** Ewing sarcoma presents with permeative, "moth-eaten" bone destruction and lamellated periosteal reactions that closely mimic osteomyelitis, aggressive benign lesions (8 misclassified as benign), and chondrosarcoma (14 misclassified as chondrosarcoma).
3. **Anatomical Heterogeneity:** Tumors occur across diaphyseal long bones, flat pelvic bones, and ribs, creating high spatial feature variance that is difficult for a network to capture with only 54 examples.

### Q6: Why was the locked test set (`test_split_LOCKED.csv`) NOT evaluated during this phase?
**Answer:** The locked test set ($N = 390$ images) is an immutable, sealed gold-standard holdout established in Phase 30. Accessing it repeatedly during model development, hyperparameter tuning, or interactive XAI optimization causes subtle informational leakage and metric overfitting ("test-set hunting"). To preserve absolute scientific integrity for future independent blinded verification, the locked test set was protected by cryptographic SHA-256 hash checks and remained 100% sealed (0 accesses).

### Q7: Why was Standard Grad-CAM chosen over Grad-CAM++?
**Answer:** In Phase 34, forensic auditing revealed that the legacy Grad-CAM++ implementation failed model parameter randomization tests ($r = 0.9518$) and target class disambiguation ($r = 0.9737$). This occurred because Grad-CAM++ artificially truncated negative gradients ($\text{relu}(g)$) prior to weighting higher-order derivatives and applied heavy Gaussian post-smoothing, collapsing into an input-edge detector. Standard Grad-CAM preserves full gradient dynamics during global pooling, passing all 11/11 sanity benchmarks.

### Q8: What was fundamentally wrong with the original Grad-CAM++ implementation?
**Answer:** The original implementation in `backend/gradcam_pp.py` contained two critical flaws:
1. It pre-filtered backpropagated gradients through a ReLU gate ($\max(0, g)$) before calculating the second and third derivatives. In deep layers with negative feature logits, this eliminated counter-evidence signals.
2. It passed the resulting saliency map through a broad spatial Gaussian blur filter ($\sigma > 3.0$). The blur dominated the visual appearance, making the heatmap correlate with basic bone silhouettes regardless of class target or model weights.

### Q9: Why does Image LIME NOT require model training or retraining?
**Answer:** LIME (Local Interpretable Model-agnostic Explanations) is a post-hoc explainer. It does not train or modify the deep neural network. Instead, it treats the frozen, pre-trained CNN as a black-box oracle. For a single query image, LIME generates $N = 120$ perturbed instances by toggling superpixels, queries the frozen CNN to observe output probability shifts, and fits a simple, local linear Ridge regression surrogate over those perturbation samples.

### Q10: Why was the historical Phase 32 report claiming "LIME has 0% accuracy" scientifically invalid?
**Answer:** The historical report evaluated LIME using a classification accuracy metric designed for supervised models. LIME is an explanatory surrogate, not a classifier. Evaluating whether a local linear model trained on 120 synthetic perturbations of a single image can classify global validation images is a category error. When properly evaluated via surrogate fidelity ($R^2 = 0.3137$) and standardized deletion/insertion metrics, LIME provides valid local linear explanations.

### Q11: What is Sampled KernelSHAP-style attribution?
**Answer:** It is a post-hoc perturbation method that frames feature attribution as a cooperative game. Pixels are grouped into $M$ superpixels ("players"). Coalitions of superpixels are created by masking unselected regions, and the resulting instances are evaluated through the frozen network. The marginal contributions are weighted using the exact game-theoretic Shapley kernel, and a weighted linear regression solves for the Shapley values $\phi_i$.

### Q12: Why is the OsteoXAI SHAP implementation NOT "Exact SHAP"?
**Answer:** Exact Shapley value calculation requires computing marginal contributions over all $2^M$ possible coalitions. For our superpixel setting ($M = 30\text{--}36$), $2^{36} \approx 6.87 \times 10^{10}$ combinations. Evaluating that many forward passes would require months of compute per image. OsteoXAI evaluates $N = 120$ sampled coalitions ($< 10^{-7}\%$ of the space). Calling a sample of 120 combinations "exact" is mathematically false. It is an empirical approximation, properly designated as *Sampled KernelSHAP-style attribution*.

### Q13: What baseline reference does OsteoXAI use for SHAP and LIME, and why?
**Answer:** OsteoXAI uses a localized Gaussian blurred baseline ($\sigma = 6.0\text{--}8.0$). In radiography, using a pure black (0) or white (255) baseline creates sharp, artificial high-frequency edges and high-contrast borders that do not exist in medical imaging. These artificial borders distort convolutional feature maps. A localized Gaussian blur removes diagnostic trabecular texture and matrix mineralization while maintaining the natural radiopacity and anatomical boundaries of the bone.

### Q14: How is the Efficiency Axiom enforced in OsteoXAI's KernelSHAP?
**Answer:** In unconstrained weighted Ridge regression with finite sampling ($N=120$), the sum of raw Shapley values $\sum_{i=1}^M \text{raw\_phi}_i$ approximately equals $\Delta f = f(x) - f(x_{\text{baseline}})$, but has small floating-point residuals ($10^{-5}$ to $10^{-8}$). In `backend/investigational_5class/xai_shap.py`, this residual discrepancy is explicitly distributed across the $M$ superpixels post-hoc:
$$\phi_{c, i} = \text{raw\_phi}_i + \frac{\Delta f - \sum \text{raw\_phi}}{M}$$
This guarantees mathematical efficiency ($|\sum \phi_i - \Delta f| < 10^{-16}$), but it is the result of explicit post-hoc residual redistribution, not an emergent property of exact combinatorial enumeration.

### Q15: Why does KernelSHAP attribution depend on superpixel segmentation?
**Answer:** Shapley values are calculated for coalitional entities. Because single pixels cannot be meaningfully masked without creating high-frequency noise, pixels are grouped into contiguous superpixels via SLIC. The boundaries of these superpixels dictate the spatial units evaluated. When SLIC parameters change ($M=30$ vs. $M=45$), the spatial partition changes, yielding an attribution correlation of $r = 0.5372$. The visual explanation is conditioned on the superpixel algorithm.

### Q16: Why is there an asymmetry between prediction scope (25 checkpoints) and explanation scope (1 checkpoint)?
**Answer:** Running 120 perturbation forward passes for LIME or SHAP across all 25 ensemble checkpoints would require 3,000 forward passes per image ($\approx 6$ minutes per query), making interactive research workstations unusable. More importantly, backpropagating gradients (Grad-CAM) or fitting local surrogates (LIME) across 25 independently trained feature spaces averages out distinct internal representations, diluting explanatory interpretability. Explaining a canonical model (Seed 42 Fold 0) provides a faithful, concrete representation of a representative network's decision boundary.

### Q17: Why is the malignant risk sum designated strictly as a "Secondary Research Aggregation"?
**Answer:** The sum $P(\text{Osteosarcoma}) + P(\text{Ewing}) + P(\text{Chondrosarcoma})$ is an arithmetic combination of non-calibrated research softmax probabilities. It was created to observe aggregate sensitivity ($90.21\%$) for screening research. Calling it a "clinical malignancy probability" or "cancer risk score" would imply diagnostic calibration and clinical validation that do not exist.

### Q18: Why is an XAI heatmap NOT equivalent to a tumor segmentation?
**Answer:** An XAI heatmap illustrates which pixels influenced the deep network's final activation layer. A network may focus on peri-tumoral cortical thinning, soft tissue displacement, adjacent healthy bone architecture, or even radiographic markers. It does not segment histological tumor margins, determine whether tissue is necrotic or viable, or indicate surgical resection margins.

### Q19: What are the three most significant limitations of this project?
**Answer:**
1. **Severe Rare-Class Sample Scarcity:** Only 54 Ewing and 57 Chondrosarcoma radiographs exist in the development pool, directly limiting Ewing recall ($50.00\%$).
2. **Lack of Independent Lesion Reference Standards:** Without radiologist-drawn ROI ground truth, localization accuracy (IoU against expert masks) cannot be formally verified.
3. **Retrospective Unicentric Origin:** The dataset has not been validated prospectively across diverse hospital radiology environments.

### Q20: Why can OsteoXAI NOT be used in a hospital today?
**Answer:** OsteoXAI is an investigational software prototype. It has not undergone prospective multi-center clinical trials, has not been tested for reader-assist utility with practicing radiologists, has not been reviewed or cleared by medical device regulators (FDA, CE-MDR), and carries known error modes (such as an $8.73\%$ false-negative rate where malignancies are classified as benign).

### Q21: What happens when an investigator selects a target class that differs from the predicted class?
**Answer:** OsteoXAI decouples the classification decision from the attribution query. When an investigator selects a non-predicted class (e.g., targeting `NORMAL` when the model predicted `CHONDROSARCOMA`), the XAI engine routes backpropagation or surrogate regression to the logit of the selected class. The resulting heatmap reveals counterfactual feature associations—highlighting which image regions supported or detracted from that alternative hypothesis.

### Q22: Why was multimodal radiomics retained only as secondary analysis rather than the primary classifier?
**Answer:** In Phase 31 ablation experiments, a radiomics-only MLP achieved only $51.71\%$ accuracy and $47.16\%$ balanced accuracy. While a high-CNN multimodal fusion (0.70 CNN + 0.10 Radiomics + 0.20 Fusion) achieved $76.45\%$ accuracy, radiomics extraction requires pre-segmented lesion masks, creating a dependency on manual contouring that defeats automated screening workflows. The 5-seed CNN ensemble operates directly on raw radiographs with higher malignant sensitivity ($90.21\%$ vs. $88.10\%$).

### Q23: How was the production system protected from regressions or contamination during Phase 31–42?
**Answer:** The production system (`backend/server.py`, `backend/hybrid_classifier.py`, `bone_tumor_efficientnet.pth`) operates on a separate port (8000) under an independent namespace. A cryptographic firewall script computed SHA-256 hashes of all protected production code and model weights before and after every phase, verifying bitwise invariance across the entire development sequence.

### Q24: How was data leakage prevented across folds?
**Answer:** Leakage was prevented through a three-tier protocol:
1. **Patient Grouping:** All images sharing a patient identifier were assigned to the same fold via `StratifiedGroupKFold`.
2. **Feature Extraction Fit:** All scalers, normalizations, and class weights were computed strictly on training folds and applied downstream to validation folds.
3. **Cryptographic Deduplication:** SHA-256 and MD5 image manifests verified zero image collisions between splits.

### Q25: What does the 67/67 automated validation score actually mean?
**Answer:** The 67/67 score represents cumulative passes across five automated software engineering, cryptographic, and algorithmic test suites (Phase 41 E2E: 16/16; Phase 40 Browser QA: 21/21; Phase 39 LIME/SHAP: 15/15; Phase 37 UI: 10/10; Phase 31 Integrity: 5/5). It proves that the software code, API contracts, numerical equations, and UI components execute reliably without software crashes, numerical divergence, or firewall breaches. It is an **automated research-system validation**, not a clinical diagnostic validation.
