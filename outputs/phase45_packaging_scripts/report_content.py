"""
OsteoXAI Report Content Source
==============================
Contains structured definitions of all 31 sections, master tables,
and verified references for the Phase 45 final report packaging.
Maintains 100% fidelity to outputs/phase43/reports/final_project_report.md.
"""

PROJECT_METADATA = {
    "title": "OsteoXAI: An Explainable Machine Learning System for Five-Class Bone-Tumor Classification from Digital Radiographs",
    "subtitle": "A 25-Checkpoint Deep Ensemble and Multi-Method Explainable AI Research Architecture for Musculoskeletal Oncology",
    "status": "INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY",
    "date": "September 20, 2026",
    "student_name": "[Student Name]",
    "usn": "[USN]",
    "guide_name": "[Guide Name]",
    "department": "[Department]",
    "institution": "[Institution]",
    "academic_year": "[Academic Year 2025 – 2026]"
}

MANDATORY_DISCLOSURES = [
    ("1. NOT A MEDICAL DEVICE", "OsteoXAI has NOT been evaluated, cleared, or approved by the U.S. FDA, European CE, or any national or international medical regulatory authority. It is strictly prohibited from clinical use in human patients."),
    ("2. ZERO DIAGNOSTIC INTENT", "All model outputs, class predictions, and probabilistic risk aggregations must NOT be used for clinical decision support, patient triage, primary diagnosis, secondary staging, prognosis estimation, surgical planning, or biopsy targeting."),
    ("3. POST-HOC HEURISTIC EXPLANATIONS", "Visual saliency and attribution maps (Standard Grad-CAM, Image LIME, Sampled KernelSHAP) represent post-hoc model-specific gradient and perturbation heuristics. They DO NOT delineate anatomical tumor margins, pathological lesion boundaries, or histology-confirmed viable tumor tissue."),
    ("4. RESEARCH REPRODUCIBILITY", "The system is designed solely for open scientific audit, comparative machine learning research, and academic demonstration under strictly controlled laboratory settings.")
]

ABSTRACT = {
    "Background": "Plain transmission radiography is the universal primary diagnostic imaging modality for evaluating suspected bone neoplasms. However, radiographic interpretation is complicated by heterogeneous, overlapping lytic and sclerotic patterns, rare sarcoma prevalence, and the uninterpretable 'black-box' nature of standard deep neural networks.",
    "Methods": "We present OsteoXAI, an investigational research platform developed for five-class bone tumor classification (NORMAL, BENIGN, OSTEOSARCOMA, EWING SARCOMA, CHONDROSARCOMA). The primary predictive engine employs a 25-checkpoint soft-voting ensemble of EfficientNet-B0 backbones trained across five independent seeds and five stratified patient folds on 3,423 development radiographs from 3,408 unique patient cohorts. To inspect internal representations, OsteoXAI integrates a tri-method post-hoc explainable AI suite—comprising corrected Standard Grad-CAM, Image LIME, and Sampled KernelSHAP-style superpixel attribution—within a PACS-style web research interface.",
    "Results": "In pooled out-of-fold cross-validation, the 25-checkpoint ensemble achieved an accuracy of 75.75%, balanced accuracy of 72.15%, macro-F1 of 0.6332, weighted-F1 of 0.7610, and a secondary research malignant sensitivity of 90.21%. Individual class recalls reached 81.06% for Normal, 67.52% for Benign, 90.26% for Osteosarcoma, 50.00% for Ewing, and 71.93% for Chondrosarcoma. Post-hoc evaluations established multi-seed Grad-CAM stability (r = 0.7772), LIME surrogate fidelity (R^2 = 0.3137), and KernelSHAP coalition convergence (r = 1.0000).",
    "Limitations": "Major limitations include constrained rare-class sample sizes, lower Ewing sensitivity (50.00%), absence of radiologist-drawn lesion ground truth, and approximate coalition sampling. OsteoXAI is strictly an investigational research prototype and has not been clinically validated."
}

