# OsteoXAI: Final Master Presentation Slide Content (15 Slides)

> **Freeze Notice:**  
> All results reported here are derived from the frozen OsteoXAI investigational system and authoritative Phase 42 evidence package. No model retraining or sealed-test evaluation was performed during document preparation.

**Authoritative Operational Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Evaluation Date:** September 20, 2026  

---

### Slide 1: Title & Mandatory Disclosure
- **Slide Title:** OsteoXAI: An Explainable Machine Learning System for Five-Class Bone-Tumor Classification from Digital Radiographs
- **Bullets:**
  - Investigational software platform for musculoskeletal oncology research.
  - Multi-class classification: Normal, Benign, Osteosarcoma, Ewing Sarcoma, Chondrosarcoma.
  - Multi-paradigm post-hoc explainability: Grad-CAM, LIME, and Sampled KernelSHAP.
  - PACS-style interactive web research workstation.
- **Suggested Visual:** Full-width dark-themed title graphic with prominent amber regulatory banner: *"Investigational Prototype Only — Not for Clinical Diagnostic Use"*.
- **Speaker Notes:**
  > *"Good morning. Today I am presenting OsteoXAI, an investigational research platform developed for five-class bone tumor classification and post-hoc visual explanation from plain digital radiographs. Before we proceed, please note the regulatory statement: OsteoXAI is strictly an academic research prototype, has not been clinically validated, and is legally and clinically prohibited from clinical diagnostic use."*

---

### Slide 2: Problem Statement & Motivation
- **Slide Title:** Clinical Motivation: The Bone Tumor Diagnostic Challenge
- **Bullets:**
  - Plain radiography is the universal first-line imaging modality for suspected bone tumors.
  - Primary malignant sarcomas are rare, aggressive, and present with overlapping radiographic patterns.
  - General practitioners and non-subspecialists face high diagnostic ambiguity.
  - Standard deep learning models function as uninterpretable black boxes.
- **Suggested Visual:** Plain radiographs contrasting lytic cortical disruption in osteosarcoma with circumscribed sclerotic margins in benign lesions.
- **Speaker Notes:**
  > *"Plain radiographs remain the primary tool for initial bone lesion evaluation. However, differentiating aggressive malignant sarcomas from benign mimics is notoriously challenging due to overlapping radiographic signs. Furthermore, black-box deep learning models cannot be verified against clinical principles. OsteoXAI was developed to address both classification subtyping and explanatory transparency."*

---

### Slide 3: Research Objectives
- **Slide Title:** Core Technical & Scientific Objectives
- **Bullets:**
  - 1. Formulate an audited 5-class bone neoplasm taxonomy.
  - 2. Implement an EfficientNet-B0 transfer learning pipeline with patient-level grouping.
  - 3. Develop a 25-checkpoint soft-voting ensemble across multiple seeds and folds.
  - 4. Audit, correct, and integrate three distinct post-hoc XAI paradigms.
  - 5. Deliver an interactive, zero-persistence PACS-style research interface.
- **Suggested Visual:** Milestone roadmap diagram showing data curation, ensemble training, XAI audits, and PACS delivery.
- **Speaker Notes:**
  > *"Our research objectives centered on establishing an audited 5-class taxonomy, building an ensemble classifier that eliminates patient leakage, implementing and mathematically verifying three post-hoc explainers, and deploying the entire system within an interactive PACS research interface."*

---

### Slide 4: Dataset & Patient-Level Guardrails
- **Slide Title:** Curated Dataset & Patient-Group Stratification
- **Bullets:**
  - **Development Pool:** 3,423 radiographs across 3,408 unique patient cohorts.
  - **5-Class Distribution:** Normal (1,684), Benign (1,361), Osteosarcoma (267), Ewing (54), Chondrosarcoma (57).
  - **Zero Patient Leakage:** `StratifiedGroupKFold` ($K = 5$, seed = 42) confines each patient cohort to a single fold.
  - **Sealed Test Set:** Independent 390-image split remained 100% sealed (0 accesses).
