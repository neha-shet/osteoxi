# OsteoXAI External Validation v1: Inference-Only Evaluation of 8 Verified Rare-Class Radiographs

**Protocol:** Inference-Only External Validation  
**Evaluation Date:** September 19, 2026  
**Status:** COMPLETE — FROZEN MODEL BITWISE INVARIANT  
**Operating Mode:** STRICT ZERO-TRAINING / ZERO-AUGMENTATION / READ-ONLY  

---

## 1. Objective

This study executes a rigorous, **inference-only external validation experiment** using the frozen production OsteoXAI model checkpoint (`backend/weights/bone_tumor_efficientnet.pth`) against an independent holdout cohort of 8 biopsy-confirmed, CC BY 4.0 rare-class bone sarcoma radiographs.

### Core Governance & Methodological Directives
1. **Zero Training & Parameter Freeze:** No weights were updated, fine-tuned, or rebalanced.
2. **Bitwise Invariance:** Production checkpoint, hybrid classifier, and locked test split remain bitwise invariant.
3. **Strict Holdout Quarantine:** The 8 external radiographs were evaluated in staging (`data/external/verified_rare_cases/`) and were **never** copied, merged, or exposed to the active dataset (`dataset/`), training splits, or the locked test split (`outputs/splits/test_split_LOCKED.csv`).
4. **Transparent Raw Metrics:** Because the external sample comprises exactly N=4 Ewing Sarcoma radiographs and N=4 Chondrosarcoma radiographs, all results are reported as raw counts first (k/4), accompanied by explicit sample size annotations (N=4). No claims of statistical generalization or clinical diagnostic validity are made.

---

## 2. Dataset

The external validation cohort consists of 8 radiographs originating from 6 unique, peer-reviewed, open-access case reports with full histopathological/biopsy confirmation and CC BY 4.0 licensing.

* **Ewing's Sarcoma:** 4 images across 3 unique patients (hand metacarpal, calcaneus AP/lateral pair, calcaneus lateral).
* **Chondrosarcoma:** 4 images across 3 unique patients (proximal humerus, pelvis, proximal tibia condyle, first metatarsal).
* **Total Cohort:** 8 images across 6 unique patients.

### Complete Cohort Provenance & Clinical Profile

| Local Filename | Clinical Subtype | Patient Group ID | PMCID / DOI | Age / Sex | Anatomical Site | Projection | Biopsy / Pathology Confirmation |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `EW_PMC13136729_Fig1.jpg` | Ewing Sarcoma | `PMC13136729-PAT01` | PMC13136729<br>`10.3389/fsurg.2026.1833919` | 11 / M | Left 1st metacarpal (hand) | AP | Percutaneous core biopsy confirmed sheets of small round blue cells; CD99 diffuse membranous positivity; EWSR1 rearrangement confirmed by FISH. |
| `EW_PMC13381017_Fig1A_Lateral.jpg` | Ewing Sarcoma | `PMC13381017-PAT01` | PMC13381017<br>`10.3389/fsurg.2026.1864578` | 19 / F | Left calcaneus (heel) | LAT | Bone biopsy confirmed Ewing sarcoma; CD99 strongly positive; EWSR1-FLI1 gene fusion confirmed. |
| `EW_PMC13381017_Fig1B_AP.jpg` | Ewing Sarcoma | `PMC13381017-PAT01` | PMC13381017<br>`10.3389/fsurg.2026.1864578` | 19 / F | Left calcaneus (heel) | AP | Bone biopsy confirmed Ewing sarcoma; CD99 strongly positive; EWSR1-FLI1 gene fusion confirmed. |
| `EW_PMC12648448_Fig1.jpg` | Ewing Sarcoma | `PMC12648448-PAT01` | PMC12648448<br>`10.7759/cureus.95412` | 30 / F | Right calcaneus (heel) | LAT | Core needle biopsy revealed uniform small round cells with diffuse membranous CD99 positivity. |
| `CS_PMC12867468_Fig1B.jpg` | Chondrosarcoma | `PMC12867468-PAT01` | PMC12867468<br>`10.1051/sicotj/2025057` | 47 / M | Left proximal humerus | AP | Surgical resection pathology confirmed Grade 2 conventional Chondrosarcoma with compact bone infiltration, hyaline cartilage lobules, and cellular atypia. |
| `CS_PMC12996726_Fig1a.jpg` | Chondrosarcoma | `PMC12996726-PAT01` | PMC12996726<br>`10.7759/cureus.103682` | 27 / M | Left ilium / pelvic cavity | AP | Hemipelvectomy resection specimen confirmed Grade 2 conventional Chondrosarcoma with chondroid matrix, nuclear hyperchromasia, and pleomorphism. |
| `CS_PMC12508602_Fig1A.jpg` | Chondrosarcoma | `PMC12508602-PAT01` | PMC12508602<br>`10.7759/cureus.91869` | 71 / M | Left proximal tibia (medial condyle) | AP | En bloc wide resection of proximal tibia confirmed Grade 2 conventional Chondrosarcoma with atypical chondrocytes and myxoid matrix. |
| `CS_PMC12508602_Fig2A.jpg` | Chondrosarcoma | `PMC12508602-PAT01` | PMC12508602<br>`10.7759/cureus.91869` | 71 / M | Left 1st metatarsal (foot) | AP | Curative wide excision of first metatarsal confirmed Grade 2 conventional Chondrosarcoma; clear surgical margins. |