TABLE_1_DATA = {
    "title": "Table 1: 5-Class Research Cohort Distribution",
    "headers": ["Class Index", "Diagnostic Taxonomy Category", "Radiograph Count", "Cohort Proportion (%)", "Biological Characterization"],
    "rows": [
        ["0", "NORMAL", "1,684", "49.20%", "Unremarkable musculoskeletal skeletal structures"],
        ["1", "BENIGN", "1,361", "39.76%", "Non-malignant neoplastic & reactive osteolytic lesions"],
        ["2", "OSTEOSARCOMA", "267", "7.80%", "High-grade osteoid-producing primary bone malignancy"],
        ["3", "EWING SARCOMA", "54", "1.58%", "Small round blue cell neuroectodermal bone sarcoma"],
        ["4", "CHONDROSARCOMA", "57", "1.66%", "Cartilage-matrix producing primary bone malignancy"],
        ["Total", "Complete Development Cohort", "3,423", "100.00%", "3,408 Unique Patient Cohorts (Zero Patient Leakage)"]
    ]
}

TABLE_2_DATA = {
    "title": "Table 2: 25-Checkpoint Soft-Voting Ensemble Performance Metrics",
    "headers": ["Performance Metric", "Pooled Out-of-Fold Result", "Authoritative Source Target", "Validation Status"],
    "rows": [
        ["Overall Ensemble Accuracy", "75.75%", "Phase 42 Ground Truth (2,593 / 3,423)", "VERIFIED EXACT"],
        ["Balanced Accuracy", "72.15%", "Phase 42 Ground Truth (Unweighted Mean)", "VERIFIED EXACT"],
        ["Macro-Averaged F1-Score", "0.6332", "Phase 42 Ground Truth (5-Class Mean)", "VERIFIED EXACT"],
        ["Weighted-Averaged F1-Score", "0.7610", "Phase 42 Ground Truth (Support-Weighted)", "VERIFIED EXACT"],
        ["Secondary Malignant Sensitivity", "90.21%", "Phase 42 Ground Truth (341 / 378 Detected)", "VERIFIED EXACT"],
        ["Class 0: Normal Recall", "81.06%", "Phase 42 Ground Truth (1,365 / 1,684)", "VERIFIED EXACT"],
        ["Class 1: Benign Recall", "67.52%", "Phase 42 Ground Truth (919 / 1,361)", "VERIFIED EXACT"],
        ["Class 2: Osteosarcoma Recall", "90.26%", "Phase 42 Ground Truth (241 / 267)", "VERIFIED EXACT"],
        ["Class 3: Ewing Sarcoma Recall", "50.00%", "Phase 42 Ground Truth (27 / 54)", "VERIFIED EXACT"],
        ["Class 4: Chondrosarcoma Recall", "71.93%", "Phase 42 Ground Truth (41 / 57)", "VERIFIED EXACT"]
    ]
}

TABLE_3_DATA = {
    "title": "Table 3: Out-of-Fold 5-Class Confusion Matrix",
    "headers": ["True Class", "Pred Normal", "Pred Benign", "Pred Osteo", "Pred Ewing", "Pred Chondro", "Total Support", "Class Recall (%)"],
    "rows": [
        ["Normal", "1365", "261", "20", "20", "18", "1684", "81.06%"],
        ["Benign", "287", "919", "81", "37", "37", "1361", "67.52%"],
        ["Osteosarcoma", "3", "19", "241", "4", "0", "267", "90.26%"],
        ["Ewing Sarcoma", "0", "8", "5", "27", "14", "54", "50.00%"],
        ["Chondrosarcoma", "1", "6", "1", "8", "41", "57", "71.93%"],
        ["Total Predicted", "1656", "1213", "348", "96", "110", "3423", "75.75%"],
        ["Precision (%)", "82.43%", "75.76%", "69.25%", "28.12%", "37.27%", "-", "-"]
    ]
}

TABLE_4_DATA = {
    "title": "Table 4: Standardized Multi-XAI Perturbation Benchmark (Descriptive)",
    "headers": ["Attribution Method", "Operational Model Scope", "Deletion AUC (Lower = Better)", "Insertion AUC (Higher = Better)", "Mathematical Formulation"],
    "rows": [
        ["Standard Grad-CAM", "Seed 42 Fold 0 Checkpoint", "0.2852", "0.3410", "Gradient-weighted activation volume pooling"],
        ["Image LIME", "Seed 42 Fold 0 Checkpoint", "0.3027", "0.3551", "Local SLIC superpixel Ridge surrogate (R^2 = 0.3137)"],
        ["Sampled KernelSHAP", "Seed 42 Fold 0 Checkpoint", "0.2757", "0.3764", "Coalition-weighted superpixel Shapley regression"]
    ]
}

