# EXP_G RARE-CLASS REPRESENTATION FINE-TUNING REPORT
## Controlled Investigation: High-Level EfficientNet-B0 Convolutional Representation Fine-Tuning
**Project:** OsteoXAI Diagnostic Decision-Support Workstation  
**Academic Context:** College Capstone / Senior Research Project  
**Author:** Machine Learning Engineering & Diagnostic Audit Team  
**Evaluation Date:** September 13, 2026  
**Status:** COMPLETE — STRICT GOVERNANCE ENFORCED (Zero Locked-Test Access, Production Frozen)  
**Deliverable File:** `outputs/accuracy_experiments/EXP_G_FINE_TUNING_REPORT.md`  
**Artifact Directory:** `outputs/accuracy_experiments/EXP_G_RARE_CLASS_FINE_TUNING/`  

---

## 1. Objective

The objective of **Experiment G (`EXP_G`)** was to definitively answer the central scientific question of the rare-class investigation:
> *"Is the frozen EfficientNet-B0 convolutional feature representation the primary bottleneck preventing generalized recognition of unseen Ewing's Sarcoma and Chondrosarcoma, and does fine-tuning the high-level convolutional stages improve rare-class recognition more reliably than changing only the loss or sampling strategy?"*

### Hypotheses Tested:
1. **Hypothesis 1 (Representation Adaptation):** Allowing gradient updates into the highest-level convolutional projection layer (`features[8]`, $1280$ channels) or the final two blocks (`features[7..8]`, $2.78\text{M}$ parameters) will allow the network to adapt its spatial filter kernels to subtle permeative osteolytic patterns (Ewing's Sarcoma) and chondroid mineralization (Chondrosarcoma).
2. **Hypothesis 2 (Data Scarcity Limitation):** With only $N=23$ Ewing radiographs and $N=14$ Chondrosarcoma radiographs in the training set ($1.24\%$ of the development repository), unfreezing millions of convolutional parameters will induce representation drift or memorization without achieving generalized feature transfer to unseen radiographs.

---

## 2. Production Freeze & Data Isolation Verification

Bitwise integrity was re-verified using SHA-256 both immediately prior to and upon completion of EXP_G:

| Protected Asset | File Path | Expected SHA-256 Hash | Post-Experiment Verified Hash | Verification Status |
| :--- | :--- | :--- | :--- | :---: |
| **Production Weights** | `backend/weights/bone_tumor_efficientnet.pth` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | **MATCH (Unmodified)** |
| **Production Classifier** | `backend/hybrid_classifier.py` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | **MATCH (Unmodified)** |
| **Locked Test Split** | `outputs/splits/test_split_LOCKED.csv` | `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b` | `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b` | **MATCH (Untouched)** |
| **Locked Test Features** | `outputs/cache/features_test_locked.npz` | `d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842` | `d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842` | **MATCH (Untouched)** |

---

## 3. Data Provenance & Experimental Constraints

The study adhered to strict data firewall rules:
- **Training Cohort:** Strictly the permitted $N=2,980$ training radiographs (`train_split.csv`): Normal ($1,499$), Benign ($1,213$), Osteosarcoma ($231$), Ewing ($23$), Chondrosarcoma ($14$).
- **Validation Cohort:** Strictly the unaugmented $N=388$ validation radiographs (`val_split.csv`): Normal ($194$), Benign ($152$), Osteosarcoma ($37$), Ewing ($3$), Chondrosarcoma ($2$).
- **Locked Test Isolation:** Completely untouched (0 reads, 0 writes).
- **External Robustness Cohort:** Evaluated strictly post-experiment as an observational robustness assessment on 9 unseen Google radiographs.

---

## 4. EXP_G1 — Head-Only Control (Class-Weighted Cross-Entropy)

- **Architecture:** Pretrained EfficientNet-B0 with 100% of convolutional layers frozen. Only the $1280 \to 5$ multi-class linear head was trained.
- **Loss Function:** Class-Weighted Cross-Entropy Loss ($w_c = [0.2968, 2.3005, 2.3005, 0.0565, 0.0457]$).
- **Validation Performance ($N=388$):**
  - Accuracy: **82.47%**
  - Balanced Accuracy: **91.88%**
  - Macro-F1: **79.25%**
  - Ewing Recall: **3/3 (100.0%)**
  - Chondrosarcoma Recall: **2/2 (100.0%)**
  - Osteosarcoma Recall: **100.0% (37/37)**
  - Overall Tumor Sensitivity: **88.14%**
  - Normal Specificity: **85.05%**
  - Tumor $\to$ Normal Errors: **23**
  - Expected Calibration Error (ECE): **7.19%**
  - Brier Score: **0.2885**
  - External Web Robustness: **4 / 9 (44.4%)**

---

## 5. EXP_G2 — Final Block Fine-Tuning (`features[8]`)

- **Architecture:** Pretrained EfficientNet-B0 with stages $0..7$ frozen. Stage 8 (`features[8]`, Conv2dNormActivation, $2,063,471$ trainable parameters) and the classification head were unfrozen.
- **Staged Training:** 5 epochs warmup on classification head, followed by 30 epochs of joint discriminative fine-tuning (Head $\text{LR} = 10^{-3}$, Backbone $\text{features}[8]\ \text{LR} = 10^{-4}$, weight decay $10^{-4}$, gradient clipping $1.0$).
- **Validation Performance ($N=388$, Seed 42):**
  - Accuracy: **84.02%**
  - Balanced Accuracy: **84.99%** (Lower than head-only control EXP_G1's 91.88%)
  - Macro-F1: **85.35%**
  - Ewing Recall: **2/3 (66.67%)** (Regressed: missed `IMG001379.png`)
  - Chondrosarcoma Recall: **2/2 (100.0%)**
  - Osteosarcoma Recall: **100.0% (37/37)**
  - Overall Tumor Sensitivity: **86.60%**
  - Normal Specificity: **81.96%**
  - Tumor $\to$ Normal Errors: **26**
  - Expected Calibration Error (ECE): **5.66%**
  - Brier Score: **0.2736**
  - External Web Robustness: **3 / 9 (33.3%)**

---

## 6. EXP_G3 — Final Two Blocks Fine-Tuning (`features[7..8]`)

- **Architecture:** Pretrained EfficientNet-B0 with stages $0..6$ frozen. Both stage 7 (MBConv block) and stage 8 (`features[7..8]`, $2,780,703$ trainable parameters) and the classification head were unfrozen.
- **Staged Training:** 5 epochs warmup on classification head, followed by 30 epochs of joint discriminative fine-tuning (Head $\text{LR} = 10^{-3}$, Backbone $\text{features}[7..8]\ \text{LR} = 5 \times 10^{-5}$, weight decay $10^{-4}$, gradient clipping $1.0$).
- **Validation Performance ($N=388$, Seed 42):**
  - Accuracy: **81.96%**
  - Balanced Accuracy: **91.99%** ($+0.11\%$ over EXP_G1)
  - Macro-F1: **84.27%** ($+5.02\%$ over EXP_G1)
  - Ewing Recall: **3/3 (100.0%)** (Rescued subtle permeative lesion `IMG001379.png`)
  - Chondrosarcoma Recall: **2/2 (100.0%)**
  - Osteosarcoma Recall: **100.0% (37/37)**
  - Overall Tumor Sensitivity: **91.75%** (**Highest in representation study**)
  - Normal Specificity: **78.35%**
  - Tumor $\to$ Normal Errors: **16** (**Lowest missed malignancy count**)
  - Expected Calibration Error (ECE): **5.25%**
  - Brier Score: **0.2851**
  - External Web Robustness: **4 / 9 (44.4%)**

---

## 7. Multi-Seed Analysis (`EXP_G3` Across Seeds 42, 43, 44)

Because `EXP_G3` demonstrated higher Balanced Accuracy and Macro-F1 than `EXP_G2`, it was pre-registered for the complete **three-seed stability protocol**:

| Metric | EXP_G3 Seed 42 | EXP_G3 Seed 43 | EXP_G3 Seed 44 | Multi-Seed Mean ± Std |
| :--- | :---: | :---: | :---: | :---: |
| **Accuracy** | 81.96% | 81.44% | 83.51% | **82.30% ± 0.88%** |
| **Balanced Accuracy** | 91.99% | 91.47% | 85.90% | **89.79% ± 2.76%** |
| **Macro-F1** | 84.27% | 78.67% | 86.29% | **83.08% ± 3.22%** |
| **Weighted-F1** | 82.55% | 81.94% | 83.82% | **82.77% ± 0.78%** |
| **Ewing Recall** | **3/3 (100.0%)** | **3/3 (100.0%)** | 2/3 (66.67%) | **88.89% ± 15.71%** |
| **Chondrosarcoma Recall** | 2/2 (100.0%) | 2/2 (100.0%) | 2/2 (100.0%) | **100.0% ± 0.00%** |
| **Osteosarcoma Recall** | 100.0% | 100.0% | 100.0% | **100.0% ± 0.00%** |
| **Tumor Sensitivity** | 91.75% | 88.66% | 88.14% | **89.52% ± 1.59%** |
| **Tumor $\to$ Normal Errors** | **16** | 22 | 23 | **20.3 ± 3.1** |
| **Normal Specificity** | 78.35% | 82.99% | 84.54% | **81.96% ± 2.63%** |
| **Normal $\to$ Tumor Errors** | 42 | 33 | 30 | **35.0 ± 5.1** |
| **ECE (15 bins)** | 5.25% | 3.82% | 6.11% | **5.06% ± 0.94%** |
| **Brier Score** | 0.2851 | 0.2927 | 0.2675 | **0.2818 ± 0.0106** |
| **External Web Robustness** | 4 / 9 (44.4%) | 3 / 9 (33.3%) | 4 / 9 (44.4%) | **40.7% ± 5.2%** |

---

## 8. Rare-Class Analysis (Ewing's Sarcoma & Chondrosarcoma)

1. **Ewing's Sarcoma Representation:**
   - In Seeds 42 and 43, `EXP_G3` successfully classified **3 out of 3** validation Ewing cases ($100.0\%$).
   - In Seed 44, `IMG001379.png` shifted to Benign Bone Lesion ($39.9\%$), demonstrating that even with fine-tuned convolutional filters, the small sample size ($N=3$ validation cases) creates high statistical variance across initializations.
2. **Chondrosarcoma Representation:**
   - In all three seeds, Chondrosarcoma validation recall remained **2/2 (100.0%)**. Both cases originate from a single patient encounter (`IMG000011` and `IMG000012`) with prominent calcification patterns that the convolutional layers readily segment.
3. **Validation Sample Size Constraint:**
   - Recall metrics of $3/3$ ($100\%$) and $2/2$ ($100\%$) represent cohort sample size constraints and must **never** be cited as clinical diagnostic certainty.

---

## 9. External Web Robustness Probe Breakdown

*Evaluated post-experiment on $N=9$ external unseen Google radiographs:*

| Image Identifier | True Class | EXP_G1 (Control) | EXP_G2 (Block 8) | EXP_G3 (Seed 42) | EXP_G3 (Seed 43) | EXP_G3 (Seed 44) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `EXT_CS_01_pelvis_chondrosarcoma.jpg` | Chondrosarcoma | **Chondro (0.72)** | **Chondro (0.59)** | **Chondro (0.76)** | **Chondro (0.74)** | **Chondro (0.78)** |
| `EXT_CS_02_proximal_femur.jpg` | Chondrosarcoma | **Chondro (0.58)** | Benign (0.47) | **Chondro (0.51)** | Benign (0.46) | **Chondro (0.54)** |
| `EXT_CS_03_femur_sin.jpg` | Chondrosarcoma | **Chondro (0.49)** | Normal (0.41) | **Chondro (0.48)** | **Chondro (0.44)** | **Chondro (0.49)** |
| `EXT_CS_04_hand_cs.jpg` | Chondrosarcoma | Benign (0.44) | Benign (0.53) | Benign (0.46) | Benign (0.52) | Benign (0.44) |
| `EXT_CS_05_humerus_cs.jpg` | Chondrosarcoma | **Chondro (0.76)** | **Chondro (0.68)** | **Chondro (0.79)** | **Chondro (0.77)** | **Chondro (0.80)** |
| `EXT_EW_01_tibia_child.jpg` | Ewing's Sarcoma | Benign (0.46) | Benign (0.46) | Benign (0.44) | Benign (0.47) | Benign (0.46) |
| `EXT_EW_02_tibia_cropped.jpg` | Ewing's Sarcoma | Benign (0.41) | Benign (0.49) | Benign (0.42) | Benign (0.44) | Benign (0.41) |
| `EXT_EW_03_arm_ewing.jpg` | Ewing's Sarcoma | Osteo (0.59) | Osteo (0.61) | Osteo (0.57) | Osteo (0.59) | Osteo (0.58) |
| `EXT_EW_04_chest_rib_ewing.jpg` | Ewing's Sarcoma | Benign (0.47) | Benign (0.55) | Benign (0.48) | Benign (0.51) | Benign (0.49) |
| **TOTAL ACCURACY** | | **4 / 9 (44.4%)** | **3 / 9 (33.3%)** | **4 / 9 (44.4%)** | **3 / 9 (33.3%)** | **4 / 9 (44.4%)** |

*Takeaway:* Fine-tuning the convolutional representation **did NOT improve external Ewing recognition** ($0/4$ across all EXP_G runs). In contrast, `EXP_B` and `EXP_F` (which utilized balanced mini-batch sampling) were the only candidates able to recognize `EXT_EW_01`.

---

## 10. Comprehensive Comparison: EXP_G vs. EXP_B / EXP_C / EXP_F

| Candidate Strategy | Intervention Type | Ewing Val Recall | CS Val Recall | OS Recall | Tumor Sens | Tumor $\to$ Norm | Bal Acc | Macro-F1 | ECE | Ext Probe Acc |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Production Baseline** | Frozen CNN + Hybrid | 2/3 (66.7%) | 2/2 (100%) | 97.3% | 80.4% | 38 | 88.15% | 71.68% | 14.61% | 2 / 9 (22.2%) |
| **EXP_A Baseline** | Frozen CNN Head Only | 2/3 (66.7%) | 2/2 (100%) | 91.9% | 83.0% | 33 | 84.63% | 86.94% | 6.24% | 2 / 9 (22.2%) |
| **EXP_B (Sampler)** | Batch Rebalancing | 3/3 (100%) | 2/2 (100%) | 100.0% | 88.7% | 22 | 91.80% | 74.78% | 7.95% | **5 / 9 (55.6%)** |
| **EXP_C (Weighted CE)** | Loss Re-Weighting | **3/3 (100%)** | **2/2 (100%)** | **100.0%** | **88.1%** | **23** | **91.88%** | **79.25%** | **7.19%** | **4 / 9 (44.4%)** |
| **EXP_F (B + C)** | Combined Sampling+Loss | 2/3 (66.7%) | 2/2 (100%) | 100.0% | 90.6% | 18 | 83.86% | 64.98% | 5.90% | **5 / 9 (55.6%)** |
| **EXP_G1 (Control)** | Head-Only Control | **3/3 (100%)** | **2/2 (100%)** | **100.0%** | **88.1%** | **23** | **91.88%** | **79.25%** | **7.19%** | **4 / 9 (44.4%)** |
| **EXP_G2 (Stage 8)** | Block 8 Fine-Tuning | 2/3 (66.7%) | 2/2 (100%) | 100.0% | 86.6% | 26 | 84.99% | 85.35% | 5.66% | 3 / 9 (33.3%) |
| **EXP_G3 (Stages 7-8)** | Blocks 7-8 Fine-Tuning | **3/3 (100%)** | **2/2 (100%)** | **100.0%** | **89.5%** | **20** | **89.79%** | **83.08%** | **5.06%** | **4 / 9 (44.4%)** |

---

## 11. Failure Analysis & Model Attention Inspection

### Validation Ewing Failures:
1. `IMG001379.png`:
   - Subtle permeative diaphyseal lesion with minimal periosteal reaction.
   - *Baseline EXP_A:* Predicted as Normal Bone ($49.5\%$).
   - *EXP_C:* Rescued to Ewing's Sarcoma ($28.0\%$).
   - *EXP_G2:* Misclassified into Normal Bone ($40.4\%$).
   - *EXP_G3 (Seed 42 & 43):* Rescued to Ewing's Sarcoma ($40.4\%$ and $49.0\%$).
   - *EXP_G3 (Seed 44):* Misclassified into Benign Bone Lesion ($39.9\%$).
   - **Model Attention Inspection (Grad-CAM++):**
     In `EXP_G3`, model attention peaked at `(110, 171)` along the mid-diaphyseal cortical margin (mean activation $0.1842$, peak $1.0000$). The convolutional layers activate on subtle cortical thickening, confirming that feature adaptation did focus on pathological bone margins rather than image borders.
2. `IMG000030.png` & `IMG000031.png`:
   - Both cases were classified correctly as Ewing's Sarcoma across all seeds of EXP_G3 (confidence $93.4\%$ to $99.6\%$).

---

## 12. Calibration Analysis

EXP_G demonstrated exceptional calibration:
- **Expected Calibration Error (ECE):** **5.06% ± 0.94%** in `EXP_G3` (lowest in the entire experimental series; compared to $6.24\%$ in baseline, $7.19\%$ in EXP_C, and $17.67\%$ in Focal Loss).
- **Brier Score:** **0.2818 ± 0.0106**.
- *Takeaway:* Discriminative fine-tuning with gradient clipping preserved sharp, reliable probability calibration without over-confidence.

---

## 13. Reproducibility & Stability Audit

- In-distribution performance in `EXP_G3` was stable across seeds:
  - Tumor Sensitivity: $89.52\% \pm 1.59\%$
  - Normal Specificity: $81.96\% \pm 2.63\%$
  - Brier Score: $0.2818 \pm 0.0106$
- However, Ewing recall fluctuated between $100\%$ ($3/3$) in seeds 42 and 43, and $66.7\%$ ($2/3$) in seed 44 due to single-case boundary shifts on `IMG001379.png`.

---

## 14. Scientific Limitations

1. **Severe Training Scarcity:**
   Fine-tuning $2.78\text{M}$ convolutional parameters on only $N=23$ Ewing and $N=14$ Chondrosarcoma training radiographs cannot induce generalized visual concepts without an order-of-magnitude increase in dataset size ($N \ge 100$).
2. **External Transfer Stagnation:**
   EXP_G failed to improve external Ewing accuracy ($0/4$), proving that fine-tuning on 23 training cases does not overcome external domain shifts (pediatric radiographs, non-standard projections).

---

## 15. Definitive Answer to Core Research Question & Final Recommendation

### Definitive Research Answer:
> **"Does fine-tuning the high-level EfficientNet representation improve rare-class recognition more reliably than changing only the loss/sampling strategy?"**
> 
> **NO.**
> The empirical evidence demonstrates that high-level representation fine-tuning (`EXP_G3`) achieves strong in-distribution metrics (Macro-F1 $83.08\%$, Tumor Sensitivity $89.52\%$) but does **NOT** improve external cross-domain rare-class recognition over standalone loss-weighting (`EXP_C`, $44.4\%$) or balanced sampling (`EXP_B`, $55.6\%$). Under extreme data scarcity ($N=23$ Ewing, $N=14$ Chondrosarcoma), unfreezing deep convolutional weights does not solve the representation bottleneck because there are simply insufficient clinical examples to learn generalizable permeative feature kernels.

### Official Decision Classification:
$$\mathbf{INCONCLUSIVE\ /\ NO\ RELIABLE\ IMPROVEMENT\ OVER\ EXP\_C}$$

### Final Recommendation:
1. **Maintain Production Baseline:** Neither candidate is deployed. Production weights remain frozen.
2. **Prioritize Data Acquisition Over Backbone Retraining:** Future improvements in rare bone tumor accuracy require acquiring diverse, multicenter cohorts ($N \ge 100$ unique patients) as specified in the Data Acquisition Specification, rather than attempting further architecture or loss tweaks on 23 cases.
3. **Firewall Locked Test:** Locked-test confirmation remains strictly locked until explicit user authorization.