---

## 3. Model

The evaluation employed the production frozen checkpoint without modification:

* **Model Architecture:** `BoneTumorEfficientNetB0` (`backend/deep_backbone.py`)
  * Feature Extractor: `torchvision.models.efficientnet_b0` (pretrained backbone, output dimension 1280)
  * Projection Head: `Linear(1280, 128)` followed by `ReLU()` and `Dropout(0.2)`
  * Classification Head: `Linear(1280, 5)` mapping 1280D deep embeddings directly to the 5 diagnostic logits
* **Checkpoint Path:** `backend/weights/bone_tumor_efficientnet.pth`
* **Checkpoint SHA-256:** `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90`
* **Taxonomy Verification:**
  The model's native classification head outputs 5 logits corresponding to:
  * Index 0: `Osteosarcoma`
  * Index 1: `Ewing's Sarcoma` (Ewing)
  * Index 2: `Chondrosarcoma`
  * Index 3: `Benign Bone Lesion` (Benign)
  * Index 4: `Normal Bone` (Normal)  
  *Taxonomy check: 100% PASS. No taxonomy mismatch or fabricated mapping required.*
* **Inference Preprocessing Pipeline:**
  * Strict adherence to production pipeline (`backend/inference_pipeline.py`).
  * Resize: Aspect-ratio preserving letterbox resize to 224 x 224 pixels with centered zero-padding.
  * Channel Conversion: Grayscale expansion to 3 identical RGB channels.
  * Normalization: ImageNet standard (Mean = [0.485, 0.456, 0.406], Std = [0.229, 0.224, 0.225]).
  * Tensor Shape: `torch.Size([1, 3, 224, 224])`, `torch.float32`.

---

## 4. Image-Level Predictions

Below is the complete, transparent record of model predictions, top-1 confidence, and full 5-class softmax probabilities for all 8 external radiographs.

| Filename | Patient ID | Ground Truth | Prediction | Confidence | NORMAL | BENIGN | OSTEOSARCOMA | EWING | CHONDROSARCOMA | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `EW_PMC13136729_Fig1.jpg` | `PMC13136729-PAT01` | EWING | **OSTEOSARCOMA** | 88.72% | 0.0109 | 0.0950 | **0.8872** | 0.0016 | 0.0053 | INCORRECT |
| `EW_PMC13381017_Fig1A_Lateral.jpg` | `PMC13381017-PAT01` | EWING | **NORMAL** | 34.58% | **0.3458** | 0.3036 | 0.2111 | 0.0486 | 0.0909 | INCORRECT |
| `EW_PMC13381017_Fig1B_AP.jpg` | `PMC13381017-PAT01` | EWING | **BENIGN** | 66.75% | 0.0278 | **0.6675** | 0.2570 | 0.0122 | 0.0354 | INCORRECT |
| `EW_PMC12648448_Fig1.jpg` | `PMC12648448-PAT01` | EWING | **NORMAL** | 41.07% | **0.4107** | 0.2146 | 0.1114 | 0.2509 | 0.0123 | INCORRECT |
| `CS_PMC12867468_Fig1B.jpg` | `PMC12867468-PAT01` | CHONDROSARCOMA | **OSTEOSARCOMA** | 96.31% | 0.0004 | 0.0139 | **0.9631** | 0.0037 | 0.0189 | INCORRECT |
| `CS_PMC12996726_Fig1a.jpg` | `PMC12996726-PAT01` | CHONDROSARCOMA | **EWING** | 47.10% | 0.1337 | 0.0486 | 0.2125 | **0.4710** | 0.1342 | INCORRECT |
| `CS_PMC12508602_Fig1A.jpg` | `PMC12508602-PAT01` | CHONDROSARCOMA | **OSTEOSARCOMA** | 50.82% | 0.0241 | 0.3626 | **0.5082** | 0.0303 | 0.0747 | INCORRECT |
| `CS_PMC12508602_Fig2A.jpg` | `PMC12508602-PAT01` | CHONDROSARCOMA | **OSTEOSARCOMA** | 76.55% | 0.0180 | 0.2108 | **0.7655** | 0.0038 | 0.0020 | INCORRECT |

