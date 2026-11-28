# OsteoXAI: Master Slide Presentation Outline (15 Slides)

**Target:** Academic Project Defense, Conference Presentation, Stakeholder Briefing  
**Duration:** 15–20 Minutes  
**Authoritative Operational Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Evaluation Date:** September 20, 2026  

---

### Slide 1: Title & Mandatory Disclosure
- **Slide Title:** OsteoXAI: An Investigational Deep Learning & Explainable AI System for Bone Tumor Radiography
- **Presenter:** Project Team / AI Engineering Group
- **Key Visual:** System logo, high-resolution PACS workstation thumbnail, dark-themed regulatory banner.
- **Mandatory Footer:** *Investigational Prototype Only — Not Approved for Clinical Diagnostic Use.*

---

### Slide 2: Clinical Motivation & Context
- **Heading:** The Clinical Diagnostic Challenge in Bone Neoplasms
- **Key Points:**
  - Plain radiography is the primary, universal first-line imaging modality for suspected bone tumors.
  - Primary malignant bone sarcomas (Osteosarcoma, Ewing, Chondrosarcoma) are rare, aggressive, and time-critical.
  - Overlapping radiological signs (lytic destruction, periosteal reactions) cause high diagnostic uncertainty among non-subspecialist readers.
- **Visual:** Plain radiograph showing distal femur osteosarcoma with Codman triangle.

---

### Slide 3: Problem Statement & AI Challenges
- **Heading:** Why Existing AI Approaches Fall Short
- **Key Points:**
  - *Oversimplified 3-Class Taxonomy:* Grouping all malignancies into one bucket fails to address distinct sarcoma biological subtypes.
  - *Severe Data Imbalance & Leakage:* Multi-view patient radiographs frequently leak across cross-validation splits.
  - *The "Black-Box" Barrier:* Clinicians cannot trust predictions without verifiable, reproducible spatial explanations.
- **Visual:** Venn diagram illustrating common vs. rare bone tumor prevalence and the risk of patient-level data leakage.

---

### Slide 4: Curated Dataset & Patient-Level Guardrails
- **Heading:** Rigorous Dataset Architecture & Split Protocol
- **Key Points:**
  - **Development Pool:** 3,423 plain radiographs across 3,408 unique patient cohorts.
  - **Taxonomy:** Normal (1,684), Benign (1,361), Osteosarcoma (267), Ewing (54), Chondrosarcoma (57).
  - **Zero Leakage:** `StratifiedGroupKFold` ($K = 5$) guarantees no patient is shared across folds.
  - **Hard Firewall:** 390-case locked test split sealed behind cryptographic SHA-256 hash checks.
- **Visual:** Bar chart showing class distributions and patient grouping diagram.

---

### Slide 5: The OsteoXAI System Architecture
- **Heading:** End-to-End Pipeline & Model Scope Separation
- **Key Points:**
  - Raw Radiograph $\to$ In-Memory Ingestion $\to$ Preprocessing ($224 \times 224$).
  - **Inference Scope:** 25-Checkpoint Soft-Voting Ensemble (5 Seeds $\times$ 5 Folds).
  - **Explanation Scope:** Canonical Seed 42 Fold 0 (Single Checkpoint) for deterministic, interpretable local attribution.
  - **Delivery:** High-performance FastAPI backend + PACS 4-Quadrant Web Interface.
- **Visual:** Clear architectural flowchart showing decoupled prediction vs. explanation streams.

---

### Slide 6: The 5-Seed EfficientNet-B0 Ensemble
- **Heading:** Multi-Seed Ensemble for Variance Reduction
- **Key Points:**
  - Backbone: `EfficientNet-B0` (compound-scaled, 5.3M parameters, 1,280D embedding).
  - Independent random seeds ($42, 1337, 2026, 2027, 2028$) trained on identical audited hyperparameter contracts.
  - Softmax probability averaging: Reduces minority-class optimization variance.
  - Rare-class protection: Ewing and Chondrosarcoma excluded from aggressive CutMix/MixUp blending.
- **Visual:** Multi-seed training curve comparison and ensemble averaging schematic.

---

### Slide 7: Primary Classification Performance
- **Heading:** Pooled Out-of-Fold Cross-Validation Results ($N = 3,423$)
- **Key Points:**
  - **Overall Accuracy:** **75.75%** ($\pm 0.72\%$)
  - **Balanced Accuracy:** **72.15%** ($\pm 3.95\%$)
  - **Macro-F1:** **0.6332** | **Weighted-F1:** **0.7610**
  - **Secondary Malignant Sensitivity:** **90.21%** (341 of 378 sarcomas detected)
  - **Subtype Recalls:** Osteosarcoma **90.26%**, Chondrosarcoma **71.93%**, Normal **81.06%**, Benign **67.52%**, Ewing **50.00%**.
- **Visual:** Clean metric summary table highlighting balanced performance across common and rare classes.

---

### Slide 8: Confusion Matrix & Oncological Safety
- **Heading:** Diagnostic Error Patterns & Routing
- **Key Points:**
  - **Osteosarcoma:** Outstanding detection ($241 / 267$ true positives, $90.26\%$).
  - **Malignancy Under-calls:** Only 4 malignant cases misclassified as Normal (1.06%); 33 misclassified as Benign (8.73%).
  - **Ewing Sarcoma Complexity:** $27 / 54$ detected ($50.00\%$); 0 misclassified as Normal, but 8 misclassified as Benign and 14 as Chondrosarcoma due to overlapping lytic manifestations.
