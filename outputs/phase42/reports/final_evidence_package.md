# OsteoXAI: Final Research Evidence Package & Project Documentation Audit

**Project:** OsteoXAI — Explainable Bone Tumor Diagnostic Intelligence System  
**Document Type:** Authoritative Research Evidence Package & Master Reference  
**Operational Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Evaluation Date:** September 20, 2026  
**Audit Phase:** Phase 42 Final Research Evidence & Project Documentation Audit  
**Authoritative Verdict:** `Decision: A — FINAL RESEARCH EVIDENCE PACKAGE COMPLETE`  

---

## 1. Mandatory Investigational Disclosures & Identity

### Project Identity
- **Primary System Name:** OsteoXAI
- **Clinical Domain:** Investigational explainable bone-tumor classification from digital transmission radiographs (X-rays).
- **Research Classification Taxonomy:** Standardized 5-class bone neoplasm taxonomy:
  `[0: NORMAL, 1: BENIGN, 2: OSTEOSARCOMA, 3: EWING, 4: CHONDROSARCOMA]`
- **Legacy System Separation:** The legacy 3-class production classifier (`NORMAL`, `BENIGN`, `MALIGNANT`) remains strictly isolated in `backend/server.py` and `backend/hybrid_classifier.py` on port 8000. It is protected by cryptographic bitwise firewalls and is not replaced by this investigational 5-class platform.

### Regulatory Safety Disclosures
```
+==============================================================================================+
|                               MANDATORY INVESTIGATIONAL DISCLOSURES                          |
+==============================================================================================+
| 1. NOT A MEDICAL DEVICE: OsteoXAI has NOT been evaluated, cleared, or approved by the FDA,  |
|    CE, or any medical regulatory agency. It is strictly prohibited from clinical use.        |
| 2. ZERO DIAGNOSTIC INTENT: Outputs must NOT be used for clinical decision support, triage,   |
|    diagnosis, staging, prognosis, surgical planning, or biopsy targeting.                   |
| 3. POST-HOC HEURISTIC EXPLANATIONS: Saliency and attribution maps (Grad-CAM, LIME, SHAP)    |
|    represent model-specific gradient and perturbation heuristics. They DO NOT delineate      |
|    anatomical tumor margins, pathological boundaries, or histology-confirmed viable tumor.  |
| 4. RESEARCH REPRODUCIBILITY: Designed solely for scientific audit, algorithmic comparison,  |
|    and academic demonstration under controlled laboratory settings.                          |
+==============================================================================================+
```

---

## 2. Complete System Architecture & Pipeline Invariants

The OsteoXAI investigational pipeline enforces strict separation between the forward inference ensemble and the local explanation generation:

```
+----------------------------------------------------------------------------------------------------+
|                                    OSTEOXAI END-TO-END PIPELINE                                    |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|                                       DIGITAL RADIOGRAPH                                           |
|                                                ↓                                                   |
|                                     IMAGE VALIDATION & SANITY                                      |
|                                                ↓                                                   |
|                                          PREPROCESSING                                             |
|                                 (224 × 224 px, ImageNet Norm)                                      |
|                                                ↓                                                   |
|                             25-CHECKPOINT EFFICIENTNET-B0 ENSEMBLE                                 |
|                                   (5 Seeds × 5 Cross-Folds)                                        |
|                                                ↓                                                   |
|                                   5-CLASS PROBABILITIES P(Y=c)                                     |
|                                                ↓                                                   |
|                                   PREDICTED CLASS (Argmax)                                         |
|                                                ↓                                                   |
|                             SECONDARY RESEARCH RISK AGGREGATION                                    |
|                             P(Osteo) + P(Ewing) + P(Chondrosarcoma)                                |
|                                                ↓                                                   |
|                                   TARGET CLASS SELECTION (0..4)                                    |
|                               (Default: Predicted / Counterfactual)                                |
|                                                ↓                                                   |
|                 ┌─────────────────────────────────────────────────────────────┐                    |
|                 │                  MULTI-XAI EXPLANATION ENGINE               │                    |
|                 │                                                             │                    |
|                 │  1. Standard Grad-CAM (Target layer: features[8])          │                    |
|                 │     • Mode A: Seed 42 Fold 0 (Canonical Checkpoint)         │                    |
|                 │     • Mode B: 5-Seed Fold 0 Spatial Mean                    │                    |
|                 │                                                             │                    |
|                 │  2. Image LIME (SLIC K=32, N=120, Ridge alpha=1.0)          │                    |
|                 │     • Scope: Seed 42 Fold 0 Canonical Checkpoint            │                    |
|                 │                                                             │                    |
|                 │  3. Sampled KernelSHAP (SLIC M=30..36, N=120, blur sigma=6)│                    |
|                 │     • Scope: Seed 42 Fold 0 Canonical Checkpoint            │                    |
|                 │     • Efficiency: Post-hoc residual redistribution          │                    |
|                 └─────────────────────────────────────────────────────────────┘                    |
|                                                ↓                                                   |
|                              PACS-STYLE RESEARCH WORKSTATION UI                                    |
|                            (4 Quadrants, Method Tabs, Comparison)                                  |
+----------------------------------------------------------------------------------------------------+
```

