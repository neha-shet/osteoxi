# Experiment 10 — Locked Test Osteosarcoma Protection Audit
**Document ID:** `outputs/experiment_10/LOCKED_TEST_FORENSIC_OS.md`  
**Evaluation Cohort:** Locked Test Osteosarcoma Cases ($N=30$)  
**Date:** 2026-09-13  
**Integrity:** Verified from Frozen Predictions  

---

## Executive Summary

Osteosarcoma sensitivity is the **Priority #1 Clinical Invariant** in the OsteoXAI decision hierarchy. A false-negative prediction on a high-grade malignant sarcoma results in catastrophic diagnostic delay and limb/life-threatening progression.

### Core Audit Findings:
- **Total Locked Test Osteosarcoma Cases:** **30**
- **Production Baseline OS Recall:** **90.00% (27/30 correct, 3 misses)**
- **Experiment 9 E-MS OS Recall:** **83.33% (25/30 correct, 5 misses)**
- **Net Difference ($\\Delta$ Recall):** **-6.67% (-2 Osteosarcoma cases lost by E-MS)**
- **OS Cases Recovered by E-MS:** **0**
- **New OS Misses Introduced by E-MS:** **2** (`IMG001458.png, IMG000226.png`)
- **Shared OS Misses (Both Failed):** **3** (`IMG000232.png, IMG000233.png, IMG001351.png`)

---

## 1. Complete Case-by-Case Osteosarcoma Audit Table

| Case ID | Deep Vision OS % | Baseline Prediction | Baseline OS % | E-MS Prediction | E-MS OS % | Status |
| :--- | :---: | :--- | :---: | :--- | :---: | :--- |
| `IMG001532.png` | 95.6% | **Osteosarcoma** (99.9%) | 99.9% | **Osteosarcoma** (88.3%) | 88.3% | `Both Correct` |
| `IMG001533.png` | 99.5% | **Osteosarcoma** (100.0%) | 100.0% | **Osteosarcoma** (98.9%) | 98.9% | `Both Correct` |
| `IMG001534.png` | 63.7% | **Osteosarcoma** (93.9%) | 93.9% | **Osteosarcoma** (51.3%) | 51.3% | `Both Correct` |
| `IMG001535.png` | 95.7% | **Osteosarcoma** (99.8%) | 99.8% | **Osteosarcoma** (91.4%) | 91.4% | `Both Correct` |
| `IMG001486.png` | 94.4% | **Osteosarcoma** (100.0%) | 100.0% | **Osteosarcoma** (95.1%) | 95.1% | `Both Correct` |
| `IMG001487.png` | 95.7% | **Osteosarcoma** (99.4%) | 99.4% | **Osteosarcoma** (93.3%) | 93.3% | `Both Correct` |
| `IMG001458.png` | 75.0% | **Osteosarcoma** (98.9%) | 98.9% | **Benign Bone Lesion** (51.7%) | 45.1% | `NEW E-MS MISS (Degradation)` |
| `IMG001459.png` | 97.0% | **Osteosarcoma** (100.0%) | 100.0% | **Osteosarcoma** (97.7%) | 97.7% | `Both Correct` |
| `IMG001760.png` | 88.9% | **Osteosarcoma** (92.7%) | 92.7% | **Osteosarcoma** (86.2%) | 86.2% | `Both Correct` |
| `IMG001761.png` | 83.9% | **Osteosarcoma** (99.6%) | 99.6% | **Osteosarcoma** (82.1%) | 82.1% | `Both Correct` |
| `IMG000077.png` | 66.7% | **Osteosarcoma** (95.4%) | 95.4% | **Osteosarcoma** (71.8%) | 71.8% | `Both Correct` |
| `IMG001521.png` | 93.4% | **Osteosarcoma** (94.9%) | 94.9% | **Osteosarcoma** (96.6%) | 96.6% | `Both Correct` |
| `IMG001402.png` | 78.1% | **Osteosarcoma** (99.4%) | 99.4% | **Osteosarcoma** (69.0%) | 69.0% | `Both Correct` |
| `IMG000099.png` | 65.0% | **Osteosarcoma** (94.3%) | 94.3% | **Osteosarcoma** (36.0%) | 36.0% | `Both Correct` |
| `IMG000100.png` | 55.2% | **Osteosarcoma** (97.3%) | 97.3% | **Osteosarcoma** (66.9%) | 66.9% | `Both Correct` |
| `IMG000175.png` | 91.4% | **Osteosarcoma** (97.4%) | 97.4% | **Osteosarcoma** (89.7%) | 89.7% | `Both Correct` |
| `IMG000176.png` | 92.6% | **Osteosarcoma** (98.7%) | 98.7% | **Osteosarcoma** (84.0%) | 84.0% | `Both Correct` |
| `IMG000067.png` | 75.9% | **Osteosarcoma** (99.5%) | 99.5% | **Osteosarcoma** (64.4%) | 64.4% | `Both Correct` |
| `IMG000068.png` | 95.9% | **Osteosarcoma** (100.0%) | 100.0% | **Osteosarcoma** (97.5%) | 97.5% | `Both Correct` |
| `IMG000095.png` | 98.1% | **Osteosarcoma** (99.9%) | 99.9% | **Osteosarcoma** (98.9%) | 98.9% | `Both Correct` |
| `IMG000096.png` | 98.6% | **Osteosarcoma** (100.0%) | 100.0% | **Osteosarcoma** (98.9%) | 98.9% | `Both Correct` |
| `IMG000226.png` | 48.8% | **Osteosarcoma** (55.4%) | 55.4% | **Benign Bone Lesion** (49.9%) | 32.4% | `NEW E-MS MISS (Degradation)` |
| `IMG000227.png` | 93.3% | **Osteosarcoma** (99.9%) | 99.9% | **Osteosarcoma** (94.6%) | 94.6% | `Both Correct` |
| `IMG000230.png` | 89.7% | **Osteosarcoma** (99.3%) | 99.3% | **Osteosarcoma** (94.3%) | 94.3% | `Both Correct` |
| `IMG000231.png` | 81.5% | **Osteosarcoma** (95.3%) | 95.3% | **Osteosarcoma** (46.6%) | 46.6% | `Both Correct` |
| `IMG000232.png` | 20.2% | **Benign Bone Lesion** (92.6%) | 5.9% | **Benign Bone Lesion** (52.5%) | 38.6% | `Shared Miss (Both Failed)` |
| `IMG000233.png` | 18.4% | **Benign Bone Lesion** (87.9%) | 7.2% | **Benign Bone Lesion** (84.1%) | 11.1% | `Shared Miss (Both Failed)` |
| `IMG001350.png` | 83.4% | **Osteosarcoma** (98.4%) | 98.4% | **Osteosarcoma** (76.5%) | 76.5% | `Both Correct` |
| `IMG001351.png` | 40.5% | **Chondrosarcoma** (43.7%) | 40.7% | **Benign Bone Lesion** (28.2%) | 24.4% | `Shared Miss (Both Failed)` |
| `IMG001352.png` | 94.0% | **Osteosarcoma** (99.9%) | 99.9% | **Osteosarcoma** (80.8%) | 80.8% | `Both Correct` |