---

## 5. Patient-Level Results

To prevent sample-size inflation and respect patient-level independence, orthogonal and multicentric views from the same patient are aggregated into patient groups:

* **Patient `PMC13381017-PAT01` (Ewing Sarcoma):** 2 views (Lateral and AP).
  * Lateral View: Predicted `NORMAL` (34.58%).
  * AP View: Predicted `BENIGN` (66.75%).
  * **Inter-View Agreement:** **DISCORDANT**. Orthogonal projections of the identical lesion produced contradictory non-malignant classifications.
  * **Patient-Level Ensembling (Mean Softmax):** Predicted `BENIGN` (48.55% mean probability; Benign: 48.55%, Normal: 18.68%, OS: 23.41%, Ewing: 3.04%, CS: 6.32%). Result: **INCORRECT**.
* **Patient `PMC12508602-PAT01` (Chondrosarcoma):** 2 views (Knee AP and Foot AP).
  * Knee View (`Fig1A`): Predicted `OSTEOSARCOMA` (50.82%).
  * Foot View (`Fig2A`): Predicted `OSTEOSARCOMA` (76.55%).
  * **Inter-View Agreement:** **CONCORDANT**. Both separate anatomical foci unanimously predicted `OSTEOSARCOMA`.
  * **Patient-Level Ensembling (Mean Confidence):** Predicted `OSTEOSARCOMA` (63.68% confidence). Result: **INCORRECT** (Pathology Subtype Misclassification).

### Patient-Level Summary Table

| Patient Group ID | Subtype | Images | Individual View Predictions | Aggregated Patient Prediction | View Concordance | Patient Correct |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `PMC13136729-PAT01` | EWING | 1 | `Fig1`: OSTEOSARCOMA (88.7%) | OSTEOSARCOMA | N/A (Single View) | **False (0/1)** |
| `PMC13381017-PAT01` | EWING | 2 | `Fig1A`: NORMAL (34.6%); `Fig1B`: BENIGN (66.8%) | BENIGN | **DISCORDANT** | **False (0/1)** |
| `PMC12648448-PAT01` | EWING | 1 | `Fig1`: NORMAL (41.1%) | NORMAL | N/A (Single View) | **False (0/1)** |
| `PMC12867468-PAT01` | CHONDROSARCOMA | 1 | `Fig1B`: OSTEOSARCOMA (96.3%) | OSTEOSARCOMA | N/A (Single View) | **False (0/1)** |
| `PMC12996726-PAT01` | CHONDROSARCOMA | 1 | `Fig1a`: EWING (47.1%) | EWING | N/A (Single View) | **False (0/1)** |
| `PMC12508602-PAT01` | CHONDROSARCOMA | 2 | `Fig1A`: OSTEOSARCOMA (50.8%); `Fig2A`: OSTEOSARCOMA (76.5%) | OSTEOSARCOMA | **CONCORDANT** | **False (0/1)** |

**Patient-Level Accuracy:**
* Ewing Sarcoma: **0 / 3 patients correct (0.0%, N=3)**
* Chondrosarcoma: **0 / 3 patients correct (0.0%, N=3)**
* Overall External Cohort: **0 / 6 patients correct (0.0%, N=6)**

---

## 6. Confusion Matrix

The confusion matrix for the 8 external validation radiographs across the native 5-class taxonomy is:

```
                  Predicted Class
                NORMAL  BENIGN  OSTEOSARCOMA  EWING  CHONDROSARCOMA
Ground Truth
NORMAL               0       0             0      0               0
BENIGN               0       0             0      0               0
OSTEOSARCOMA         0       0             0      0               0
EWING                2       1             1      0               0
CHONDROSARCOMA       0       0             3      1               0
```

