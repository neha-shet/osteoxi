# Experiment 10 — Locked Test Tumor → Normal Forensic Audit
**Document ID:** `outputs/experiment_10/LOCKED_TEST_TUMOR_NORMAL_FORENSIC.md`  
**Evaluation Cohort:** Locked Test True Tumor Cases Misdiagnosed as Normal ($N=195$ True Tumors)  
**Date:** 2026-09-13  
**Integrity:** Verified from Frozen Predictions  

---

## Executive Summary

Misclassifying a genuine bone tumor as normal healthy bone (Tumor → Normal) constitutes a catastrophic false negative where pathology goes untreated.

### Core Audit Findings:
- **Total Locked Test True Tumor Cases:** **195**
- **Production Baseline Tumor → Normal Misses:** **29** (14.87% of all tumors)
- **Experiment 9 E-MS Tumor → Normal Misses:** **29** (14.87% of all tumors)
- **Net Difference ($\\Delta$ Misses):** **0 (EXACT TIE: 29 vs 29)**
- **Baseline Misses Retained by E-MS:** **22**
- **Baseline Misses Recovered by E-MS:** **7**
- **New Misses Introduced by E-MS:** **7**

---

## 1. Categorical Breakdown of Transitions

| Transition Category | Case Count ($N$) | Clinical Interpretation |
| :--- | :---: | :--- |
| **1. Baseline Miss Retained by E-MS** | **22** | Shared difficult cases where visual and radiomic evidence both appear normal. |
| **2. Baseline Miss RECOVERED by E-MS** | **7** | Cases where reliability weighting rescued tumor evidence from the ad-hoc rule. |
| **3. NEW E-MS Miss (Degradation)** | **7** | Cases where E-MS temperature softening allowed Normal to overtake Tumor. |

---

## 2. Complete Case-by-Case Tumor → Normal Audit Table

