# OSTEOXAI: COMPREHENSIVE VIVA QUESTIONS & DEFENSE GUIDE
## 55 Rigorous Questions & Answers Across 17 Technical Categories
**Project:** OsteoXAI — Explainable AI for Bone Tumor Classification from Plain Radiographs  
**Academic Context:** Senior Capstone / Final Year Engineering Defense  
**Governance:** Strict Alignment with Frozen Production Baseline & Empirical Audit Evidence  

---

## SECTION A: BASIC PROJECT QUESTIONS

### Q1: What is OsteoXAI in one sentence?
- **SHORT VIVA ANSWER:** OsteoXAI is an academic research prototype providing an explainable, multimodal decision-support pipeline that classifies plain bone radiographs into five diagnostic categories using deep vision embeddings, handcrafted radiomics, and interpretability methods.
- **DEEPER ANSWER:** The system addresses radiographic ambiguity in musculoskeletal oncology by coupling a transfer-learned EfficientNet-B0 backbone with a 26-feature radiomics extraction engine. These representations are synthesized via a 145-dimensional log-linear geometric consensus fusion head, producing multi-class probabilities, calibrated MSTS clinical urgency staging, and multi-faceted XAI visual attributions (Grad-CAM, Grad-CAM++, LIME, SHAP, Saliency).
- **IMPORTANT CAUTION:** Never say "OsteoXAI diagnoses bone cancer." It is an AI-assisted classification and decision-support prototype; clinical diagnostic authority remains solely with qualified medical specialists.

### Q2: What are the five diagnostic classes classified by the model?
- **SHORT VIVA ANSWER:** Osteosarcoma (0), Ewing's Sarcoma (1), Chondrosarcoma (2), Benign Bone Lesion (3), and Normal Bone (4).
- **DEEPER ANSWER:** Classes 0, 1, and 2 represent primary malignant bone sarcomas; Class 3 encompasses non-malignant neoplasms and pseudotumors (e.g., osteochondroma, enchondroma, non-ossifying fibroma, simple bone cyst); Class 4 represents healthy skeletal radiographs free of focal neoplastic lesions.
- **IMPORTANT CAUTION:** Do not state that the model identifies specific benign histologies (e.g., giant cell tumor vs. osteoblastoma); all benign entities are pooled under Class 3.

### Q3: Why is plain radiography (X-ray) chosen over advanced modalities like MRI or CT?
- **SHORT VIVA ANSWER:** Plain radiography is the universal, low-cost first-line imaging modality for all suspected bone pathology worldwide, making early decision-support tools most impactful at this clinical entry point.
- **DEEPER ANSWER:** While MRI provides superior soft-tissue resolution and CT evaluates micro-trabecular architecture, international orthopedic oncology guidelines (e.g., NCCN, ESMO) mandate plain radiography as the essential primary triage tool. Radiographs uniquely display pattern of bone destruction (Lodwick grade) and periosteal reaction across large anatomical fields.
- **IMPORTANT CAUTION:** Acknowledge that plain X-rays cannot replace MRI for local compartmental staging or chest CT for pulmonary metastasis screening.

### Q4: Is OsteoXAI an autonomous diagnostic tool?
- **SHORT VIVA ANSWER:** Absolutely not; it is strictly an AI-assisted decision-support prototype intended to assist human experts by highlighting suspicious patterns and providing quantified texture descriptors.
- **DEEPER ANSWER:** Autonomous diagnosis is clinically unsafe, ethically impermissible, and legally unapproved. OsteoXAI outputs probabilities and model attention to augment human radiological interpretation, never to supersede clinical biopsy and histopathology.
- **IMPORTANT CAUTION:** Always emphasize that final diagnosis requires tissue biopsy and multidisciplinary tumor board review.

---

## SECTION B: DATASET & REPOSITORY QUESTIONS

### Q5: What is the physical size and composition of your dataset?
- **SHORT VIVA ANSWER:** The clean physical dataset contains 3,758 verified plain radiographs after quarantining 4 exact cross-class duplicates from an initial 3,762 raw images.
- **DEEPER ANSWER:** The physical dataset consists of 1,890 Normal Bone (50.3%), 1,527 Benign Bone Lesion (40.6%), 298 Osteosarcoma (7.9%), 29 Ewing's Sarcoma (0.77%), and 18 Chondrosarcoma (0.48%).
- **IMPORTANT CAUTION:** Do not cite unverified historical claims of "5,458 images"; the physical on-disk repository contains exactly 3,758 clean images.

### Q6: How was the dataset split, and what are the partition sizes?
- **SHORT VIVA ANSWER:** The dataset was split into 2,980 training images, 388 validation images, and 390 locked test images using group-aware stratified partitioning.
- **DEEPER ANSWER:** The split preserves identical class proportions across partitions while preventing patient-level image series from leaking across splits. The locked test set ($N=390$) was cryptographically isolated and reserved exclusively for un-tuned final evaluation.
- **IMPORTANT CAUTION:** Never touch or retrain on the locked test partition; it is frozen to prevent data snooping.

