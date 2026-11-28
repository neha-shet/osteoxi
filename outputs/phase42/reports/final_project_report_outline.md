# OsteoXAI: Final Project Report & Academic Paper Structure

**Document Type:** Master Thesis / Comprehensive Project Report / Research Paper Outline  
**System Identity:** OsteoXAI — Explainable Bone Tumor Diagnostic Intelligence System  
**Authoritative Operational Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Evaluation Date:** September 20, 2026  

---

## Master Chapter & Section Outline

### 1. Title Page & Regulatory Disclaimer
- **Title:** OsteoXAI: An Investigational Multi-Class Deep Learning System with Explainable Radiographic Attribution for Bone Tumor Research
- **Operational Status:** Investigational Device Exemption (IDE) / Academic Research Prototype Notice.
- **Mandatory Statement:** Non-diagnostic software; prohibited from active clinical decision support.

### 2. Abstract
- Background, clinical motivation, proposed 5-class EfficientNet-B0 ensemble ($N=3,423$ radiographs).
- Key empirical results: Accuracy 75.75%, Balanced Accuracy 72.15%, Malignant Sensitivity 90.21%.
- Explainability suite (Standard Grad-CAM, Image LIME, Sampled KernelSHAP) and PACS workstation.
- Crucial scientific and epidemiological limitations.

### 3. Introduction
- Clinical importance of plain transmission radiography as primary triage modality in suspected musculoskeletal lesions.
- Challenges of primary bone sarcomas: overlapping radiographic signs (Codman triangle, sunburst periosteal reaction, lytic destruction).
- The "black-box" dilemma in medical deep learning and necessity of verifiable post-hoc explanation.

### 4. Problem Statement
- Diagnostic ambiguity in distinguishing benign bone lesions from aggressive malignant sarcomas on plain radiographs.
- Scarcity of rare pediatric and young-adult bone tumors (Ewing Sarcoma, Chondrosarcoma).
- Vulnerability of post-hoc explainers to gradient artifacts, baseline biases, and pseudo-localization claims.

### 5. Research Objectives
- Objective 1: Implement a 5-class bone neoplasm classifier with patient-level leakage prevention.
- Objective 2: Build a 25-checkpoint soft-voting ensemble across multiple training seeds and folds.
- Objective 3: Implement, audit, and compare three distinct XAI paradigms (gradient, local surrogate, coalition game).
- Objective 4: Integrate models into an interactive, zero-persistence PACS workstation UI.
- Objective 5: Conduct exhaustive end-to-end automated software and scientific validity audits.

### 6. Dataset & Cohort Characterization
- Acquisition of the 3,423 Tier A development radiographs across 3,408 unique patient cohorts.
- Taxonomy representation: Normal ($N=1,684$), Benign ($N=1,361$), Osteosarcoma ($N=267$), Ewing ($N=54$), Chondrosarcoma ($N=57$).
- Strict isolation of the 390-case locked test split (`test_split_LOCKED.csv`).

### 7. Data Preparation & Harmonization
- DICOM and transmission radiograph ingestion, non-destructive aspect-ratio padding, resizing to $224 \times 224$ pixels.
- Intensity normalization using standard ImageNet parameters ($\mu = [0.485, 0.456, 0.406]$, $\sigma = [0.229, 0.224, 0.225]$).
- Rare-class protection: exclusion of Ewing and Chondrosarcoma from aggressive convex blending (MixUp/CutMix).

### 8. Patient-Level Splitting & Leakage Prevention
- Application of `StratifiedGroupKFold` ($K = 5$, seed = 42) over patient groups.
- Mathematical verification of zero patient overlap between folds.
- Cross-split cryptographic image deduplication via MD5 and SHA-256.

### 9. Proposed Deep Learning Architecture
- Selection of EfficientNet-B0 backbone for compound-scaled feature extraction (1,280-dimensional embedding).
- Custom classification head: `BoneTumorHead5Class` with linear projection and dropout ($p = 0.25$).
- Two-stage fine-tuning schedule with AdamW optimizer and CosineAnnealingWarmRestarts.

### 10. Multi-Seed Ensemble Strategy
- Five independent random training seeds ($42, 1337, 2026, 2027, 2028$) trained across all 5 folds ($25$ checkpoints).
- Uniform soft-voting aggregation formula across pooled softmax probabilities.
- Variance reduction and calibration benefits on rare tumor classes.

### 11. Five-Class Taxonomy Formulation
- Formal indexing: `0: NORMAL`, `1: BENIGN`, `2: OSTEOSARCOMA`, `3: EWING`, `4: CHONDROSARCOMA`.
- Decoupling from legacy 3-class system (`backend/server.py`).
- Secondary research risk aggregation: $P(\text{Osteosarcoma}) + P(\text{Ewing}) + P(\text{Chondrosarcoma})$.

### 12. Quantitative Evaluation Metrics
- Multi-class metrics: Accuracy, Balanced Accuracy (unweighted macro recall), Macro-F1, Support-Weighted F1.
- Oncological safety metrics: Malignant Sensitivity, Malignant $\to$ Benign miss rate, False-Alarm rate.
- Metric provenance and source-of-truth policy.

### 13. Explainable AI (XAI) Methodology & Framework
- Mathematical taxonomy of post-hoc explainers: gradient-based vs. perturbation surrogates vs. coalitional game theory.
- Model scope separation: 25-checkpoint prediction vs. single-checkpoint canonical explanation.
- Target class routing: decoupling classification decisions from counterfactual explanatory queries.