### Authoritative Model Scope Rules:
1. **Prediction Scope:** 25-Checkpoint Soft-Voting Ensemble (5 Seeds: 42, 1337, 2026, 2027, 2028 across 5 Stratified Patient Folds). Softmax probabilities are pooled across all 25 checkpoints:
   $$P_{\text{ensemble}}(c) = \frac{1}{25} \sum_{s=1}^5 \sum_{k=0}^4 P_{s, k}(c)$$
2. **Explanation Scope:**
   - **Grad-CAM Mode A:** Seed 42 Fold 0 (Single canonical checkpoint).
   - **Grad-CAM Mode B:** 5-Seed Fold 0 Spatial Mean.
   - **Image LIME:** Seed 42 Fold 0 (Single canonical checkpoint).
   - **Sampled KernelSHAP:** Seed 42 Fold 0 (Single canonical checkpoint).
3. **Scientific Rationale:** Perturbation explainers (LIME, SHAP) evaluate hundreds of coalition states through a concrete neural graph. Evaluating $N=120$ perturbations across 25 distinct models would require $3,000$ forward passes, rendering interactive explanation intractable while obscuring local surrogate fidelity. The UI explicitly discloses: *"Explanation: Seed 42 Fold 0 | Prediction: 25-Checkpoint Soft-Vote Ensemble"*.

---

## 3. Dataset Evidence Audit

All experimental results are established on the leakage-free Tier A development pool. The locked test set remains **strictly sealed**.

### Development Cohort Breakdown ($N = 3,423$)

| Class Index | Diagnostic Class | Category | Radiographs ($N$) | Unique Patient Groups | Stratification % | Locked Test Set Status |
|:---:|:---|:---|:---:|:---:|:---:|:---:|
| `0` | **NORMAL** | Non-Neoplastic | 1,684 | 1,684 | 49.20% | SEALED (390 locked test images) |
| `1` | **BENIGN** | Non-Malignant | 1,361 | 1,361 | 39.76% | SEALED (390 locked test images) |
| `2` | **OSTEOSARCOMA** | Primary Malignant | 267 | 267 | 7.80% | SEALED (390 locked test images) |
| `3` | **EWING** | Primary Malignant | 54 | 47 | 1.58% | SEALED (390 locked test images) |
| `4` | **CHONDROSARCOMA**| Primary Malignant | 57 | 49 | 1.66% | SEALED (390 locked test images) |
| **TOTAL** | **DEVELOPMENT POOL** | **All 5 Classes** | **3,423** | **3,408** | **100.00%** | **SEALED (Zero reads / evaluations)**|

*(Source: Phase 31 Audit Report, `outputs/phase31/reports/seed_ensemble_results.md`)*

### Rigorous Cross-Validation Protocol:
- **Partitioning:** `StratifiedGroupKFold` ($K = 5$, random seed = 42).
- **Patient Grouping:** All images from the same patient are constrained to the same fold. Zero patient leakage across folds ($\text{Leakage} = 0$).
- **Fold Distribution:**
  - Fold 0: 685 images, 681 patient groups
  - Fold 1: 685 images, 682 patient groups
  - Fold 2: 685 images, 683 patient groups
  - Fold 3: 684 images, 681 patient groups
  - Fold 4: 684 images, 681 patient groups
