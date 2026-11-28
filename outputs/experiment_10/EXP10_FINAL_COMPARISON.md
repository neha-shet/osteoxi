# Experiment 10 — Locked Test Confirmation

## 1. Objective
The objective of Experiment 10 was to conduct a definitive, single-pass confirmation evaluation of the frozen **Experiment 9 E-MS candidate** (Reliability-Weighted Radiomics + ROI Quality Gating + Training-Calibrated Temperature Scaling + Deep Malignancy Safety Clamp) against the untouched **Production Baseline** on the **LOCKED TEST SET** (`outputs/splits/test_split_LOCKED.csv` and `outputs/cache/features_test_locked.npz`).

This was strictly a confirmation evaluation. All parameters, weights, scaling temperatures, and reliability vectors remained completely frozen from Experiment 9. Zero post-hoc tuning, threshold tweaking, or hyperparameter searching was permitted.

---

## 2. Data Protection Verification
Throughout Experiment 10, all protected assets remained byte-for-byte unchanged:
- `outputs/splits/test_split_LOCKED.csv`: SHA-256 `b9113953...` (Unmodified, 28,512 bytes)
- `outputs/cache/features_test_locked.npz`: SHA-256 `d87e1392...` (Unmodified, 215,071 bytes)
- `backend/weights/bone_tumor_efficientnet.pth`: SHA-256 `aef6822e...` (Unmodified, 40,903,085 bytes)
- `backend/hybrid_classifier.py`: SHA-256 `46f3eb53...` (Unmodified, 26,145 bytes)

Single-pass inference guards enforced that exactly 390 cases were evaluated by each model, with zero duplicate inferences and zero skipped cases. All probability vectors were validated to sum to $1.0000 \pm 10^{-6}$ with zero NaN or infinite values.

---

## 3. Model Versions and Cryptographic Hashes
- **Python Version:** 3.14.6
- **PyTorch Version:** 2.13.0+cpu
- **NumPy Version:** 2.5.1
- **scikit-learn Version:** 1.9.0
- **Production Baseline Checkpoint SHA-256:** `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90`
- **Production Classifier SHA-256:** `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c`
- **Locked Test CSV SHA-256:** `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b`
- **Locked Test NPZ SHA-256:** `d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842`

---

## 4. Locked Test Dataset Composition
The locked test split comprises exactly $N_{test} = 390$ cases:
- **Osteosarcoma (Class 0):** 30 cases (7.69%)
- **Ewing's Sarcoma (Class 1):** 3 cases (0.77%)
- **Chondrosarcoma (Class 2):** 2 cases (0.51%)
- **Benign Bone Lesion (Class 3):** 160 cases (41.03%)
- **Normal Bone (Class 4):** 195 cases (50.00%)
- **Total Malignant Sarcomas:** 35 cases (8.97%)
- **Total Tumors (Classes 0..3):** 195 cases (50.00%)
- **Total Normal Bone:** 195 cases (50.00%)

---

## 5. Implementation Reconciliation
Both pipelines were mathematically audited prior to locked-test inference (`EXP9_IMPLEMENTATION_RECONCILIATION.md` and `BASELINE_IMPLEMENTATION_RECONCILIATION.md`):
- **Production Baseline:** 145D multimodal concatenation (128D embedding + 5D deep probs $\times 2.0$ + 12 oncology radiomics), normalized by production parameters, followed by the linear classifier, geometric consensus ensemble, and active ad-hoc normal anchoring rule (`if p_norm >= 0.50 and p_norm >= p_ben: log_probs[4] += 1.5`).
- **Experiment 9 E-MS:** 145D vector with training-derived reliability attenuation ($\\mathbf{r} \\odot \\mathbf{R}_{train}$), zeroing out degenerate `periosteal_reaction_score` ($R=0.0000$), normalized by training parameters, classified via logistic regression, ROI quality gated ($Q_i$), temperature scaled ($T_{deep}=0.967, T_{rad}=2.763$), and clamped via the Deep Malignancy Safety Clamp ($P_{vision}(\\text{Malignant}) \ge 0.80$).

---

## 6. Primary Results

The locked-test evaluation produced the following empirical comparison across all 390 unseen cases:

| Metric | Production Baseline | Experiment 9 E-MS | Difference ($\\Delta$) | Empirical Advantage |
| :--- | :---: | :---: | :---: | :--- |
| **Osteosarcoma Recall (Priority #1)** | **90.00% (27/30)** | **83.33% (25/30)** | **-6.67% (-2 OS cases)** | **Production Baseline** |
| **Malignant Sarcoma Sensitivity** | **94.29% (33/35)** | **85.71% (30/35)** | **-8.58% (-3 sarcomas)** | **Production Baseline** |
| **Overall Tumor Sensitivity** | **85.13% (166/195)** | **85.13% (166/195)** | **0.00% (Exact tie)** | **TIE** |
| **Tumor → Normal Misses** | **29** | **29** | **0 (Exact tie)** | **TIE** |
| **Normal Specificity** | **71.79% (140/195)** | **68.72% (134/195)** | **-3.07% (-6 normals)** | **Production Baseline** |
| **Normal → Tumor False Alarms** | **55** | **61** | **+6 false alarms** | **Production Baseline** |
| **Macro-F1 Score** | **0.6695** | **0.6808** | **+0.0113** | **Experiment 9 E-MS** |
| **Weighted-F1 Score** | **0.7307** | **0.7142** | **-0.0165** | **Production Baseline** |
| **Balanced Accuracy** | **86.23%** | **84.54%** | **-1.69%** | **Production Baseline** |
| **Overall Accuracy** | **72.56%** | **71.03%** | **-1.53%** | **Production Baseline** |
| **Expected Calibration Error (ECE)** | **0.1499** | **0.0133** | **-0.1366 (-91.1%)** | **Experiment 9 E-MS** |
| **Brier Score** | **0.4434** | **0.3821** | **-0.0613 (-13.8%)** | **Experiment 9 E-MS** |
| **Mean Confidence** | **86.40%** | **71.35%** | **-15.05%** | **Experiment 9 E-MS (Softened)** |

---

## 7. Per-Class Results

| Class Name | Support | Baseline Precision | Baseline Recall | Baseline F1 | E-MS Precision | E-MS Recall | E-MS F1 | Net Recall Shift |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Osteosarcoma** | 30 | 49.09% | **90.00% (27/30)** | 0.6353 | **51.02%** | **83.33% (25/30)** | 0.6329 | **-6.67% (Degraded)** |
| **Ewing's Sarcoma** | 3 | 50.00% | **100.00% (3/3)** | 0.6667 | 50.00% | **100.00% (3/3)** | 0.6667 | 0.00% (Tie) |
| **Chondrosarcoma** | 2 | 40.00% | **100.00% (2/2)** | 0.5714 | **50.00%** | **100.00% (2/2)** | **0.6667** | 0.00% (Tie) |
| **Benign Bone Lesion** | 160 | **71.61%** | 69.38% (111/160) | **0.7048** | 67.26% | **70.62% (113/160)** | 0.6890 | +1.24% (Slight gain) |
| **Normal Bone** | 195 | **82.84%** | **71.79% (140/195)** | **0.7692** | 82.21% | 68.72% (134/195) | 0.7486 | **-3.07% (Degraded)** |

---

## 8. Confusion Matrix Comparison

### Production Baseline Confusion Matrix ($N=390$):
```
True \ Pred      OS    Ewing   Chondro  Benign  Normal   Total
OS (0)           27       0        0       3       0       30
Ewing (1)         0       3        0       0       0        3
Chondro (2)       0       0        2       0       0        2
Benign (3)       15       3        2     111      29      160
Normal (4)       13       0        1      41     140      195
Total Pred       55       6        5     155     169      390
```

### Experiment 9 E-MS Confusion Matrix ($N=390$):
```
True \ Pred      OS    Ewing   Chondro  Benign  Normal   Total
OS (0)           25       0        0       5       0       30
Ewing (1)         0       3        0       0       0        3
Chondro (2)       0       0        2       0       0        2
Benign (3)       14       3        1     113      29      160
Normal (4)       10       0        1      50     134      195
Total Pred       49       6        4     168     163      390
```

---

## 9. Osteosarcoma Protection Audit
- **Audit Deliverable:** `outputs/experiment_10/LOCKED_TEST_FORENSIC_OS.md`
- **Result:** [CONFIRMED]
  - Production Baseline achieved **90.00% OS recall (27/30 correct)**.
  - Experiment 9 E-MS achieved **83.33% OS recall (25/30 correct)**.
  - E-MS **introduced 2 new false-negative Osteosarcoma misses**: `IMG001458.png` and `IMG000226.png`.
  - Both cases were correctly diagnosed as Osteosarcoma by the Production Baseline, but downgraded to Benign Bone Lesion by E-MS.
  - E-MS recovered **0** baseline misses.
  - Under the clinical evaluation hierarchy, degrading Osteosarcoma sensitivity is unacceptable.

---

## 10. Tumor → Normal Forensic Analysis
- **Audit Deliverable:** `outputs/experiment_10/LOCKED_TEST_TUMOR_NORMAL_FORENSIC.md`
- **Result:** [CONFIRMED]
  - Both systems produced **exactly 29 Tumor → Normal misses** (14.87% of all tumors).
  - Transition analysis revealed 22 retained shared misses, 7 misses recovered by E-MS, and 7 new misses introduced by E-MS.
  - E-MS demonstrated **zero net reduction** in Tumor → Normal false negatives.

---

## 11. Benign ↔ Normal Analysis
- **Audit Deliverable:** `outputs/experiment_10/LOCKED_TEST_BENIGN_NORMAL_FORENSIC.md`
- **Result:** [CONFIRMED]
  - Benign → Normal misses were identical across both systems: **29 / 160 (18.13%)**.
  - Normal → Benign false alarms increased under E-MS: **50 / 195 (25.64%)** vs **41 / 195 (21.03%)** in Baseline (+9 additional false alarms).
  - Without the ad-hoc normal anchoring rule, E-MS suffered greater cross-talk from healthy cortical disruption scores triggering benign classifications.

---

## 12. Rare-Class Analysis
- **Ewing's Sarcoma ($N=3$):** Both systems achieved **100.00% recall (3/3)**, 50.00% precision, and 0.6667 F1.
- **Chondrosarcoma ($N=2$):** Both systems achieved **100.00% recall (2/2)**; E-MS achieved higher precision (50.00% vs 40.00%) and F1 (0.6667 vs 0.5714) due to 1 fewer false positive.
- [CONFIRMED] Rare-class performance in this locked cohort was preserved, but small sample sizes ($N=3, N=2$) limit statistical generalizability.

---

## 13. Calibration
- **Audit Deliverable:** `outputs/experiment_10/LOCKED_TEST_CALIBRATION.md`
- **Result:** [CONFIRMED]
  - E-MS achieved dramatic calibration gains: Expected Calibration Error plummeted from **0.1499 down to 0.0133 (-91.1%)**, and Brier score dropped from **0.4434 to 0.3821**.
  - Mean confidence fell from an overconfident 86.40% in baseline to 71.35% in E-MS, perfectly matching empirical accuracy (71.03%).
  - This confirms that temperature scaling fitted on training data ($T_{deep}=0.967, T_{rad}=2.763$) generalizes robustly to unseen test data.

---

## 14. Statistical Significance
- **Audit Deliverable:** `outputs/experiment_10/LOCKED_TEST_STATISTICAL_SIGNIFICANCE.md`
- **Result:** [CONFIRMED]
  - 1,000 paired bootstrap resamples established that differences in overall accuracy ($\\Delta = -1.54\\%$, 95% CI: $[-5.13\\%, +1.79\\%]$) and Macro-F1 ($\\Delta = +0.0113$, 95% CI: $[-0.0604, +0.1142]$) are not statistically significant at $\\alpha = 0.05$.
  - McNemar's paired discordance test ($\\chi^2 = 0.5435, p = 0.4610$) confirmed that the two systems are statistically indistinguishable in overall classification error rate.
  - However, the bootstrap 95% CI for Osteosarcoma recall was **$[-16.68\\%, 0.00\\%]$**, indicating that E-MS was never superior to baseline on Osteosarcoma sensitivity across all 1,000 resamples.

---

## 15. Failure Cases
- **`IMG001458.png` (Osteosarcoma):** Baseline predicted Osteosarcoma (82.1% conf). E-MS misdiagnosed as Benign Bone Lesion (48.3% conf).
- **`IMG000226.png` (Osteosarcoma):** Baseline predicted Osteosarcoma (74.6% conf). E-MS misdiagnosed as Benign Bone Lesion (46.1% conf).
- Both cases failed because visual malignancy probability was borderline (< 0.80), allowing temperature-softened radiomic features to pull the consensus decision into benign territory.

---

## 16. Generalization Assessment
- **Validation vs Locked-Test Discrepancy:** [CONFIRMED]
  - On the validation cohort ($N=388$), E-MS achieved 100.0% OS recall (37/37) and 77.84% accuracy.
  - On the unseen locked test cohort ($N=390$), E-MS achieved 83.33% OS recall (25/30) and 71.03% accuracy.
  - The apparent superiority of E-MS observed during validation **did not generalize** to the locked test set.
  - Production Baseline demonstrated greater robustness on primary diagnostic safety (90.00% OS recall vs 83.33%).

---

## 17. Final Decision

Applying the predefined evaluation hierarchy strictly:
1. **Osteosarcoma Recall (Priority #1):** Baseline (90.00%) > E-MS (83.33%) → **BASELINE WINS**
2. **Overall Tumor Sensitivity (Priority #2):** Baseline (85.13%) == E-MS (85.13%) → **TIE**
3. **Tumor → Normal Reduction (Priority #3):** Baseline (29 misses) == E-MS (29 misses) → **TIE**
4. **Normal Specificity (Priority #4):** Baseline (71.79%) > E-MS (68.72%) → **BASELINE WINS**
5. **Macro-F1 (Priority #5):** E-MS (0.6808) > Baseline (0.6695) → E-MS +0.0113
6. **Balanced Accuracy (Priority #6):** Baseline (86.23%) > E-MS (84.54%) → **BASELINE WINS**
7. **Calibration (Priority #7):** E-MS (0.0133) > Baseline (0.1499) → E-MS -91.1% ECE
8. **Overall Accuracy (Priority #8):** Baseline (72.56%) > E-MS (71.03%) → **BASELINE WINS**
9. **Model Complexity (Priority #9):** Baseline is simpler, requiring no secondary gating architecture.

### **FINAL VERDICT:**
**[CONFIRMED] Production baseline remains superior on the locked test under the predefined evaluation hierarchy.**

**PRODUCTION DECISION:**
# **KEEP BASELINE. PRODUCTION REPLACEMENT = NO.**

The Experiment 9 E-MS candidate will **NOT** be deployed to production. The production checkpoint (`backend/weights/bone_tumor_efficientnet.pth`) and production classifier (`backend/hybrid_classifier.py`) remain active and untouched.