- **Suggested Visual:** Class distribution bar chart accompanied by a schematic illustrating patient-level cluster partitioning.
- **Speaker Notes:**
  > *"Our development pool comprises 3,423 plain radiographs across 3,408 unique patient groups. Crucially, multi-view examinations from the same patient were strictly restricted to the same fold using StratifiedGroupKFold, guaranteeing zero patient leakage. Additionally, the 390-image locked test set remained completely sealed throughout all development phases."*

---

### Slide 5: Proposed OsteoXAI Architecture
- **Slide Title:** End-to-End Pipeline & Model Scope Separation
- **Bullets:**
  - Digital radiograph $\to$ In-memory preprocessing ($224 \times 224$ px).
  - **Prediction Scope:** 25-checkpoint soft-voting ensemble (5 seeds $\times$ 5 folds).
  - **Explanation Scope:** Single canonical checkpoint (Seed 42 Fold 0) for interpretable local surrogates.
  - **Counterfactual Routing:** Decoupled classification decision from explanatory target queries.
- **Suggested Visual:** High-level architectural flowchart clearly illustrating the separated prediction and explanation pathways.
- **Speaker Notes:**
  > *"This diagram illustrates the OsteoXAI architecture. An essential design principle is the strict separation between prediction scope and explanation scope. Forward classification pools outputs across all 25 checkpoints, whereas local gradient and perturbation explainers operate on a single canonical checkpoint to preserve computational tractability and clear local interpretability."*

---

### Slide 6: EfficientNet-B0 & 25-Checkpoint Ensemble
- **Slide Title:** Convolutional Backbone & Multi-Seed Ensembling
- **Bullets:**
  - EfficientNet-B0 backbone: Compound-scaled, parameter-efficient (5.3M parameters).
  - Avoids extreme overfitting observed in heavier architectures on scarce sarcoma cohorts.
  - 25 Checkpoints: 5 independent random training seeds ($42, 1337, 2026, 2027, 2028$) $\times$ 5 patient folds.
  - Uniform soft voting averages softmax probabilities, reducing minority-class optimization variance.
- **Suggested Visual:** Training loss curve diagram illustrating convergence across multiple seeds and fold models.
- **Speaker Notes:**
  > *"We chose EfficientNet-B0 for its compound scaling and parameter efficiency, which prevents overfitting on our scarce sarcoma classes. By training across five random seeds and five patient folds, our 25-checkpoint ensemble significantly dampens optimization variance, boosting overall generalization."*

---

### Slide 7: Five-Class Classification Performance
- **Slide Title:** Pooled Out-of-Fold Benchmark Results ($N = 3,423$)
- **Bullets:**
  - **Overall Accuracy:** **75.75%** ($\pm 0.72\%$)
  - **Balanced Accuracy:** **72.15%** ($\pm 3.95\%$)
  - **Macro-F1 / Weighted-F1:** **0.6332** / **0.7610**
  - **Secondary Malignant Sensitivity:** **90.21%** (341 of 378 sarcomas detected).
  - **Class Recalls:** Osteosarcoma **90.26%**, Chondrosarcoma **71.93%**, Normal **81.06%**, Benign **67.52%**, Ewing **50.00%**.
- **Suggested Visual:** Clean performance summary table with highlighted metrics and confidence ranges.
- **Speaker Notes:**
  > *"Evaluated strictly out-of-fold across all 3,423 development radiographs, the 25-checkpoint ensemble achieved 75.75% accuracy and 72.15% balanced accuracy. Most importantly for screening research, secondary malignant sensitivity reached 90.21%, with osteosarcoma recall at 90.26%."*

---

### Slide 8: 5-Class Confusion Matrix & Safety Analysis
- **Slide Title:** Out-of-Fold Diagnostic Error Patterns
- **Bullets:**
  - Osteosarcoma detection is outstanding: 241 of 267 detected correctly ($90.26\%$).
  - Malignancy under-calls: Only 4 malignant cases misclassified as Normal ($1.06\%$).
  - Benign misclassifications: 33 malignant cases misclassified as Benign ($8.73\%$).
  - Ewing Sarcoma challenges: 27 of 54 detected ($50.00\%$), with 8 misclassified as Benign and 14 as Chondrosarcoma.