- **Rare-Class Safeguards:** Ewing Sarcoma ($N=54$) and Chondrosarcoma ($N=57$) cases were strictly excluded from MixUp and CutMix convex blending during training to preserve uncorrupted morphology.

---

## 4. Final Model Performance Evidence

The primary research classifier is the 5-seed CNN soft-voting ensemble evaluated strictly out-of-fold (OOF) across all $N=3,423$ Tier A development radiographs.

### Primary Benchmark Results

| Metric | 5-Seed Ensemble (Authoritative) | Seed 42 Baseline | Seed 1337 | Seed 2026 | Seed 2027 | Seed 2028 |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Accuracy** | **75.75%** | 74.50% | 74.91% | 74.96% | 75.66% | 75.08% |
| **Balanced Accuracy** | **72.15%** | 71.15% | 72.46% | 72.64% | 71.68% | 72.30% |
| **Macro-F1** | **0.6332** | 0.6154 | 0.6260 | 0.6229 | 0.6314 | 0.6265 |
| **Weighted-F1** | **0.7610** | 0.7496 | 0.7531 | 0.7544 | 0.7604 | 0.7544 |
| **Malignant Sensitivity** | **90.21%** | 91.27% | 90.48% | 90.21% | 89.95% | 91.27% |
| **Ewing Recall** | **50.00%** | 46.30% | 51.85% | 53.70% | 51.85% | 51.85% |
| **Chondrosarcoma Recall** | **71.93%** | 71.93% | 73.68% | 73.68% | 68.42% | 71.93% |

*(Source: Phase 31 Audit Report, `outputs/phase31/reports/seed_ensemble_results.md`)*

### Fold-Level Ensemble Stability ($K = 5$)
- Accuracy: $75.75\% \pm 0.72\%$ (Range: $74.45\%\text{--}76.46\%$)
- Balanced Accuracy: $72.20\% \pm 3.95\%$ (Range: $66.22\%\text{--}76.54\%$)
- Macro-F1: $0.6329 \pm 0.0279$ (Range: $0.6012\text{--}0.6836$)
- Weighted-F1: $0.7609 \pm 0.0074$ (Range: $0.7493\text{--}0.7702$)
- Malignant Sensitivity: $90.18\% \pm 3.14\%$ (Range: $86.67\%\text{--}96.10\%$)

---

## 5. Authoritative 5-Class Confusion Matrix

Evaluated pooled out-of-fold across all $N=3,423$ radiographs:

### Raw Counts Confusion Matrix

```
                      PREDICTED CLASS
             Normal    Benign     Osteo     Ewing   Chondro  |  Support   Recall (%)
  Normal       1365       261        20        20        18  |     1684       81.06%
  Benign        287       919        81        37        37  |     1361       67.52%
TRUE   Osteo          3        19       241         4         0  |      267       90.26%
CLASS  Ewing          0         8         5        27        14  |       54       50.00%
  Chondro       1         6         1         8        41  |       57       71.93%
-------------------------------------------------------------+-----------------------
  Total Pred   1656      1213       348        96       110  |     3423       75.75%
  Precision  82.43%    75.76%    69.25%    28.12%    37.27%  |
```

### Normalized Confusion Matrix (Row-Normalized by True Class Support)

```
                      PREDICTED CLASS
             Normal    Benign     Osteo     Ewing   Chondro
  Normal     0.8106    0.1550    0.0119    0.0119    0.0107
  Benign     0.2109    0.6752    0.0595    0.0272    0.0272
TRUE   Osteo     0.0112    0.0712    0.9026    0.0150    0.0000
CLASS  Ewing     0.0000    0.1481    0.0926    0.5000    0.2593
  Chondro    0.0175    0.1053    0.0175    0.1404    0.7193
```

*(Source: Phase 31 Audit Report, `outputs/phase31/reports/seed_ensemble_results.md`)*

---

## 6. Secondary Malignant Risk Aggregation Evidence