### 14. Standard Grad-CAM Implementation & Audit
- Target layer selection: final convolutional stage `model.features[8]`.
- Forensic correction of legacy Grad-CAM++: preservation of negative gradients, removal of Gaussian smoothing blur.
- Numerical sanity: finite-value checks, flat map zero-variance handling.

### 15. Image LIME Implementation & Surrogate Modeling
- Superpixel partitioning via SLIC ($K \approx 32$ contiguous regions).
- Generation of $N = 120$ binary perturbations with Gaussian-blurred baseline ($\sigma = 8.0$).
- Weighted Ridge regression surrogate fitting and empirical surrogate $R^2$ fidelity ($R^2 = 0.3137$).
- Stochastic sensitivity across random seeds ($r = 0.3194$).

### 16. Sampled KernelSHAP-Style Attribution
- Formulation of cooperative game over $M \approx 30\text{--}36$ superpixels.
- Evaluated coalition space: $N = 120$ samples with deterministic extreme boundaries ($z=\mathbf{0}$, $z=\mathbf{1}$, leave-one-in, leave-one-out).
- Exact Shapley kernel weights and post-hoc residual redistribution for efficiency enforcement ($< 10^{-16}$).
- Mathematical audit: coalition convergence ($r = 1.0000$), superpixel sensitivity ($r = 0.5372$), and baseline sensitivity ($r = 0.2969$).

### 17. PACS-Style Web Research Workstation
- 4-Quadrant diagnostic UI design: Manifest, Primary Radiograph Viewer, XAI Overlay, Quantitative Distribution.
- Client-side DICOM-style viewport controls (window/level contrast, inversion, pan/zoom).
- Interactive target class switching and synchronized 3-panel multi-XAI comparison modal.

### 18. Experimental Results & Performance Analysis
- Pooled out-of-fold benchmark: Accuracy 75.75%, Balanced Accuracy 72.15%, Macro-F1 0.6332, Weighted-F1 0.7610.
- Class-level performance: Osteosarcoma recall 90.26%, Chondrosarcoma recall 71.93%, Ewing recall 50.00%.
- Complete $5 \times 5$ raw and normalized confusion matrices.

### 19. Comprehensive XAI Empirical Evaluation
- Multi-seed Grad-CAM stability: overall mean $r = 0.7772$, median $r = 0.7906$, top-20% IoU = 0.5620.
- Target class disambiguation across all 10 diagnostic pairs ($3,000$ evaluations).
- Perturbation robustness under photometric and geometric shifts.
- Standardized same-mask Deletion/Insertion benchmark (Grad-CAM Del 0.2852 / Ins 0.3410; LIME Del 0.3027 / Ins 0.3551; SHAP Del 0.2757 / Ins 0.3764).

### 20. Ablation & Comparative Studies
- Evaluation of multimodal Pyradiomics features (28 shape, texture, first-order metrics).
- Comparison of Radiomics-only MLP ($51.71\%$ accuracy) and Multimodal Fusion ($76.45\%$ accuracy).
- Architectural rationale for establishing the pure CNN ensemble as the authoritative primary classifier.

### 21. System Engineering & Verification Matrix
- Automated test suites: Phase 41 E2E (16/16), Phase 40 Browser QA (21/21), Phase 39 LIME/SHAP (15/15), Phase 37 UI (10/10), Phase 31 Integrity (5/5).
- Cumulative 67/67 automated test pass rate.
- Latency and throughput profiling: Inference $\approx 52$ ms, Grad-CAM $\approx 295$ ms.

### 22. Privacy, Zero-Persistence & Data Protection
- In-memory radiograph decoding via `io.BytesIO`; zero disk caching.
- Absence of third-party telemetry, tracking pixels, or external analytical scripts.
- Ephemeral lifecycle and automatic garbage collection.

### 23. Comprehensive Scientific Limitations
- Lack of regulatory clearance (FDA/CE) and prospective clinical trials.
- Severe rare sarcoma scarcity and lower Ewing sensitivity.
- Non-equivalence of visual saliency maps to anatomical lesion segmentation.
- Approximative nature and superpixel/baseline sensitivity of KernelSHAP.

### 24. Future Research Directions
- Multi-center external cohort acquisition across international radiology departments.
- Acquisition of expert-annotated lesion contour ground truth for formal pointing-game validation.
- Integration of whole-slide histopathology fusion alongside radiographic imaging.

### 25. Conclusion
- Summary of the OsteoXAI system's research contributions, methodological transparency, and open-science auditability.
- Final reaffirmation of investigational status.

### 26. Key Literature References
- Selvaraju et al., "Grad-CAM: Visual Explanations from Deep Networks via Gradient-Based Localization", ICCV 2017.
- Ribeiro et al., "'Why Should I Trust You?': Explaining the Predictions of Any Classifier", ACM KDD 2016.
- Lundberg & Lee, "A Unified Approach to Interpreting Model Predictions", NeurIPS 2017.
- Tan & Le, "EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks", ICML 2019.
- Adebayo et al., "Sanity Checks for Saliency Maps", NeurIPS 2018.
- Achanta et al., "SLIC Superpixels Compared to State-of-the-Art Superpixel Methods", IEEE TPAMI 2012.