- **Suggested Visual:** Annotated $5 \times 5$ confusion matrix heatmap displaying raw counts and row-normalized percentages.
- **Speaker Notes:**
  > *"Here is the 5-class confusion matrix. Notice that only four malignant cases were misclassified as Normal. However, 33 were misclassified as Benign, and Ewing Sarcoma achieved only 50% recall due to its radiographic resemblance to osteomyelitis and chondroid lesions, underscoring a key diagnostic challenge."*

---

### Slide 9: Multi-Method Explainable AI Architecture
- **Slide Title:** Multi-Paradigm Post-Hoc Explainability Suite
- **Bullets:**
  - Multi-method approach: No single explainer provides a complete picture.
  - **Standard Grad-CAM:** Rapid gradient-weighted feature activation.
  - **Image LIME:** Local interpretable Ridge surrogate over superpixels.
  - **Sampled KernelSHAP:** Cooperative game-theoretic coalition weighting.
  - Counterfactual exploration: Explaining predicted vs. alternative classes.
- **Suggested Visual:** Three-panel graphic displaying Grad-CAM continuous heatmap, LIME superpixel segments, and KernelSHAP coalition attributions on the same lesion.
- **Speaker Notes:**
  > *"Because no single explanation technique is sufficient, OsteoXAI incorporates three distinct post-hoc paradigms: gradient-based Grad-CAM, local surrogate LIME, and coalitional KernelSHAP. Furthermore, investigators can target alternative classes to inspect counterfactual evidence."*

---

### Slide 10: Standard Grad-CAM: Forensic Audit & Stability
- **Slide Title:** Correcting Gradient-Weighted Saliency
- **Bullets:**
  - *Forensic Discovery:* Legacy Grad-CAM++ failed sanity checks due to negative-gradient truncation and Gaussian blur.
  - *Canonical Correction:* Targets `features[8]`, preserves negative gradients, uses pure bilinear upsampling.
  - *Inter-Seed Stability ($N = 300$):* Mean Pearson $r = \mathbf{0.7772}$ (Median $r = \mathbf{0.7906}$).
  - *Perturbation Robustness:* Highly stable under contrast ($r = 0.9231$) and translation ($r = 0.8124$).
- **Suggested Visual:** Side-by-side visual comparison showing legacy blurred map versus corrected focal Grad-CAM saliency.
- **Speaker Notes:**
  > *"During our Phase 34 audit, we discovered that legacy Grad-CAM++ collapsed into an edge detector due to negative-gradient truncation and heavy Gaussian smoothing. We implemented canonical Grad-CAM, which passed all sanity tests and demonstrated high multi-seed agreement with an inter-seed correlation of 0.7772."*

---

### Slide 11: Image LIME & Local Linear Surrogates
- **Slide Title:** Image LIME: Interpretable Local Approximations
- **Bullets:**
  - Segments radiographs into $K \approx 32$ SLIC superpixels.
  - Evaluates $N = 120$ binary perturbations using a Gaussian-blurred baseline ($\sigma = 8.0$).
  - Fits a weighted local Ridge surrogate model against the frozen CNN.
  - *Surrogate Fidelity:* Achieves mean $R^2 = \mathbf{0.3137} \ge 0.10$.
  - *Stochastic Sensitivity:* Inter-seed variation yields $r = 0.3194$, reflecting sampling stochasticity.
- **Suggested Visual:** Diagram illustrating SLIC superpixel tessellation, blurred baseline replacement, and resulting local linear feature weights.
- **Speaker Notes:**
  > *"Image LIME segments radiographs into superpixels, masks them using a blurred baseline, and fits a local Ridge surrogate. It achieved an R-squared fidelity of 0.3137. We also transparently document its stochasticity: varying random seeds produces an explanation correlation of 0.3194, reflecting the nature of Monte Carlo perturbation sampling."*

---

