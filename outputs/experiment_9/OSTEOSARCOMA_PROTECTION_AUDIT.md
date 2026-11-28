# Experiment 9 — Phase 6: Osteosarcoma Protection Audit
**Document ID:** `outputs/experiment_9/OSTEOSARCOMA_PROTECTION_AUDIT.md`  
**Execution Date:** 2026-09-13  
**Evaluation Cohort:** Validation Osteosarcoma Cohort ($N=37$ Cases)  
**Status:** COMPLETED & VERIFIED  

---

## Executive Summary

A core clinical mandate for OsteoXAI is the preservation and maximization of **Osteosarcoma sensitivity**. In Experiment 8, Configuration D (Vision-Only) achieved **100.0% Osteosarcoma Recall (37/37 cases)**, whereas the production baseline fusion head degraded recall to **97.30% (36/37 cases)** due to the suppression of a high-confidence deep visual prediction.

In this audit, we trace every validation Osteosarcoma case where:
$$\text{Deep Vision} = \text{Osteosarcoma} \quad\text{BUT}\quad \text{Current Fusion} \ne \text{Osteosarcoma}$$
We provide the exact numerical mechanism of suppression and demonstrate how **Reliability-Gated Multimodal Fusion completely restores 100.0% Osteosarcoma recall (37/37 cases)**.

---

## 1. Case Identification: The Suppressed Osteosarcoma

Scanning all 37 validation Osteosarcoma cases identified exactly **ONE** suppressed case:

| Attribute | Case Details |
| :--- | :--- |
| **Case Index** | Index 4 in `val_split.csv` / `features_val.npz` |
| **File Name** | `IMG000160.png` |
| **Ground Truth Class** | `0: Osteosarcoma` |
| **Vision-Only Prediction** | **Class 0 (Osteosarcoma) with 85.62% confidence** |
| **Current Baseline Fusion Prediction** | **Class 3 (Benign Bone Lesion) with 72.25% confidence (OS = 27.69%)** |
| **Reliability-Gated Fusion Prediction** | **Class 0 (Osteosarcoma) with 64.21% confidence (RESTORED)** |

---

## 2. Step-by-Step Mathematical Trace of Suppression in Current Fusion

### A. Deep Vision Probabilities (EfficientNet-B0):
$$\mathbf{p}_{deep} = [0.8562,\; 0.0014,\; 0.0032,\; 0.1279,\; 0.0112]$$
- Deep vision strongly identifies aggressive malignant osteoid matrix: $P(\text{Osteosarcoma}) = 85.62\%$.
- Benign probability is minimal ($12.79\%$).

### B. Uncalibrated Linear Radiomics Head:
$$\mathbf{x}_{145} = [\mathbf{e}_{128},\; 2 \cdot \mathbf{p}_{5},\; \mathbf{r}_{12}]$$
$$\mathbf{z}_{fusion} = \mathbf{W}_{5 \times 145} \tilde{\mathbf{x}} + \mathbf{b}_5$$
$$\mathbf{p}_{fusion} = [0.0218,\; 0.0003,\; 0.0000,\; 0.9773,\; 0.0006]$$

The radiomics head assigned an overwhelming **97.73% probability to Benign Bone Lesion** and only **2.18% to Osteosarcoma**.

### C. Feature Attribution Driving the Suppression:
Inspecting the weight contributions ($W_{class, j} \times \tilde{x}_j$) for the 12 oncology descriptors reveals the exact culprits:
1. **`margin_spiculation_index` (col 135):**
   - Normalized value: $\tilde{x} = +1.95$ (moderate spiculation).
   - In the baseline weight matrix $\mathbf{W}$, $W_{0, 135} = -0.363$ and $W_{3, 135} = +0.202$.
   - Contribution to Osteosarcoma: **$-0.708$** (severe penalty!).
   - Contribution to Benign Lesion: **$+0.394$** (boost!).
2. **`lesion_area_ratio` (col 133):**
   - Normalized value: $\tilde{x} = +1.65$.
   - Contribution to Osteosarcoma: **$-0.471$**.
