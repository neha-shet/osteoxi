# Experiment 10 — Experiment 9 Implementation Reconciliation
**Document ID:** `outputs/experiment_10/EXP9_IMPLEMENTATION_RECONCILIATION.md`  
**Date:** 2026-09-13  
**Status:** VERIFIED & FROZEN (100% Parameter Match)  

---

## 1. Trace of Complete E-MS Candidate Pipeline

The exact pipeline of the Experiment 9 E-MS candidate was traced from the raw radiograph to final classification:

$$\text{Raw Radiograph} \to \text{Preprocessing} \to \text{Deep Backbone} \to \begin{pmatrix} \text{128D Embedding} \\ \text{5D Deep Probabilities} \end{pmatrix} \to \text{12D Oncology Radiomics} \to \mathbf{R}_{train} \text{ Gating} \to \text{Calibrated Fusion} \to \text{Safety Clamp} \to \hat{y}$$

---

## 2. Component-by-Component Verification Table

| Component | Experiment 9 Expected Definition | Actual Implementation / Artifact | Match | Evidence |
| :--- | :--- | :--- | :---: | :--- |
| **Deep Backbone** | EfficientNet-B0 fine-tuned on bone tumor X-rays | `backend/weights/bone_tumor_efficientnet.pth` | **YES** | SHA-256 `aef6822e...` verified untouched |
| **Deep Embedding** | 128D penultimate latent embedding | `X[:, 0:128]` from cache | **YES** | Shape verified `(N, 128)` float32 |
| **Deep Probabilities** | 5D Softmax visual probabilities | `X[:, 128:133] / 2.0` and `deep_probs` | **YES** | Shape `(N, 5)`, sums to 1.0 |
| **Radiomics Slicing** | 12 oncology features (indices 14..25 of 26 descriptors) | `X[:, 133:145]` | **YES** | 6 morphology + 6 bone oncology features |
| **Concatenated Representation** | 145D multimodal vector ($128 + 5 + 12$) | `X` shape `(N, 145)` | **YES** | Exactly matches 145D input shape |
| **Reliability Weights $\mathbf{R}_{train}$** | Training-derived ($N=857$) reliability vector $\mathbf{R} \in [0, 1]^{12}$ | `outputs/experiment_9/RADIOMIC_RELIABILITY_PROFILE.csv` | **YES** | Periosteal=0.000, Lytic/Sclerotic=0.248, Convexity=0.100, Solidity=0.987 |
| **Reliability Application** | Feature-wise multiplication $\mathbf{r} \odot \mathbf{R}_{train}$ | `X_rel[:, 133:145] = X[:, 133:145] * R_train` | **YES** | `scratch/exp9_run_controlled_ablations.py` Line 103 |
| **Feature Normalization** | Training mean and std with $[-4.0, 4.0]$ clipping | `mean_rel`, `std_rel` fitted on $X_{tr,rel}$ | **YES** | Clipped to $[-4.0, 4.0]$; zero-variance protected |
| **Multimodal Head** | Multiclass Logistic Regression ($C=1.0$) on training data | `LogisticRegression(max_iter=1000, C=1.0, random_state=42)` | **YES** | Fitted strictly on $X_{tr,rel,norm}, y_{tr}$ |
| **ROI Quality Prior $Q_i$** | $Q_i = 0.20$ if area ratio $< 0.005$, else $1.0$ | `np.where(X[:, 133] < 0.005, 0.20, 1.0)` | **YES** | Area ratio feature at column 133 |
| **Fusion Weights** | $w_{rad} = 0.50 \times Q_i, w_{deep} = 1.0 - w_{rad}$ | Dynamic log-linear weights | **YES** | Soft-attenuation of radiomics on poor ROIs |
| **Temperature Calibration** | $T_{deep} = 0.967, T_{rad} = 2.763$ | Frozen values from training NLL optimization | **YES** | `scratch/exp9_run_controlled_ablations.py` Line 99 |
| **Consensus Fusion** | $w_{deep} \log(p_{deep}^{cal}) + w_{rad} \log(p_{rad}^{cal})$ | Log-linear geometric consensus ensemble | **YES** | `scratch/exp9_run_controlled_ablations.py` Line 195 |
| **Malignancy Definition** | $P_{vis}(\text{Malignant}) = P(\text{OS}) + P(\text{Ewing}) + P(\text{Chondro})$ | `p_mal_deep = d_raw[0] + d_raw[1] + d_raw[2]` | **YES** | Sum of classes 0, 1, 2 (Correction 3 compliance) |
| **Deep Malignancy Clamp** | Clamp if $P_{vis} \ge 0.80$ and fusion drops by $> 0.05$ | Multiplicative scaling on classes 0..2 | **YES** | `scratch/exp9_run_controlled_ablations.py` Lines 216-224 |
| **Final Class Decision** | Argmax over clamped probabilities | `np.argmax(probs_e_ms, axis=1)` | **YES** | Exact discrete classification decision |

---

## 3. Discrepancy & Equivalence Declaration
- **Discrepancies Found**: ZERO.
- **Confirmation**: The frozen Experiment 9 E-MS candidate implementation in `scratch/exp9_run_controlled_ablations.py` is identical to the specifications in `EXP9_RESULTS.md` and the Experiment 10 protocol.
