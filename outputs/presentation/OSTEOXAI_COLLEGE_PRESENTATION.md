# OSTEOXAI: COLLEGE PROJECT PRESENTATION
## Explainable AI for Bone Tumor Classification from Plain Radiographs
### AI-Assisted Bone Oncology Analysis Prototype

---

<!-- slide -->
## SLIDE 1 — TITLE

# OsteoXAI
### Explainable AI for Bone Tumor Classification from Radiographs
**AI-Assisted Bone Oncology Analysis Prototype**

- **Project Type:** Senior Capstone / Final Year Academic Engineering Project
- **Domain:** Deep Learning, Medical Image Processing, Multimodal Radiomics & Explainable AI (XAI)
- **Student Names:** [Student Name 1, Roll No.] | [Student Name 2, Roll No.]
- **Department:** Department of Computer Science & Engineering / Biomedical Engineering
- **Institution:** [College / University Name, City]
- **Project Guide / Supervisor:** [Prof. Guide Name, Designation, Department]
- **Academic Year:** 2025–2026

*Disclaimer: OsteoXAI is an academic engineering research prototype developed for educational and experimental analysis. It is not approved as medical device software and does not provide autonomous clinical diagnoses.*

---

<!-- slide -->
## SLIDE 2 — PROBLEM STATEMENT

### Clinical Diagnostic Ambiguity & Scarcity in Bone Oncology

