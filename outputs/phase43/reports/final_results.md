# OsteoXAI: Master Empirical Results & Audit Tables

> **Freeze Notice:**  
> All results reported here are derived from the frozen OsteoXAI investigational system and authoritative Phase 42 evidence package. No model retraining or sealed-test evaluation was performed during document preparation.

**Authoritative Operational Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Evaluation Date:** September 20, 2026  

---

## 1. Dataset Composition & Development Cohort

Evaluated across the leakage-free Tier A development pool ($N = 3,423$ radiographs across $3,408$ unique patient groups):

| Class Index | Class Name | Category | Radiographs ($N$) | Unique Patient Cohorts | Cohort Share (%) | Locked Test Split Status |
|:---:|:---|:---|:---:|:---:|:---:|:---:|
| `0` | **NORMAL** | Non-Neoplastic | 1,684 | 1,684 | 49.20% | SEALED (390 locked test images intact) |
| `1` | **BENIGN** | Non-Malignant | 1,361 | 1,361 | 39.76% | SEALED (390 locked test images intact) |
| `2` | **OSTEOSARCOMA** | Primary Malignant | 267 | 267 | 7.80% | SEALED (390 locked test images intact) |
| `3` | **EWING** | Primary Malignant | 54 | 47 | 1.58% | SEALED (390 locked test images intact) |
| `4` | **CHONDROSARCOMA**| Primary Malignant | 57 | 49 | 1.66% | SEALED (390 locked test images intact) |
| **TOTAL** | **ALL CLASSES** | **Development Pool**| **3,423** | **3,408** | **100.00%** | **SEALED (Zero reads / evaluations)**|

*(Source: Phase 31 Audit Report, `outputs/phase31/reports/seed_ensemble_results.md`)*

---

## 2. Primary Classification Model Performance

Evaluated pooled out-of-fold (OOF) across all $N = 3,423$ radiographs:

| Architecture / Model Configuration | Accuracy | Balanced Accuracy | Macro-F1 | Weighted-F1 | Malignant Sensitivity | Ewing Recall | Chondrosarcoma Recall |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **5-Seed CNN Ensemble (Authoritative)**| **75.75%** | **72.15%** | **0.6332** | **0.7610** | **90.21%** | **50.00%** | **71.93%** |
| Seed 42 Baseline (H5) | 74.50% | 71.15% | 0.6154 | 0.7496 | 91.27% | 46.30% | 71.93% |
| Seed 1337 Baseline | 74.91% | 72.46% | 0.6260 | 0.7531 | 90.48% | 51.85% | 73.68% |
| Seed 2026 Baseline | 74.96% | 72.64% | 0.6229 | 0.7544 | 90.21% | 53.70% | 73.68% |
| Seed 2027 Baseline | 75.66% | 71.68% | 0.6314 | 0.7604 | 89.95% | 51.85% | 68.42% |
| Seed 2028 Baseline | 75.08% | 72.30% | 0.6265 | 0.7544 | 91.27% | 51.85% | 71.93% |
| 3-Branch High-CNN (0.70/0.10/0.20 Ablation) | 76.45% | 72.23% | 0.6621 | 0.7669 | 88.10% | 50.00% | 71.93% |
| Radiomics-Only MLP (Secondary Analysis) | 51.71% | 47.16% | 0.3589 | 0.5600 | 79.89% | 24.07% | 47.37% |

*(Source: Phase 31 Audit Report, `outputs/phase31/reports/seed_ensemble_results.md`)*

---

## 3. Development Pooled Out-of-Fold Confusion Matrix

Evaluated across all $N = 3,423$ radiographs:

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

### Normalized Confusion Matrix (Row-Normalized by Support)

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

## 4. Secondary Research Risk Aggregation Results

Computed across $N = 378$ total malignant sarcomas in the development pool:
- **Calculation:** $\text{Malignant Risk}_{\text{research}} = P(\text{Osteosarcoma}) + P(\text{Ewing}) + P(\text{Chondrosarcoma})$
- **Total Malignant Sensitivity:** **90.21%** (341 / 378 detected)
- **Malignant $\to$ Benign Under-calls:** 33 cases (8.73%)
- **Malignant $\to$ Normal Under-calls:** 4 cases (1.06%)
- **Benign $\to$ Malignant False Alarms:** 155 cases
- **Normal $\to$ Malignant False Alarms:** 58 cases
- **Mathematical Invariant:** Recomputed across all API endpoints with absolute error $|\Delta| = 7.45 \times 10^{-9} \le 10^{-6}$.

---

## 5. Corrected Standard Grad-CAM Validation Evidence

Evaluated on $N = 300$ plain radiographs across 285 unique patient cohorts:
- **Inter-Seed Agreement (5 Ensemble Seeds):**
  - Cohort Mean Pearson $r$: **0.7772** (95% Bootstrap CI: $[0.7557, 0.7977]$)
  - Cohort Median Pearson $r$: **0.7906**
  - Top-20% Saliency Overlap (IoU): **0.5620** (95% Bootstrap CI: $[0.5439, 0.5808]$)  
    *(Note: Reflects model attribution consistency, NOT lesion localization accuracy)*
  - Canonical Seed 42 vs. 5-Seed Spatial Mean: Pearson $r = \mathbf{0.8998}$ (95% CI: $[0.8859, 0.9126]$)