### Q7: What is the degree of class imbalance in the training set?
- **SHORT VIVA ANSWER:** Severe class imbalance exists, with Normal and Benign cases comprising 91% of training data, while Ewing's Sarcoma (23 images) and Chondrosarcoma (14 images) make up just 1.24% combined.
- **DEEPER ANSWER:** The ratio of Benign to Ewing's Sarcoma in training is $52.7:1$ ($1,213:23$), and Benign to Chondrosarcoma is $86.6:1$ ($1,213:14$). This steep imbalance creates dominant optimization gradients toward majority classes during standard backpropagation.
- **IMPORTANT CAUTION:** Be honest about the sample sizes; 23 Ewing images represent approximately 13–15 unique patient encounters.

### Q8: What was the duplicate quarantine step?
- **SHORT VIVA ANSWER:** Automated SHA-256 bitwise hashing identified 4 exact duplicate files that were erroneously labeled across multiple conflicting categories; these were quarantined prior to model evaluation.
- **DEEPER ANSWER:** Exact bitwise duplicates with conflicting class labels (e.g., an identical file present in both Benign and Normal) distort cross-entropy loss and produce artificial accuracy spikes. These 4 files were segregated into an quarantine archive.
- **IMPORTANT CAUTION:** Differentiate between exact cryptographic duplicates and multi-view sequential series from the same patient.

---

## SECTION C: MACHINE LEARNING & PREPROCESSING

### Q9: Describe the image preprocessing pipeline from raw file to neural tensor.
- **SHORT VIVA ANSWER:** Uploaded images are converted to grayscale, resized to $384 \times 384$ using Lanczos interpolation, scaled to $[0, 1]$, letterbox-padded to $224 \times 224$, and normalized using ImageNet channel statistics.
- **DEEPER ANSWER:** Lanczos-4 kernel filtering preserves fine trabecular and cortical micro-textures. Reflection letterbox padding prevents aspect ratio distortion when handling non-square radiographs (e.g., long leg films). Tensor transformation normalizes values to ImageNet means and standard deviations ($\mu=[0.485, 0.456, 0.406]$, $\sigma=[0.229, 0.224, 0.225]$).
- **IMPORTANT CAUTION:** Avoid bilinear interpolation for medical radiographs as it tends to blur delicate periosteal spiculation.

### Q10: What is the purpose of the Input Validation module?
- **SHORT VIVA ANSWER:** The Input Validator acts as an automated pre-inference safety gate that intercepts non-radiographic uploads, corrupted files, and cross-sectional CT/MRI scans before they reach the classifier.
- **DEEPER ANSWER:** It evaluates pixel histogram distributions, aspect ratios, dynamic range variance, and modality cross-entropy to reject photographs, documents, dual-panel CT/X-ray collages, and blank files. It also identifies inverted negative scans and corrects polarity.
- **IMPORTANT CAUTION:** Do not claim the validator completely solves out-of-distribution detection; it screens common unsuitable uploads.

### Q11: What is the two-tier classification strategy?
- **SHORT VIVA ANSWER:** Tier 1 acts as a calibrated binary gate separating Normal Bone from Tumor; Tier 2 performs multi-class subtype evaluation across specific neoplastic entities.
- **DEEPER ANSWER:** In Tier 1, a calibrated threshold ($\tau^* = 0.500$) evaluates whether bone pathology is present. If normal bone probability strongly dominates, the physiological normal gate stabilizes the prediction to prevent false alarms on healthy individuals.
- **IMPORTANT CAUTION:** Emphasize that Tier 1 and Tier 2 operate cooperatively via the geometric consensus ensemble, not as disconnected models.

---

## SECTION D: CONVOLUTIONAL NEURAL NETWORKS (CNN)

### Q12: Why use a deep CNN for bone radiograph classification?
- **SHORT VIVA ANSWER:** Deep CNNs automatically learn hierarchical spatial features—ranging from low-level cortical edge gradients to high-level lesion morphology—directly from pixel arrays without manual feature engineering.
- **DEEPER ANSWER:** Convolutional layers maintain spatial translation equivariance, enabling the network to detect bone erosion, periosteal reactions, and medullary mottling regardless of where the tumor appears along the bone shaft.
- **IMPORTANT CAUTION:** Clarify that CNNs require large, diverse datasets to learn invariant features, which is why rare classes suffer under low sample sizes.