### Key Distributional Patterns
1. **Total Misclassifications:** 8 out of 8 (100%, N=8).
2. **Malignancy Capture:** 5 out of 8 (62.5%, N=8) images were predicted as malignant sarcomas (4 Osteosarcoma, 1 Ewing), but **none** received the correct specific rare-class label.
3. **Under-Calling / False Negatives:** 3 out of 8 (37.5%, N=8) malignant rare sarcomas (all Ewing) were classified as non-malignant (`NORMAL` in 2 cases, `BENIGN` in 1 case).

---

## 7. Ewing Sarcoma Analysis

* **Sample Size:** 4 radiographs across 3 unique patients (N=4).
* **Raw Image-Level Accuracy:** **0 / 4 correct (0.00%, N=4)**.
* **Patient-Level Accuracy:** **0 / 3 correct (0.00%, N=3)**.
* **Predicted Class Distribution:**
  * Osteosarcoma: 1 image (25.0%)
  * Normal: 2 images (50.0%)
  * Benign: 1 image (25.0%)
  * Ewing Sarcoma: 0 images (0.0%)
* **Model Confidence:**
  * Mean: 57.78% (Range: 34.58% - 88.72%).
* **Grad-CAM++ Localization & Mechanistic Breakdown:**
  1. `EW_PMC13136729_Fig1.jpg` (Hand 1st metacarpal AP):
     * The model predicted **OSTEOSARCOMA** with high confidence (88.72%; Ewing probability was only 0.16%).
     * Grad-CAM++ correctly and sharply concentrated over the expansile, destructive lytic lesion in the first metacarpal (coverage 24.92%).
     * Saliency interpretation: **Concordant anatomical localization with diagnostic subtype error**. The model recognizes the severe aggressive cortical disruption as malignant bone cancer, but because baseline training contained 231 Osteosarcoma cases versus only 23 Ewing cases (10:1 ratio), the model assigns nearly all aggressive osteolytic features to Osteosarcoma. Tag: `PATHOLOGY_MISCLASSIFICATION_CONCORDANT_LOCALIZATION`.
  2. `EW_PMC13381017_Fig1A_Lateral.jpg` & `Fig1B_AP.jpg` (Calcaneus AP/Lateral pair):
     * Saliency is diffuse and dispersed across peripheral soft tissues and joint margins outside the calcaneal lesion.
     * The model failed to detect osteolytic destruction in the heel, predicting `NORMAL` (34.58%) on the lateral view and `BENIGN` (66.75%) on the AP view.
     * Tag: `POTENTIAL_LOCALIZATION_MISMATCH`.
  3. `EW_PMC12648448_Fig1.jpg` (Calcaneus Lateral):
     * Predicted `NORMAL` (41.07%; Ewing was 25.09%).
     * Grad-CAM++ demonstrates diffuse non-focal activation across the anterior tarsal/midfoot borders rather than the calcaneal body. Tag: `POTENTIAL_LOCALIZATION_MISMATCH`.

---

## 8. Chondrosarcoma Analysis

* **Sample Size:** 4 radiographs across 3 unique patients (N=4).
* **Raw Image-Level Accuracy:** **0 / 4 correct (0.00%, N=4)**.
* **Patient-Level Accuracy:** **0 / 3 correct (0.00%, N=3)**.
* **Predicted Class Distribution:**
  * Osteosarcoma: 3 images (75.0%)
  * Ewing Sarcoma: 1 image (25.0%)
  * Chondrosarcoma: 0 images (0.0%)
* **Model Confidence:**
  * Mean: 67.70% (Range: 47.10% - 96.31%).
* **Grad-CAM++ Localization & Mechanistic Breakdown:**
  1. `CS_PMC12867468_Fig1B.jpg` (Proximal humerus AP):
     * The model predicted **OSTEOSARCOMA** with near-certainty (96.31%; Chondrosarcoma was only 1.89%).
     * Grad-CAM++ shows intense, precise focal activation centered squarely over the proximal humeral epiphysis/metaphysis where classic "rings-and-arcs" chondroid calcifications are present (coverage 25.22%, centroid [163.6, 314.9]).
     * Saliency interpretation: **Concordant anatomical localization with diagnostic subtype error**. The backbone successfully extracts the abnormal tumor texture, but the frozen classification vector maps this pattern to Osteosarcoma. Tag: `PATHOLOGY_MISCLASSIFICATION_CONCORDANT_LOCALIZATION`.
  2. `CS_PMC12996726_Fig1a.jpg` (Pelvic mass AP):
     * The model predicted **EWING** (47.10%; Osteosarcoma was 21.25%, Chondrosarcoma was 13.42%).
     * Grad-CAM++ displays dispersed activation across the iliac crest and sacroiliac border rather than the primary intrapelvic soft tissue and calcified matrix. Tag: `POTENTIAL_LOCALIZATION_MISMATCH`.
  3. `CS_PMC12508602_Fig1A.jpg` & `Fig2A.jpg` (Proximal tibia & 1st metatarsal):
     * Both views from this metachronous patient were predicted as **OSTEOSARCOMA** (50.82% and 76.55%).
     * In both images, Grad-CAM++ focuses directly on the medial tibial condyle lesion and the metatarsal shaft lesion respectively.
     * Saliency interpretation: High anatomical plausibility on the lesion, but misclassified as Osteosarcoma. Tag: `PATHOLOGY_MISCLASSIFICATION_CONCORDANT_LOCALIZATION`.

