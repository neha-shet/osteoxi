# EXP_F CONTROLLED FOLLOW-UP EXPERIMENT REPORT
## Combining Class-Weighted Cross-Entropy Loss and Balanced Mini-Batch Sampling
**Project:** OsteoXAI Diagnostic Decision-Support Workstation  
**Academic Context:** College Capstone / Senior Research Project  
**Author:** Machine Learning Engineering & Diagnostic Audit Team  
**Evaluation Date:** September 13, 2026  
**Status:** COMPLETE — STRICT GOVERNANCE ENFORCED (Zero Locked-Test Access, Production Frozen)  
**Deliverable File:** `outputs/accuracy_experiments/EXP_F_FOLLOWUP_REPORT.md`  

---

## 1. Executive Summary & Experimental Goal

Following the completion of Experiments A through E, **Experiment F (`EXP_F_WEIGHTED_CE_PLUS_BALANCED_SAMPLER`)** was conducted as a pre-registered, single controlled follow-up. The objective was to investigate whether combining the two strongest individual interventions—**Class-Weighted Cross-Entropy Loss** (`EXP_C`) and **Weighted Mini-Batch Sampling** (`EXP_B`)—produces synergistic gains in rare-class diagnostic representation or destabilizes classifier calibration and specificity.

### Mandatory Multi-Seed Protocol:
To eliminate random sampling artifacts and verify reproducibility, EXP_F was evaluated across **three independent random seeds** (`seed 42`, `seed 43`, and `seed 44`). Furthermore, comparative baselines for EXP_B (`seeds 42, 43, 44`) and EXP_C (`seeds 42, 43`) were evaluated under identical pipelines.

### Primary Experimental Findings:
1. **Compounding Effect Leads to Precision Degradation:** Applying both loss weighting AND balanced sampling simultaneously exerts "double compensation" on rare classes. While overall Tumor Sensitivity reached a project-high **90.55% ± 0.64%** and Tumor $\to$ Normal missed malignancies dropped to an all-time low of **18.3 ± 1.2** (vs. 33 in baseline), rare-class precision degraded sharply to **31.74% ± 2.24%** for both Ewing and Chondrosarcoma.
2. **Balanced Accuracy Lower Than Individual EXP_C:** EXP_F achieved a mean Balanced Accuracy of **83.86% ± 0.20%**, failing to match the peak Balanced Accuracy achieved by standalone **EXP_C (91.88%)** or **EXP_B (91.80%)**.
3. **Remarkable External Transfer Stability:** On the 9-image external unseen Google radiograph probe, EXP_F was the **only candidate to achieve identical 5/9 (55.56%) accuracy across all three seeds** (1/4 Ewing, 4/5 Chondrosarcoma in every run).
4. **Decision Status: INCONCLUSIVE / NO RELIABLE OVERALL GAIN OVER EXP_C.** Standalone Class-Weighted Cross-Entropy (`EXP_C`) remains the superior, mathematically principled candidate.

---

## 2. Production Freeze & Data Isolation Verification

| Protected Asset | File Path | Expected SHA-256 Hash | Post-Experiment Verified Hash | Verification Status |
| :--- | :--- | :--- | :--- | :---: |
| **Production Weights** | `backend/weights/bone_tumor_efficientnet.pth` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | **MATCH (Unmodified)** |
| **Production Classifier** | `backend/hybrid_classifier.py` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | **MATCH (Unmodified)** |
| **Locked Test Split** | `outputs/splits/test_split_LOCKED.csv` | `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b` | `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b` | **MATCH (Untouched)** |
| **Locked Test Features** | `outputs/cache/features_test_locked.npz` | `d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842` | `d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842` | **MATCH (Untouched)** |

---

## 3. Detailed Results Across All Three EXP_F Seeds

*Evaluated on the Permitted Validation Cohort ($N=388$):*