### Slide 12: Sampled KernelSHAP-Style Attribution
- **Slide Title:** KernelSHAP: Game-Theoretic Coalition Modeling
- **Bullets:**
  - Formulates cooperative game over $M \approx 30\text{--}36$ superpixels.
  - Evaluates $N = 120$ coalitions with deterministic boundary sampling.
  - *Efficiency Axiom:* Residual redistribution enforces efficiency error $< 10^{-16}$.
  - *Convergence:* Attributions converge decisively from $N=60$ to $N=480$ ($r = 1.0000$).
  - *Randomization Sanity:* Passes parameter randomization ($r = 0.0163$, 10/10 passed).
- **Suggested Visual:** Coalition convergence curve and Shapley superpixel attribution overlay.
- **Speaker Notes:**
  > *"Our KernelSHAP module evaluates coalitions of superpixels against theoretical Shapley kernel weights. Evaluating 120 samples with deterministic boundary inclusion achieves complete convergence with an r of 1.0000. The interface enforces efficiency via post-hoc residual redistribution while explicitly disclosing that this is a sampled approximation rather than exact enumeration."*

---

### Slide 13: PACS-Style Web Research Workstation
- **Slide Title:** Clinical-Grade PACS Research Workstation
- **Bullets:**
  - 4-Quadrant Diagnostic Grid: Manifest, Primary Viewer, XAI Overlay, Quantitative Panel.
  - Client-side DICOM tools: Window/Level contrast, inversion, pan, and zoom.
  - Synchronized crosshairs linking the original radiograph with the XAI attribution map.
  - Multi-XAI comparison modal displaying Grad-CAM, LIME, and SHAP side-by-side.
  - Strict privacy: In-memory processing with zero disk caching and zero external telemetry.
- **Suggested Visual:** High-resolution screenshot of the PACS web interface in full 1920x1080 desktop mode.
- **Speaker Notes:**
  > *"The entire capability is accessible through our dark-themed PACS research workstation. It features a 4-quadrant layout with DICOM window/leveling, crosshair synchronization, and an interactive 3-panel comparison modal. All processing is strictly ephemeral in memory, ensuring research data privacy."*

---

### Slide 14: Engineering Validation & Core Limitations
- **Slide Title:** Automated Software Verification & Scientific Limitations
- **Bullets:**
  - **Automated Verification:** Passed **67 / 67** tests across five automated software suites.
  - **Investigational Only:** Not cleared by FDA/CE; zero prospective clinical trials.
  - **Rare-Class Scarcity:** Small Ewing sample size ($N=54$) limits recall ($50.00\%$).
  - **Attribution vs. Segmentation:** XAI maps show neural feature associations; they do **not** delineate anatomical tumor margins.
- **Suggested Visual:** Split slide featuring the 67/67 software validation badge on the left and a prominent limitations checklist on the right.
- **Speaker Notes:**
  > *"The software platform has passed 67 out of 67 automated software, cryptographic, and browser validation tests. However, we emphasize that this is an engineering validation, not a clinical trial. Our core limitations include rare-class scarcity, 50% Ewing recall, and the fact that saliency heatmaps are neural heuristics, not anatomical tumor segmentations."*

---

### Slide 15: Conclusion & Future Research Agenda
- **Slide Title:** Conclusion & Future Directions
- **Bullets:**
  - Successfully demonstrated technical feasibility of 5-class bone tumor ensembling with multi-paradigm XAI.
  - Achieved 75.75% accuracy and 90.21% malignant sensitivity across 3,423 development radiographs.
  - *Future Work:* International multi-center data collection, radiologist-annotated lesion ground truth, and multimodal histopathology fusion.
  - **Final Disclosure:** *OsteoXAI is an investigational research prototype and does not establish a clinical diagnosis.*
- **Suggested Visual:** Summary infographic summarizing key contributions alongside an open-science research banner.
- **Speaker Notes:**
  > *"In conclusion, OsteoXAI establishes an audited, transparent research prototype combining multi-class deep learning with verifiable post-hoc explainability. In future work, we plan to expand international multi-center collections and acquire expert-annotated lesion masks. Thank you, and I welcome your questions."*