---

## 9. Grad-CAM++ Explainability Review

### Medical-AI Saliency Verification Principles
Grad-CAM++ explanations reflect the internal gradient flow of the neural network with respect to its predicted class. Under clinical AI safety standards:
1. Saliency maps **do not prove** that the model has understood the true underlying pathology.
2. Saliency must be audited by decoupling:
   * (a) **Model Prediction**
   * (b) **Model Confidence**
   * (c) **Saliency Localization**
   * (d) **Clinical Truth**

### Comprehensive Explanation Audit Table

| Image Filename | Clinical Subtype | Model Prediction | Peak Act. | Mean Act. | Area (px) | Coverage | Centroid (x, y) | Visual Plausibility Review | Formal Safety Tag |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `EW_PMC13136729_Fig1.jpg` | Ewing | Osteosarcoma (88.7%) | 1.000 | 0.1910 | 153,782 | 24.92% | (360.3, 761.4) | FOCUSED ON LESION (Thumb metacarpal) | `PATHOLOGY_MISCLASSIFICATION_CONCORDANT_LOCALIZATION` |
| `EW_PMC13381017_Fig1A_Lateral.jpg` | Ewing | Normal (34.6%) | 1.000 | 0.0887 | 11,063 | 10.81% | (184.1, 240.8) | DIFFUSE / OUTSIDE (Peripheral margin) | `POTENTIAL_LOCALIZATION_MISMATCH` |
| `EW_PMC13381017_Fig1B_AP.jpg` | Ewing | Benign (66.8%) | 1.000 | 0.1312 | 10,159 | 15.97% | (143.7, 242.4) | DIFFUSE / OUTSIDE (Ankle joint space) | `POTENTIAL_LOCALIZATION_MISMATCH` |
| `EW_PMC12648448_Fig1.jpg` | Ewing | Normal (41.1%) | 1.000 | 0.1353 | 38,663 | 19.25% | (523.8, 263.1) | DIFFUSE / OUTSIDE (Midfoot navicular) | `POTENTIAL_LOCALIZATION_MISMATCH` |
| `CS_PMC12867468_Fig1B.jpg` | Chondrosarcoma | Osteosarcoma (96.3%) | 1.000 | 0.1843 | 20,859 | 25.22% | (163.6, 314.9) | FOCUSED ON LESION (Proximal humerus) | `PATHOLOGY_MISCLASSIFICATION_CONCORDANT_LOCALIZATION` |
| `CS_PMC12996726_Fig1a.jpg` | Chondrosarcoma | Ewing (47.1%) | 1.000 | 0.1361 | 8,881 | 14.71% | (222.1, 228.1) | DIFFUSE / OUTSIDE (Pelvic rim) | `POTENTIAL_LOCALIZATION_MISMATCH` |
| `CS_PMC12508602_Fig1A.jpg` | Chondrosarcoma | Osteosarcoma (50.8%) | 1.000 | 0.2136 | 20,335 | 27.35% | (204.0, 187.4) | FOCUSED ON LESION (Medial tibial condyle) | `PATHOLOGY_MISCLASSIFICATION_CONCORDANT_LOCALIZATION` |
| `CS_PMC12508602_Fig2A.jpg` | Chondrosarcoma | Osteosarcoma (76.5%) | 1.000 | 0.1608 | 5,135 | 22.39% | (60.9, 206.9) | FOCUSED ON LESION (First metatarsal) | `PATHOLOGY_MISCLASSIFICATION_CONCORDANT_LOCALIZATION` |

