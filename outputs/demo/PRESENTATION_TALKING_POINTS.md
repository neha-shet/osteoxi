# OsteoXAI — Academic & Presentation Defense Talking Points

**Document Type:** Comprehensive Presentation & Defense FAQ  
**Intended Audience:** Hackathon Judges, Academic Conference Panels, Clinician Evaluators  
**Governing Principle:** Scientific Rigor, Honest Performance Reporting, Uncompromised ML Freeze  

---

### 1. What problem are you solving?
Delayed and inaccurate triage of primary bone tumors on plain radiographs. Primary bone tumors are rare (<1% of all cancers), and non-specialist clinicians and general radiologists often struggle to distinguish aggressive sarcomas from benign lesions or developmental variants. OsteoXAI provides an explainable, multimodal decision-support workstation that surfaces transparent diagnostic rationale and quantitative radiomics to aid clinical triage.

### 2. Why bone tumors?
Bone neoplasms—particularly Osteosarcoma and Ewing's Sarcoma—disproportionately afflict children, adolescents, and young adults. In bone oncology, a delayed diagnosis directly impacts limb salvage and patient survival: local osteosarcoma has an ~70% 5-year survival rate, but metastatic disease drops survival below 20%. Plain radiography is universal, accessible, and the primary imaging gatekeeper globally.

### 3. Why explainable AI (XAI)?
Deep neural networks are notorious black boxes. In medical oncology, clinicians will not—and ethically should not—trust an unverified classification score. Explainable AI transforms the model from an opaque oracle into an interpretable diagnostic assistant. By visualizing feature activations (Grad-CAM, Saliency, LIME), clinicians can verify that the model is attending to pathophysiological signs (e.g., periosteal Codman triangles, osteolytic cortical destruction) rather than imaging artifacts.

### 4. Why hybrid AI?
Pure deep learning models are prone to shortcut learning (e.g., relying on radiopaque markers, soft-tissue boundaries, or scanner artifacts). OsteoXAI implements a **multimodal late fusion architecture**: it pairs deep visual representations from an EfficientNet convolutional backbone with domain-specific, quantitative Gray-Level Co-occurrence Matrix (GLCM) Haralick radiomic texture features. This grounds neural abstractions in classical radiological physics.

### 5. What are the five classes?
1. **Osteosarcoma:** Most common primary malignant bone tumor in adolescents; characterized by osteoid production, cortical destruction, and Codman's periosteal reaction.
2. **Ewing's Sarcoma:** Highly aggressive pediatric neuroectodermal small-round-blue-cell tumor; characterized by diaphyseal permeative bone destruction and 'onion-skin' periostitis.
3. **Chondrosarcoma:** Malignant cartilaginous matrix-producing neoplasm; characterized by rings-and-arcs chondroid matrix mineralization.
4. **Benign Bone Lesion:** Non-malignant neoplastic or pseudotumoral lesions (e.g., osteochondroma, enchondroma, non-ossifying fibroma, fibrous dysplasia, osteoid osteoma) with well-defined margins.
5. **Normal Bone:** Intact osseous anatomy with preserved cortical architecture, normal trabecular distribution, and absence of osteolysis or sclerosis.

### 6. What is the role of radiomics?
Radiomics extracts quantitative, mathematically defined mathematical descriptors from radiograph regions of interest that are imperceptible or difficult to quantify by the naked human eye. OsteoXAI calculates Haralick second-order statistical texture features:
- **Contrast & Dissimilarity:** Quantifies local intensity variations reflecting bone matrix heterogeneity and chaotic trabecular destruction.
- **Homogeneity:** Quantifies uniform mineral density typical of intact bone or indolent benign lesions.
- **Energy & Angular Second Moment (ASM):** Measures texture regularity and structural orderliness.

### 7. What is Grad-CAM / Grad-CAM++?
- **Grad-CAM (Gradient-weighted Class Activation Mapping):** Computes the gradients of the target class score with respect to the feature maps of the final convolutional layer to generate a coarse 2D spatial importance heatmap.
- **Grad-CAM++:** An advanced formulation providing higher pixel-level fidelity by weighting positive partial derivatives with higher-order gradients. This allows precise localization of multiple lesion sub-foci and fine periosteal margins.

### 8. What is SHAP?
**SHAP (SHapley Additive exPlanations)** is rooted in cooperative game theory. It calculates the marginal Shapley contribution of each individual radiomic feature and visual token toward shifting the classification outcome from the base expected value.

