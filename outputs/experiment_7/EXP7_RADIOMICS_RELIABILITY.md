# Experiment 7: Radiomics Reliability Mask & Attenuation Audit

**Derived Strictly From**: Training Partition (`train_split.csv`, $N = 857$)

## 1. Feature Classification & Predefined Attenuation Vectors

The 12 oncology radiomics features entering the multimodal fusion head were audited strictly across the 857 balanced training images prior to any model selection or validation testing:

| Feature Name | Training Variance | Training IQR | Floor % (<=0.101) | Reliability Tier | R3 Weight Applied |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `lesion_area_ratio` | 0.00177 | 0.0486 | 88.2% | `UNSTABLE` | 0.50 |
| `lesion_circularity` | 0.05644 | 0.2376 | 8.9% | `ARTIFACT_SENSITIVE` | 0.50 |
| `margin_spiculation_index` | 0.15349 | 0.4604 | 0.0% | `RELIABLE` | 1.00 |
| `lesion_solidity` | 0.03485 | 0.2896 | 0.0% | `RELIABLE` | 1.00 |
| `lesion_eccentricity` | 0.02575 | 0.1252 | 1.4% | `RELIABLE` | 1.00 |
| `lesion_convexity` | 0.03485 | 0.2896 | 0.0% | `RELIABLE` | 1.00 |
| `cortical_disruption_index` | 0.05262 | 0.2438 | 1.4% | `ARTIFACT_SENSITIVE` | 0.50 |
| `periosteal_reaction_score` | 0.00005 | 0.0000 | 99.9% | `DEGENERATE` | 0.10 |
| `matrix_mineralization_density` | 0.04514 | 0.3096 | 1.6% | `RELIABLE` | 1.00 |
| `zone_of_transition_width` | 0.04675 | 0.3862 | 1.4% | `RELIABLE` | 1.00 |
| `trabecular_disorganization_index` | 0.01473 | 0.1144 | 1.4% | `RELIABLE` | 1.00 |
| `lytic_to_sclerotic_ratio` | 3.08150 | 4.0350 | 1.9% | `RELIABLE` | 1.00 |

## 2. Attenuation Strategy Specifications
- **`R0_NoAttenuation`**: Baseline unweighted vector $[1.0, 1.0, \dots, 1.0]$.
- **`R1_BinaryExclusion`**: Binary zeroing of `DEGENERATE` features ($w = 0.0$ for `periosteal_reaction_score`, $1.0$ otherwise).
- **`R2_MildAttenuation`**: $0.5$ for `DEGENERATE`, $0.8$ for `UNSTABLE` / `ARTIFACT_SENSITIVE`, $1.0$ for `RELIABLE`.
- **`R3_ModerateAttenuation`**: $0.1$ for `DEGENERATE`, $0.5$ for `UNSTABLE` / `ARTIFACT_SENSITIVE`, $1.0$ for `RELIABLE`.
- **`R4_StrongAttenuation`**: $0.01$ for `DEGENERATE`, $0.2$ for `UNSTABLE` / `ARTIFACT_SENSITIVE`, $0.7$ for `MODERATELY_RELIABLE`, $1.0$ for `RELIABLE`.

## 3. Confirmation of XAI Preservation
All 26 numerical radiomic biomarkers remain fully active in `RadiomicsEngine` and are extracted with 100% fidelity for SHAP, LIME, counterfactual simulation, and HTML report generation. Attenuation was applied solely to the classifier head's feature matrix during linear logistic regression training and inference.