OsteoXAI provides a secondary research calculation aggregating the probabilities of all three malignant sarcoma categories:
$$\text{Malignant Risk}_{\text{research}} = P(\text{OSTEOSARCOMA}) + P(\text{EWING}) + P(\text{CHONDROSARCOMA})$$

### Empirical Malignancy Detection Metrics (Development Pool, $N = 378$ Malignant Cases)
- **Total Malignant Sensitivity:** **90.21%** (341 of 378 detected)
- **Malignant $\to$ Benign Under-calls:** 33 cases (8.73%)
- **Malignant $\to$ Normal Misses:** 4 cases (1.06%)
- **Benign $\to$ Malignant False Alarms:** 155 cases
- **Normal $\to$ Malignant False Alarms:** 58 cases
- **Mathematical Invariant:** Recomputed across all API endpoints with absolute error $|\Delta| = 7.45 \times 10^{-9} \le 10^{-6}$.
- **Terminology Mandate:** Strictly designated as **"SECONDARY RESEARCH RISK AGGREGATION"**. It must **never** be described as clinical cancer risk, patient prognosis, or biopsy urgency.

---

## 7. Grad-CAM Evidence & Forensic Validation

### Algorithmic Evolution & Correction
- **Legacy Engine (`backend/gradcam_pp.py`):** Failed sanity checks in Phase 34 because it truncated negative gradients ($\text{relu}(g)$) before channel weighting and applied a wide spatial Gaussian smoothing blur. This caused class-target disambiguation to collapse ($r > 0.91$ across distinct classes).
- **Corrected Engine (`backend/investigational_5class/xai_gradcam.py`):**
  - Targets the final convolutional layer: `model.features[8]`.
  - Preserves negative gradients during channel-weight averaging: $\alpha_k^c = \frac{1}{Z} \sum_i \sum_j \frac{\partial Y^c}{\partial A_{i, j}^k}$.
  - Applies ReLU rectification strictly to the combined weighted feature map: $L_{\text{Grad-CAM}}^c = \text{ReLU}\left(\sum_k \alpha_k^c A^k\right)$.
  - Uses pure bilinear interpolation ($224 \times 224$); eliminates artificial Gaussian smoothing.
  - Passes 11/11 sanity checks including parameter randomization and class disambiguation.

### Phase 35 Empirical Validation ($N = 300$ Radiographs across 285 Patient Groups)
- **Overall Inter-Seed Correlation:** Mean Pearson $r = \mathbf{0.7772}$ (95% Bootstrap CI: $[0.7557, 0.7977]$); Median $r = \mathbf{0.7906}$.
- **Top-20% Saliency Overlap:** Mean IoU = $\mathbf{0.5620}$ (95% Bootstrap CI: $[0.5439, 0.5808]$).  
  *(Crucial Note: This measures model attribution consistency, NOT anatomical tumor boundary accuracy).*
- **Canonical Seed 42 vs. 5-Seed Spatial Mean:** Pearson $r = \mathbf{0.8998}$ (95% Bootstrap CI: $[0.8859, 0.9126]$).
- **Class-Specific Agreement:**
  - Benign: $r = 0.8526$, IoU = $0.6142$
  - Chondrosarcoma: $r = 0.7925$, IoU = $0.5907$
  - Normal: $r = 0.7890$, IoU = $0.5624$
  - Ewing: $r = 0.7665$, IoU = $0.5537$
  - Osteosarcoma: $r = 0.6854$, IoU = $0.4907$ (Heterogeneity across lytic and sclerotic lesions lowers agreement)
- **Perturbation Robustness:**
  - Contrast (+20%): $r = 0.9231$
  - Brightness (+20%): $r = 0.9408$
  - Small Translation (4 px): $r = 0.8124$
  - Bilateral Symmetry Flip: $r = 0.8842$
  - Gaussian Noise ($\sigma = 0.15$): $r = 0.6124$
- **Target Disambiguation:** 10/10 class pairs exhibit distinct spatial focus (e.g., Osteosarcoma vs. Chondrosarcoma $r = -0.0232$; Ewing vs. Chondrosarcoma $r = -0.1909$).

---

## 8. LIME Evidence & Forensic Validation

