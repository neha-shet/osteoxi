# Experiment 10 — Locked Test Calibration & Uncertainty Analysis
**Document ID:** `outputs/experiment_10/LOCKED_TEST_CALIBRATION.md`  
**Evaluation Cohort:** Locked Test Split ($N=390$)  
**Date:** 2026-09-13  
**Status:** FROZEN LOCKED-TEST EVALUATION  

---

## Executive Summary

Probability calibration measures how reliably model confidence reflects true diagnostic accuracy: a well-calibrated system assigning 80% confidence to a lesion should be correct 80% of the time. In clinical oncology, overconfident predictions lead to misplaced trust, while underconfident predictions trigger unnecessary confirmatory testing.

### Key Calibration Comparison:

| Metric | Production Baseline | Experiment 9 E-MS | Relative Improvement |
| :--- | :---: | :---: | :---: |
| **Expected Calibration Error (ECE)** | **0.1499** (14.99%) | **0.0133** (1.33%) | **-91.1% (Massive Calibration Gain)** |
| **Brier Score (Multi-class)** | **0.4434** | **0.3821** | **-13.8% (Superior Probabilistic Accuracy)** |
| **Mean Confidence** | **86.40%** | **71.35%** | **Softened (Eliminated Hyper-Overconfidence)** |
| **Empirical Accuracy** | **72.56%** | **71.03%** | **Baseline higher by 1.53%** |

---

## 1. Reliability Tables (10 Bins)

### A. Production Baseline Calibration Table (ECE = 0.1499)
| Bin Range | Case Count ($N$) | Proportion (%) | Mean Confidence | Empirical Accuracy | Calibration Gap |
| :---: | :---: | :---: | :---: | :---: | :---: |
| [0.0, 0.1] | 0 | 0.0% | 5.0% | 0.0% | 0.0% |
| [0.1, 0.2] | 0 | 0.0% | 15.0% | 0.0% | 0.0% |
| [0.2, 0.3] | 0 | 0.0% | 25.0% | 0.0% | 0.0% |
| [0.3, 0.4] | 2 | 0.5% | 37.8% | 0.0% | 37.8% |
| [0.4, 0.5] | 15 | 3.8% | 45.7% | 46.7% | 1.0% |
| [0.5, 0.6] | 30 | 7.7% | 54.7% | 60.0% | 5.3% |
| [0.6, 0.7] | 30 | 7.7% | 65.0% | 66.7% | 1.7% |
| [0.7, 0.8] | 32 | 8.2% | 75.6% | 50.0% | 25.6% |
| [0.8, 0.9] | 43 | 11.0% | 85.2% | 53.5% | 31.7% |
| [0.9, 1.0] | 238 | 61.0% | 97.7% | 83.6% | 14.1% |

### B. Experiment 9 E-MS Calibration Table (ECE = 0.0133)
| Bin Range | Case Count ($N$) | Proportion (%) | Mean Confidence | Empirical Accuracy | Calibration Gap |
| :---: | :---: | :---: | :---: | :---: | :---: |
| [0.0, 0.1] | 0 | 0.0% | 5.0% | 0.0% | 0.0% |
| [0.1, 0.2] | 0 | 0.0% | 15.0% | 0.0% | 0.0% |
| [0.2, 0.3] | 2 | 0.5% | 28.6% | 0.0% | 28.6% |
| [0.3, 0.4] | 12 | 3.1% | 37.0% | 50.0% | 13.0% |
| [0.4, 0.5] | 37 | 9.5% | 46.4% | 45.9% | 0.5% |
| [0.5, 0.6] | 65 | 16.7% | 55.5% | 55.4% | 0.1% |
| [0.6, 0.7] | 62 | 15.9% | 64.7% | 64.5% | 0.2% |
| [0.7, 0.8] | 62 | 15.9% | 74.7% | 71.0% | 3.8% |
| [0.8, 0.9] | 86 | 22.1% | 84.8% | 84.9% | 0.1% |
| [0.9, 1.0] | 64 | 16.4% | 94.8% | 95.3% | 0.5% |

---

## 2. Confidence Distribution Breakdown

- **Production Baseline Distribution:** Heavily skewed toward extreme overconfidence ($> 90\%$ bin contains the vast majority of cases), with an average confidence of 86.40% despite an actual accuracy of only 72.56% (a massive 13.84% overconfidence gap).
- **Experiment 9 E-MS Distribution:** Smoothly distributed across the $[0.50, 0.90]$ range, with an average confidence of 71.35% closely tracking the actual empirical accuracy of 71.03% (a negligible 0.32% gap).

---

## 3. Methodological Distinction: Training vs Locked-Test Calibration

> [!NOTE]
> Calibration parameters for E-MS ($T_{deep} = 0.967, T_{rad} = 2.763$) were fitted **strictly on training data ($N=857$)** during Experiment 9.
> **ZERO calibration tuning was performed on the locked test set.**
> 
> The fact that ECE dropped from 0.1499 down to **0.0133** on unseen locked-test data proves that the training-fitted temperature scaling **generalized exceptionally well** in fixing probability calibration across all 5 classes.

---

## 4. Clinical Trade-Off Assessment

While E-MS achieved near-flawless probability calibration (ECE = 0.0133), the **decision hierarchy strictly prioritizes Osteosarcoma recall and Tumor → Normal miss reduction above calibration**. 
Because E-MS dropped 2 Osteosarcoma cases (83.33% vs 90.00%) and did not reduce Tumor → Normal errors (29 vs 29), superior calibration alone **cannot override** the diagnostic degradation in high-risk malignancy detection.