TABLE_5_DATA = {
    "title": "Table 5: Cumulative Engineering & Software Validation Suite",
    "headers": ["Audit Test Suite", "Target Functional Domain", "Tests Executed", "Tests Passed", "Pass Rate"],
    "rows": [
        ["Phase 41 System Audit", "End-to-End Pipeline & Parity", "16", "16", "100.0%"],
        ["Phase 40 Playwright QA", "Workstation UI & Interaction", "21", "21", "100.0%"],
        ["Phase 39 LIME/SHAP Suite", "Algorithmic XAI Integrity", "15", "15", "100.0%"],
        ["Phase 37 Frontend Suite", "PACS Quadrant Rendering", "10", "10", "100.0%"],
        ["Phase 31 Integrity Audit", "Cryptographic Firewalls & Splits", "5", "5", "100.0%"],
        ["Cumulative Total", "Complete Research System", "67", "67", "100.0%"]
    ]
}

TABLE_6_DATA = {
    "title": "Table 6: Investigational REST API Endpoints (FastAPI, Port 8001)",
    "headers": ["HTTP Method", "Endpoint Path", "Request Type", "Response Schema", "Operational Purpose"],
    "rows": [
        ["GET", "/investigational/5class/status", "Empty", "JSON Status Object", "Health check, model freeze verification, and firewall check"],
        ["GET", "/investigational/5class/preset_cases", "Empty", "Array of Cases", "Retrieves curated clinical research preset cases manifest"],
        ["POST", "/investigational/5class/predict", "Multipart Form", "5-Class Probabilities", "Executes 25-checkpoint soft-voting ensemble forward pass"],
        ["POST", "/investigational/5class/explain", "Multipart Form", "XAI Overlay Map", "Computes post-hoc Grad-CAM, LIME, or KernelSHAP map"],
        ["POST", "/investigational/5class/compare_xai", "Multipart Form", "Tri-Panel Visual Payload", "Generates synchronized side-by-side multi-XAI comparison"]
    ]
}

REFERENCES_DATA = [
    ("1", "Tan, M., & Le, Q. V.", "2019", "EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks", "International Conference on Machine Learning (ICML 2019)", "PMLR 97:6105-6114", "https://proceedings.mlr.press/v97/tan19a.html"),
    ("2", "Selvaraju, R. R., Cogswell, M., Das, A., Vedaldi, A., Parikh, D., & Batra, D.", "2017", "Grad-CAM: Visual Explanations from Deep Networks via Gradient-Based Localization", "IEEE International Conference on Computer Vision (ICCV 2017)", "pp. 618-626", "https://doi.org/10.1109/ICCV.2017.74"),
    ("3", "Ribeiro, M. T., Singh, S., & Guestrin, C.", "2016", "\"Why Should I Trust You?\": Explaining the Predictions of Any Classifier", "ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (KDD 2016)", "pp. 1135-1144", "https://doi.org/10.1145/2939672.2939778"),
    ("4", "Lundberg, S. M., & Lee, S. I.", "2017", "A Unified Approach to Interpreting Model Predictions", "Advances in Neural Information Processing Systems (NeurIPS 2017)", "pp. 4765-4774", "https://proceedings.neurips.cc/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html"),
    ("5", "Adebayo, J., Gilmer, J., Muelly, M., Goodfellow, I., Hardt, M., & Kim, B.", "2018", "Sanity Checks for Saliency Maps", "Advances in Neural Information Processing Systems (NeurIPS 2018)", "pp. 9505-9515", "https://proceedings.neurips.cc/paper/2018/hash/294a8ed24b1ad22ec2e7efea049b8737-Abstract.html"),
    ("6", "Achanta, R., Shaji, A., Smith, K., Lucchi, A., Fua, P., & Süsstrunk, S.", "2012", "SLIC Superpixels Compared to State-of-the-Art Superpixel Methods", "IEEE Transactions on Pattern Analysis and Machine Intelligence (IEEE TPAMI)", "34(11):2274-2282", "https://doi.org/10.1109/TPAMI.2012.120"),
    ("7", "Loshchilov, I., & Hutter, F.", "2019", "Decoupled Weight Decay Regularization", "International Conference on Learning Representations (ICLR 2019)", "OpenReview.net", "https://openreview.net/forum?id=Bkg6RiCqY7"),
    ("8", "Kingma, D. P., & Ba, J.", "2015", "Adam: A Method for Stochastic Optimization", "International Conference on Learning Representations (ICLR 2015)", "Computational and Language (cs.LG)", "https://arxiv.org/abs/1412.6980"),
    ("9", "WHO Classification of Tumours Editorial Board", "2020", "Soft Tissue and Bone Tumours (WHO Classification of Tumours, 5th Edition, Volume 3)", "International Agency for Research on Cancer (IARC), Lyon, France", "ISBN 978-92-832-4502-5", "https://publications.iarc.fr/588"),
    ("10", "van Griethuysen, J. J. M., Fedorov, A., Parmar, C., Hosny, A., Aucoin, N., Narayan, V., Beets-Tan, R. G. H., Fillion-Robin, J. C., Pieper, S., & Aerts, H. J. W. L.", "2017", "Computational Radiomics System to Decode the Radiographic Phenotype", "Cancer Research", "77(21):e104-e107", "https://doi.org/10.1158/0008-5472.CAN-17-0339"),
    ("11", "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, E.", "2011", "Scikit-learn: Machine Learning in Python", "Journal of Machine Learning Research (JMLR)", "12:2825-2830", "https://jmlr.org/papers/v12/pedregosa11a.html")
]

