# IJRSI Reviewer Response Draft

**Manuscript:** A Hybrid Explainable Machine Learning System for Automated Bone Cancer Diagnosis  
**Paper ID / UMI:** 12IJ09SI1N32264  
**Recommendation:** Accepted with Changes

This is a repository-grounded working draft. Update final page, table and figure numbers after the manuscript is typeset.

| Reviewer comment | Planned correction / response | Evidence or action |
|---|---|---|
| 1. Table 2.3 fonts and size | Reformat using one readable font family and size, consistent with the manuscript body. Standardize headings, units, decimal precision and borders. | Requires the original manuscript file, which is not in this repository. |
| 2. Page 15 diagram unclear | Replace the low-resolution diagram with a high-resolution/vector system pipeline. The repository README documents the EfficientNet-B0 and radiomics branches, fusion/classification and XAI outputs. | Export as vector PDF/SVG or 300-dpi PNG; do not use a UI screenshot as the architecture diagram. |
| 3. Training/testing image counts missing | Add the five-class cohort and evaluation protocol: 3,423 development-eligible radiographs, distributed as 1,684 normal, 1,361 benign, 267 osteosarcoma, 54 Ewing sarcoma and 57 chondrosarcoma. The cohort contains 3,408 patient groups and uses patient-grouped stratified five-fold cross-validation. Each fold contains 684–685 images. Eight separately designated external-holdout images are recorded. | Cite outputs/phase31/reports/phase31_final_report.md, Sections 3–5, and outputs/phase31/manifests/MASTER_DATASET_REPORT.md. Do not describe all 3,423 as a single fixed training split. |
| 4. Clarify hospital vs standard database source | State that the documented research cohort uses public/academic radiograph sources, including BTXRD (Figshare DOI 10.6084/m9.figshare.27865398) and verified open-access published case-report radiographs for rare classes. The repository describes the Munich/Freiburg hospital cohort as access-restricted and not downloaded; do not claim hospital PACS acquisition. | Cross-check the final cohort manifest and retain source/DOI/license details. |
| 5. Simulation results need images | Add actual model-output figures with captions: original radiograph, Grad-CAM, Grad-CAM++, and where available LIME/SHAP. Report quantitative localization evaluation separately; explain that heatmaps are attribution maps, not lesion segmentations. | Candidate figures are linked in IJRSI_REVISED_CONTENT.md. The XAI audit reports a 25.0% pointing-game hit rate and Top-20% IoU 0.1607 for candidate Grad-CAM++ on its annotated subset. |
| 6. List all 28 quantitative features | Current backend/radiomics_engine.py defines 26 feature names, not 28. Do not invent two features. The 26 implemented names are tabulated in IJRSI_REVISED_CONTENT.md. backend/hybrid_classifier.py uses the 12 oncology-domain features at vector indices 14–25 in its radiomics branch. | Verify the code/version used for the submitted paper. Correct “28” to 26 if this is the same implementation; otherwise recover the two missing names from the exact submitted version. |

## Dataset wording for the revised manuscript

> The five-class development cohort comprised 3,423 eligible plain-radiograph images grouped into 3,408 patient groups. The class distribution was 1,684 normal, 1,361 benign, 267 osteosarcoma, 54 Ewing sarcoma and 57 chondrosarcoma images. Model development used patient-grouped stratified five-fold cross-validation (random state 42), with each fold containing 684–685 images. An eight-image external holdout was maintained separately and excluded from model training. The cohort was assembled from documented public and open-access academic sources; it was not a hospital-PACS acquisition cohort.

**Important:** Other repository snapshots report different totals, including a separate 3,762-image audit and a three-class model's 3,368-image development split. Do not mix those figures into the five-class paragraph. Reconcile the final manuscript's data snapshot against the exact cohort manifest and checkpoint used for the submitted results.

## Results wording for the revised manuscript

> In the five-fold patient-grouped evaluation reported for the Phase 31 five-class model, mean balanced accuracy was 73.01% ± 4.16% and mean macro-F1 was 0.6547 ± 0.0159. Mean malignant sensitivity was 88.05% ± 6.08%. On Fold 0, the selected H5 configuration achieved 77.62% balanced accuracy and 96.10% malignant sensitivity. These are development cross-validation results, not evidence of clinical validation or deployment readiness.

Do not use the separate 152-image exploratory benchmark's 100% accuracy as generalization performance: the repository's forensic report documents that 25 osteosarcoma images overlapped the training data. Do not present the three-class locked-test metrics as five-class results.

## Figure captions to adapt

1. **Figure X.** OsteoXAI system architecture showing the EfficientNet-B0 image feature branch, radiomics feature extraction branch, fusion/classification stage and explainability outputs.
2. **Figure Y.** Representative Grad-CAM++ visual attribution examples for the five output categories. Warm regions indicate image areas contributing strongly to the selected model output; they are not pixel-level tumor segmentations.
3. **Figure Z.** Comparison of original Grad-CAM++ and candidate tumor-focused Grad-CAM++ attribution on radiologist-annotated cases. The quantitative audit found a 25.0% pointing-game hit rate and Top-20% IoU of 0.1607 for candidate Grad-CAM++; localization remains limited.
4. **Figure W.** Representative LIME superpixel explanation for an Ewing sarcoma example. This is a local model explanation, not independent clinical evidence.

## Final checks before resubmission

- [ ] Confirm the exact manuscript version and reconcile 26 vs 28 radiomic features.
- [ ] Confirm the final five-class cohort manifest matches the counts above.
- [ ] Ensure source citations and dataset licenses are acknowledged.
- [ ] Replace the page 15 diagram with a clear vector/high-resolution export.
- [ ] Insert actual result images and ensure every image is cited in the text.
- [ ] Include limitations: retrospective image dataset, rare-class imbalance, imperfect localization, no formal clinical validation, and no autonomous diagnostic use.
- [ ] Update all page, table and figure numbers after final formatting.
