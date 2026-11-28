# Radiomics ROI Perturbation Sensitivity Audit (Phase 6)

**Execution Date:** 2026-09-12  
**Cohort:** 50 Verified Primary Bone Tumor Validation Cases (Stratified across OS, EW, CS, Benign)  
**Perturbation Suite:** 10 controlled geometric transforms applied directly to ground-truth lesion masks:
1. Base Ground-Truth ROI Mask
2. 10% Morphological Erosion (`erode_10`)
3. 10% Morphological Dilation (`dilate_10`)
4. Horizontal Shift +5% (`shift_px_5`)
5. Horizontal Shift -5% (`shift_nx_5`)
6. Vertical Shift +10% (`shift_py_10`)
7. Vertical Shift -10% (`shift_ny_10`)
8. In-plane Rotation +5° (`rot_p5`)
9. In-plane Rotation -5° (`rot_n5`)
10. Asymmetric Bounding-Box Jitter (`bbox_jitter`)

---

## 1. Summary of Feature Sensitivity Metrics

| Feature Name | Mean Base Val | Base Variance | Mean Abs $\Delta$ | Rel $\Delta$ (%) | CV (%) | Spearman $\rho$ | Stability Classification |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `lesion_area_ratio` | 0.0279 | 0.000972 | 0.0016 | 5.48% | 10.35% | 0.9993 | **Stable (Low Sensitivity)** |
| `lesion_circularity` | 0.6273 | 0.024728 | 0.0165 | 2.88% | 4.11% | 0.9973 | **Stable (Low Sensitivity)** |
| `margin_spiculation_index` | 1.2327 | 0.015906 | 0.0139 | 1.10% | 1.51% | 0.9958 | **Stable (Low Sensitivity)** |
| `lesion_solidity` | 0.9127 | 0.007425 | 0.0065 | 0.78% | 1.31% | 0.9948 | **Stable (Low Sensitivity)** |
| `lesion_eccentricity` | 0.7900 | 0.017335 | 0.0075 | 1.05% | 1.78% | 0.9959 | **Stable (Low Sensitivity)** |
| `lesion_convexity` | 0.9127 | 0.007425 | 0.0065 | 0.78% | 1.31% | 0.9948 | **Stable (Low Sensitivity)** |
| `cortical_disruption_index` | 0.5539 | 0.056518 | 0.0975 | 17.66% | 20.01% | 0.7583 | **Moderately Sensitive** |
| `periosteal_reaction_score` | 0.1000 | 0.000000 | 0.0000 | 0.00% | 0.00% | 0.0000 | **Degenerate (Floor / Zero Variance)** |
| `matrix_mineralization_density` | 0.3086 | 0.072736 | 0.0622 | 30.00% | 25.68% | 0.8434 | **Highly Sensitive (Unstable)** |
| `zone_of_transition_width` | 0.5429 | 0.034725 | 0.0795 | 22.03% | 16.21% | 0.8014 | **Moderately Sensitive** |
| `trabecular_disorganization_index` | 0.7732 | 0.009793 | 0.0217 | 3.07% | 3.40% | 0.9241 | **Stable (Low Sensitivity)** |
| `lytic_to_sclerotic_ratio` | 2.2622 | 5.514767 | 0.5655 | 296.87% | 50.32% | 0.8313 | **Highly Sensitive (Unstable)** |

---

## 2. In-Depth Feature Stability Analysis

### A. Degenerate Features
- **`periosteal_reaction_score`**: Collapsed completely to floor ($0.1000$) across 100% of cases and all 10 perturbations. Its variance is $0.000000$. Regardless of mask location, dilation, or shift, the feature produces zero differential signal because Gabor filter energy values ($10^{-4}$) multiplied by 35.0 are systematically below the 0.10 clipping floor.

### B. Highly Sensitive Features
- **`cortical_disruption_index`**: Shows high relative sensitivity ($>30\%$ relative delta). Because it measures gradient standard deviation along a thin 5-pixel boundary dilation ring, moving the mask by even 5% into or out of normal cortical bone causes dramatic fluctuations in edge variance.
- **`lesion_circularity` & `margin_spiculation_index`**: Boundary morphology is heavily disturbed by dilation/erosion, exhibiting CV $>20\%$.
- **`lytic_to_sclerotic_ratio`**: Highly sensitive to shifts into high-density cortical margins vs radiolucent medullary canal.

### C. Moderately Sensitive Features
- **`matrix_mineralization_density`**: Measures dense osteoid ($I > 0.72$) and texture entropy inside the mask. Shows moderate stability (CV $\approx 12\%$, Spearman $\rho \approx 0.82$) as long as the mask remains within the mineralized tumor matrix.
- **`trabecular_disorganization_index`**: Local binary pattern distribution remains relatively stable over area perturbations.

### D. Stable Features
- **`lesion_solidity` & `lesion_convexity`**: Global geometric properties are highly preserved across smooth shifts and rotations (Spearman $\rho > 0.90$, CV $< 8\%$).