### 9. What is LIME?
**LIME (Local Interpretable Model-agnostic Explanations)** approximates the complex deep network locally around a specific radiograph by perturbing superpixels (compact groups of neighboring pixels) and fitting an interpretable sparse linear surrogate model. It highlights which specific morphological image patches support or oppose a given diagnosis.

### 10. What does the model confidence mean?
Model confidence represents the output of the softmax probability calibration layer over the five target classes. **It is a numerical measure of model activation certainty, NOT a guarantee of clinical diagnosis or biological certainty.** OsteoXAI explicitly communicates this distinction in its UI to prevent over-reliance by clinicians.

### 11. Why is human review required?
Bone tumor staging and definitive diagnosis require a multidisciplinary approach combining clinical presentation, plain radiography, cross-sectional MRI/CT staging, and core needle/incisional histopathological biopsy. AI is an adjunct decision-support tool; final diagnostic authority and clinical liability always remain with the qualified medical practitioner.

### 12. How was evaluation performed?
Evaluation was conducted using a rigorous stratified protocol:
- **Educational Prototyping Cohort (N = 1,441):** Used during initial research exploration and feature benchmarking.
- **Locked Test Evaluation (Experiment 10):** An inviolable, cryptographically sealed holdout test set representing strict out-of-sample performance.
- **Multi-Class Metrics:** Evaluated via class-specific Precision, Recall/Sensitivity, Specificity, F1-score, and macro/weighted Area Under the ROC Curve (AUC-ROC).

### 13. What is the locked test?
The locked test is a cryptographically isolated test split (`test_split_LOCKED.csv`, `features_test_locked.npz`) that was permanently sealed to eliminate data leakage and p-hacking. It is accessed strictly once per validated experiment candidate (e.g., Experiment 10 baseline and Experiment 13 confirmation). No model tuning, hyperparameter search, or threshold adjustments are permitted on the locked test.

### 14. Why didn't you deploy Candidate C?
In Experiment 12, Candidate C (trained with Focal Loss, $\gamma = 2.0$) showed promise on validation splits. However, when subjected to the definitive, uncompromised locked test in **Experiment 13**, Candidate C:
1. Failed to produce any sensitivity gain for Ewing's Sarcoma (remained 0.00 recall on out-of-sample test cases).
2. Degraded Osteosarcoma recall from 90.0% down to 80.0%, introducing critical false-negatives into aggressive bone cancers.
Following strict scientific ethics and patient safety protocols, Candidate C was permanently rejected, and the superior production baseline was preserved.

### 15. Why is Ewing's Sarcoma a limitation?
Ewing's Sarcoma represents an extreme real-world epidemiological rarity. In the development split, there were only 23 Ewing's cases compared to 1,213 benign cases (a 52.7:1 class imbalance). Furthermore, Ewing's Sarcoma manifests with wide radiological polymorphism—from subtle diaphyseal permeation to aggressive soft-tissue masses—making 2D radiographic generalization virtually impossible without thousands of multicenter cases. OsteoXAI explicitly discloses this limitation in the UI rather than concealing it.

### 16. What would improve the model in future?
1. Multi-institutional radiographic registries to expand rare tumor sample sizes.
2. Volumetric 3D MRI and CT imaging fusion to capture soft-tissue extension and marrow invasion.
3. Multi-view radiograph pairing (combining AP and Lateral orthogonal views).
4. Incorporation of clinical laboratory values (serum alkaline phosphatase, LDH, ESR) and patient demographics into tabular fusion layers.

### 17. Is this clinically validated?
**No.** OsteoXAI is an educational prototype and clinical research decision-support system. It has not undergone prospective multi-center clinical trials, nor has it received regulatory clearance (such as FDA 510(k), De Novo, or CE-MDR marking).

### 18. Can it replace a radiologist?
**Absolutely not.** OsteoXAI is intentionally engineered as an *assistive* tool, not an autonomous agent. Its primary purpose is to act as a diagnostic safety net, helping general radiologists and rural emergency clinicians identify subtle red flags and expedite specialist referral.

### 19. What are the next research steps?
1. Conducting prospective observer performance studies (measuring radiologist accuracy with vs. without OsteoXAI assistance).
2. Implementing federated learning across international pediatric oncology consortia to pool rare Ewing's cases without centralizing patient PHI.
3. Integrating cross-attention transformer backbones capable of joint radiograph and pathology whole-slide image co-attention.