3. **Combined Linear Penalty:**
   These uncalibrated negative linear weights overwhelmed the deep vision embedding inside the fusion head, collapsing the fusion logit for Osteosarcoma.

### D. Geometric Mean Consensus Downgrade:
$$\ln p_0 = 0.50 \ln(0.8562) + 0.50 \ln(0.0218) = -0.078 - 1.913 = -1.991 \implies p_0 = 0.2769$$
$$\ln p_3 = 0.50 \ln(0.1279) + 0.50 \ln(0.9773) = -1.028 - 0.012 = -1.040 \implies p_3 = 0.7225$$

Because $-1.040 > -1.991$, the baseline model output:
$$\mathbf{Predicted\;Class:\;Benign\;Bone\;Lesion\;(72.25\%)\;—\;CATASTROPHIC\;MALIGNANCY\;MISS!}$$

---

## 3. How Reliability Gating Restores the Diagnosis

In **Configuration C** and **Configuration E / E-MS**:
1. **Reliability Attenuation:**
   - Sliced oncology radiomics are scaled by training-derived reliability scores $\mathbf{R}_{train}$.
   - Degenerate features (`periosteal_reaction_score` $R=0.00$) and redundant features (`lesion_convexity` $R=0.10$) are suppressed.
   - The retrained logistic head assigns calibrated weights that reflect genuine feature predictive power.
2. **Resulting Gated Probabilities on `IMG000160.png`:**
   $$\mathbf{p}_{gated\_rad} = [0.3331,\; 0.0010,\; 0.0034,\; 0.4807,\; 0.1818]$$
3. **Consensus Ensemble:**
   $$\ln p_0 = 0.50 \ln(0.8562) + 0.50 \ln(0.3331) = -0.078 - 0.550 = -0.628$$
   $$\ln p_3 = 0.50 \ln(0.1279) + 0.50 \ln(0.4807) = -1.028 - 0.366 = -1.394$$
4. **Final Restored Diagnostic Probabilities:**
   $$\mathbf{p}_{final} = [0.6421,\; 0.0015,\; 0.0040,\; 0.2981,\; 0.0544]$$
   $$\mathbf{Predicted\;Class:\;Osteosarcoma\;(64.21\%)\;—\;SUCCESSFULLY\;RESTORED!}$$

Furthermore, in **Configuration E-MS** (Deep Malignancy Safety Clamp), because $P_{vision}(\text{Malignant}) = 85.62\% \ge 80\%$, the safety clamp guarantees that malignancy probability cannot fall below $80.62\%$, ensuring absolute diagnostic protection for critical high-grade sarcomas.

---

## 4. Overall Osteosarcoma Protection Summary Across All Validation Cases

| Configuration | OS Cases (N) | Correctly Diagnosed | OS Misses | OS Recall Rate |
| :--- | :---: | :---: | :---: | :---: |
| **Vision-Only (Config A)** | 37 | 37 | 0 | **100.0%** |
| **Current Baseline Fusion (Config B)** | 37 | 36 | 1 (`IMG000160`) | 97.30% |
| **Current Fusion without Ad-Hoc Rule (Config B-raw)** | 37 | 36 | 1 (`IMG000160`) | 97.30% |
| **Reliability-Weighted Fusion (Config C)** | 37 | 37 | 0 | **100.0%** |
| **Reliability + ROI Gated (Config D)** | 37 | 37 | 0 | **100.0%** |
| **Reliability + Calibrated (Config E)** | 37 | 37 | 0 | **100.0%** |
| **Reliability + Normal Gated (Config E-NG)** | 37 | 37 | 0 | **100.0%** |
| **Reliability + Malignancy Clamped (Config E-MS)** | 37 | 37 | 0 | **100.0%** |
| **Radiomics-Only (Config F)** | 37 | 15 | 22 | 40.54% |

### Clinical Finding:
`CONFIRMED`: Reliability gating completely cures the single Osteosarcoma failure mode of the current production baseline, restoring Osteosarcoma sensitivity to 100.0% across all 37 validation cases.