- **Class-Specific Agreement:**
  - Benign: $r = 0.8526$, IoU = $0.6142$
  - Chondrosarcoma: $r = 0.7925$, IoU = $0.5907$
  - Normal: $r = 0.7890$, IoU = $0.5624$
  - Ewing: $r = 0.7665$, IoU = $0.5537$
  - Osteosarcoma: $r = 0.6854$, IoU = $0.4907$
- **Physical Perturbation Robustness:**
  - Contrast (+20%): $r = 0.9231$
  - Brightness (+20%): $r = 0.9408$
  - Translation (4 px): $r = 0.8124$
  - Horizontal Flip Symmetry: $r = 0.8842$
  - Gaussian Sensor Noise ($\sigma = 0.15$): $r = 0.6124$

*(Source: Phase 35 Evaluation Report, `outputs/phase35/reports/phase35_xai_evaluation_report.md`)*

---

## 6. Image LIME Validation Evidence

- **Fidelity:** Evaluates $N = 120$ superpixel perturbations using a local Ridge surrogate ($\alpha = 1.0$) against the frozen CNN. Mean surrogate $R^2 = \mathbf{0.3137} \ge 0.10$.
- **Stochastic Sensitivity:** When random seed varies (Seed 42 vs. Seed 1337), inter-seed explanation correlation is $r = 0.3194$ (Top-20% IoU = $0.2389$).
- **Deterministic Replication:** With seed fixed, replication correlation is $r = 0.999998$.

*(Source: Phase 39 / 39.1 Audit Reports, `outputs/phase391/reports/phase391_shap_math_audit.md`)*

---

## 7. Sampled KernelSHAP Validation Evidence

- **Coalition Convergence:**
  - $N = 60 \to 120$: Pearson $r = 1.0000$, Spearman $r = 1.0000$, IoU = $1.0000$, $\text{MAD} = 2.5 \times 10^{-5}$
  - $N = 120 \to 240$: Pearson $r = 1.0000$, Spearman $r = 1.0000$, IoU = $1.0000$, $\text{MAD} = 2.1 \times 10^{-5}$
  - $N = 240 \to 480$: Pearson $r = 1.0000$, Spearman $r = 0.9997$, IoU = $1.0000$, $\text{MAD} = 1.67 \times 10^{-4}$
  - $N = 60 \to 480$: Pearson $r = 1.0000$, Spearman $r = 0.9997$, IoU = $1.0000$, $\text{MAD} = 1.82 \times 10^{-4}$
- **Superpixel Granularity Sensitivity ($M \approx 30$ vs. $M \approx 45$):**
  - Pearson $r = 0.5372$, Spearman $r = 0.4950$, Top-20% Mask IoU = $0.3328$.
- **Baseline Reference Sensitivity (Blur vs. Black):**
  - Pearson $r = 0.2969$, Spearman $r = 0.2792$, Top-20% Mask IoU = $0.2199$.
- **Model Randomization Sanity Test:**
  - Pearson $r = 0.0163$, Spearman $r = -0.0066$, Top-20% IoU = $0.2358$. (10 / 10 passed sanity test $r < 0.50$).

*(Source: Phase 39.1 Mathematical Audit Report, `outputs/phase391/reports/phase391_shap_math_audit.md`)*

---

## 8. Standardized Development XAI Comparison

Evaluated under an identical standardized protocol (Gaussian blur reference $\sigma = 6.0$, progressive occlusion from 0% to 50% of salient mass):

| Method | Standardized Deletion AUC (Lower = Better) | Standardized Insertion AUC (Higher = Better) | Median Latency |
|:---|:---:|:---:|:---:|
| **Standard Grad-CAM** | **0.2852** | **0.3410** | **295.2 ms** |
| **Image LIME** | **0.3027** | **0.3551** | **14,952.8 ms** |
| **Sampled KernelSHAP** | **0.2757** | **0.3764** | **18,806.2 ms** |

*Descriptive characterization only: Under this evaluation protocol, measured deletion/insertion metrics differed across methods. No ranking or "winner" is asserted.*

*(Source: Phase 39.1 Mathematical Audit Report, `outputs/phase391/reports/phase391_shap_math_audit.md`)*

---

## 9. Cumulative Automated Engineering Validation

| Validation Suite | Target Scope | Tests Run | Tests Passed | Pass Rate | Source Phase | Status |
|:---|:---|:---:|:---:|:---:|:---:|:---:|
| Phase 41 End-to-End Audit | Full Pipeline, Numerical Parity & API | 16 | 16 | 100.0% | Phase 41 | **PASS** |
| Phase 40 Playwright Browser QA | PACS UI Interactions across 3 Viewports | 21 | 21 | 100.0% | Phase 40 | **PASS** |
| Phase 39 LIME/SHAP Forensic Suite| Mathematical Axioms & Surrogates | 15 | 15 | 100.0% | Phase 39 | **PASS** |
| Phase 37 PACS Frontend Suite | UI Quadrant Delivery & Controls | 10 | 10 | 100.0% | Phase 37 | **PASS** |
| Phase 31 Protected Integrity Audit | Cryptographic Hashes & Leakage Separation| 5 | 5 | 100.0% | Phase 31 | **PASS** |
| **CUMULATIVE PROGRAM TOTAL** | **Entire OsteoXAI Software Platform** | **67** | **67** | **100.0%** | **All Phases**| **PASS** |

*(Crucial Definition: Reflects automated software and numerical testing; does NOT constitute clinical validation).*