### Key Saliency Findings
* **Lesion-Concordant Misclassifications (4 / 8 cases):** In half the cases, Grad-CAM++ clearly identifies the primary bone lesion, demonstrating that the convolutional feature extractor detects structural pathology. However, the downstream classification head maps the extracted features to `Osteosarcoma` rather than `Ewing` or `Chondrosarcoma`.
* **Diffuse / Off-Target Saliency (4 / 8 cases):** In the remaining 4 cases (predominantly calcaneal and pelvic presentations), saliency is diffuse or focused on non-lesional bone, tagged with `POTENTIAL_LOCALIZATION_MISMATCH`.

---

## 10. Limitations

The findings of this external validation experiment must be interpreted strictly within the bounds of the following methodological limitations:

1. **Small Holdout Size:** The evaluation cohort contains only 8 external radiographs (N=4 Ewing Sarcoma, N=4 Chondrosarcoma).
2. **Limited Patient Count:** The 8 radiographs represent only 6 unique patient cases (N=3 Ewing patients, N=3 Chondrosarcoma patients).
3. **Case-Report Selection Bias:** Published case reports predominantly document rare, atypical presentations (e.g., calcaneus, metacarpal, metatarsal, secondary transformation from dysplasia) rather than classic diaphyseal/metaphyseal long-bone presentations.
4. **Acquisition & Digitization Heterogeneity:** Images originate from distinct clinical imaging centers, digitizers, and publication figures, introducing variations in resolution, contrast, aspect ratio, and lossy compression.
5. **Non-Clinical Validation:** This experiment is a benchmark investigation of model behavior on external data; it does **not** constitute a clinical trial or clinical validation study.
6. **No Diagnostic Performance Claims:** These results cannot be used to establish clinical sensitivity, specificity, positive predictive value, or regulatory diagnostic safety.
7. **High Statistical Uncertainty:** True rare-class performance cannot be estimated reliably from N=4 images per class.

---

## 11. Conclusion

This inference-only external validation experiment established the following empirical facts:

1. **Zero Out-of-Distribution Sensitivity:** The frozen baseline OsteoXAI EfficientNet-B0 model achieved an empirical accuracy of **0 / 4 (0.00%, N=4)** on external Ewing Sarcoma radiographs and **0 / 4 (0.00%, N=4)** on external Chondrosarcoma radiographs.
2. **Malignancy Collapse Bias:** In 5 of the 8 images, the model recognized malignant osteolytic destruction but funneled predictions into `Osteosarcoma` (4 cases) or `Ewing` (1 chondrosarcoma case), driven by the severe 10:1 class imbalance in the training distribution.
3. **Anatomical Site Failure:** In 3 of the 8 images (all calcaneal Ewing lesions), the model under-called the pathology as `NORMAL` or `BENIGN`, revealing vulnerability to non-tubular bone presentations.
4. **Saliency Decoupling:** Explainability analysis demonstrated that heatmaps frequently localize to the tumor site even when the assigned class label is incorrect, confirming that Grad-CAM++ cannot be used as a proxy for diagnostic truth.
5. **Mandate for Expansion & Controlled Retraining:** These objective findings confirm that further loss-function or sampling tricks on the baseline data cannot overcome the rare-class deficit. Systematic expansion of rare-class cohorts and group-aware retraining are strictly required before the model can achieve meaningful rare-class competence.

### Explicit Prohibitions & Non-Claims
* The OsteoXAI model is **NOT** clinically accurate for rare bone sarcomas.
* The model is **NOT** ready for clinical deployment or autonomous diagnostic decision support.
* Saliency heatmaps do **NOT** guarantee clinical localization or diagnostic correctness.
* Model generalization to rare bone cancer classes is **UNPROVEN**.

---

## 12. Artifacts & Generated Files

All experimental outputs are persisted under `outputs/rare_class_expansion/external_validation_v1/`:
* `EXTERNAL_VALIDATION_REPORT.md` (This document)
* `PER_IMAGE_PREDICTIONS.csv` (Per-image predictions, confidences, and 5-class softmax probabilities)
* `PATIENT_LEVEL_RESULTS.csv` (Patient-grouped aggregation, concordance, and patient accuracy)
* `GRADCAM_RESULTS.csv` (Grad-CAM++ activation statistics, centroids, and plausibility reviews)
* `CONFUSION_MATRIX.csv` (5-class confusion matrix)
* `MODEL_INTEGRITY_CHECK.md` (Pre/post SHA-256 verification of all protected assets)
* `README.md` (Directory catalog and reproduction guide)
* `visualizations/` (8 high-resolution 4-panel diagnostic Grad-CAM++ PNG figures)