### Algorithmic Architecture
- **Methodology:** Interpretable local linear surrogate model operating directly in the image domain.
- **Segmentation:** SLIC (Simple Linear Iterative Clustering) partitions the $224 \times 224$ image into $K \approx 32$ contiguous superpixels.
- **Perturbation:** Perturbation vectors $z' \in \{0, 1\}^K$ toggle superpixel presence; inactive superpixels receive blurred radiograph baseline values ($\sigma = 8.0$) to avoid non-physical edge ringing artifacts.
- **Surrogate:** Weighted Ridge regression ($\alpha = 1.0$) with exponential cosine distance weighting:
  $$\pi(z') = \exp\left(-\frac{D_{\text{cosine}}(z', \mathbf{1})^2}{\sigma^2}\right)$$
- **Fidelity:** Evaluates $N = 120$ perturbations against the frozen CNN. Mean surrogate $R^2 = \mathbf{0.3137} \ge 0.10$.
- **Historical Rectification:** The historical "0% accuracy" framing was formally rejected; LIME is an explanatory surrogate, not a classification model.
- **Stochasticity Limitation:** When the random seed varies (Seed 42 vs. Seed 1337), inter-seed explanation correlation is $r = 0.3194$ (IoU = $0.2389$), reflecting sensitivity to random perturbation sampling.

---

## 9. Sampled KernelSHAP Evidence & Mathematical Audit

### Authoritative Designation
The method is strictly designated as:
> **"Sampled KernelSHAP-style superpixel attribution"**  
*(Terms such as "Exact SHAP", "Exact Shapley", or "Exact Enumeration" are formally retracted).*

### Mathematical Architecture
- **Coalition Space:** For $M \approx 30\text{--}36$ superpixels, the complete coalition space is $2^M > 10^9$ states. Exact enumeration is computationally impossible in interactive contexts.
- **Sampling Budget:** Evaluates $N = 120$ coalitions (benchmarked across $N \in [60, 120, 240, 480]$).
- **Extreme Coalitions:** Deterministically includes base coalition ($z = \mathbf{0}$, baseline blur), full coalition ($z = \mathbf{1}$, original image), leave-one-in ($|z|=1$), and leave-one-out ($|z|=M-1$).
- **Kernel Weights:** Exact Shapley kernel formulation:
  $$\Omega(z') = \frac{M - 1}{\binom{M}{|z'|} |z'| (M - |z'|)}, \quad \Omega(\mathbf{0}) = \Omega(\mathbf{1}) = 10^6$$
- **Efficiency Enforcement:** Post-hoc additive residual redistribution:
  $$\Delta f = f(x) - f(x_{\text{baseline}}), \quad \phi_{c, i} = \text{raw\_phi}_i + \frac{\Delta f - \sum \text{raw\_phi}}{M}$$
  Residual efficiency error is $< 10^{-16}$.

### Phase 39.1 Mathematical Audit Findings ($N = 10$ Cases)
1. **Coalition Convergence:**
   - $N = 60 \to 120$: Pearson $r = 1.0000$, Spearman $r = 1.0000$, Top-20% IoU = $1.0000$, $\text{MAD} = 2.5 \times 10^{-5}$
   - $N = 120 \to 240$: Pearson $r = 1.0000$, Spearman $r = 1.0000$, Top-20% IoU = $1.0000$, $\text{MAD} = 2.1 \times 10^{-5}$
   - $N = 240 \to 480$: Pearson $r = 1.0000$, Spearman $r = 0.9997$, Top-20% IoU = $1.0000$, $\text{MAD} = 1.67 \times 10^{-4}$
   - $N = 60 \to 480$: Pearson $r = 1.0000$, Spearman $r = 0.9997$, Top-20% IoU = $1.0000$, $\text{MAD} = 1.82 \times 10^{-4}$
2. **Superpixel Granularity Sensitivity ($M \approx 30$ vs. $M \approx 45$):**
   - Pearson $r = \mathbf{0.5372}$, Spearman $r = \mathbf{0.4950}$, Top-20% Mask IoU = $\mathbf{0.3328}$.
   - Attributions are quantitatively sensitive to superpixel boundary tessellation.