---

## 2. Deep Forensic Analysis of Failure Cases

### A. New Osteosarcoma Misses Introduced by E-MS ($N=2$)

#### Case `IMG001458.png`:
- **Deep Vision Evidence:** OS probability = 74.99%
- **Production Baseline:** Correctly classified as **Osteosarcoma** (98.87% confidence, OS prob = 98.87%).
- **Experiment 9 E-MS:** Misclassified as **Benign Bone Lesion** (51.70% confidence, OS prob dropped to 45.08%).
- **Forensic Mechanism:** In this case, deep vision malignancy probability was borderline (< 0.80), so the Deep Malignancy Safety Clamp did not engage. Meanwhile, temperature softening (T_deep=0.967 vs T_rad=2.763) and reliability weighting attenuated visual malignancy logits relative to the logistic head, allowing the non-malignant tumor logits to edge out Osteosarcoma.

#### Case `IMG000226.png`:
- **Deep Vision Evidence:** OS probability = 48.82%
- **Production Baseline:** Correctly classified as **Osteosarcoma** (55.35% confidence, OS prob = 55.35%).
- **Experiment 9 E-MS:** Misclassified as **Benign Bone Lesion** (49.85% confidence, OS prob dropped to 32.37%).
- **Forensic Mechanism:** In this case, deep vision malignancy probability was borderline (< 0.80), so the Deep Malignancy Safety Clamp did not engage. Meanwhile, temperature softening (T_deep=0.967 vs T_rad=2.763) and reliability weighting attenuated visual malignancy logits relative to the logistic head, allowing the non-malignant tumor logits to edge out Osteosarcoma.

### B. Shared Osteosarcoma Misses ($N=3$)
Both systems failed on the following 3 cases:
- `IMG000232.png`: Deep OS = 20.2% | Baseline predicted **Benign Bone Lesion** | E-MS predicted **Benign Bone Lesion**.
- `IMG000233.png`: Deep OS = 18.4% | Baseline predicted **Benign Bone Lesion** | E-MS predicted **Benign Bone Lesion**.
- `IMG001351.png`: Deep OS = 40.5% | Baseline predicted **Chondrosarcoma** | E-MS predicted **Benign Bone Lesion**.

---

## 3. Clinical Impact Assessment

In accordance with Section 12 of the protocol:
> *"A small accuracy improvement MUST NOT justify E-MS if it substantially damages OS recall or tumor sensitivity."*

Here, E-MS not only failed to improve overall accuracy (71.03% vs 72.56%), but **substantially degraded Osteosarcoma recall from 90.00% down to 83.33%**, introducing 2 new false negatives. Under the clinical evaluation hierarchy, this represents an unacceptable degradation in the highest-priority diagnostic requirement.