| Case ID | True Tumor Class | Baseline Prediction | Baseline Conf | E-MS Prediction | E-MS Conf | Transition Category |
| :--- | :--- | :--- | :---: | :--- | :---: | :--- |
| `IMG001618.png` | **Benign Bone Lesion** | Benign Bone Lesion | 97.7% | Normal Bone | 43.1% | `3. NEW E-MS Miss (Degradation)` |
| `IMG000272.png` | **Benign Bone Lesion** | Normal Bone | 99.0% | Normal Bone | 78.5% | `1. Baseline Miss Retained by E-MS` |
| `IMG000626.png` | **Benign Bone Lesion** | Normal Bone | 99.6% | Normal Bone | 75.7% | `1. Baseline Miss Retained by E-MS` |
| `IMG000696.png` | **Benign Bone Lesion** | Normal Bone | 97.0% | Normal Bone | 55.8% | `1. Baseline Miss Retained by E-MS` |
| `IMG000697.png` | **Benign Bone Lesion** | Benign Bone Lesion | 74.5% | Normal Bone | 65.9% | `3. NEW E-MS Miss (Degradation)` |
| `IMG000986.png` | **Benign Bone Lesion** | Normal Bone | 50.0% | Benign Bone Lesion | 80.2% | `2. Baseline Miss RECOVERED by E-MS` |
| `IMG000439.png` | **Benign Bone Lesion** | Normal Bone | 99.1% | Normal Bone | 69.7% | `1. Baseline Miss Retained by E-MS` |
| `IMG000510.png` | **Benign Bone Lesion** | Normal Bone | 80.8% | Normal Bone | 52.6% | `1. Baseline Miss Retained by E-MS` |
| `IMG001586.png` | **Benign Bone Lesion** | Benign Bone Lesion | 77.9% | Normal Bone | 57.0% | `3. NEW E-MS Miss (Degradation)` |
| `IMG000222.png` | **Benign Bone Lesion** | Normal Bone | 91.3% | Normal Bone | 76.2% | `1. Baseline Miss Retained by E-MS` |
| `IMG000246.png` | **Benign Bone Lesion** | Normal Bone | 89.0% | Normal Bone | 80.9% | `1. Baseline Miss Retained by E-MS` |
| `IMG000511.png` | **Benign Bone Lesion** | Normal Bone | 99.7% | Normal Bone | 74.8% | `1. Baseline Miss Retained by E-MS` |
| `IMG000512.png` | **Benign Bone Lesion** | Normal Bone | 98.1% | Normal Bone | 63.7% | `1. Baseline Miss Retained by E-MS` |
| `IMG000523.png` | **Benign Bone Lesion** | Normal Bone | 99.5% | Normal Bone | 79.2% | `1. Baseline Miss Retained by E-MS` |
| `IMG000337.png` | **Benign Bone Lesion** | Normal Bone | 99.7% | Normal Bone | 78.0% | `1. Baseline Miss Retained by E-MS` |
| `IMG000441.png` | **Benign Bone Lesion** | Normal Bone | 84.8% | Normal Bone | 54.8% | `1. Baseline Miss Retained by E-MS` |
| `IMG000513.png` | **Benign Bone Lesion** | Chondrosarcoma | 75.7% | Normal Bone | 49.3% | `3. NEW E-MS Miss (Degradation)` |
| `IMG000312.png` | **Benign Bone Lesion** | Normal Bone | 76.2% | Benign Bone Lesion | 60.6% | `2. Baseline Miss RECOVERED by E-MS` |
| `IMG000313.png` | **Benign Bone Lesion** | Normal Bone | 85.0% | Normal Bone | 48.2% | `1. Baseline Miss Retained by E-MS` |
| `IMG000776.png` | **Benign Bone Lesion** | Normal Bone | 43.8% | Benign Bone Lesion | 72.7% | `2. Baseline Miss RECOVERED by E-MS` |
| `IMG000809.png` | **Benign Bone Lesion** | Normal Bone | 91.1% | Normal Bone | 59.3% | `1. Baseline Miss Retained by E-MS` |
| `IMG001783.png` | **Benign Bone Lesion** | Normal Bone | 72.7% | Normal Bone | 61.7% | `1. Baseline Miss Retained by E-MS` |
| `IMG000433.png` | **Benign Bone Lesion** | Normal Bone | 80.2% | Normal Bone | 59.2% | `1. Baseline Miss Retained by E-MS` |
| `IMG000434.png` | **Benign Bone Lesion** | Benign Bone Lesion | 75.0% | Normal Bone | 47.9% | `3. NEW E-MS Miss (Degradation)` |
| `IMG000600.png` | **Benign Bone Lesion** | Normal Bone | 99.2% | Normal Bone | 85.8% | `1. Baseline Miss Retained by E-MS` |
| `IMG000878.png` | **Benign Bone Lesion** | Normal Bone | 68.7% | Benign Bone Lesion | 55.5% | `2. Baseline Miss RECOVERED by E-MS` |
| `IMG001426.png` | **Benign Bone Lesion** | Normal Bone | 94.8% | Normal Bone | 58.4% | `1. Baseline Miss Retained by E-MS` |
| `IMG001427.png` | **Benign Bone Lesion** | Normal Bone | 97.3% | Normal Bone | 54.6% | `1. Baseline Miss Retained by E-MS` |
| `IMG000737.png` | **Benign Bone Lesion** | Normal Bone | 89.2% | Benign Bone Lesion | 51.9% | `2. Baseline Miss RECOVERED by E-MS` |
| `IMG001627.png` | **Benign Bone Lesion** | Normal Bone | 43.4% | Benign Bone Lesion | 91.4% | `2. Baseline Miss RECOVERED by E-MS` |
| `IMG001763.png` | **Benign Bone Lesion** | Normal Bone | 95.7% | Benign Bone Lesion | 59.7% | `2. Baseline Miss RECOVERED by E-MS` |
| `IMG001751.png` | **Benign Bone Lesion** | Benign Bone Lesion | 57.7% | Normal Bone | 48.7% | `3. NEW E-MS Miss (Degradation)` |
| `IMG001753.png` | **Benign Bone Lesion** | Normal Bone | 87.8% | Normal Bone | 43.3% | `1. Baseline Miss Retained by E-MS` |
| `IMG001754.png` | **Benign Bone Lesion** | Normal Bone | 72.6% | Normal Bone | 62.5% | `1. Baseline Miss Retained by E-MS` |
| `IMG001757.png` | **Benign Bone Lesion** | Normal Bone | 99.2% | Normal Bone | 62.2% | `1. Baseline Miss Retained by E-MS` |
| `IMG001758.png` | **Benign Bone Lesion** | Benign Bone Lesion | 75.7% | Normal Bone | 48.7% | `3. NEW E-MS Miss (Degradation)` |