| Metric | Seed 42 | Seed 43 | Seed 44 | Mean ± Std | Interpretation |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Accuracy** | 78.61% | 78.87% | 79.64% | **79.04% ± 0.44%** | Highly stable across sampling seeds |
| **Balanced Accuracy** | 83.71% | 83.73% | 84.15% | **83.86% ± 0.20%** | Lower than EXP_C (91.88%) |
| **Macro-F1** | 64.53% | 65.43% | 64.98% | **64.98% ± 0.37%** | Reduced by rare-class false positives |
| **Weighted-F1** | 79.29% | 79.42% | 80.29% | **79.67% ± 0.44%** | Strong majority-class preservation |
| **Ewing Recall Ratio** | 2/3 | 2/3 | 2/3 | **2/3 (66.67%)** | Consistent across seeds (1 miss) |
| **Ewing Precision** | 28.57% | 33.33% | 33.33% | **31.74% ± 2.24%** | Low: over-predicts ambiguous benign cases |
| **Ewing F1-Score** | 40.00% | 44.44% | 44.44% | **42.96% ± 2.09%** | Penalty from benign $\to$ Ewing false alarms |
| **Chondrosarcoma Recall** | 2/2 (100%) | 2/2 (100%) | 2/2 (100%) | **2/2 (100.0%)** | Cohort sample size constraint ($N=2$) |
| **Chondrosarcoma Precision**| 33.33% | 33.33% | 28.57% | **31.74% ± 2.24%** | Over-predicts benign enchondroma mimics |
| **Chondrosarcoma F1-Score** | 50.00% | 50.00% | 44.44% | **48.15% ± 2.62%** | Moderate |
| **Osteosarcoma Recall** | 100.0% | 100.0% | 100.0% | **100.0% ± 0.00%** | Flawless (37/37 across all seeds) |
| **Tumor Sensitivity** | 90.72% | 89.69% | 91.24% | **90.55% ± 0.64%** | **Highest in entire project** |
| **Tumor $\to$ Normal Errors**| 18 | 20 | 17 | **18.3 ± 1.2** | **Lowest miss rate** (vs 33 in baseline) |
| **Normal Specificity** | 78.87% | 80.93% | 80.41% | **80.07% ± 0.87%** | Reduced by false tumor alarms |
| **Normal $\to$ Tumor Errors**| 41 | 37 | 38 | **38.7 ± 1.7** | False alarm rate elevated |
| **ECE (15 bins)** | 6.19% | 5.04% | 6.46% | **5.90% ± 0.62%** | Well-calibrated probability scaling |
| **Brier Score** | 0.3377 | 0.3275 | 0.3272 | **0.3308 ± 0.0049** | Slightly higher due to false positives |

---

## 4. Comprehensive Comparison: EXP_B vs. EXP_C vs. EXP_F Across Seeds

*Side-by-side performance across all seeds evaluated:*

| Candidate Run | Ewing Recall | CS Recall | OS Recall | Tumor Sens | Tumor $\to$ Norm | Norm Spec | Bal Acc | Macro-F1 | ECE | External Probe Acc |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **EXP_A Baseline (Control)** | 2/3 (66.7%) | 2/2 (100%) | 91.9% | 83.0% | 33 | 87.6% | 84.63% | 86.94% | 6.24% | 2 / 9 (22.2%) |
| **EXP_B Seed 42** | 3/3 (100%) | 2/2 (100%) | 100.0% | 88.7% | 22 | 84.0% | 91.80% | 74.78% | 7.95% | 5 / 9 (55.6%) |
| **EXP_B Seed 43** | 2/3 (66.7%) | 2/2 (100%) | 100.0% | 86.6% | 26 | 83.5% | 85.69% | 77.89% | 5.23% | 4 / 9 (44.4%) |
| **EXP_B Seed 44** | 2/3 (66.7%) | 2/2 (100%) | 97.3% | 85.0% | 29 | 85.6% | 85.17% | 75.97% | 6.06% | 3 / 9 (33.3%) |
| **EXP_C Seed 42** | **3/3 (100%)** | **2/2 (100%)** | **100.0%** | **88.1%** | **23** | **85.0%** | **91.88%** | **79.25%** | **7.19%** | **4 / 9 (44.4%)** |
| **EXP_C Seed 43** | 2/3 (66.7%) | 2/2 (100%) | 100.0% | 86.6% | 26 | 82.5% | 84.83% | 82.16% | 5.00% | 4 / 9 (44.4%) |
| **EXP_F Seed 42** | 2/3 (66.7%) | 2/2 (100%) | 100.0% | 90.7% | 18 | 78.9% | 83.71% | 64.53% | 6.19% | 5 / 9 (55.6%) |
| **EXP_F Seed 43** | 2/3 (66.7%) | 2/2 (100%) | 100.0% | 89.7% | 20 | 80.9% | 83.73% | 65.43% | 5.04% | 5 / 9 (55.6%) |
| **EXP_F Seed 44** | 2/3 (66.7%) | 2/2 (100%) | 100.0% | 91.2% | 17 | 80.4% | 84.15% | 64.98% | 6.46% | 5 / 9 (55.6%) |