### Q13: What does the CNN learn from a radiograph? Does it "understand" bone biology?
- **SHORT VIVA ANSWER:** The CNN learns statistical correlations between pixel intensity patterns and diagnostic labels; it does not understand biological or cellular pathology.
- **DEEPER ANSWER:** Receptive fields in early layers respond to high-contrast interfaces (cortical margins, soft-tissue boundaries), middle layers capture texture coarseness (trabecular disorganization), and deeper layers activate on complex geometries (Codman's triangle, sunburst spiculation, expansile blowout).
- **IMPORTANT CAUTION:** Never personify the model by stating it "diagnoses like an oncologist."

---

## SECTION E: EFFICIENTNET-B0 BACKBONE

### Q14: Why choose EfficientNet-B0 over ResNet-50 or VGG-16?
- **SHORT VIVA ANSWER:** EfficientNet-B0 achieves competitive accuracy with significantly fewer parameters (5.3M vs. 25.6M in ResNet-50), reducing overfitting risks on our small dataset while maintaining high computational efficiency.
- **DEEPER ANSWER:** EfficientNet uses compound scaling, jointly balancing network depth, width, and image resolution using fixed compound coefficients. Its MBConv (mobile inverted bottleneck) blocks with squeeze-and-excitation (SE) modules capture inter-channel dependencies effectively, which is vital for subtle trabecular texture.
- **IMPORTANT CAUTION:** A larger model like ResNet-152 or ViT would suffer severe parameter over-capacity and memorization given only 23 training Ewing cases.

### Q15: What is the embedding dimension extracted from the backbone?
- **SHORT VIVA ANSWER:** The backbone outputs a 128-dimensional dense visual embedding.
- **DEEPER ANSWER:** The final 1280-channel feature map from `features[8]` is adaptively average-pooled and passed through an embedding projection block: `Linear(1280, 256) -> BatchNorm1d -> SiLU -> Dropout(0.2) -> Linear(256, 128)`.
- **IMPORTANT CAUTION:** Do not confuse the 1280-channel raw conv feature depth with the 128D compact embedding vector.

---

## SECTION F: RADIOMICS & TEXTURE DESCRIPTORS

### Q16: What is radiomics, and why include it in a deep learning project?
- **SHORT VIVA ANSWER:** Radiomics extracts engineered mathematical and statistical descriptors from medical images, providing explicit domain-grounded texture, morphology, and clinical tumor markers that complement deep features.
- **DEEPER ANSWER:** While deep learning learns latent patterns, radiomics computes clinically verified biomarkers (Haralick texture, cortical disruption, transition zone width) that mirror the diagnostic vocabulary used by musculoskeletal radiologists.
- **IMPORTANT CAUTION:** Radiomics features are handcrafted mathematical functions and are sensitive to image noise and segmentation boundary accuracy.

### Q17: How many radiomic features are extracted, and what are their categories?
- **SHORT VIVA ANSWER:** The system extracts 26 numerical radiomic features across four categories: First-Order Statistics (8), Haralick GLCM Texture (6), Morphological Geometry (6), and Bone Oncology Biomarkers (6).
- **DEEPER ANSWER:**
  - *First-Order:* Mean, std, skewness, kurtosis, discrete Shannon entropy, p10, p90, intensity range.
  - *Haralick GLCM:* Contrast, dissimilarity, homogeneity, energy, correlation, angular second moment (ASM).
  - *Morphology:* Area ratio, circularity, spiculation index, solidity, eccentricity, convexity.
  - *Oncology:* Cortical disruption index, periosteal reaction score, matrix mineralization density, zone of transition width, trabecular disorganization, lytic-to-sclerotic ratio.
- **IMPORTANT CAUTION:** Acknowledge that the 26 features are derived from automated lesion approximations, not manual ground-truth segmentations.

### Q18: What is a Haralick Gray-Level Co-occurrence Matrix (GLCM)?
- **SHORT VIVA ANSWER:** A GLCM quantifies spatial relationships between pairs of pixels with specific gray levels at defined distances and angles, capturing fine trabecular bone texture.
- **DEEPER ANSWER:** Images are quantized into 32 levels, and co-occurrence frequencies $P(i, j | d, \theta)$ are calculated across distances $d \in \{1, 2, 4\}$ and angles $\theta \in \{0, \pi/4, \pi/2, 3\pi/4\}$. Contrast measures local intensity variations, while homogeneity reflects structural uniformity.
- **IMPORTANT CAUTION:** Gray levels must be quantized to prevent sparse, unstable co-occurrence matrices.

---

## SECTION G: MULTIMODAL HYBRID FUSION

### Q19: What constitutes the 145-dimensional feature vector in the fusion stage?
- **SHORT VIVA ANSWER:** The 145D vector combines the 128D deep visual embedding, 5D scaled raw CNN multi-class probabilities ($2.0 \times \mathbf{p}_{\text{cnn}}$), and 12 oncology radiomic features.
- **DEEPER ANSWER:**
  $$\mathbf{x}_{\text{fusion}} = [\mathbf{e}_{\text{deep}} (128\text{D}), \; 2.0 \cdot \mathbf{p}_{\text{cnn}} (5\text{D}), \; \mathbf{r}_{\text{oncology}} (12\text{D})] \in \mathbb{R}^{145}$$
  This vector is standardized using precomputed training means and standard deviations, then evaluated by a calibrated linear logistic classifier.
- **IMPORTANT CAUTION:** State clearly that 12 oncology radiomic features are used in the classifier vector, while all 26 features are extracted for clinical reporting and radar visualization.

### Q20: How does the geometric consensus ensemble work mathematically?
- **SHORT VIVA ANSWER:** It computes an equal-weight geometric mean between the raw CNN probabilities and the multimodal fusion head probabilities: $\log p_{\text{ens}, c} = 0.50 \log p_{\text{cnn}, c} + 0.50 \log p_{\text{fusion}, c}$.
- **DEEPER ANSWER:** By combining log probabilities in equal proportion, neither model can dominate if the other is confident and divergent. If the binary CNN indicates healthy bone ($\ge 50\%$) and normal multi-class probability exceeds benign, an anatomical normal anchor ($+1.5$ log prior) is applied to prevent false alarms.
- **IMPORTANT CAUTION:** Do not describe this as simple linear probability averaging; it is a logarithmic geometric consensus.

---

## SECTION H: EXPLAINABLE AI (XAI) CONCEPTS

### Q21: Why is explainability mandatory in clinical decision-support AI?
- **SHORT VIVA ANSWER:** Explainability is essential to establish clinical trust, verify that the network relies on true pathological anatomy rather than artifacts, and satisfy medical software auditability standards.
- **DEEPER ANSWER:** High accuracy can be achieved via "Clever Hans" shortcuts (e.g., hospital radiographic markers, patient positioners, collimator borders). XAI exposes model attention, enabling clinicians to audit whether model focus aligns with clinical lesion boundaries.
- **IMPORTANT CAUTION:** XAI does not prove medical truth; it only reveals what influenced the model's computation.

### Q22: What are the differences between spatial attribution and feature attribution?
- **SHORT VIVA ANSWER:** Spatial attribution (Grad-CAM, Saliency) highlights *where* in the 2D image the model focused, while feature attribution (SHAP) explains *which* numerical radiomic features drove the classification score.
- **DEEPER ANSWER:** Grad-CAM produces spatial heatmaps over convolutional activation maps; SHAP computes Shapley values assigning positive or negative credit to engineered radiomic descriptors (e.g., cortical disruption index $+0.24$, matrix density $-0.12$).
- **IMPORTANT CAUTION:** Never conflate attention heatmaps with clinical tumor boundaries.

---

## SECTION I: GRAD-CAM & GRAD-CAM++

### Q23: How does Grad-CAM compute model attention?
- **SHORT VIVA ANSWER:** Grad-CAM calculates the gradients of the target class score with respect to feature activation maps of the final convolutional layer, global-average-pools them into weights, and computes a ReLU-activated weighted sum.
- **DEEPER ANSWER:** For class $c$ and feature map $A^k$:
  $$\alpha_k^c = \frac{1}{Z} \sum_{i} \sum_{j} \frac{\partial y^c}{\partial A_{i,j}^k}, \quad L_{\text{Grad-CAM}}^c = \text{ReLU}\left(\sum_{k} \alpha_k^c A^k\right)$$
  The resulting map is upsampled via bilinear interpolation and mapped across the input image.
- **IMPORTANT CAUTION:** Target layer selection matters; in our model, Grad-CAM is attached to `features[8]` (the final 1280-channel conv layer).

### Q24: What advantage does Grad-CAM++ provide over standard Grad-CAM?
- **SHORT VIVA ANSWER:** Grad-CAM++ uses second- and third-order partial derivatives to weight individual pixels, providing sharper localization and better attention over multi-focal or composite lesions.
- **DEEPER ANSWER:** In standard Grad-CAM, uniform pooling over gradients can cancel out positive and negative contributions across large lesions. Grad-CAM++ weights pixel locations non-linearly, resolving sub-regions of interest with higher spatial fidelity.
- **IMPORTANT CAUTION:** Grad-CAM++ is computationally more intensive as it calculates higher-order gradient tensors.

---

## SECTION J: LIME & SHAP

### Q25: How does LIME operate on plain radiographs?
- **SHORT VIVA ANSWER:** LIME segments the radiograph into interpretable superpixels (using SLIC or watershed), randomly perturbs them by masking regions with gray values, and fits a sparse linear surrogate model to quantify segment contributions.
- **DEEPER ANSWER:** The surrogate model optimizes:
  $$\xi(x) = \arg\min_{g \in G} \mathcal{L}(f, g, \pi_x) + \Omega(g)$$
  Superpixels with positive coefficients highlight bony regions supporting the prediction; negative coefficients highlight regions pulling the prediction away.
- **IMPORTANT CAUTION:** LIME superpixel segmentations are non-deterministic and can vary slightly across perturbation random seeds.

### Q26: How is SHAP implemented in OsteoXAI?
- **SHORT VIVA ANSWER:** SHAP calculates Shapley values from cooperative game theory across the 26 radiomic features, determining each feature's marginal contribution relative to the training baseline.
- **DEEPER ANSWER:** Using background reference distributions from the training set, SHAP attributes credit:
  $$\phi_i(v) = \sum_{S \subseteq N \setminus \{i\}} \frac{|S|!(|N|-|S|-1)!}{|N|!} (v(S \cup \{i\}) - v(S))$$
  Features like high cortical disruption and wide transition zone emerge as top positive drivers for malignant classes.
- **IMPORTANT CAUTION:** Do not claim SHAP was computed across all 50,000 image pixels; it is computed across engineered radiomic features.

---

## SECTION K: BACKEND & API ARCHITECTURE

### Q27: What technology stack powers the OsteoXAI backend?
- **SHORT VIVA ANSWER:** The backend is built using Python 3.14 and FastAPI, utilizing PyTorch for deep vision inference, Scikit-Image/SciPy for radiomics, and NumPy for multimodal fusion.
- **DEEPER ANSWER:** FastAPI provides asynchronous REST endpoints (`/api/analyze`, `/api/health`, `/api/report`), automatic OpenAPI documentation, and fast JSON serialization. Inference is executed in `torch.no_grad()` evaluation mode to prevent memory accumulation.
- **IMPORTANT CAUTION:** Highlight that the backend enforces strict separation between model weights and API routing.

### Q28: How does the `/api/analyze` endpoint process a clinical upload?
- **SHORT VIVA ANSWER:** It decodes the base64 or multipart image, passes it through the Input Validator, triggers parallel CNN forward pass and radiomics extraction, executes fusion classification, computes XAI heatmaps, and returns a unified JSON telemetry response.
- **DEEPER ANSWER:** Telemetry includes: predicted class, 5-class calibrated probability distribution, MSTS staging advisory, 26 radiomic metrics, base64 heatmaps (Grad-CAM, Grad-CAM++, LIME, Saliency), and validator audit metadata.
- **IMPORTANT CAUTION:** Emphasize that all computation occurs server-side without reliance on external cloud APIs.

---

## SECTION L: FRONTEND & CLINICAL USER INTERFACE

### Q29: Describe the user experience workflow in the frontend workstation.
- **SHORT VIVA ANSWER:** The user uploads a radiograph, views validation status, selects anatomical skeletal landmarks, inspects the radiograph in a PACS-style viewer (window/level, zoom, invert), and reviews classification probabilities alongside interactive XAI heatmaps.
- **DEEPER ANSWER:** Developed in lightweight vanilla JavaScript, CSS3, and HTML5, the frontend incorporates interactive skeleton mapping, radar charts for oncology biomarkers, side-by-side XAI comparison sliders, and one-click clinical report generation.
- **IMPORTANT CAUTION:** Emphasize that the UI is explicitly labeled as an "AI-Assisted Analysis Prototype."

---

## SECTION M: LOCKED-TEST PERFORMANCE & EVALUATION

### Q30: What is your model's overall locked-test performance?
- **SHORT VIVA ANSWER:** On the frozen locked test set ($N=390$), the model achieved 85.13% Tumor Sensitivity, 90.00% Osteosarcoma Recall, 71.79% Normal Specificity, and 86.23% Balanced Accuracy.
- **DEEPER ANSWER:** The model exhibited a Macro-F1 score of 0.6695, an Expected Calibration Error (ECE) of 0.1499, a Brier score of 0.4434, and produced 29 Tumor-to-Normal false negatives out of 195 tumor cases.
- **IMPORTANT CAUTION:** Immediately follow up by explaining that Ewing and Chondrosarcoma test counts were only 3 and 2 images respectively.

### Q31: What is the difference between accuracy and balanced accuracy?
- **SHORT VIVA ANSWER:** Standard accuracy is biased toward majority classes in imbalanced datasets, whereas balanced accuracy is the unweighted macro-average of recall across all classes.
- **DEEPER ANSWER:**
  $$\text{Accuracy} = \frac{\sum \text{TP}}{N}, \quad \text{Balanced Accuracy} = \frac{1}{C} \sum_{c=1}^{C} \text{Recall}_c$$
  In a dataset with $90\%$ Normal/Benign cases, a naive model predicting only majority classes achieves $90\%$ accuracy but only $40\%$ balanced accuracy. Our balanced accuracy is $86.23\%$.
- **IMPORTANT CAUTION:** Never quote overall accuracy alone without balanced accuracy and macro-F1.

### Q32: What is Expected Calibration Error (ECE)?
- **SHORT VIVA ANSWER:** ECE measures the gap between predicted numerical confidence and actual observed accuracy by partitioning predictions into $M$ confidence bins.
- **DEEPER ANSWER:**
  $$\text{ECE} = \sum_{m=1}^{M} \frac{|B_m|}{N} \left| \text{acc}(B_m) - \text{conf}(B_m) \right|$$
  An ECE of $0.1499$ means that on average, the model's confidence deviates from empirical accuracy by approximately $15\%$.
- **IMPORTANT CAUTION:** A model can have high accuracy but poor calibration if it is systematically overconfident.

---

## SECTION N: RARE-CLASS INVESTIGATION & AUDIT

### Q33: How did the model perform when evaluated on external Google/web radiographs?
- **SHORT VIVA ANSWER:** On an external qualitative cohort of 9 unseen radiographs, the model correctly classified 3 of 5 Chondrosarcomas (60%) but 0 of 4 Ewing's Sarcomas (0%).
- **DEEPER ANSWER:** Forensic ablation revealed that 5 of the 6 failures were upstream CNN representation errors (e.g., confusing thoracic Askin Ewing tumors with Chondrosarcoma, or multi-panel CT collages with Osteosarcoma). Exactly 1 case (`EXT_EW_01`) showed fusion suppression from Ewing (32.9%) to Benign (66.0%).
- **IMPORTANT CAUTION:** Do not refer to these 9 images as a statistically representative test set; they are a qualitative robustness stress-test.

### Q34: What is a "Fusion Suppression Event"?
- **SHORT VIVA ANSWER:** A fusion suppression event occurs when the raw CNN correctly identifies a target class, but the multimodal fusion stage overrides it to an incorrect class.
- **DEEPER ANSWER:** On `EXT_EW_01`, the CNN output Ewing's Sarcoma as its top prediction ($32.9\%$). However, because CNN confidence was diffuse, the linear fusion head's weights pulled the probability into Benign Bone Lesion ($66.0\%$). On in-distribution data, 0 suppression events occurred across 42 rare cases.
- **IMPORTANT CAUTION:** Clarify that suppression was observed only under low CNN confidence ($<40\%$) on external images, not on in-distribution validation.

### Q35: What is Candidate C, and why was it rejected?
- **SHORT VIVA ANSWER:** Candidate C was an experimental focal-loss head ($\gamma=2.0$) developed in Experiment 12/13; it was rejected because it degraded Osteosarcoma recall from 90% to 83.3% and failed to improve external Ewing recall.
- **DEEPER ANSWER:** Under locked-test confirmation, Candidate C increased catastrophic Tumor-to-Normal false negatives from 29 to 34 cases and caused 5 high-grade osteosarcomas to be misclassified as normal bone. In accordance with safety governance, it was permanently rejected to preserve the authoritative baseline.
- **IMPORTANT CAUTION:** Emphasize that rejecting Candidate C demonstrated safety-first engineering discipline.

---

## SECTION O: TECHNICAL LIMITATIONS

### Q36: What are the primary technical limitations of OsteoXAI?
- **SHORT VIVA ANSWER:** Primary limitations include extreme rare-class data scarcity, lack of paired histological staging metadata, susceptibility to external domain shift, and reliance on automated bounding box approximations.
- **DEEPER ANSWER:**
  1. Imbalance: 23 Ewing and 14 Chondrosarcoma training images from limited patient encounters.
  2. Small holdout sets: Only 3 Ewing and 2 Chondrosarcoma locked-test cases.
  3. External sensitivity: Non-standard projections and composite figures trigger CNN misclassification.
  4. Feature dependence: Radiomic stability varies with image contrast and beam energy.
- **IMPORTANT CAUTION:** Presenting limitations proactively demonstrates academic maturity.

---

## SECTION P: FUTURE WORK & EXPANSION

### Q37: What is the single most critical requirement for future project improvements?
- **SHORT VIVA ANSWER:** Genuine dataset expansion with at least 100 biopsy-confirmed, multi-center unique patients per rare class, partitioned strictly at the patient level.
- **DEEPER ANSWER:** Algorithmic tweaks (focal loss, oversampling, synthetic generation) cannot overcome fundamental data scarcity. True improvement requires curated institutional datasets (Tier A) featuring paired AP and lateral views across diverse skeletal subsites.
- **IMPORTANT CAUTION:** Never claim that retraining on synthetic or web-scraped images is an acceptable substitute.

---

## SECTION Q: TOUGH EXAMINER QUESTIONS (HARD-CORE DEFENSE)

### Q38: "Your locked-test Ewing recall is 100%. Why shouldn't I believe your model is completely solved for Ewing's Sarcoma?"
- **SHORT VIVA ANSWER:** Because that 100% figure represents exactly 3 test images, making the 95% binomial confidence interval span from 29% to 100%; it is a small-sample artifact, not evidence of solved generalization.
- **DEEPER ANSWER:** In our thesis, we explicitly disclaim this metric. When stress-tested against unseen external Ewing radiographs, the model achieved 0/4 recall. The 3 locked-test cases shared visual similarities with the training cohort, which masked underlying representation limits.
- **IMPORTANT CAUTION:** Never brag about the 100% rare-class metrics; always cite the sample size immediately.

### Q39: "Why does the model fail on external Google Images if it achieved >85% balanced accuracy on your locked test?"
- **SHORT VIVA ANSWER:** External web images suffer from out-of-distribution domain shift, including non-standard cropping, burned-in clinical annotations, multi-panel collages, and pediatric thoracic presentations not present in the BTXRD dataset.
- **DEEPER ANSWER:** Deep CNNs rely on canonical anatomical framing. For instance, `EXT_CS_02` included an axial CT slice beside the radiograph, triggering osteosarcoma confusion. `EXT_EW_04` was an Askin tumor of the rib, whereas our training Ewing cases were predominantly diaphyseal tibia/femur films.
- **IMPORTANT CAUTION:** Explain that this discrepancy is exactly why we conducted our forensic audit.

### Q40: "Why didn't you simply use SMOTE or generative diffusion models to generate 1,000 synthetic Ewing images?"
- **SHORT VIVA ANSWER:** Synthetic generation in medical imaging hallucinate plausible-looking textures that lack verified biological ground truth, risking learning unvalidated artifacts in high-stakes oncology.
- **DEEPER ANSWER:** SMOTE in high-dimensional feature space (145D) creates synthetic points along linear interpolations that may violate anatomical constraints. Generative models (GANs, Diffusion) can invent artificial periosteal reactions that do not correlate with histopathology. In medical AI, training on synthetic hallucinations is scientifically unproven and clinically irresponsible.
- **IMPORTANT CAUTION:** Rejecting synthetic shortcuts shows adherence to medical research ethics.

### Q41: "Does Grad-CAM prove where the tumor is?"
- **SHORT VIVA ANSWER:** No; Grad-CAM visualizes which pixels produced the largest gradients in the final convolutional layer, indicating model attention rather than pathological tumor margins.
- **DEEPER ANSWER:** Grad-CAM has coarse resolution ($7 \times 7$ feature grid upsampled to $224 \times 224$). It highlights regions of high mathematical influence, which often correlate with lesion borders but can also attend to adjacent soft-tissue edema or cortical disruption. It cannot replace histological margin assessment.
- **IMPORTANT CAUTION:** Use the term "Analysis Region" or "Model Attention Area," never "tumor boundary."

### Q42: "Is 85% Tumor Sensitivity acceptable for a clinical tool?"
- **SHORT VIVA ANSWER:** No, 85% sensitivity is insufficient for autonomous clinical diagnosis; it means 15% of tumors are missed, which is why OsteoXAI is strictly an exploratory decision-support prototype.
- **DEEPER ANSWER:** In a clinical screening setting, tumor sensitivity must exceed 95–98% to minimize false negatives. Missing 29 tumor cases out of 195 on the locked test underscores that human specialist review remains mandatory for every scan.
- **IMPORTANT CAUTION:** Do not defend 85% as "good enough for hospitals"; acknowledge it as an academic baseline.

### Q43: "Can this system replace a radiologist?"
- **SHORT VIVA ANSWER:** No. AI cannot integrate patient clinical history, constitutional symptoms, laboratory findings, cross-sectional imaging, and tissue biopsies—all of which radiologists evaluate.
- **DEEPER ANSWER:** AI serves as a "second set of eyes" to highlight suspicious regions and compute texture metrics. Comprehensive musculoskeletal oncology diagnosis requires holistic clinical synthesis that pure image classifiers cannot perform.
- **IMPORTANT CAUTION:** State definitively that AI should empower, not replace, medical specialists.

### Q44: "How do you know your dataset doesn't suffer from patient data leakage between train and test?"
- **SHORT VIVA ANSWER:** We performed group-aware partitioning based on sequential image filenames and visual inspection to ensure that serial scans from the same encounter reside in the same split.
- **DEEPER ANSWER:** However, because the public BTXRD repository lacked de-identified master patient IDs, absolute guarantee against cross-hospital patient re-admission was impossible. In our future specification (`RARE_CLASS_SPLIT_PROTOCOL.md`), we mandate institutional master patient keys to eliminate this risk completely.
- **IMPORTANT CAUTION:** Proactively admitting repository limitations disarms examiner criticism.

### Q45: "What is the concrete difference between classification and localization?"
- **SHORT VIVA ANSWER:** Classification assigns a global categorical label to the entire image, whereas localization determines the spatial coordinates (bounding box or mask) of the pathological entity.
- **DEEPER ANSWER:** Classification answers "What is present in this radiograph?" (e.g., Osteosarcoma with 90% confidence). Localization answers "Where is the suspicious lesion located?" (e.g., bounding box $[y_{\min}, x_{\min}, y_{\max}, x_{\max}]$).
- **IMPORTANT CAUTION:** Clarify that our localization uses thresholded activation maps and anatomical bone contours, not trained bounding-box regression heads like YOLO.

### Q46: "What exactly does radiomics add if the deep CNN already achieves 85% accuracy?"
- **SHORT VIVA ANSWER:** Radiomics provides explicit domain interpretability, stability against resolution shifts, and engineered clinical biomarkers (cortical disruption, matrix density) that allow clinicians to audit feature contributions via SHAP.
- **DEEPER ANSWER:** In our hybrid vector, radiomics provides orthogonal information that grounds the latent embedding. When CNN features are ambiguous, radiomic textures help distinguish dense sclerotic osteoid matrix from cartilaginous matrix calcification.
- **IMPORTANT CAUTION:** Acknowledge that the exact mathematical partial derivative attribution of radiomics could not be isolated without violating our freeze protocol.

### Q47: "What happens when the CNN and the radiomics fusion head disagree?"
- **SHORT VIVA ANSWER:** The log-linear geometric consensus ensemble balances both predictions equally ($50/50$), preventing either model from forcing an extreme decision unless supported by the other.
- **DEEPER ANSWER:** If the CNN predicts Osteosarcoma (0.70) and the fusion head predicts Benign (0.60), the geometric mean pulls the probability toward an intermediate distribution, elevating epistemic entropy (uncertainty) and signaling ambiguity in the UI.
- **IMPORTANT CAUTION:** When models disagree, the system elevates the uncertainty score to alert the user.

### Q48: "Why not simply add a hardcoded rule: 'If periosteal score > 0.8, classify as Ewing'?"
- **SHORT VIVA ANSWER:** Hardcoded heuristic rules create brittle systems that fail unpredictably on real-world edge cases and violate machine learning principles.
- **DEEPER ANSWER:** High periosteal reactions also occur in osteomyelitis, eosinophilic granuloma, and high-grade osteosarcoma. Hardcoding a rule would generate high false-positive rates and degrade majority-class calibration, repeating the Candidate C error.
- **IMPORTANT CAUTION:** Rejecting ad-hoc heuristic hacks proves disciplined engineering standards.

### Q49: "Why was Candidate C permanently rejected instead of tuned further?"
- **SHORT VIVA ANSWER:** Candidate C improved rare-class focal loss optimization but caused a fatal clinical safety regression, dropping Osteosarcoma recall from 90% to 83.3% and increasing tumor false negatives from 29 to 34.
- **DEEPER ANSWER:** Under our safety hierarchy, Osteosarcoma is the dominant primary bone malignancy. Sacrificing majority cancer detection to artificially boost under-sampled rare classes violates clinical risk utility.
- **IMPORTANT CAUTION:** The rejection of Candidate C is a core achievement demonstrating adherence to clinical safety priorities.

### Q50: "What happens if a radiograph is taken on a different hospital scanner with different contrast?"
- **SHORT VIVA ANSWER:** Extreme contrast variations can shift radiomic GLCM features and trigger CNN feature map attenuation, which is why our preprocessing incorporates dynamic range scaling and our future plan mandates multi-center data.
- **DEEPER ANSWER:** Different kVp tube voltages affect beam hardening and bone-soft tissue contrast ratios. Our input validator screens dynamic range, but true scanner invariance requires multi-vendor training data (Siemens, GE, Philips) as specified in our acquisition roadmap.
- **IMPORTANT CAUTION:** Do not claim scanner invariance has been achieved.

### Q51: "What is the Brier score, and why is it important?"
- **SHORT VIVA ANSWER:** The Brier score is the mean squared difference between predicted probability vectors and one-hot ground-truth indicators, assessing both calibration and accuracy simultaneously.
- **DEEPER ANSWER:**
  $$\text{Brier} = \frac{1}{N} \sum_{i=1}^{N} \sum_{c=1}^{C} (f_{ic} - y_{ic})^2$$
  A lower Brier score ($0.4434$ in our baseline) indicates well-calibrated probabilistic predictions that do not assign extreme confidence to incorrect classes.
- **IMPORTANT CAUTION:** Brier score penalizes overconfident errors much more heavily than accuracy.

### Q52: "How does your system handle normal bone radiographs?"
- **SHORT VIVA ANSWER:** It utilizes a calibrated binary gate ($\tau^* = 0.500$) combined with a physiological normal consensus anchor that applies a $+1.5$ log-prior boost when normal bone probability dominates.
- **DEEPER ANSWER:** In healthy bone, subtle vascular nutrient canals can be misclassified as osteolytic lesions. The normal consensus gate requires both binary and multi-class branches to concur before locking a normal diagnosis, achieving $71.79\%$ normal specificity.
- **IMPORTANT CAUTION:** High normal specificity is vital to prevent clinical alarm fatigue.

### Q53: "Why did you use Lanczos interpolation instead of standard bilinear or nearest-neighbor?"
- **SHORT VIVA ANSWER:** Lanczos-4 uses a sinc-windowed sinc kernel that preserves fine spatial frequency details and high-contrast edges better than bilinear smoothing or nearest-neighbor aliasing.
- **DEEPER ANSWER:** Trabecular micro-architecture and delicate periosteal reactions (e.g., hair-on-end spicules) occupy high spatial frequencies. Bilinear filtering acts as a low-pass filter, blurring these features; Lanczos maintains boundary sharpness across downsampling.
- **IMPORTANT CAUTION:** Lanczos is computationally slower, but necessary for medical radiograph fidelity.

### Q54: "Could this model be deployed in a rural clinic today?"
- **SHORT VIVA ANSWER:** No. It is an un-cleared academic prototype lacking prospective multi-center validation, HIPAA/GDPR clinical compliance, and institutional review board (IRB) clearance.
- **DEEPER ANSWER:** Deploying medical software requires prospective clinical trials, ISO 13485 medical device quality management, FDA 510(k) or CE mark certification, and verified integration with hospital PACS/HL7/DICOM networks.
- **IMPORTANT CAUTION:** Always maintain strict regulatory honesty.

### Q55: "What is your main takeaway from this entire research project?"
- **SHORT VIVA ANSWER:** That medical AI is fundamentally limited by data representation and clinical diversity; rigorous evaluation and forensic auditing are far more valuable than pursuing artificial 100% accuracy on small holdout sets.
- **DEEPER ANSWER:** The project proved that an end-to-end multimodal pipeline (deep vision, radiomics, XAI) is technically viable and transparent. However, our forensic audit proved that rare-class failure was an upstream data scarcity problem, not a fusion failure—demonstrating that disciplined verification must precede clinical deployment.
- **IMPORTANT CAUTION:** End your viva with scientific integrity and humility.