---

## 3. Detailed Transition Analysis

### A. Cases Recovered by E-MS ($N=7$)
- `IMG000986.png` (Benign Bone Lesion): Baseline misclassified as Normal (50.0%), whereas E-MS correctly recovered it as **Benign Bone Lesion** (80.2%).
- `IMG000312.png` (Benign Bone Lesion): Baseline misclassified as Normal (76.2%), whereas E-MS correctly recovered it as **Benign Bone Lesion** (60.6%).
- `IMG000776.png` (Benign Bone Lesion): Baseline misclassified as Normal (43.8%), whereas E-MS correctly recovered it as **Benign Bone Lesion** (72.7%).
- `IMG000878.png` (Benign Bone Lesion): Baseline misclassified as Normal (68.7%), whereas E-MS correctly recovered it as **Benign Bone Lesion** (55.5%).
- `IMG000737.png` (Benign Bone Lesion): Baseline misclassified as Normal (89.2%), whereas E-MS correctly recovered it as **Benign Bone Lesion** (51.9%).
- `IMG001627.png` (Benign Bone Lesion): Baseline misclassified as Normal (43.4%), whereas E-MS correctly recovered it as **Benign Bone Lesion** (91.4%).
- `IMG001763.png` (Benign Bone Lesion): Baseline misclassified as Normal (95.7%), whereas E-MS correctly recovered it as **Benign Bone Lesion** (59.7%).

### B. New Misses Introduced by E-MS ($N=7$)
- `IMG001618.png` (Benign Bone Lesion): Baseline detected as **Benign Bone Lesion** (97.7%), but E-MS dropped it to **Normal Bone** (43.1%).
- `IMG000697.png` (Benign Bone Lesion): Baseline detected as **Benign Bone Lesion** (74.5%), but E-MS dropped it to **Normal Bone** (65.9%).
- `IMG001586.png` (Benign Bone Lesion): Baseline detected as **Benign Bone Lesion** (77.9%), but E-MS dropped it to **Normal Bone** (57.0%).
- `IMG000513.png` (Benign Bone Lesion): Baseline detected as **Chondrosarcoma** (75.7%), but E-MS dropped it to **Normal Bone** (49.3%).
- `IMG000434.png` (Benign Bone Lesion): Baseline detected as **Benign Bone Lesion** (75.0%), but E-MS dropped it to **Normal Bone** (47.9%).
- `IMG001751.png` (Benign Bone Lesion): Baseline detected as **Benign Bone Lesion** (57.7%), but E-MS dropped it to **Normal Bone** (48.7%).
- `IMG001758.png` (Benign Bone Lesion): Baseline detected as **Benign Bone Lesion** (75.7%), but E-MS dropped it to **Normal Bone** (48.7%).

---

## 4. Conclusion on Tumor → Normal Sensitivity

On the locked test set, E-MS achieved **exact parity** with the Production Baseline on Tumor → Normal misses (29 vs 29). While E-MS recovered several subtle benign lesions previously missed by the baseline's ad-hoc normal rule, it simultaneously introduced an equal number of new misses where calibrated visual probabilities fell below the normal bone prior. Consequently, E-MS demonstrated **zero net reduction** in Tumor → Normal false negatives.
