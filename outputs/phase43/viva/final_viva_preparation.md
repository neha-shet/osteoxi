# OsteoXAI: Master Viva Voce & Technical Defense Preparation (32 Questions)

> **Freeze Notice:**  
> All results reported here are derived from the frozen OsteoXAI investigational system and authoritative Phase 42 evidence package. No model retraining or sealed-test evaluation was performed during document preparation.

**Authoritative Operational Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Evaluation Date:** September 20, 2026  

---

## Category A: Problem & Clinical Motivation

### Q1: What specific clinical problem does OsteoXAI address in musculoskeletal oncology?
**Spoken Answer:**  
> *"OsteoXAI addresses the challenge of diagnostic ambiguity in plain radiographic bone tumor evaluation. While radiographs are the universal first-line tool, benign lesions and aggressive malignant sarcomas often exhibit overlapping features like lytic bone destruction and periosteal reaction. Furthermore, deep neural networks are black boxes. OsteoXAI investigates an audited 5-class subtype classification system paired with verifiable post-hoc spatial explanations."*

### Q2: Why is automated classification on plain radiographs challenging compared to CT or MRI?
**Spoken Answer:**  
> *"Plain radiography is a 2D transmission projection through a 3D anatomical structure. Three-dimensional bone density, complex trabecular architecture, soft tissue components, and overlapping normal structures are collapsed into a single planar image with variable contrast and exposure, creating high visual complexity without volumetric depth."*

### Q3: Does OsteoXAI claim to diagnose bone cancer or replace practicing radiologists?
**Spoken Answer:**  
> *"No, absolutely not. OsteoXAI is strictly an investigational software prototype designed for machine learning and medical imaging research. It is legally and clinically prohibited from active diagnostic decision-making and has not undergone clinical diagnostic trials."*

---

## Category B: Dataset & Patient-Level Guardrails

### Q4: What is the exact composition of the development dataset?
**Spoken Answer:**  
> *"The development pool consists of 3,423 digital plain radiographs across 3,408 unique patient groups: 1,684 Normal (49.20%), 1,361 Benign (39.76%), 267 Osteosarcoma (7.80%), 54 Ewing Sarcoma (1.58%), and 57 Chondrosarcoma (1.66%)."*

### Q5: Why is patient-level grouping strictly necessary when splitting radiographic data?
**Spoken Answer:**  
> *"Patients frequently receive multiple radiographic views—such as AP, lateral, and follow-up projections. If images from the same patient are split randomly between training and validation, the network memorizes patient-specific bone morphology and scanner artifacts, leading to severe data leakage and artificially inflated accuracy. Using StratifiedGroupKFold on 3,408 patient groups guarantees zero cross-fold patient leakage."*

### Q6: Why was the locked test set (`test_split_LOCKED.csv`) NOT evaluated during this research phase?
**Spoken Answer:**  
> *"The locked test set of 390 radiographs is an immutable, sealed gold standard established in Phase 30. Repeatedly querying it during iterative model development, threshold tuning, or XAI experimentation causes subtle informational leakage and metric overfitting. To maintain scientific integrity for future independent validation, it was kept 100% sealed with zero accesses."*

---

## Category C: Preprocessing & Data Pipeline

### Q7: How does OsteoXAI preprocess input radiographs?
**Spoken Answer:**  
> *"Radiographs are ingested in memory via PIL, resized isotropically with black padding to 224 by 224 pixels to preserve anatomical proportions, expanded to three channels, and normalized using standard ImageNet channel statistics. A zero-variance guard ensures uniform exposures do not trigger numerical divide-by-zero errors."*

### Q8: What data augmentations were applied, and were there any rare-class exclusions?
**Spoken Answer:**  
> *"Augmentations included random horizontal flips, mild rotations up to 10 degrees, and photometric contrast scaling up to 15%. Crucially, rare classes—Ewing Sarcoma and Chondrosarcoma—were strictly excluded from MixUp and CutMix convex blending to prevent morphological distortion of scarce neoplastic patterns."*

---

## Category D: EfficientNet-B0 Backbone

### Q9: Why was EfficientNet-B0 chosen as the convolutional feature extractor?
**Spoken Answer:**  
> *"EfficientNet-B0 employs compound coefficient scaling, balancing depth, width, and resolution with only 5.3 million parameters. On our dataset with constrained rare sarcomas, larger architectures like ResNet-50 or Vision Transformers severely overfit and impose prohibitive latency during 25-checkpoint ensembling and perturbation loops. EfficientNet-B0 provides an optimal inductive bias with sub-60 millisecond inference."*

### Q10: What is the configuration of the custom classification head?
**Spoken Answer:**  
> *"The stock head was replaced by BoneTumorHead5Class. The 7x7x1280 feature volume from stage features[8] is spatially pooled via AdaptiveAvgPool2d to a 1,280-dimensional embedding, passed through inverted dropout at p=0.25 during training, and linearly projected to 5 class logits."*

---

## Category E: 25-Checkpoint Soft-Voting Ensemble

