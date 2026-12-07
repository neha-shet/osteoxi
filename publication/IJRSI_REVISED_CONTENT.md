# IJRSI Revised Content — OsteoXAI

**Paper ID:** 12IJ09SI1N32264  
**Title:** A Hybrid Explainable Machine Learning System for Automated Bone Cancer Diagnosis

This file contains repository-grounded replacement text and a verified feature inventory for incorporation into the journal manuscript. It does not replace editing the original manuscript DOCX/PDF, which is not stored in this repository.

## 1. Dataset and source description

The Phase 31 five-class report records **3,423 development-eligible plain radiographs** distributed across five classes:

| Class | Images | Percentage |
|---|---:|---:|
| Normal | 1,684 | 49.20% |
| Benign | 1,361 | 39.76% |
| Osteosarcoma | 267 | 7.80% |
| Ewing sarcoma | 54 | 1.58% |
| Chondrosarcoma | 57 | 1.67% |
| **Total** | **3,423** | **100%** |

The images were grouped into 3,408 patient groups and evaluated using stratified group five-fold cross-validation (K=5, random_state=42). Fold 0 contains 685 images; Folds 1 and 2 contain 685 each; Folds 3 and 4 contain 684 each. The eight-image external holdout is separate from the development cohort.

**Data-source statement:** Repository documentation identifies BTXRD (Figshare DOI 10.6084/m9.figshare.27865398) as a public bone-tumor radiograph source and documents additional rare-class radiographs extracted from open-access, peer-reviewed case reports with provenance recorded in data/external/verified_rare_cases/IMAGE_PROVENANCE.csv and outputs/phase31/manifests/MASTER_DATASET_MANIFEST.csv. The Munich/Freiburg hospital cohort is described as access-restricted and not publicly downloaded. Therefore, do not state that the study obtained images directly from hospitals or hospital PACS unless separate acquisition records establish this.

**Version-control warning:** Other audit snapshots in this repository report 3,762 images and a separate three-class development set of 3,368 images. Those figures refer to different audit/model states and must not be merged with the Phase 31 five-class cohort above. Confirm the final paper's exact checkpoint and manifest before locking the counts.

## 2. Evaluation protocol and results

Suggested text:

> A patient-grouped stratified five-fold cross-validation protocol was used to reduce patient-level overlap between training and validation partitions. The five-class development pool contained 3,423 radiographs assigned to 3,408 patient groups. Each fold contained 684–685 images. In the Phase 31 report, the five-class model achieved a mean balanced accuracy of 73.01% ± 4.16%, macro-F1 of 0.6547 ± 0.0159 and malignant sensitivity of 88.05% ± 6.08% across the five folds. The selected H5 configuration achieved 77.62% balanced accuracy and 96.10% malignant sensitivity on Fold 0. These results represent retrospective development evaluation and do not establish clinical validity.

The repository separately documents Grad-CAM++ localization evaluation on a small radiologist-annotated subset. Candidate Grad-CAM++ attained 25.0% pointing-game hit rate and Top-20% IoU of 0.1607. Report these as limited localization results, not proof that the heatmap reliably segments or identifies the tumor.

## 3. Quantitative feature inventory in current code

backend/radiomics_engine.py defines **26** entries in RadiomicsEngine.feature_names. The list below follows the implementation order.