- **Visual:** Annotated $5 \times 5$ confusion matrix heatmap with class recall callouts.

---

### Slide 9: Explainable AI (XAI) Architecture
- **Heading:** Multi-Method Post-Hoc Explainability Framework
- **Key Points:**
  - **Decoupled Architecture:** Inference predicts the class; XAI explores hypotheses.
  - **Counterfactual Routing:** Investigators can target predicted OR alternative diagnoses.
  - **Tri-Method Suite:**
    1. *Standard Grad-CAM:* Fast gradient-weighted convolutional activations.
    2. *Image LIME:* Interpretable local linear surrogate on SLIC superpixels.
    3. *Sampled KernelSHAP:* Cooperative game-theoretic coalition weighting.
- **Visual:** Side-by-side thumbnail showing the three explanation modalities on a single femur lesion.

---

### Slide 10: Standard Grad-CAM: Forensic Audit & Stability
- **Heading:** Correcting Gradient-Weighted Saliency
- **Key Points:**
  - *Forensic Discovery:* Legacy Grad-CAM++ truncated negative gradients and blurred maps, collapsing into an edge detector.
  - *Canonical Correction:* Operates at `features[8]`, preserves negative gradients, removes Gaussian blur.
  - *Empirical Stability ($N = 300$):* Inter-seed correlation mean $r = \mathbf{0.7772}$ (Median $r = \mathbf{0.7906}$).
  - *Perturbation Robustness:* High stability under contrast ($r = 0.923$) and translation ($r = 0.812$).
- **Visual:** Before/after comparison showing legacy blur vs. corrected focal Grad-CAM saliency.

---

### Slide 11: LIME & Sampled KernelSHAP
- **Heading:** Local Linear Surrogates & Shapley Coalition Attribution
- **Key Points:**
  - **Image LIME:** $K=32$ superpixels, $N=120$ perturbations, local Ridge surrogate. Achieves surrogate $R^2 = \mathbf{0.3137}$.
  - **Sampled KernelSHAP:** $M=30\text{--}36$ superpixels, $N=120$ coalitions with deterministic boundary sampling.
  - **Efficiency Enforcement:** Residual efficiency error $< 10^{-16}$ via post-hoc residual redistribution.
  - **Randomization Sanity:** Passes model parameter randomization ($r = 0.0163$, 10/10 passed).
- **Visual:** Visual breakdown showing superpixel segmentation, coalition masking, and resulting bar attributions.

---

### Slide 12: PACS-Style Research Workstation
- **Heading:** Seamless Clinical-Style Interface
- **Key Points:**
  - **4-Quadrant Layout:** Case Manifest, Primary Radiograph Viewport, XAI Overlay, Quantitative Distribution.
  - **Interactive Controls:** Window/Level brightness/contrast, pan/zoom, opacity blending slider.
  - **Dynamic Metrics:** Real-time LIME $R^2$ fidelity and SHAP efficiency residual displays.
  - **Synchronized Comparison Modal:** Simultaneous 3-method side-by-side view with execution latencies.
- **Visual:** High-resolution screenshot of the PACS UI in desktop 1920x1080 mode.

---

### Slide 13: Automated Engineering Validation
- **Heading:** 67 / 67 Automated Research-System Tests Passed
- **Key Points:**
  - Complete multi-phase verification across software, cryptographic, and mathematical layers:
    - Phase 41 End-to-End System Audit: **16/16 PASS**
    - Phase 40 Playwright Browser QA: **21/21 PASS**
    - Phase 39 LIME/SHAP Forensic Suite: **15/15 PASS**
    - Phase 37 PACS Frontend Suite: **10/10 PASS**
    - Phase 31 Protected Integrity Audit: **5/5 PASS**
  - **Zero Telemetry / Zero Disk Persistence:** In-memory image processing guarantees research data privacy.
- **Visual:** Dashboard graphic showing 100% pass status across all five validation suites.

---

### Slide 14: Master Research Limitations
- **Heading:** Transparent Scientific Boundaries
- **Key Points:**
  - **Investigational Only:** No regulatory clearance (FDA/CE); zero prospective clinical trials.
  - **Rare-Class Scarcity:** Ewing Sarcoma sample size ($N=54$) constrains sensitivity ($50.00\%$).
  - **Attribution vs. Segmentation:** Saliency maps highlight neural feature associations; they do **not** delineate anatomical tumor margins or viable tumor tissue.
  - **Approximative XAI:** KernelSHAP evaluates a sample of coalitions ($N=120$); LIME is stochastic across random seeds ($r \approx 0.32$).
- **Visual:** Warning / Limitations banner with clear icon bullet points.

---

### Slide 15: Conclusion & Future Roadmap
- **Heading:** Summary of Contributions
- **Key Points:**
  - Established an audited 5-class bone neoplasm research classifier with 25-checkpoint ensembling ($75.75\%$ accuracy, $90.21\%$ malignant sensitivity).
  - Integrated and validated three distinct post-hoc XAI paradigms within an interactive PACS research environment.
  - Future Roadmap: Multi-center international radiographic data acquisition, radiologist lesion ground-truth annotations, and multimodal histopathology fusion.
  - **Final Closing:** *OsteoXAI is an investigational research prototype and does not establish a clinical diagnosis.*
- **Visual:** Project summary banner, open-source code/audit availability notice, and Q&A prompt.