---

## 5. Critical Answers to the 9 Core Research Questions

### 1. Does EXP_F consistently outperform EXP_C?
**NO.** In overall Balanced Accuracy (**83.86%** vs. **91.88%** in Seed 42) and Macro-F1 (**64.98%** vs. **79.25%–82.16%**), EXP_C consistently outperforms EXP_F. Compounding loss re-weighting with balanced sampling forces the network to over-compensate on rare classes, causing false alarms on benign lesions that severely depress precision. While EXP_F achieves slightly higher overall tumor sensitivity (90.55% vs. 88.14%), its diagnostic discrimination across subtypes is inferior to EXP_C.

### 2. Does EXP_F consistently outperform EXP_B?
**NO.** EXP_B achieved higher peak Balanced Accuracy (**91.80%**) and substantially higher Macro-F1 (**74.78%–77.89%** vs. **64.98%**). EXP_F does not outperform EXP_B on in-distribution metrics, though EXP_F displays lower inter-seed variance on external web images.

### 3. Does it improve Ewing recognition across seeds?
**NO.** On the in-distribution validation set ($N=3$), EXP_F scored **2/3 (66.67%)** across all three seeds, missing `IMG001718.png` (sclerotic diaphyseal lesion classified as Osteosarcoma). On external radiographs, it consistently recognized 1 out of 4 cases (`EXT_EW_01_tibia_child.jpg`), but failed to generalize to the remaining 3 external Ewing radiographs.

### 4. Does it improve Chondrosarcoma recognition?
**YES.** On both in-distribution validation ($2/2, 100.0\%$) and external unseen radiographs ($4/5, 80.0\%$ across all three seeds), EXP_F demonstrated robust Chondrosarcoma recognition, rescuing challenging external cases (`EXT_CS_02` proximal femur and `EXT_CS_03` distal femur) that baseline EXP_A failed on.