SECTIONS_DATA = [
    {
        "num": "1",
        "title": "Title Page & Mandatory Disclosures",
        "content": [
            "This report documents the architectural implementation, experimental evaluation, post-hoc explainability audits, and software engineering validation of the OsteoXAI research platform. All empirical findings reported herein are derived exclusively from the frozen Phase 42 evidence package and validated through the Phase 44 academic audit suite.",
            "OsteoXAI is developed and evaluated strictly under non-diagnostic investigational guidelines. Clinical deployment or patient decision-making is strictly prohibited."
        ]
    },
    {
        "num": "2",
        "title": "Abstract",
        "content": [
            "The structured research abstract is reproduced in the front matter of this document, summarizing background motivation, deep ensembling methodology, quantitative classification results, explainability stability findings, and clinical non-diagnostic limitations."
        ]
    },
    {
        "num": "3",
        "title": "Introduction",
        "content": [
            "Primary bone neoplasms represent a complex, heterogeneous spectrum of musculoskeletal diseases ranging from common, indolent benign lesions to highly aggressive, life-threatening sarcomas. Across clinical settings, plain transmission radiography (X-ray) remains the universal first-line diagnostic modality due to its immediate accessibility, low cost, and unique ability to display gross bone mineralization, cortical integrity, and periosteal dynamics.",
            "However, the radiographic interpretation of bone tumors is notoriously challenging. Many benign and malignant lesions display overlapping radiographic signs—such as geographic bone destruction, permeative osteolysis, endosteal scalloping, and lamellated periosteal reactions. Non-subspecialist radiologists and general practitioners frequently face diagnostic uncertainty, leading to delayed specialist referral or inappropriate biopsies.",
            "While computer vision using deep convolutional neural networks (CNNs) has demonstrated strong pattern recognition capabilities in medical imaging, standard deep architectures operate as uninterpretable 'black boxes'. In oncology, black-box predictions cannot be verified against clinical principles. To address these challenges, the OsteoXAI project investigates both multi-class deep convolutional ensembling and post-hoc visual attribution within an integrated research environment."
        ]
    },
    {
        "num": "4",
        "title": "Problem Statement",
        "content": [
            "Automated bone tumor classification on plain radiographs faces four critical scientific barriers:",
            "1. Biological and Radiographic Subtype Heterogeneity: Prior computer-assisted systems predominantly collapsed bone lesions into a binary or 3-class schema (NORMAL, BENIGN, MALIGNANT). This oversimplification obscures critical biological differences between osteosarcoma, Ewing sarcoma, and chondrosarcoma.",
            "2. Extreme Class Imbalance: Primary malignant sarcomas are rare diseases. Collecting representative cohorts of rare pediatric and adult subtypes without data leakage is exceptionally difficult.",
            "3. Multi-View Patient Contamination: Patients routinely undergo multiple radiographic projections. Allowing images from the same patient to span training and validation partitions leads to severe data leakage and artificially inflated accuracy.",
            "4. Flawed Explanatory Heuristics: Standard visual attribution tools frequently suffer from implementation flaws—such as gradient pre-truncation, artificial smoothing, and tabular-to-image mismatch—yielding unfaithful visualizations."
        ]
    },
    {
        "num": "5",
        "title": "Motivation",
        "content": [
            "Developing an open, rigorously audited research framework that combines multi-class deep learning with multiple post-hoc attribution paradigms provides valuable insights into how neural networks represent musculoskeletal pathology. Demonstrating this capability within a DICOM-like Picture Archiving and Communication System (PACS) interface bridges the gap between machine learning engineering and medical research visualization."
        ]
    },
    {
        "num": "6",
        "title": "Objectives",
        "content": [
            "The OsteoXAI project was structured around seven specific technical objectives:",
            "1. Formulate and implement a 5-class bone tumor taxonomy separating primary sarcomas into osteosarcoma, Ewing sarcoma, and chondrosarcoma.",
            "2. Build an EfficientNet-B0 transfer learning pipeline optimized for plain transmission radiographs.",
            "3. Construct a 25-checkpoint soft-voting ensemble across multiple random seeds and patient folds to reduce predictive variance.",
            "4. Enforce strict patient-level separation using StratifiedGroupKFold over 3,408 patient groups.",
            "5. Implement, audit, and compare three distinct post-hoc XAI paradigms: Standard Grad-CAM, Image LIME, and Sampled KernelSHAP.",
            "6. Integrate the predictive engine and explainers into a responsive, zero-persistence PACS-style research interface.",
            "7. Conduct end-to-end software, numerical parity, and cryptographic firewall audits across all system layers."
        ]
    },
    {
        "num": "7",
        "title": "Contributions",
        "content": [
            "The primary research and engineering contributions of the OsteoXAI project include:",
            "• Standardized 5-Class Dataset Infrastructure: Curated 3,423 development radiographs across 3,408 unique patient groups with zero patient leakage.",
            "• Audited 25-Checkpoint Soft-Voting Ensemble: Achieved 75.75% accuracy, 72.15% balanced accuracy, and 90.21% secondary malignant sensitivity on pooled out-of-fold evaluations.",
            "• Forensic Correction of Grad-CAM: Audited and corrected legacy Grad-CAM++ deficiencies, restoring full negative-gradient dynamics and removing artificial smoothing.",
            "• Authentic Image LIME & Sampled KernelSHAP Implementation: Implemented SLIC superpixel surrogates (R^2 = 0.3137) and coalition-weighted regression with post-hoc efficiency enforcement (< 10^-16).",
            "• Web-Based PACS Workstation: Delivered a 4-quadrant interactive research UI supporting window/leveling, counterfactual target class switching, and synchronized 3-panel XAI comparisons.",
            "• Authoritative Validation Matrix: Passed 67 out of 67 cumulative automated research validation checks."
        ]
    },
    {
        "num": "8",
        "title": "Related & Existing Approaches",
        "content": [
            "Early approaches to bone tumor analysis relied on manual feature engineering, extracting morphological contours, fractal dimensions, and Gray-Level Co-occurrence Matrix (GLCM) texture metrics (e.g., PyRadiomics by van Griethuysen et al. [10]) fed into support vector machines or random forests (Pedregosa et al. [11]). While interpretable, handcrafted features fail to capture complex, multi-scale bone matrix mineralization and periosteal patterns.",
            "Recent deep learning studies have utilized transfer learning with architectures like ResNet-50, VGG-16, and DenseNet-121. However, most published studies exhibit major methodological limitations:",
            "• Binary/Ternary Grouping: Classifying lesions merely as benign vs. malignant, failing to distinguish sarcoma subtypes.",
            "• Split Contamination: Failing to group multi-view images by patient identifier, causing severe data leakage.",
            "• Superficial Saliency: Relying on unvalidated Grad-CAM implementations [2] without assessing parameter randomization sanity benchmarks (Adebayo et al. [5]) or comparing against alternative paradigms like LIME (Ribeiro et al. [3]) and KernelSHAP (Lundberg & Lee [4]).",
            "OsteoXAI addresses these deficiencies through patient-level grouping, five-class subtyping, multi-seed ensembling, and multi-method XAI evaluation."
        ]
    },
    {
        "num": "9",
        "title": "Proposed OsteoXAI System Architecture",
        "content": [
            "The OsteoXAI architecture decouples forward inference from post-hoc visual attribution. Input radiographs undergo isotropic aspect-ratio padding to 224x224 pixels and ImageNet normalization. The image is passed simultaneously to the 25-checkpoint EfficientNet-B0 ensemble (5 seeds x 5 folds) to produce five-class probabilities.",
            "Simultaneously, the secondary research risk aggregator computes the combined malignant risk sum P(Osteo) + P(Ewing) + P(Chondro). For visual explanation, the canonical Seed 42 Fold 0 checkpoint generates Standard Grad-CAM, Image LIME, and Sampled KernelSHAP maps on demand for the predicted class or an arbitrary user-selected counterfactual target class."
        ]
    },
    {
        "num": "10",
        "title": "Dataset & Cohort Characterization",
        "content": [
            "The research dataset comprises N = 3,423 plain digital radiographs across 3,408 unique patient groups conforming to the WHO Classification of Tumours [9].",
            "Class counts are: Normal: 1,684 (49.20%), Benign: 1,361 (39.76%), Osteosarcoma: 267 (7.80%), Ewing Sarcoma: 54 (1.58%), and Chondrosarcoma: 57 (1.66%).",
            "An independent sealed split of 390 radiographs (test_split_LOCKED.csv) was strictly firewalled throughout development to preserve evaluation integrity."
        ]
    },
    {
        "num": "11",
        "title": "Data Preparation & Augmentation",
        "content": [
            "Input radiographs are preprocessed via isotropic aspect-ratio padding to 224x224 pixels, 3-channel grayscale expansion, and ImageNet standardization (mu = [0.485, 0.456, 0.406], sigma = [0.229, 0.224, 0.225]).",
            "Data augmentation includes random horizontal flipping, mild rotations (+/- 10 deg), and photometric contrast adjustments (+/- 15%). Ewing and Chondrosarcoma samples were strictly excluded from MixUp/CutMix convex blending to prevent pathological pattern distortion."
        ]
    },
    {
        "num": "12",
        "title": "Patient-Level Splitting & Leakage Prevention",
        "content": [
            "Partitioning was performed via StratifiedGroupKFold from Scikit-Learn (Pedregosa et al. [11]) (K = 5, seed = 42). All radiographs associated with a given patient cohort were allocated exclusively to a single cross-validation fold.",
            "Patient overlap across folds was verified to be exactly zero (Leakage = 0), preventing cross-fold multi-view memorization."
        ]
    },
    {
        "num": "13",
        "title": "Five-Class Taxonomy Formulation",
        "content": [
            "OsteoXAI standardizes classification on an invariant five-class index: 0: NORMAL, 1: BENIGN, 2: OSTEOSARCOMA, 3: EWING, 4: CHONDROSARCOMA.",
            "The legacy 3-class production classifier (backend/server.py) remains completely isolated on port 8000 behind cryptographic firewalls."
        ]
    },
    {
        "num": "14",
        "title": "EfficientNet-B0 Architecture",
        "content": [
            "The backbone is BoneTumorEfficientNetB0 (5.3M parameters) based on compound-scaled EfficientNet by Tan & Le [1].",
            "The final convolutional feature extractor (model.features[8]) yields a 7x7x1280 activation volume. Spatial pooling reduces this representation to a 1,280-dimensional embedding, followed by BoneTumorHead5Class with dropout (p=0.25) and linear projection to 5 class logits."
        ]
    },
    {
        "num": "15",
        "title": "The 25-Checkpoint Soft-Voting Ensemble",
        "content": [
            "The predictive engine pools outputs across 25 frozen checkpoints (5 training seeds: 42, 1337, 2026, 2027, 2028 across 5 cross-validation folds).",
            "Uniform soft voting averages softmax probabilities: P_ensemble(c) = (1/25) * sum_{m=1}^{25} p_m(c). Ensembling substantially suppresses predictive variance on rare classes."
        ]
    },
    {
        "num": "16",
        "title": "Training & Evaluation Methodology",
        "content": [
            "Models were trained using AdamW with decoupled weight decay (Loshchilov & Hutter [7]), extending stochastic Adam optimization (Kingma & Ba [8]), with lambda = 5e-4, CosineAnnealingWarmRestarts, and SubtypeWeightedCrossEntropy with inverse class weighting and label smoothing (0.05).",
            "Evaluation was performed strictly out-of-fold across all 3,423 development radiographs."
        ]
    },
    {
        "num": "17",
        "title": "Classification Results",
        "content": [
            "Pooled out-of-fold ensemble performance demonstrated robust generalization across common classes and elevated sensitivity for osteosarcoma:",
            "• Overall Accuracy: 75.75% (2,593 / 3,423)",
            "• Balanced Accuracy: 72.15%",
            "• Macro-Averaged F1-Score: 0.6332 | Weighted-Averaged F1-Score: 0.7610",
            "• Secondary Research Malignant Sensitivity: 90.21% (341 / 378 detected)",
            "• Individual Class Recalls: Normal: 81.06% (1365/1684), Benign: 67.52% (919/1361), Osteosarcoma: 90.26% (241/267), Ewing Sarcoma: 50.00% (27/54), Chondrosarcoma: 71.93% (41/57)."
        ]
    },
    {
        "num": "18",
        "title": "Confusion Matrix Analysis",
        "content": [
            "The pooled out-of-fold 5-class confusion matrix demonstrates that osteosarcoma achieved high discrimination (90.26% recall, 69.25% precision). Normal radiographs achieved 81.06% recall and 82.43% precision.",
            "The primary classification confusion occurred between Benign and Normal categories (287 Normal misclassified as Benign; 261 Benign misclassified as Normal). Ewing sarcoma suffered from confusion with Chondrosarcoma (14 cases) and Benign lesions (8 cases), reflecting overlapping small round blue cell and lytic bone patterns in pediatric cohorts."
        ]
    },
    {
        "num": "19",
        "title": "Explainable AI Architecture & Scope Separation",
        "content": [
            "OsteoXAI maintains strict separation between prediction scope (25-checkpoint ensemble) and explanation scope (Seed 42 Fold 0 canonical single checkpoint).",
            "Perturbation and gradient methods require concrete neural computational graphs; evaluating 120 perturbations across 25 checkpoints would require 3,000 forward passes per query, diluting local surrogate interpretability without improving attribution fidelity."
        ]
    },
    {
        "num": "20",
        "title": "Corrected Standard Grad-CAM",
        "content": [
            "Standard Grad-CAM (Selvaraju et al. [2]) operates at model.features[8]. Negative gradients are preserved during global average pooling to maintain inhibitory evidence channels. Saliency maps are rectified with ReLU and projected via pure bilinear interpolation.",
            "Empirical validation (N = 300) established an inter-seed agreement of r = 0.7772 (median r = 0.7906) and top-20% overlap (IoU) of 0.5620, demonstrating consistent localization of model-associated image regions."
        ]
    },
    {
        "num": "21",
        "title": "Image LIME",
        "content": [
            "Image LIME (Ribeiro et al. [3]) segments radiographs into K ~ 32 superpixels via SLIC (Achanta et al. [6]) and evaluates N = 120 perturbations against a Gaussian blurred baseline (sigma = 8.0).",
            "A weighted Ridge regression surrogate (alpha = 1.0) achieved a mean surrogate fidelity of R^2 = 0.3137 >= 0.10. Inter-seed stochastic sensitivity is r = 0.3194, indicating local image attribution varies with perturbation sampling."
        ]
    },
    {
        "num": "22",
        "title": "Sampled KernelSHAP-Style Attribution",
        "content": [
            "Sampled KernelSHAP frames attribution over M ~ 30-36 superpixels (Achanta et al. [6]), evaluating N = 120 coalitions with deterministic boundary sampling based on Shapley regression (Lundberg & Lee [4]).",
            "Exact Shapley kernel weights are solved via weighted Ridge regression, and efficiency (< 10^-16) is enforced via post-hoc residual redistribution. Coalition convergence was verified across N=60 to 480 (r = 1.0000), and parameter randomization passed 10/10 cases (Adebayo et al. [5], r = 0.0163)."
        ]
    },
    {
        "num": "23",
        "title": "Standardized Multi-XAI Comparison",
        "content": [
            "Evaluated on 10 audit cases under a standardized occlusion protocol (blur baseline sigma=6.0, 0–50% area occlusion):",
            "• Standard Grad-CAM: Deletion AUC = 0.2852, Insertion AUC = 0.3410",
            "• Image LIME: Deletion AUC = 0.3027, Insertion AUC = 0.3551",
            "• Sampled KernelSHAP: Deletion AUC = 0.2757, Insertion AUC = 0.3764",
            "(Descriptive benchmark; no method ranking is asserted)."
        ]
    },
    {
        "num": "24",
        "title": "PACS-Style Web Research Interface",
        "content": [
            "Delivered as an interactive 4-quadrant web interface: Case Manifest (top-left), Primary Viewer (top-right), XAI Overlay with synchronized crosshairs (bottom-left), and Probabilities with Secondary Risk Gauge (bottom-right).",
            "Includes client-side window/leveling, counterfactual target switching, and a 3-panel multi-XAI comparison modal displaying synchronized Grad-CAM, LIME, and KernelSHAP attributions."
        ]
    },
    {
        "num": "25",
        "title": "System & API Architecture",
        "content": [
            "The FastAPI investigational service (port 8001) exposes 5 core endpoints: GET /investigational/5class/status, GET /investigational/5class/preset_cases, POST /investigational/5class/predict, POST /investigational/5class/explain, and POST /investigational/5class/compare_xai.",
            "All image processing is strictly ephemeral in RAM via io.BytesIO. Zero customer images or patient metadata are stored on local persistent storage."
        ]
    },
    {
        "num": "26",
        "title": "Engineering & Software Validation",
        "content": [
            "The OsteoXAI system passed 67 out of 67 cumulative automated tests across five independent test suites:",
            "• Phase 41 End-to-End Audit: 16/16 Passed",
            "• Phase 40 Playwright Browser QA: 21/21 Passed",
            "• Phase 39 LIME/SHAP Algorithmic Suite: 15/15 Passed",
            "• Phase 37 PACS Frontend Suite: 10/10 Passed",
            "• Phase 31 Protected Integrity Audit: 5/5 Passed"
        ]
    },
    {
        "num": "27",
        "title": "Privacy, Zero-Persistence & Data Protection",
        "content": [
            "Uploaded radiographs are processed entirely in volatile RAM. No image files are persisted to disk.",
            "Client script sweeps confirmed zero external tracking pixels, third-party analytics scripts, or telemetry domains."
        ]
    },
    {
        "num": "28",
        "title": "Comprehensive Project Limitations",
        "content": [
            "1. Investigational research prototype only; no FDA or CE regulatory approval.",
            "2. Zero prospective clinical trials or paired reader studies.",
            "3. Retrospective dataset selection bias.",
            "4. Extreme rarity of Ewing (N=54) and Chondrosarcoma (N=57).",
            "5. Ewing sensitivity (50.00%) remains substantially lower than common classes.",
            "6. XAI heatmaps do not delineate anatomical tumor margins or viable tumor tissue.",
            "7. Absence of radiologist-drawn lesion ground truth for pointing-game validation.",
            "8. LIME stochastic sensitivity across random seeds (r ~ 0.32).",
            "9. Sampled KernelSHAP evaluates N=120 coalitions (< 10^-7% of space); it is an approximation, not exact Shapley enumeration.",
            "10. Saliency boundaries shift with SLIC superpixel granularity (r = 0.5372).",
            "11. Saliency distributions depend on baseline reference selection (r = 0.2969).",
            "12. Model scope asymmetry: single checkpoint explained vs. 25 checkpoints predicting.",
            "13. Secondary malignant risk sum is an uncalibrated research aggregation.",
            "14. Lack of multi-center external validation."
        ]
    },
    {
        "num": "29",
        "title": "Future Work",
        "content": [
            "Prospective research priorities include international multi-center data collection, targeted rare sarcoma cohort expansion, radiologist-annotated lesion ground truth for pointing-game studies, dedicated semantic segmentation architectures (nnU-Net), multimodal histopathology fusion, and formal conformal prediction frameworks to bound predictive error."
        ]
    },
    {
        "num": "30",
        "title": "Conclusion",
        "content": [
            "OsteoXAI demonstrates the technical feasibility of integrating an audited 25-checkpoint EfficientNet-B0 ensemble with a multi-paradigm post-hoc XAI suite and a PACS-style web research workstation.",
            "The system establishes reproducible, transparent engineering benchmarks but does NOT establish clinical diagnostic validity."
        ]
    },
    {
        "num": "31",
        "title": "References",
        "content": [
            "The complete verified bibliography is detailed in the references section below, containing 11 genuine peer-reviewed publications and clinical classification guidelines."
        ]
    }
]
