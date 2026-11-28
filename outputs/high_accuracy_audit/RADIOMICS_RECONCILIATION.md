# OsteoXAI — Radiomics Dimension & Feature Reconciliation Audit

**Document Path**: `outputs/high_accuracy_audit/RADIOMICS_RECONCILIATION.md`  
**Execution Date**: September 12, 2026  
**Auditor**: Diagnostic Forensics & Feature Architecture Unit  
**Status**: AUDITED & RECONCILED — 26 Numerical Biomarkers + 2 Metadata Keys = 28 Dictionary Entries; 12 Enter 145-D Multimodal Fusion

---

## 1. Executive Summary of Discrepancy Resolution

| Question / Discrepancy | Forensic Reality | Verification Source |
| :--- | :--- | :--- |
| **Why did documentation say "26 radiomic biomarkers"?** | Exactly **26 numerical radiomic feature values** are calculated by the engine and stored in `self.feature_names`. | `backend/radiomics_engine.py:24-38` |
| **Why did test reports say "extracted 28 features"?** | The dictionary returned by `extract_features()` contains **28 key-value pairs**: 26 numerical biomarkers + 2 boolean metadata flags (`localization_available`, `has_focal_lesion`). | `backend/radiomics_engine.py:66-69`, `test_system.py:31` |
| **Which features enter the multimodal classifier?** | Exactly **12 features** (indices 14 through 25: 6 morphological geometry + 6 bone oncology descriptors). | `backend/hybrid_classifier.py:388-389` |
| **What is the exact input dimension to the classifier head?** | **145 Dimensions**: 128D deep visual embedding + 5D amplified deep probabilities + 12D oncology radiomics. | `backend/hybrid_classifier.py:389` |
| **Is there a dimension mismatch between training & inference?** | **No mismatch**: Both training and inference strictly consume identical 145-D normalized vectors. | Verified in `train_experiments.py` & `hybrid_classifier.py` |

---

## 2. Complete Inventory of the 26 Numerical Biomarkers

The 26 numerical features defined in `RadiomicsEngine.feature_names` are partitioned into four clinical tiers:

### Tier 1: First-Order Intensity Statistics (8 Features, Indices 0..7)
*Used for global radiographic density, cortical sclerosis, and lytic bone destruction quantification.*
1. `intensity_mean` (index 0): Mean luminance of the bone area.
2. `intensity_std` (index 1): Standard deviation of radiographic density.
3. `intensity_skewness` (index 2): Asymmetry of bone pixel histogram (cortical vs marrow).
4. `intensity_kurtosis` (index 3): Peak sharpness of density distribution.
5. `intensity_entropy` (index 4): Shannon entropy of bone pixel values.
6. `intensity_p10` (index 5): 10th percentile bone density (radiolucent threshold).
7. `intensity_p90` (index 6): 90th percentile bone density (cortical/sclerotic threshold).
8. `intensity_range` (index 7): Dynamic dynamic range across bone tissue (`p90 - p10`).

### Tier 2: Gray-Level Co-occurrence Matrix (GLCM / Haralick Texture, 6 Features, Indices 8..13)
*Quantifies trabecular architectural regularity, micro-texture coarseness, and tissue homogeneity.*
9. `glcm_contrast` (index 8): Local intensity variation between neighboring trabeculae.
10. `glcm_dissimilarity` (index 9): Mean difference between adjacent pixel pairs.
11. `glcm_homogeneity` (index 10): Closeness of element distribution to diagonal.
12. `glcm_energy` (index 11): Uniformity / orderliness of trabecular architecture.
13. `glcm_correlation` (index 12): Linear dependency of gray levels at distance 1.
14. `glcm_asm` (index 13): Angular Second Moment (measure of structural homogeneity).

### Tier 3: Morphological & Lesion Geometry (6 Features, Indices 14..19) — *Enters Fusion Head*
*Quantifies geometric shape, boundary irregularities, and invasive margin spiculation.*
15. `lesion_area_ratio` (index 14): Proportion of total bone area occupied by the suspicious lesion.
16. `lesion_circularity` (index 15): Compactness metric ($4\pi \cdot \text{Area} / \text{Perimeter}^2$).
17. `margin_spiculation_index` (index 16): Boundary roughness ratio ($\text{Perimeter} / \text{Convex Perimeter}$). Crucial for malignant sunburst / Codman triangle margins.
18. `lesion_solidity` (index 17): Ratio of lesion area to its convex hull area.
19. `lesion_eccentricity` (index 18): Aspect ratio elongation along the long bone shaft axis.
20. `lesion_convexity` (index 19): Convex hull perimeter ratio.