3. **Baseline Reference Sensitivity (Blur vs. Black):**
   - Pearson $r = \mathbf{0.2969}$, Spearman $r = \mathbf{0.2792}$, Top-20% Mask IoU = $\mathbf{0.2199}$.
   - Black baselines introduce unnatural edge contrast; Gaussian blur ($\sigma=6.0$) is the scientifically preferred baseline.
4. **Model Parameter Randomization Sanity Test:**
   - Pearson $r = \mathbf{0.0163}$, Spearman $r = \mathbf{-0.0066}$, Top-20% IoU = $\mathbf{0.2358}$.
   - 10 / 10 cases passed the Adebayo sanity test ($r < 0.50$). Confirms attribution reflects learned parameters.

---

## 10. Authoritative Standardized XAI Comparison

To ensure an unbiassed, scientifically valid comparison, all three XAI methods were benchmarked using an identical standardized perturbation protocol (local Gaussian blur baseline $\sigma = 6.0$, progressive occlusion from 0% to 50% of ranked salient mass):

| XAI Method | Standardized Deletion AUC (Lower = More Faithful) | Standardized Insertion AUC (Higher = More Faithful) | Execution Latency (Median) | Algorithmic Paradigm |
|:---|:---:|:---:|:---:|:---|
| **Standard Grad-CAM** | **0.2852** | **0.3410** | **295.2 ms** | Gradient-weighted convolutional feature activation |
| **Image LIME** | **0.3027** | **0.3551** | **14,952.8 ms** | Local interpretable linear surrogate over superpixels |
| **Sampled KernelSHAP** | **0.2757** | **0.3764** | **18,806.2 ms** | Shapley-weighted coalition regression with post-hoc efficiency |

### Scientific Interpretation Policy:
- **No Ranking Rule:** OsteoXAI does **not** declare any method as "best" or "the winner".
- **Descriptive Reporting:** Under the standardized Phase 39.1 evaluation protocol, the measured deletion/insertion metrics differed across methods. Grad-CAM provides sub-second execution suited for rapid exploratory triage; LIME offers interpretable linear coefficients; KernelSHAP provides cooperative game-theoretic coalition weighting with post-hoc efficiency.

---

## 11. Radiomics & Multimodal Ablation Evidence

During development (Phase 31), multimodal architectures incorporating 28 Pyradiomics features (shape, first-order statistics, GLCM texture) were benchmarked against the deep CNN ensemble:

### Multimodal Investigation Summary (Tier A Pooled OOF, $N = 3,423$)

| Configuration | Architecture Details | Accuracy | Balanced Accuracy | Macro-F1 | Weighted-F1 | Malignant Sensitivity |
|:---|:---|:---:|:---:|:---:|:---:|:---:|
| **Primary Research Model** | **5-Seed CNN Ensemble (25 Checkpoints)** | **75.75%** | **72.15%** | **0.6332** | **0.7610** | **90.21%** |
| Multimodal Fusion High-CNN | 0.70 CNN + 0.10 Radiomics + 0.20 Fusion | 76.45% | 72.23% | 0.6621 | 0.7669 | 88.10% |
| Multimodal Fusion Preregistered | 0.50 CNN + 0.20 Radiomics + 0.30 Fusion | 75.93% | 69.75% | 0.6668 | 0.7612 | 83.60% |
| Multimodal Fusion Equal-Weight | 0.33 CNN + 0.33 Radiomics + 0.33 Fusion | 74.61% | 66.01% | 0.6417 | 0.7487 | 77.78% |
| Radiomics-Only MLP | 28 PyRadiomics Features (MLP Head) | 51.71% | 47.16% | 0.3589 | 0.5600 | 79.89% |

### Strategic Scientific Determination:
- Radiomics-only classification yielded an unacceptable drop in accuracy ($51.71\%$) and balanced accuracy ($47.16\%$).
- While high-CNN multimodal fusion achieved marginal numerical variance (+0.70% accuracy, -2.11% malignant sensitivity), radiomics extraction requires manual or semi-automatic lesion segmentation, which is impractical in automated plain radiograph workflows.
- **Architectural Policy:** The 5-seed CNN ensemble was established as the authoritative primary classifier. Radiomics is retained strictly for secondary exploratory research.

---

## 12. Complete Engineering Validation Matrix

Automated system validation tests executed across development phases:

| Phase | Description | Test Suite Script | Test Count | Passed | Pass Rate | Status |
|:---:|:---|:---|:---:|:---:|:---:|:---:|
| **Phase 41** | Comprehensive End-to-End System Audit | `test_end_to_end_validation.py` | 16 | 16 | 100.0% | **PASS** |
| **Phase 40** | Multi-XAI Playwright Browser QA Suite | `run_multi_xai_browser_qa.py` | 21 | 21 | 100.0% | **PASS** |
| **Phase 39** | LIME / SHAP Forensic Algorithmic Suite | `test_lime_shap.py` | 15 | 15 | 100.0% | **PASS** |
| **Phase 37** | PACS Investigational UI Verification | `test_pacs_frontend.py` | 10 | 10 | 100.0% | **PASS** |
| **Phase 31** | Protected Integrity & Split Leakage Audit | `verify_phase31_integrity.py` | 5 | 5 | 100.0% | **PASS** |
| **ALL** | **Cumulative Automated Research Validation**| **All Suites** | **67** | **67** | **100.0%** | **PASS** |

*(Crucial Definition: This reflects automated software and numerical validation; it does NOT constitute clinical validation).*

---

## 13. Comprehensive Project Limitations

The following 15 scientific and clinical limitations are formally documented:
1. **Investigational Prototype Only:** The system is an investigational research tool and has not received regulatory approval (FDA, CE) as a medical device.
2. **Zero Clinical Diagnostic Validation:** The system has not been evaluated in prospective clinical trials or paired diagnostic studies.
3. **Development Dataset Representativeness:** Retrospective radiograph collections exhibit distribution shifts, varying exposure protocols, and hospital-specific artifacts not representative of universal patient populations.
4. **Rare Sarcoma Sample Scarcity:** Ewing Sarcoma ($N=54$) and Chondrosarcoma ($N=57$) remain heavily constrained, limiting statistical power.
5. **Ewing Sarcoma Recall Disparity:** Ewing Sarcoma sensitivity is $50.00\%$, substantially lower than common-class performance (Osteosarcoma $90.26\%$, Normal $81.06\%$).
6. **No Tumor Localization Standard:** Visual heatmaps represent neural activation correlations; they do not delineate histological tumor boundaries or viable tumor tissue.
7. **Absence of Ground-Truth Lesion Masks:** No independent radiologist-drawn bounding box or contour reference standard was available for pointing-game evaluation.
8. **LIME Stochastic Sensitivity:** LIME's perturbation sampling causes spatial variance across differing random seeds ($r \approx 0.32$).
9. **KernelSHAP Approximative Nature:** Evaluates $N=120$ coalitions out of $> 10^9$ combinations; it is an approximation, not an exact Shapley computation.
10. **SHAP Superpixel Dependency:** Attribution boundaries quantitatively shift with superpixel tessellation granularity ($r \approx 0.54$ between $M=30$ and $M=45$).
11. **SHAP Baseline Dependency:** Saliency patterns depend strongly on reference image choice ($r \approx 0.30$ between blur and black baselines).
12. **Model Scope Asymmetry:** Saliency maps explain a single canonical checkpoint (Seed 42 Fold 0), whereas predictions reflect a 25-checkpoint ensemble.
13. **Secondary Risk Caveat:** The malignant risk sum is an uncalibrated research aggregation, not a clinical risk score.
14. **Lack of Prospective Testing:** All evaluations were performed retrospectively; real-time clinical workflows have not been tested.
15. **Lack of Multi-Center Generalization:** Multi-center cross-validation across diverse healthcare systems has not been conducted.

---

## 14. Final Claims Audit