### Q11: Why does OsteoXAI use a 25-checkpoint ensemble rather than a single best model?
**Spoken Answer:**  
> *"Deep neural networks exhibit seed-dependent optimization trajectories, particularly on minority classes. By training across five independent seeds (42, 1337, 2026, 2027, 2028) across five patient-level cross-validation folds, our 25-checkpoint ensemble dampens variance, smooths probability calibration, and achieves superior balanced accuracy of 72.15% and malignant sensitivity of 90.21%."*

### Q12: How are individual predictions aggregated across the 25 checkpoints?
**Spoken Answer:**  
> *"Aggregation is performed via uniform soft voting: each of the 25 checkpoints produces a softmax probability vector, and these vectors are arithmetically averaged. The class with the highest average probability is selected as the predicted label."*

---

## Category F: Quantitative Performance & Metrics

### Q13: What are the authoritative primary performance metrics of the 25-checkpoint ensemble?
**Spoken Answer:**  
> *"In pooled out-of-fold cross-validation across all 3,423 radiographs, the ensemble achieved 75.75% accuracy, 72.15% balanced accuracy, a Macro-F1 of 0.6332, a Weighted-F1 of 0.7610, and a secondary research malignant sensitivity of 90.21%."*

### Q14: What were the individual class recalls in the pooled out-of-fold evaluation?
**Spoken Answer:**  
> *"Osteosarcoma achieved 90.26% (241/267), Normal achieved 81.06% (1365/1684), Chondrosarcoma achieved 71.93% (41/57), Benign achieved 67.52% (919/1361), and Ewing Sarcoma achieved 50.00% (27/54)."*

### Q15: Why is Ewing Sarcoma sensitivity noticeably lower at 50.00%?
**Spoken Answer:**  
> *"Ewing Sarcoma is constrained by extreme sample scarcity (only 54 cases, or 1.58% of data) and high radiographic polymorphism. Its permeative destruction and lamellated periosteal reactions closely mimic osteomyelitis, aggressive benign lesions (8 misclassified as benign), and chondrosarcoma (14 misclassified as chondrosarcoma). Improving Ewing detection remains a primary future research priority."*

### Q16: What does the "Secondary Research Risk Aggregation" represent?
**Spoken Answer:**  
> *"It is the arithmetic sum of the three malignant probabilities: Osteosarcoma, Ewing, and Chondrosarcoma. It was developed to observe aggregate malignant sensitivity (90.21%) for screening research. It is strictly a secondary exploratory metric, not a clinical risk score or patient prognosis."*

---

## Category G: Corrected Standard Grad-CAM

### Q17: Why did the legacy Grad-CAM++ implementation fail, and how was it corrected?
**Spoken Answer:**  
> *"In Phase 34, auditing revealed that legacy Grad-CAM++ truncated negative gradients before weighting and applied heavy spatial Gaussian smoothing, collapsing into a class-insensitive bone silhouette detector. We implemented canonical Standard Grad-CAM targeting features[8], which preserves negative gradients, eliminates artificial smoothing, uses bilinear upsampling, and passed all 11 sanity benchmarks."*

### Q18: What were the key empirical findings from the Phase 35 Grad-CAM evaluation?
**Spoken Answer:**  
> *"Across 300 radiographs, Grad-CAM demonstrated strong multi-seed agreement with a mean Pearson r of 0.7772, median r of 0.7906, and high correlation between Seed 42 and the 5-seed spatial mean at r=0.8998. It also showed high robustness under contrast (r=0.9231) and translation (r=0.8124)."*

---

## Category H: Image LIME & Local Linear Surrogates

### Q19: Is Image LIME a trained classifier, and why was the old "0% accuracy" claim invalid?
**Spoken Answer:**  
> *"No, Image LIME is an explainer, not a classifier. It queries the frozen CNN on 120 superpixel perturbations of a single query image and fits a local Ridge surrogate. The historical 0% accuracy report evaluated LIME using a classification accuracy metric across validation sets, which is a conceptual category error. When evaluated for surrogate fidelity, LIME achieves an R-squared of 0.3137, confirming it explains over 31% of the local decision variance."*

### Q20: What is LIME's primary limitation?
**Spoken Answer:**  
> *"LIME's primary limitation is stochastic sensitivity. Because perturbations are sampled stochastically, varying the random seed (Seed 42 vs. Seed 1337) produces an inter-seed explanation correlation of r=0.3194. It must be interpreted as a stochastic local linear approximation."*

---

## Category I: Sampled KernelSHAP-Style Attribution

### Q21: What is Sampled KernelSHAP, and why is it NOT "Exact SHAP"?
**Spoken Answer:**  
> *"Exact Shapley value computation requires evaluating all 2 to the M coalitions. For 30 to 36 superpixels, that exceeds 10 to the 9 combinations, which is computationally intractable in interactive tools. OsteoXAI evaluates 120 sampled coalitions with deterministic boundary inclusion. Calling 120 samples exact is mathematically false. It is an empirical approximation, properly designated as Sampled KernelSHAP-style attribution."*