- **Radiographic Overlap:** Primary malignant bone tumors, benign lesions, and normal physiological variations present with closely overlapping radiographic features (e.g., subtle cortical erosions, periosteal reactions, and mixed sclerotic/lytic zones).
- **Specialist Expertise Bottleneck:** Accurately interpreting plain musculoskeletal radiographs requires subspecialized musculoskeletal (MSK) radiologist expertise, which is scarce in primary and secondary healthcare settings.
- **Severe Class Scarcity:** Primary bone cancers are rare epidemiological diseases. Within real-world repositories, rare subtypes (e.g., Ewing's Sarcoma and Chondrosarcoma) account for under $1.5\%$ of cases, creating severe training data scarcity.
- **The Core Investigation:** Can an end-to-end engineering pipeline combining deep convolutional representations, engineered radiomics, multimodal geometric fusion, and explainability provide a transparent, AI-assisted decision-support workflow for bone radiographs?

---

<!-- slide -->
## SLIDE 3 — MOTIVATION

### Why Build an Explainable Multimodal Framework?

- **Visual Heterogeneity:** Bone neoplasms manifest across diverse anatomical sites (long bone diaphysis, metaphysis, flat pelvic bones) with variable lesion borders and bone remodeling patterns.
- **The "Black-Box" Barrier:** Standard deep convolutional neural networks produce isolated class predictions without reasoning, rendering them unacceptable and unverifiable in high-stakes clinical decision-support contexts.
- **Transparency via Multimodal Grounding:** Complementing deep visual features with engineered radiomic descriptors (cortical disruption, periosteal scores, transition zones) grounds model representations in established radiographic principles.
- **Model Attention & Localization:** Integrating spatial attention methods (Grad-CAM, Grad-CAM++, LIME, SHAP, Saliency) enables examiners and clinicians to verify whether the model is focusing on genuine pathological patterns or image artifacts.
- **Engineering Demonstration:** An academic prototype that demonstrates a complete, disciplined engineering lifecycle: input validation, feature extraction, fusion, calibration, forensic audit, and interactive PACS-style visualization.

---

<!-- slide -->
## SLIDE 4 — OBJECTIVES

### System Objectives & Target Diagnostic Taxonomy

1. **Multi-Class Classification:** Classify plain bone radiographs into five distinct diagnostic categories.
2. **Input Validation:** Screen and validate uploaded images to intercept unsuitable inputs before inference.
3. **Deep Representation Extraction:** Extract rich visual embeddings using a transfer-learned EfficientNet-B0 backbone.
4. **Radiomic Feature Profiling:** Compute quantitative Haralick texture, morphological, and bone oncology biomarkers.
5. **Multimodal Information Fusion:** Combine deep vision embeddings and radiomic descriptors via geometric consensus.
6. **Model Attention & Explainability:** Provide multi-faceted visual and feature-attribution explanations.
7. **Interactive Clinical Workstation:** Deliver an intuitive, PACS-style web interface with skeleton navigation and report generation.
8. **Forensic Generalization Audit:** Empirically investigate model failure modes and rare-class limitations under external domain shift.

#### The Five Diagnostic Categories:
- **Class 0:** Osteosarcoma *(Primary High-Grade Malignant Bone Cancer)*
- **Class 1:** Ewing's Sarcoma *(Aggressive Small Round Cell Sarcoma)*
- **Class 2:** Chondrosarcoma *(Malignant Cartilaginous Matrix Tumor)*
- **Class 3:** Benign Bone Lesion *(Osteochondroma, Enchondroma, Bone Cyst, NOF)*
- **Class 4:** Normal Bone *(Healthy Skeletal Architecture)*

---

<!-- slide -->
## SLIDE 5 — SYSTEM OVERVIEW

### End-to-End Multimodal Analysis Pipeline

```
                     ┌───────────────────────────┐
                     │       INPUT X-RAY         │
                     │  (Digital Plain Radiograph)│
                     └─────────────┬─────────────┘
                                   │
                                   ▼
                     ┌───────────────────────────┐
                     │      INPUT VALIDATION     │
                     │ (Modality & Quality Check)│
                     └─────────────┬─────────────┘
                                   │
                                   ▼
                     ┌───────────────────────────┐
                     │       PREPROCESSING       │
                     │ (Grayscale, 384x384, Norm)│
                     └─────────────┬─────────────┘
                                   │
                     ┌─────────────┴─────────────┐
                     ▼                           ▼
        ┌─────────────────────────┐ ┌─────────────────────────┐
        │     DEEP VISION CNN     │ │     RADIOMICS ENGINE    │
        │    (EfficientNet-B0)    │ │   (26 Handcrafted Feats)│
        │ 128D Embedding + 5D Prob│ │   12 Oncology Descriptors│
        └────────────┬────────────┘ └────────────┬────────────┘
                     │                           │
                     └─────────────┬─────────────┘
                                   ▼
                     ┌───────────────────────────┐
                     │     MULTIMODAL FUSION     │
                     │  (145D Geometric Consensus│
                     │   + Normal Consensus Gate)│
                     └─────────────┬─────────────┘
                                   │
                     ┌─────────────┴─────────────┐
                     ▼                           ▼
        ┌─────────────────────────┐ ┌─────────────────────────┐
        │  MODEL CLASSIFICATION   │ │     MODEL ATTENTION     │
        │ (Subtype Probabilities  │ │ (Grad-CAM, LIME, SHAP,  │
        │   & MSTS Clinical Stage)│ │   Saliency Analysis)    │
        └────────────┬────────────┘ └────────────┬────────────┘
                     │                           │
                     └─────────────┬─────────────┘
                                   ▼
                     ┌───────────────────────────┐
                     │   INTERACTIVE UI/REPORT   │
                     │(PACS Viewer, Radar, Staging)
                     └───────────────────────────┘
```

*Key Project Terminology: **INPUT VALIDATION**, **MODEL CLASSIFICATION**, **MODEL ATTENTION**, and **ANALYSIS REGION**.*

---

<!-- slide -->
## SLIDE 6 — DATASET & CLASS DISTRIBUTION

### Physical Repository & Split Composition (BTXRD Cohort)

- **Total Physical Repository:** 3,762 raw radiographs.
- **Quality Quarantine:** 4 exact cross-class duplicates quarantined $\to$ **3,758 verified clean images**.
- **Partitioning Strategy:** Group-aware stratified partitioning isolating patient series into consistent splits.

```
DATASET DISTRIBUTION (3,758 Clean Images):
├── Normal Bone:            1,890 (50.29%)  ████████████████████
├── Benign Bone Lesion:     1,527 (40.63%)  ████████████████
├── Osteosarcoma:             298  (7.93%)  ███
├── Ewing's Sarcoma:           29  (0.77%)  ▍
└── Chondrosarcoma:            18  (0.48%)  ▎
```

#### Verified Partition Allocation:
- **Training Set:** **2,980 images** (Normal: 1,499 | Benign: 1,213 | Osteo: 231 | Ewing: 23 | Chondro: 14)
- **Validation Set:** **388 images** (Normal: 194 | Benign: 152 | Osteo: 37 | Ewing: 3 | Chondro: 2)
- **Locked Test Set:** **390 images** (Normal: 197 | Benign: 162 | Osteo: 30 | Ewing: 3 | Chondro: 2)

> **Critical Scientific Caveat:** Ewing's Sarcoma ($0.77\%$) and Chondrosarcoma ($0.48\%$) are severely underrepresented. The entire training set contains only 23 Ewing images (representing an estimated $\sim 13-15$ unique patient encounters) and 14 Chondrosarcoma images.

---

<!-- slide -->
## SLIDE 7 — PREPROCESSING & INPUT VALIDATION

### Image Standardization & Quality Pre-Screening

#### Verified Preprocessing Pipeline:
1. **Grayscale Standardization:** Conversion of single-channel or RGB radiographs to 2D single-channel grayscale float representations.
2. **High-Fidelity Resampling:** Spatial resize to $384 \times 384$ pixels via **Lanczos interpolation** to preserve fine trabecular and cortical texture.
3. **Dynamic Range Normalization:** Intensity rescaling to floating point range $[0.0, 1.0]$.
4. **Aspect Ratio Preservation:** Letterbox padding with reflection boundaries to canonical $224 \times 224$ PyTorch tensor input.
5. **Standardized Normalization:** Tensor zero-centering and scaling using ImageNet statistical priors ($\mu=[0.485, 0.456, 0.406]$, $\sigma=[0.229, 0.224, 0.225]$).

#### Input Validation Guardrails:
An automated pre-inference validator screens uploads and flags unsuitable inputs:
- **Modality Verification:** Rejects non-radiographic content, photography, documents, and screenshots.
- **Cross-Sectional Screening:** Detects and flags CT slices, MRI scans, and dual-modality collages.
- **Color & Artifact Checks:** Intercepts color medical illustrations and blank/corrupted image files.
- **Dynamic Range Audit:** Verifies standard radiographic contrast and flags inverted negative scans for polarity correction.

---

<!-- slide -->
## SLIDE 8 — DEEP LEARNING ARCHITECTURE

### EfficientNet-B0 Neural Feature Extractor

```
INPUT TENSOR [1, 3, 224, 224]
        │
        ▼
[EfficientNet-B0 Convolutional Backbone]
  ├── Mobile Inverted Bottleneck Conv (MBConv) Stages 1–8
  └── Final Convolutional Layer: features[8] (1,280 channels)
        │
        ├─────────────────────────────┬─────────────────────────────┐
        ▼                             ▼                             ▼
 [Embedding Projection]     [Binary Tumor Head]         [Multi-Class Head]
  Linear(1280→256) + SiLU    Dropout(0.2) + Linear(2)    Dropout(0.2) + Linear(5)
  + Linear(256→128)           Softmax                     Softmax
        │                             │                             │
        ▼                             ▼                             ▼
  128D Deep Vision             2D Binary Probs             5D Multi-Class Probs
     Embedding            (Normal vs. Tumor Gate)       [OS, EW, CS, BEN, NORM]
```

#### Learned Visual Descriptors:
- **Cortical Boundary Integrity:** Breakthrough, erosion, and continuity of bone margins.
- **Trabecular Texture:** Disorganization and loss of normal medullary cancellous architecture.
- **Periosteal Reaction:** Sunburst spiculation, Codman's triangles, and multi-laminated "onion-skin" layering.
- **Lesion Matrix Mineralization:** Dense osteoid cloud formation vs. radiolucent osteolytic destruction.

*Scientific Boundary: The CNN extracts mathematical feature representations correlated with tissue density; it does not possess autonomous histological comprehension.*

---

<!-- slide -->
## SLIDE 9 — RADIOMICS & MULTIMODAL FUSION

### Complementing Deep Learning with Engineered Oncology Biomarkers

#### 26 Extracted Radiomic Descriptors:
- **First-Order Statistics (8):** Mean, variance, skewness, kurtosis, discrete Shannon entropy, 10th/90th percentiles, dynamic range.
- **Haralick GLCM Texture (6):** Contrast, dissimilarity, homogeneity, energy, correlation, angular second moment.
- **Morphological Geometry (6):** Area ratio, circularity, margin spiculation index, solidity, eccentricity, convexity.
- **Musculoskeletal Oncology Features (6):** Cortical disruption index, periosteal reaction score, matrix mineralization density, zone of transition width, trabecular disorganization, lytic-to-sclerotic ratio.

#### 145-Dimensional Multimodal Feature Vector:
$$\mathbf{x}_{\text{fusion}} = \Big[ \underbrace{\mathbf{e}_{\text{deep}}}_{128\text{D Embedding}}, \; \underbrace{2.0 \times \mathbf{p}_{\text{cnn}}}_{5\text{D Visual Probabilities}}, \; \underbrace{\mathbf{r}_{\text{oncology}}}_{12\text{D Clinical Radiomics}} \Big] \in \mathbb{R}^{145}$$

#### Calibrated Geometric Consensus Ensemble:
1. Standardize 145D vector using empirical training z-score parameters: $\mathbf{x}_{\text{norm}} = \text{clip}((\mathbf{x} - \boldsymbol{\mu})/\boldsymbol{\sigma}, -4, 4)$.
2. Evaluate linear multinomial logistic head: $\mathbf{z}_{\text{fusion}} = \mathbf{W}\mathbf{x}_{\text{norm}} + \mathbf{b} \to \mathbf{p}_{\text{fusion}} = \text{Softmax}(\mathbf{z}_{\text{fusion}})$.
3. Geometric mean consensus ensemble ($50\%$ Deep Vision CNN $+ 50\%$ Multi-Modal Radiomics):
   $$\log p_{\text{ens}, c} = 0.50 \log p_{\text{cnn}, c} + 0.50 \log p_{\text{fusion}, c}$$
4. Physiological normal gate anchor: If binary CNN indicates normal bone ($\ge 50\%$) and normal multi-class probability dominates benign, enforce normal anchoring prior.

---

<!-- slide -->
## SLIDE 10 — TUMOR LOCALIZATION & MODEL ATTENTION

### Spatial Attribution vs. Clinical Segmentation

- **Dedicated Localization Pathway:** Combines automated Otsu bone thresholding, morphological closing, and gradient boundary edge detection to define the anatomical bone envelope and focal lesion candidate.
- **Model Attention Framework:** Uses convolutional activation maps to visualize which regions of the radiograph influenced the network's output.

```
INPUT RADIOGRAPH          ANATOMICAL SILHOUETTE        MODEL ATTENTION HEATMAP
┌────────────────┐          ┌────────────────┐          ┌────────────────┐
│  Femur Shaft   │          │  Bone Mask     │          │  High Heat     │
│  with Lesion   │   ───►   │  (Suppresses   │   ───►   │  over Cortical │
│                │          │   Background)  │          │  Breakthrough  │
└────────────────┘          └────────────────┘          └────────────────┘
```

#### Critical Clinical & Terminological Boundary:
- **"Analysis Region" / "Model Attention Area":** Visualizations illustrate feature importance and gradient concentration.
- **Not a Histological Boundary:** Attention heatmaps do **not** delineate microscopic tumor margins, reactive edema envelopes, or surgical resection margins.
- **Intended Use:** Serves as visual auditability for the clinician to verify that the model is attending to actual bony pathology rather than hospital markers or image borders.

---

<!-- slide -->
## SLIDE 11 — EXPLAINABLE AI (XAI) FRAMEWORK

### Multi-Faceted Visual and Attribution Explanations

| Method | Technical Mechanism | Interpretability Purpose |
| :--- | :--- | :--- |
| **Grad-CAM** | Coarse localization via gradient-weighted pooled activations at `features[8]` | Visualizes primary anatomical region driving top prediction |
| **Grad-CAM++** | Second-order positive partial derivatives weighting feature map pixels | Provides sharper attention boundaries over multi-focal lesions |
| **LIME** | Perturbs watershed/SLIC superpixels and fits an interpretable local surrogate | Identifies positive & negative image segments influencing class score |
| **SHAP** | Shapley value game-theoretic attribution across 26 radiomic features | Identifies specific clinical descriptors (e.g., cortical disruption) driving diagnosis |
| **Saliency Maps** | Raw input-pixel gradient magnitudes ($\|\nabla_{\mathbf{x}} \mathcal{L}\|$) | High-resolution audit of individual high-contrast structural edges |

> **XAI Clinical Boundary:** Explainable AI demonstrates *why* the model made a specific prediction; it does *not* prove that the highlighted region is histologically malignant or pathologically definitive.

---

<!-- slide -->
## SLIDE 12 — APPLICATION INTERFACE & WORKFLOW

### PACS-Style Interactive Research Workstation

```
[ CLINICAL WORKSTATION WORKFLOW ]
1. Upload Radiograph (DICOM / PNG / JPEG)
   └─► Automated Input Validation (Screens non-radiographs & corrupted uploads)
2. Interactive Skeleton Navigator
   └─► Anatomical landmark selection (femur, tibia, pelvis, humerus)
3. Full PACS-Style Viewer
   └─► Window/level brightness-contrast, pan, zoom, digital inversion, ruler calibration
4. Dual-Tier Model Classification
   └─► Calibrated Normal/Tumor gate + 5-Class subtype probability spectrum
5. Explainability Dashboard
   └─► Side-by-side toggling: Grad-CAM, Grad-CAM++, LIME superpixels, Saliency
6. Radiomic Feature Profiling
   └─► Radar charts displaying cortical disruption, matrix density, transition width
7. MSTS Staging & Audit Export
   └─► Surgical urgency staging advisory & single-click clinical HTML/PDF report
```

*System Status: Fully operational web workstation running FastAPI backend and vanilla JavaScript frontend.*

---

<!-- slide -->
## SLIDE 13 — LOCKED-TEST PERFORMANCE

### Authoritative Experiment 13 Production Benchmark ($N=390$)

The production model was evaluated on the strictly isolated, un-tuned locked test set ($N=390$ images):

| Diagnostic Metric | Evaluated Result | Clinical Context & Interpretation |
| :--- | :---: | :--- |
| **Overall Tumor Sensitivity** | **85.13%** | 166 of 195 tumor-bearing radiographs correctly identified as abnormal |
| **Osteosarcoma Recall** | **90.00%** | 27 of 30 high-grade osteosarcomas correctly identified |
| **Normal Bone Specificity** | **71.79%** | 140 of 195 healthy normal radiographs correctly cleared |
| **Tumor $\to$ Normal False Negatives** | **29 cases** | Primary clinical safety metric; missed tumors requiring specialist review |
| **Balanced Accuracy** | **86.23%** | Macro-averaged recall across all evaluated categories |
| **Macro-F1 Score** | **0.6695** | Multi-class harmonic mean reflecting class imbalance impact |
| **Expected Calibration Error (ECE)** | **0.1499** | Reliability measure of predicted probability vs. true accuracy |
| **Brier Score** | **0.4434** | Mean squared probability error |
| **Ewing's Sarcoma Recall** | **100.0% (3/3)** | *Sample-size caveat applies: based on only 3 test images* |
| **Chondrosarcoma Recall** | **100.0% (2/2)** | *Sample-size caveat applies: based on only 2 test images* |

> **CRITICAL SCIENTIFIC CAVEAT:**  
> The $100\%$ locked-test recall figures for Ewing's Sarcoma and Chondrosarcoma are based on **only 3 and 2 test cases respectively**. They are small-sample evaluation artifacts and **cannot establish generalized real-world performance**.

---

<!-- slide -->
## SLIDE 14 — RARE-CLASS GENERALIZATION AUDIT

### Forensic Evaluation on Unseen External Radiographs ($N=9$)

To test whether the model generalizes beyond the BTXRD distribution, an external qualitative cohort of 9 unseen clinical radiographs from medical literature and web sources was evaluated:

- **Chondrosarcoma ($N=5$):** $3/5$ correctly classified ($60.0\%$ recall)
  - `EXT_CS_01` (pelvis): Correct (CNN $56.9\% \to$ Hybrid $69.3\%$)
  - `EXT_CS_04` (hand): Correct (CNN $80.0\% \to$ Hybrid $99.0\%$)
  - `EXT_CS_05` (humerus): Correct (CNN $67.6\% \to$ Hybrid $95.1\%$)
  - `EXT_CS_02` (femur collage): Failed (CNN Osteosarcoma $62.2\%$ due to dual CT/X-ray collage)
  - `EXT_CS_03` (femur): Failed (CNN Benign $43.2\%$ due to benign enchondroma visual overlap)
- **Ewing's Sarcoma ($N=4$):** $0/4$ correctly classified ($0.0\%$ recall)
  - `EXT_EW_01` (pediatric tibia): **Fusion Suppression Event** (CNN Ewing $32.9\% \to$ Hybrid Benign $66.0\%$)
  - `EXT_EW_02` (cropped tibia): Upstream CNN Failure (CNN Benign $31.8\%$)
  - `EXT_EW_03` (arm): Upstream CNN Failure (CNN Chondrosarcoma $53.8\%$)
  - `EXT_EW_04` (thoracic rib): Upstream CNN Failure (CNN Chondrosarcoma $50.4\%$ on Askin tumor)

#### Forensic Summary:
In 5 of 6 failure cases ($83.3\%$), the error originated **upstream in the CNN representation**, while exactly 1 case exhibited fusion suppression under low CNN confidence ($<40\%$).

---

<!-- slide -->
## SLIDE 15 — KEY RESEARCH FINDING

### "Rare-Class Generalization Is a Data Problem Before It Is a Fusion Problem"

```
EVIDENCE SYNTHESIS:
├── In-Distribution Training Representation:
│   ├── Ewing's Sarcoma:    23 images (~13 unique patients)
│   └── Chondrosarcoma:     14 images (~10 unique patients)
│
├── In-Distribution Validation Set:
│   ├── Ewing's Sarcoma:     3 images (2 unique patients)   -> 100% Recall
│   └── Chondrosarcoma:      2 images (1 unique patient)    -> 100% Recall
│
└── External Unseen Test:
    ├── Ewing's Sarcoma:     0 / 4 Recall (75% Upstream CNN Failure, 25% Fusion Override)
    └── Chondrosarcoma:      3 / 5 Recall (100% of Failures Upstream in CNN)
```

#### Research Conclusions:
1. **Validation Mirage:** High validation scores on rare classes represent small-sample patient clustering artifacts, not broad diagnostic competence.
2. **CNN Backbone Limitation:** EfficientNet-B0 cannot form invariant, generalizable representations of permeative small round cell bone tumors from only 23 training examples.
3. **Engineering Decision:** **Do NOT modify production weights or add heuristic rules** to fit a handful of external web images. Ad-hoc modifications degrade majority-class safety without solving underlying feature representation limits.

---

<!-- slide -->
## SLIDE 16 — SYSTEM LIMITATIONS

### Transparent Technical & Methodological Boundaries

1. **Severe Class Imbalance:** Normal and Benign cases constitute $90.9\%$ of the dataset; rare malignancies comprise just $1.25\%$.
2. **Patient-Level Clustering:** Sequential scans in the historical dataset reduce effective biological diversity across rare classes.
3. **Small Rare-Class Holdout Counts:** 3 Ewing and 2 Chondrosarcoma test cases cannot provide statistically robust confidence intervals.
4. **Vulnerability to Domain Shift:** Performance degrades on non-standard projections, cropped patches, and pediatric chest wall presentations.
5. **Absence of Staging Metadata:** The dataset lacks paired histological biopsy, cytogenetic, or survival outcome metadata.
6. **Localization Approximations:** Bounding boxes and heatmaps reflect mathematical model gradients, not anatomical tumor margins.
7. **Radiomic Feature Sensitivity:** Radiomic extraction depends on automated bone thresholding, which varies across scanner beam energies.
8. **Clinical Validity Not Established:** The software has not undergone prospective clinical trials or multi-center blinded testing.
9. **Mandatory Human Oversight:** Model confidence scores must not be used for standalone clinical triage or diagnostic decisions.
10. **Web Image Inadequacy:** Uncurated Google/web images are noisy and unstandardized; they cannot substitute for curated clinical cohorts.

---

<!-- slide -->
## SLIDE 17 — FUTURE WORK & IMPROVEMENT ROADMAP

### Structured Engineering Protocol for Prospective Improvement

#### Phase 1: Curated Dataset Expansion (Non-Negotiable Pre-Condition)
- Prospective acquisition of $\ge 100$ biopsy-confirmed, multi-center unique patients for Ewing's Sarcoma and Chondrosarcoma.
- Strict patient-level grouping to ensure orthogonal projections of the same subject remain in the same split.
- Acquisition diversity spanning pediatric and adult populations across long, flat, and axial skeletal subsites.
- Independent, pre-sealed external test cohort ($\ge 50$ patients per subtype) completely isolated from training.

#### Phase 2: Controlled Modeling Experiments (Protocol Designed)
- **Loss Formulations:** Class-weighted cross-entropy and focal loss ($\gamma=2.0$) with hard-negative mining.
- **Sampling Strategies:** PyTorch `WeightedRandomSampler` uniform mini-batch sampling.
- **Targeted Augmentation:** Texture-preserving geometric and contrast jitter without synthetic hallucinations.
- **Backbone Fine-Tuning:** Unfreezing upper convolutional stages (stages 6–8) with discriminative learning rates.
- **Calibration Engineering:** Temperature scaling optimized for Expected Calibration Error (ECE) minimization.

*Note: These experiments are formally specified in our research protocols but have not been executed in order to preserve the frozen production baseline.*

---

<!-- slide -->
## SLIDE 18 — CONCLUSION & FINAL SUMMARY

### Project Contribution & Scientific Closure

> "OsteoXAI demonstrates an end-to-end explainable AI workflow for AI-assisted bone radiograph analysis. The project combines deep visual features, engineered radiomics, multimodal geometric fusion, and multi-faceted explainability within an interactive workstation. Our systematic audits demonstrate that rare-class generalization remains constrained by limited data diversity and upstream representation limits, highlighting the vital importance of rigorous scientific evaluation over premature optimization for isolated metrics."

```
PROJECT VERDICT:
┌────────────────────────────────────────────────────────────────────────┐
│ - End-to-end multimodal engineering workflow:              COMPLETE    │
│ - Explainability, radiomics, and interactive workstation:  OPERATIONAL │
│ - Forensic ablation and rare-class limitations:            DOCUMENTED  │
│ - Scientific integrity & strict production freeze:         PRESERVED   │
│                                                                        │
│ MANDATORY REGULATORY STATEMENT:                                        │
│ Clinical validity, regulatory clearance, and suitability for autonomous│
│ clinical diagnosis are NOT ESTABLISHED.                                │
└────────────────────────────────────────────────────────────────────────┘
```

---
# THANK YOU
### Questions & Technical Discussion