### Tier 4: Bone Oncology Domain-Specific Descriptors (6 Features, Indices 20..25) — *Enters Fusion Head*
*Engineered clinical markers reflecting orthopedic oncology radiological criteria.*
21. `cortical_disruption_index` (index 20): Boundary gradient variation along lesion margins. High values indicate cortical violation / breakthrough.
22. `periosteal_reaction_score` (index 21): Multi-orientation Gabor edge energy outside the normal cortical shaft (detects onionskin / sunburst periosteal reaction).
23. `matrix_mineralization_density` (index 22): Punctate chondroid rings/arcs or dense ivory osteoid matrix calcification.
24. `zone_of_transition_width` (index 23): Lodwick margin classification: wide ill-defined zone (permeative / moth-eaten malignant) vs narrow sclerotic rim (benign geographic).
25. `trabecular_disorganization_index` (index 24): Local Binary Pattern (LBP) entropy inside the lesion zone.
26. `lytic_to_sclerotic_ratio` (index 25): Ratio of radiolucent bone breakdown pixels to radiopaque sclerotic bone pixels.

---

## 3. Metadata Dictionary Keys (2 Entries)

In addition to the 26 numerical biomarkers, `extract_features()` returns:
27. `localization_available` (bool): Flag indicating if an identifiable lesion region ($\ge 50$ pixels) was found.
28. `has_focal_lesion` (bool): Secondary alias for lesion focal visibility.

**Reconciliation Note**: In `test_system.py:28`, the assertion:
```python
assert len(feats) - 2 == len(rad_eng.feature_names)
```
proves that `len(feats) == 28` and `len(rad_eng.feature_names) == 26`. The print statement `[OK] RadiomicsEngine extracted 28 features` referred to `len(feats)` (the dictionary keys), while the actual numeric feature vector `rad_eng.vector_from_features(feats)` has length 26.

---

## 4. Exact Feature Slicing in the 145-D Fusion Vector

In `backend/hybrid_classifier.py:388-389`:
```python
oncology_feats = radiomics_vec[14:26] if len(radiomics_vec) >= 26 else np.zeros(12, dtype=np.float32)
feat_vector = np.concatenate([deep_embedding, deep_probs * 2.0, oncology_feats])
```

The feature composition of the 145-D vector is:
1. **Dimensions 0..127 (128 Features)**: Deep visual embedding from EfficientNet-B0 `embedding_proj`.
2. **Dimensions 128..132 (5 Features)**: Deep multi-class probabilities $[P_{\text{OS}}, P_{\text{EW}}, P_{\text{CS}}, P_{\text{Benign}}, P_{\text{Normal}}]$ amplified by $\times 2.0$.
3. **Dimensions 133..144 (12 Features)**: The 12 oncology-specific features:
   - 133: `lesion_area_ratio` (radiomics index 14)
   - 134: `lesion_circularity` (radiomics index 15)
   - 135: `margin_spiculation_index` (radiomics index 16)
   - 136: `lesion_solidity` (radiomics index 17)
   - 137: `lesion_eccentricity` (radiomics index 18)
   - 138: `lesion_convexity` (radiomics index 19)
   - 139: `cortical_disruption_index` (radiomics index 20)
   - 140: `periosteal_reaction_score` (radiomics index 21)
   - 141: `matrix_mineralization_density` (radiomics index 22)
   - 142: `zone_of_transition_width` (radiomics index 23)
   - 143: `trabecular_disorganization_index` (radiomics index 24)
   - 144: `lytic_to_sclerotic_ratio` (radiomics index 25)

**Total**: $128 + 5 + 12 = 145\text{ Dimensions}$.

---

## 5. Architectural Integrity Conclusion

The radiomics pipeline is clean and mathematically verified:
- `RadiomicsEngine` computes **26 numerical biomarkers**.
- `vector_from_features()` outputs a **26-element float32 vector**.
- `HybridClassifier` utilizes **12 domain-critical features** (Morphology + Bone Oncology).
- The First-Order (8) and GLCM (6) features remain available for SHAP/LIME explanation reporting and clinical case auditing.
- No changes to feature definitions or slicing are necessary; the discrepancy was purely semantic between dictionary keys (28) and numerical vector length (26).