```
+----------------------------------------------------------------------------------------------------+
|                                         CLAIMS AUDIT MATRIX                                        |
+----------------------------------------------------------------------------------------------------+
| A. CLAIMS WE CAN SAFELY MAKE                                                                       |
| -------------------------------------------------------------------------------------------------- |
| 1. "OsteoXAI is an investigational software prototype for 5-class bone tumor research."           |
| 2. "The system uses a 25-checkpoint soft-voting EfficientNet-B0 ensemble for inference."          |
| 3. "The PACS interface provides interactive access to Grad-CAM, LIME, and KernelSHAP."            |
| 4. "The pipeline enforces strict patient-level separation across 3,408 unique patient groups."    |
| 5. "Standard Grad-CAM was evaluated independently across 300 radiographs."                         |
| 6. "Image LIME evaluates local Ridge surrogates on perturbed superpixels (mean R2 = 0.3137)."     |
| 7. "Sampled KernelSHAP was mathematically audited and passes parameter randomization sanity."      |
| 8. "The software platform passed 67/67 automated engineering and regression validation tests."     |
|                                                                                                    |
| B. CLAIMS WE MUST NOT MAKE                                                                         |
| -------------------------------------------------------------------------------------------------- |
| 1. "Diagnoses bone cancer or provides clinical diagnostic recommendations."                       |
| 2. "Detects bone tumors with clinical accuracy or replaces specialist radiologists."              |
| 3. "Delineates anatomical tumor margins, lesions, or surgical resection boundaries."              |
| 4. "Identifies viable tumor versus necrotic tissue or guides biopsy needle placement."             |
| 5. "Produces exact Shapley values or provably exact SHAP attributions."                           |
| 6. "Proves that SHAP (or any single XAI method) is universally superior or 'the best'."          |
| 7. "Establishes clinical readiness, medical device clearance, or prospective validation."          |
+----------------------------------------------------------------------------------------------------+
```

---

## 15. Final Scientific Abstract

> **OsteoXAI: An Investigational System for Multi-Class Bone Tumor Classification and Explainable Radiographic Attribution**  
> Plain transmission radiography remains the first-line imaging modality for suspected bone neoplasms, yet radiographic interpretation is complicated by overlapping lytic and sclerotic morphologies, rare tumor prevalence, and the black-box nature of deep neural networks. In this work, we present OsteoXAI, an investigational research system designed for five-class bone tumor analysis (`NORMAL`, `BENIGN`, `OSTEOSARCOMA`, `EWING SARCOMA`, `CHONDROSARCOMA`). The primary predictive engine employs a 25-checkpoint soft-voting ensemble of EfficientNet-B0 backbones trained with patient-level stratification across 3,408 unique patient cohorts ($N = 3,423$ radiographs). In pooled out-of-fold cross-validation, the ensemble achieved an overall accuracy of 75.75%, balanced accuracy of 72.15%, macro-F1 of 0.6332, weighted-F1 of 0.7610, and an aggregate secondary malignant sensitivity of 90.21%, with individual class recalls of 81.06% (Normal), 67.52% (Benign), 90.26% (Osteosarcoma), 50.00% (Ewing), and 71.93% (Chondrosarcoma). To explore neural decision dynamics, OsteoXAI integrates a multi-method XAI suite comprising corrected Standard Grad-CAM, Image LIME, and Sampled KernelSHAP-style attribution within a PACS-style web research workstation. Saliency maps were systematically evaluated for inter-seed stability ($r = 0.7772$ for Grad-CAM), coalition convergence ($r = 1.0000$), model parameter randomization sanity, and standardized deletion/insertion dynamics. All visual attributions represent model-specific heuristics rather than anatomical tumor boundaries. OsteoXAI is strictly an investigational prototype and is not approved for clinical diagnostic use.

---

## 16. Final Authoritative Decision Block

```text
============================================================
PHASE42_FINAL_RESEARCH_EVIDENCE_PACKAGE_COMPLETE
============================================================
Decision: A (FINAL RESEARCH EVIDENCE PACKAGE COMPLETE)
Dataset_Evidence: PASS
Model_Evidence: PASS
Performance_Evidence: PASS
Confusion_Matrix: PASS
GradCAM_Evidence: PASS
LIME_Evidence: PASS
KernelSHAP_Evidence: PASS
XAI_Comparison: PASS
Ablation_Evidence: PASS
Engineering_Validation: PASS
Limitations: PASS
Claims_Audit: PASS
Demo_Script: PASS
Viva_Material: PASS
Report_Outline: PASS
PPT_Outline: PASS
Evidence_Traceability: PASS

LOCKED_TEST: SEALED
PRODUCTION_FIREWALL: INTACT

STATUS:
INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY
============================================================
```