| No. | Feature name in code | Group | Description |
|---:|---|---|---|
| 1 | intensity_mean | First-order intensity | Mean grayscale intensity of selected lesion/analysis pixels |
| 2 | intensity_std | First-order intensity | Standard deviation of grayscale intensity |
| 3 | intensity_skewness | First-order intensity | Third standardized central moment of intensity |
| 4 | intensity_kurtosis | First-order intensity | Excess fourth standardized central moment of intensity |
| 5 | intensity_entropy | First-order intensity | Shannon entropy of a 64-bin intensity histogram |
| 6 | intensity_p10 | First-order intensity | 10th percentile of intensity |
| 7 | intensity_p90 | First-order intensity | 90th percentile of intensity |
| 8 | intensity_range | First-order intensity | Difference between the 90th and 10th intensity percentiles |
| 9 | glcm_contrast | GLCM texture | Mean GLCM contrast across configured distances and angles |
| 10 | glcm_dissimilarity | GLCM texture | Mean GLCM dissimilarity |
| 11 | glcm_homogeneity | GLCM texture | Mean GLCM homogeneity |
| 12 | glcm_energy | GLCM texture | Mean GLCM energy |
| 13 | glcm_correlation | GLCM texture | Mean GLCM correlation |
| 14 | glcm_asm | GLCM texture | Mean angular second moment (ASM) |
| 15 | lesion_area_ratio | Morphology / geometry | Largest segmented component area divided by image area |
| 16 | lesion_circularity | Morphology / geometry | Circularity computed as 4πA/P² |
| 17 | margin_spiculation_index | Morphology / geometry | Perimeter relative to an estimated convex perimeter |
| 18 | lesion_solidity | Morphology / geometry | Region area divided by convex area |
| 19 | lesion_eccentricity | Morphology / geometry | Region eccentricity from region properties |
| 20 | lesion_convexity | Morphology / geometry | Region area divided by convex area in this implementation |
| 21 | cortical_disruption_index | Bone-oncology descriptor | Boundary-gradient variability proxy |
| 22 | periosteal_reaction_score | Bone-oncology descriptor | Maximum directional Gabor response proxy |
| 23 | matrix_mineralization_density | Bone-oncology descriptor | High-intensity fraction and texture-variation proxy |
| 24 | zone_of_transition_width | Bone-oncology descriptor | Boundary-gradient-derived transition proxy |
| 25 | trabecular_disorganization_index | Bone-oncology descriptor | LBP texture-variation proxy |
| 26 | lytic_to_sclerotic_ratio | Bone-oncology descriptor | Ratio of low-intensity to high-intensity pixels within the mask |

**Important implementation qualification:** These are the 26 feature names currently extracted by RadiomicsEngine. They are image-derived computational descriptors/proxies; several bone-oncology descriptors are heuristic image metrics, not validated clinical measurements. lesion_solidity and lesion_convexity are mathematically equivalent in the current code (both area/convex-area), so do not describe them as independent biomarkers.

backend/hybrid_classifier.py takes radiomics_vec[14:26] as the 12-dimensional oncology feature subset for that classifier's fusion head. Thus, the 26 extracted descriptors and the 12 radiomics inputs used by this specific hybrid classifier are not interchangeable descriptions.

**Unresolved discrepancy:** The reviewer refers to 28 quantitative features, but the current repository implementation defines 26. Verify the exact code revision used to generate the submitted manuscript. Do not add two guessed features. If the submitted experiment genuinely used 28, recover their names from that version's feature manifest/checkpoint metadata before publication; otherwise amend the manuscript to 26 and explain the implementation-defined inventory.

## 4. Suggested simulation figures from the repository

Use the existing image files below, preserving original outputs and checking legibility at print size.

### Grad-CAM++ examples

![Grad-CAM++ benign example](../GRADCAMPP_BENIGN.png)

![Grad-CAM++ osteosarcoma example](../GRADCAMPP_OSTEOSARCOMA.png)

![Grad-CAM++ Ewing sarcoma example](../GRADCAMPP_EWING.png)

![Grad-CAM++ chondrosarcoma example](../GRADCAMPP_CHONDROSARCOMA.png)

![Grad-CAM++ normal example](../GRADCAMPP_NORMAL.png)

### Side-by-side Grad-CAM++ comparisons

![Benign Grad-CAM++ side-by-side](../GRADCAMPP_SIDEBYSIDE_BENIGN.png)

![Osteosarcoma Grad-CAM++ side-by-side](../GRADCAMPP_SIDEBYSIDE_OSTEOSARCOMA.png)

![Ewing sarcoma Grad-CAM++ side-by-side](../GRADCAMPP_SIDEBYSIDE_EWING.png)

![Chondrosarcoma Grad-CAM++ side-by-side](../GRADCAMPP_SIDEBYSIDE_CHONDROSARCOMA.png)

![Normal Grad-CAM++ side-by-side](../GRADCAMPP_SIDEBYSIDE_NORMAL.png)

### LIME / SHAP examples

![LIME Ewing example](../LIME_EWING.png)

![SHAP Ewing example](../PHASE17_SHAP_EWING.png)

Use captions that identify true class, predicted class, explanation method, and whether the image is a representative case or part of a quantitative evaluation subset. Do not imply a selected showcase image is representative of overall model performance.

## 5. Limitations to retain

- The system is investigational; clinical validity and regulatory clearance are not established.
- The five-class cohort is imbalanced, particularly for Ewing sarcoma and chondrosarcoma.
- Grad-CAM/Grad-CAM++ are visual attribution methods, not validated lesion segmentation.
- The XAI localization audit reports modest localization performance and should be disclosed.
- No direct hospital PACS acquisition should be claimed based on the repository evidence currently available.