### Q22: What baseline reference is used for SHAP, and how is the efficiency axiom enforced?
**Spoken Answer:**  
> *"We use a localized Gaussian blurred baseline (sigma=6.0) because black baselines introduce artificial high-contrast borders that distort convolutional activations. Efficiency is enforced post-hoc: unconstrained Ridge regression leaves tiny floating-point residuals, which are explicitly distributed across superpixels, reducing the efficiency error below 10 to the minus 16."*

### Q23: How sensitive is KernelSHAP to superpixel granularity and baseline choice?
**Spoken Answer:**  
> *"Our audit revealed significant sensitivity: changing SLIC granularity from M=30 to M=45 yielded an attribution correlation of r=0.5372, while comparing a blurred baseline against a black baseline yielded r=0.2969. This proves that visual attributions are strongly conditioned on the choice of spatial tessellation and reference state."*

---

## Category J: PACS-Style Workstation Interface

### Q24: What are the key features of the OsteoXAI PACS research workstation?
**Spoken Answer:**  
> *"It features a dark-themed 4-quadrant layout: Case Manifest top-left, Primary Viewer top-right, XAI Overlay bottom-left, and Probabilities with Secondary Risk Gauge bottom-right. It includes DICOM-style window/level contrast tools, crosshair synchronization, counterfactual target class switching, and a 3-panel side-by-side comparison modal."*

### Q25: Why does the system separate prediction scope from explanation scope?
**Spoken Answer:**  
> *"Inference pools all 25 checkpoints to maximize generalization. However, running 120 perturbation forward passes across 25 checkpoints would require 3,000 passes per query, taking over six minutes. Furthermore, backpropagating gradients or fitting surrogates across 25 distinct feature spaces averages out internal representations, reducing interpretability. Explaining Seed 42 Fold 0 provides a concrete, faithful view of a representative network's decision boundary."*

---

## Category K: Automated Engineering Validation

### Q26: What does the 67/67 automated software validation score represent?
**Spoken Answer:**  
> *"It represents cumulative passes across five automated software engineering, regression, and cryptographic test suites: Phase 41 End-to-End (16/16), Phase 40 Browser QA (21/21), Phase 39 LIME/SHAP (15/15), Phase 37 Frontend (10/10), and Phase 31 Integrity (5/5). It confirms software stability, numerical parity, and cryptographic firewall invariance. It is an engineering validation, NOT a clinical diagnostic validation."*

### Q27: How does OsteoXAI ensure research data privacy?
**Spoken Answer:**  
> *"Uploaded radiographs are decoded in volatile RAM as io.BytesIO streams and processed entirely in memory. Zero image files or DICOM metadata are written to disk, and the client application contains zero external tracking pixels, analytics scripts, or telemetry connections."*

---

## Category L: Core Limitations & Boundaries

### Q28: Why are XAI attribution heatmaps NOT equivalent to tumor segmentations?
**Spoken Answer:**  
> *"Attribution heatmaps represent neural feature associations—pixels that influenced the network's final classification logit. Networks frequently focus on peri-tumoral cortical thinning, soft tissue swelling, or surrounding bone architecture. They do NOT delineate anatomical tumor margins, true pathological boundaries, or histology-confirmed viable tumor tissue."*

### Q29: What are the primary dataset and epidemiological limitations of this work?
**Spoken Answer:**  
> *"Primary limitations include: retrospective collection bias, severe sample scarcity in rare sarcomas (54 Ewing, 57 Chondrosarcoma), absence of expert-annotated lesion ground truth for pointing-game validation, and lack of multi-center external validation across differing healthcare systems."*

---

## Category M: Future Research Directions

### Q30: What are the immediate next steps for the OsteoXAI research program?
**Spoken Answer:**  
> *"Immediate next steps include: international multi-center data collection to augment Ewing and Chondrosarcoma cohorts, partnering with musculoskeletal radiologists to collect manual lesion bounding-box annotations, developing dedicated semantic segmentation architectures like nnU-Net, and exploring multimodal fusion with digitized histopathology."*

### Q31: How does the standardized XAI benchmark compare the three explainers?
**Spoken Answer:**  
> *"Under the standardized Phase 39.1 occlusion benchmark, Grad-CAM achieved Deletion AUC 0.2852 / Insertion AUC 0.3410; LIME achieved Deletion 0.3027 / Insertion 0.3551; and KernelSHAP achieved Deletion 0.2757 / Insertion 0.3764. We assert no ranking or winner: each method provides complementary insights suited for different stages of research exploration."*

### Q32: What is your final concluding takeaway regarding OsteoXAI?
**Spoken Answer:**  
> *"OsteoXAI demonstrates that multi-class deep learning ensembling and multi-paradigm explainable AI can be rigorously engineered, audited, and integrated into a clinical-style PACS workstation. However, all outputs are heuristic research aids, and the system is strictly an investigational prototype that does not establish a clinical diagnosis."*