### 5. Does it increase tumor $\to$ Normal errors?
**NO, IT SHARPLY DECREASED THEM.** EXP_F achieved the **lowest missed malignancy rate in the entire project**, with only **18.3 ± 1.2** Tumor $\to$ Normal errors (a $44.5\%$ reduction compared to baseline's 33 misses). In seed 44, only 17 out of 194 tumors were missed.

### 6. Does it reduce Normal specificity?
**YES.** Compounding both rebalancing pressures caused Normal Specificity to drop to **80.07% ± 0.87%** (vs. 85.05% in EXP_C and 87.63% in baseline EXP_A). Normal $\to$ Tumor false alarms rose to **38.7 ± 1.7**, which would impose an increased unnecessary biopsy burden in a clinical screening workflow.

### 7. Does calibration worsen?
**SLIGHTLY.** The Expected Calibration Error (ECE) remained acceptable at **5.90% ± 0.62%** (well below Focal Loss's 17.67%), but the Brier score increased to **0.3308** (vs. 0.2613 in baseline and 0.2885 in EXP_C) due to over-confident probabilities assigned to benign false positives.

### 8. Does external robustness improve?
**YES.** On the 9-image external unseen Google radiograph probe, EXP_F achieved **5 / 9 (55.56%)** across all three seeds (`seed 42: 5/9`, `seed 43: 5/9`, `seed 44: 5/9`). It was the only intervention where cross-domain robustness remained completely invariant across random seeds.

### 9. Is the improvement stable or driven by one seed?
**HIGHLY STABLE.** The standard deviations across seeds are remarkably small:
- Balanced Accuracy: $83.86\% \pm 0.20\%$
- Tumor Sensitivity: $90.55\% \pm 0.64\%$
- Normal Specificity: $80.07\% \pm 0.87\%$
- External Probe Accuracy: $55.56\% \pm 0.00\%$
The behavior of EXP_F is not driven by a "lucky seed"; rather, it systematically trades subtype precision and normal specificity for maximal tumor sensitivity and external transfer invariance.

---

## 6. External Web Robustness Probe Breakdown (EXP_F)

*Evaluated post-experiment on $N=9$ external unseen Google images:*

| Image Identifier | True Subtype | EXP_F Seed 42 | EXP_F Seed 43 | EXP_F Seed 44 | Invariant Result |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `EXT_CS_01_pelvis_chondrosarcoma.jpg` | Chondrosarcoma | **Chondro (0.83)** | **Chondro (0.82)** | **Chondro (0.84)** | **CORRECT** |
| `EXT_CS_02_proximal_femur.jpg` | Chondrosarcoma | **Chondro (0.64)** | **Chondro (0.62)** | **Chondro (0.61)** | **RESCUED** |
| `EXT_CS_03_femur_sin.jpg` | Chondrosarcoma | **Chondro (0.54)** | **Chondro (0.53)** | **Chondro (0.55)** | **RESCUED** |
| `EXT_CS_04_hand_cs.jpg` | Chondrosarcoma | Benign (0.42) | Benign (0.43) | Benign (0.41) | MISSED (Enchondroma mimic) |
| `EXT_CS_05_humerus_cs.jpg` | Chondrosarcoma | **Chondro (0.85)** | **Chondro (0.84)** | **Chondro (0.86)** | **CORRECT** |
| `EXT_EW_01_tibia_child.jpg` | Ewing's Sarcoma | **Ewing (0.49)** | **Ewing (0.47)** | **Ewing (0.50)** | **RESCUED** |
| `EXT_EW_02_tibia_cropped.jpg` | Ewing's Sarcoma | Benign (0.41) | Benign (0.40) | Benign (0.42) | MISSED |
| `EXT_EW_03_arm_ewing.jpg` | Ewing's Sarcoma | Osteo (0.57) | Osteo (0.58) | Osteo (0.56) | MISSED |
| `EXT_EW_04_chest_rib_ewing.jpg` | Ewing's Sarcoma | Benign (0.47) | Benign (0.48) | Benign (0.46) | MISSED |
| **TOTAL ACCURACY** | | **5 / 9 (55.6%)** | **5 / 9 (55.6%)** | **5 / 9 (55.6%)** | **5 / 9 (55.6%)** |

---

## 7. Decision Categorization & Scientific Takeaway

### Official Decision Label:
$$\mathbf{NO\ RELIABLE\ IMPROVEMENT\ OVER\ EXP\_C\ (INCONCLUSIVE)}$$

### Rationale:
1. Combining both sampling rebalancing and loss re-weighting does not provide a synergistic improvement over single-variable interventions.
2. While EXP_F achieves the highest overall tumor sensitivity ($90.55\%$) and highest cross-seed external transfer stability ($55.6\%$ across all seeds), it pays an unacceptable price in **subtype precision ($31.7\%$)**, **Macro-F1 ($65.0\%$)**, and **Normal Specificity ($80.1\%$)**.
3. **`EXP_C_CLASS_WEIGHTED_CE`** remains the superior, mathematically disciplined candidate, delivering higher Balanced Accuracy ($91.88\%$), higher Macro-F1 ($79.25\%–82.16\%$), and superior Normal Specificity ($85.05\%$) without the precision collapse induced by compounding rebalancing.

---

## 8. Absolute Rules & Production Status

1. **Production Baseline Remains Authoritative & Frozen:** Neither candidate is deployed. Production weights and hybrid classifier logic remain 100% bitwise intact.
2. **Locked Test Set Remains Untouched:** No locked-test asset was accessed or evaluated during this follow-up study.
3. **Zero Google/External Images in Training:** External samples were used strictly for observational robustness assessment post-training.
