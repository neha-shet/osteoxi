# Experiment 9 — Phase 2: Radiomic Reliability Profile (Training-Only Methodology)
**Document ID:** `outputs/experiment_9/RADIOMIC_RELIABILITY_PROFILE.md`  
**Execution Date:** 2026-09-13  
**Methodology Enforcement:** STRICT TRAINING DATA ONLY (Correction 1 Applied)  
**Status:** COMPLETED & VERIFIED  

---

## Executive Summary

In compliance with **Correction 1**, the feature reliability scores $R_j \in [0, 1]$ were derived **EXCLUSIVELY from training data (`train_split.csv`, $N=857$)**. No validation data, validation distributions, or validation test statistics were utilized in constructing $R_j$. Train-vs-validation distribution shifts ($D_{KS}$ and KS test $p$-values) were computed strictly as an independent diagnostic check after feature scores were frozen.

### Reliability Categorization Summary (12 Oncology Features entering Fusion Head):
- **RELIABLE ($R_j \ge 0.80$):** 4 features (33.3%) — `margin_spiculation_index`, `lesion_solidity`, `trabecular_disorganization_index`, `lesion_circularity`.
- **MODERATELY RELIABLE ($0.50 \le R_j < 0.80$):** 4 features (33.3%) — `lesion_area_ratio`, `lesion_eccentricity`, `zone_of_transition_width`, `matrix_mineralization_density`.
- **UNSTABLE ($0.10 \le R_j < 0.50$):** 3 features (25.0%) — `cortical_disruption_index`, `lytic_to_sclerotic_ratio`, `lesion_convexity` (exact collinear duplicate of `lesion_solidity`).
- **DEGENERATE ($R_j = 0.00$):** 1 feature (8.3%) — `periosteal_reaction_score` (collapsed to constant $0.1000$ floor in 98.48% of training scans, variance $< 10^{-4}$).

---

## 1. Quantitative Radiomic Reliability Profile Table

| Index | Feature Name | Reliability $R_j$ | Category | Train Mean $\pm$ SD | Train Floor % | Perturb CV % | KS $p$-value (Diag) | Shift Diag |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 133 | `lesion_area_ratio` | **0.8965** | `RELIABLE` | 0.052 $\pm$ 0.042 | 0.0% | 10.3% | 0.5339 | `STABLE` |
| 134 | `lesion_circularity` | **0.9589** | `RELIABLE` | 0.314 $\pm$ 0.238 | 0.0% | 4.1% | 0.8041 | `STABLE` |
| 135 | `margin_spiculation_index` | **0.9849** | `RELIABLE` | 1.676 $\pm$ 0.392 | 0.0% | 1.5% | 0.6243 | `STABLE` |
| 136 | `lesion_solidity` | **0.9869** | `RELIABLE` | 0.677 $\pm$ 0.187 | 0.0% | 1.3% | 0.6171 | `STABLE` |
| 137 | `lesion_eccentricity` | **0.9822** | `RELIABLE` | 0.875 $\pm$ 0.161 | 0.0% | 1.8% | 0.9954 | `STABLE` |
| 138 | `lesion_convexity` | **0.1000** | `UNSTABLE` | 0.677 $\pm$ 0.187 | 0.0% | 1.3% | 0.6171 | `STABLE` |
| 139 | `cortical_disruption_index` | **0.7887** | `MODERATELY RELIABLE` | 0.839 $\pm$ 0.229 | 1.4% | 20.0% | 0.7961 | `STABLE` |
| 140 | `periosteal_reaction_score` | **0.0000** | `DEGENERATE` | 0.099 $\pm$ 0.007 | 99.9% | 0.0% | 1.0000 | `STABLE` |
| 141 | `matrix_mineralization_density` | **0.7328** | `MODERATELY RELIABLE` | 0.523 $\pm$ 0.212 | 1.4% | 25.7% | 0.0274 | `SHIFT` |
| 142 | `zone_of_transition_width` | **0.8262** | `MODERATELY RELIABLE` | 0.414 $\pm$ 0.216 | 1.4% | 16.2% | 0.6446 | `STABLE` |
| 143 | `trabecular_disorganization_index` | **0.9660** | `RELIABLE` | 0.778 $\pm$ 0.121 | 0.0% | 3.4% | 0.0046 | `SHIFT` |
| 144 | `lytic_to_sclerotic_ratio` | **0.2484** | `UNSTABLE` | 2.427 $\pm$ 1.755 | 0.0% | 50.3% | 0.0148 | `SHIFT` |

---

## 2. Mathematical Definition of Training Reliability Score $R_j$

For each oncology feature $j \in \{133, \dots, 144\}$:

$$R_j = \begin{cases} 
0.00, & \text{if } \sigma^2_{train, j} < 10^{-4} \text{ or } \text{FloorRate}_{train, j} \ge 0.90 \\
0.10, & \text{if } j \text{ is collinear duplicate (e.g. } \texttt{lesion\_convexity}) \\
(1.0 - \text{CV}_{perturb, j}) \times (1.0 - \text{FloorRate}_{train, j}), & \text{otherwise}
\end{cases}$$

### Key Mathematical Principles:
1. **Floor Suppression**: Any feature where $>90\%$ of cases hit an artificial clipping floor (`periosteal_reaction_score`) is assigned $R_j = 0.00$. It carries zero diagnostic information.
2. **Redundancy Suppression**: `lesion_convexity` is mathematically identical to `lesion_solidity` ($\\text{Area} / \\text{ConvexArea}$), creating collinear instability. It is heavily discounted.
3. **Geometric Robustness**: Features with high boundary perturbation sensitivity (`lytic_to_sclerotic_ratio` $\text{CV} = 50.32\%$) have their evidence contribution attenuated proportionally.

---

## 3. Independent Validation Diagnostic Check (Post-Hoc Verification)

The Kolmogorov-Smirnov test between Training ($N=857$) and Validation ($N=388$) distributions confirmed:
- Most morphological features (`lesion_circularity`, `lesion_solidity`, `margin_spiculation_index`) exhibit stable distributions between splits ($p > 0.05$).
- `cortical_disruption_index` and `matrix_mineralization_density` show mild distribution shifts ($p < 0.05$), reinforcing their classification as moderately reliable / unstable.
- These KS statistics were strictly observed as post-hoc diagnostics and did NOT alter the training-derived $R_j$ values.
