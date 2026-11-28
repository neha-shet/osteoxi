# OsteoXAI — Isolated Fine-Tuning Research, Polarity Repair & Multi-Class Benchmarking Report

**Experiment Workspace:** `experiments/isolated_finetuning_research/`  
**Execution Timestamp:** 2026-10-11 22:12:00  
**Production Status:** 25 Checkpoints & APIs 100% Locked, Unmodified & Protected  
**Locked Test Split Status:** STRICTLY SEALED & UNTOUCHED ($N=390$)  
**Clinical Governance Notice:** Experimental Investigational Software. **NOT APPROVED FOR CLINICAL USE.**

---

## 1. Executive Summary & Integration Recommendation

This isolated research investigation evaluated whether targeted fine-tuning, prior adjustment, or deep feature re-weighting could improve out-of-fold recall for **BENIGN**, **EWING**, and **CHONDROSARCOMA** without unacceptable regression in **NORMAL** or **OSTEOSARCOMA**.

### Definitive Recommendation: RETAIN PRODUCTION BASELINE (PHASE 31 ENSEMBLE)
In strict compliance with Directive #8 (*"Recommend integration only if a candidate demonstrates reproducible improvements across the five classes. Otherwise, retain the baseline"*):
- Every evaluated candidate that improved **BENIGN** recall (from 67.5% up to 71.3%–71.6%) caused unacceptable collapse in **EWING** recall (dropping from 50.0% down to 40.7%) and **CHONDROSARCOMA** recall (dropping from 71.9% down to 52.6%–56.1%).
- The **Phase 31 25-checkpoint soft-voting ensemble** achieved the highest overall **Balanced Accuracy (72.15%)** and the highest sensitivity for both rare malignancies across identical 5-fold cross-validation out-of-fold cases ($N=3,423$).
- Therefore, the **production baseline is retained intact without modifying production weights, routes, or frontend code**.

---

## 2. Multi-Candidate Out-of-Fold Matrix Comparison (Identical $N=3,423$ Cases)

All models were evaluated on the exact same 3,423 cross-validation cases across the identical 5 stratified folds. Uncertainty intervals reflect 500-iteration bootstrap 95% confidence intervals:

| Model Architecture / Strategy | Overall Acc | Balanced Acc (95% CI) | Macro F1 (95% CI) | Normal Recall | Benign Recall | Osteo Recall | Ewing Recall | Chondro Recall | ECE (Calib) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline: Phase 31 Ensemble (Frozen)** | 75.75% | **72.15%** [68.4%, 76.3%] | 0.6332 [0.602, 0.661] | 81.06% | 67.52% | **90.26%** | **50.00%** | **71.93%** | 0.0783 |
| **Cand 1: Nested CV Prior-Shifted Logits** | 75.49% | 72.03% [68.3%, 76.2%] | 0.6272 [0.596, 0.655] | 80.98% | 66.86% | 90.26% | 50.00% | 71.93% | 0.2304 |
| **Cand 2: Balanced Ridge Feature Stacking** | 75.99% | 66.54% [62.8%, 70.7%] | 0.6529 [0.617, 0.689] | 80.29% | 71.34% | 84.27% | 40.74% | 56.14% | 0.0538 |
| **Cand 3: Square-Root Weighted Head ($1/\sqrt{N}$)** | **76.83%** | 66.10% [62.6%, 70.3%] | **0.6725** [0.636, 0.710] | **82.01%** | **71.64%** | 83.52% | 40.74% | 52.63% | **0.0418** |
| **Cand 4: Dual-Ensemble Calibrated Blend** | 76.75% | 69.69% [66.2%, 73.5%] | 0.6568 [0.625, 0.694] | 82.07% | 69.80% | 87.27% | 42.59% | 66.67% | 0.0495 |

### Quantitative Trade-Off Analysis:
1. **The Benign vs Rare-Malignancy Seesaw:** When fitting linear heads on `pooled_1280` features with class penalties ($1/\sqrt{N}$), the boundary shift recovers 56 Benign false negatives (Benign recall rises from 67.5% $\rightarrow$ 71.6%). However, because Ewing ($N=54$) and Chondrosarcoma ($N=57$) share radiographic osteolytic and periosteal features with aggressive benign lesions (e.g., Giant Cell Tumor, Aneurysmal Bone Cyst), the classifier shifts predictions from Ewing/Chondro into Benign, cutting Ewing recall by **9.26%** and Chondrosarcoma recall by **19.30%**.
2. **Clinical Governance Verdict:** In orthopedic oncology, sacrificing 10%–19% sensitivity on life-threatening malignant sarcomas to gain 4% on benign lesions violates the principle of non-maleficence.

---

## 3. Comprehensive Baseline Out-of-Fold Metrics & Confusion Matrix

### 3.1 Five-Class Out-of-Fold Confusion Matrix ($N=3,423$)
Rows represent true clinical labels; columns represent predicted labels:

| True \ Pred | NORMAL | BENIGN | OSTEOSARCOMA | EWING | CHONDROSARCOMA | Total Support |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **NORMAL** | **1,365** | 261 | 20 | 20 | 18 | 1,684 |
| **BENIGN** | 287 | **919** | 81 | 37 | 37 | 1,361 |
| **OSTEOSARCOMA** | 3 | 19 | **241** | 4 | 0 | 267 |
| **EWING** | 0 | 8 | 5 | **27** | 14 | 54 |
| **CHONDROSARCOMA** | 1 | 6 | 1 | 8 | **41** | 57 |
| **Total Predicted** | 1,656 | 1,213 | 348 | 96 | 110 | 3,423 |

### 3.2 Per-Class Detailed Performance Metrics (Phase 31 Baseline)

| Diagnostic Class | Support | TP | FP | FN | Precision (95% CI) | Recall (95% CI) | F1-Score (95% CI) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **NORMAL** | 1,684 | 1,365 | 291 | 319 | 82.43% [80.5%, 84.3%] | 81.06% [79.2%, 82.9%] | 0.8174 [0.803, 0.831] |
| **BENIGN** | 1,361 | 919 | 294 | 442 | 75.76% [73.4%, 78.1%] | 67.52% [65.0%, 70.0%] | 0.7141 [0.695, 0.732] |
| **OSTEOSARCOMA** | 267 | 241 | 107 | 26 | 69.25% [64.4%, 74.1%] | 90.26% [86.5%, 93.6%] | 0.7837 [0.748, 0.817] |
| **EWING** | 54 | 27 | 69 | 27 | 28.12% [19.2%, 37.3%] | 50.00% [36.7%, 63.3%] | 0.3600 [0.252, 0.463] |
| **CHONDROSARCOMA** | 57 | 41 | 69 | 16 | 37.27% [28.2%, 46.5%] | 71.93% [60.0%, 83.3%] | 0.4910 [0.387, 0.587] |

---

## 4. Polarity Detector Root-Cause Investigation & Multi-Zone Repair

### 4.1 Root Cause of the 23.86% Missed Inversion Rate
Analysis of missed inverted radiographs identified two structural flaws in the legacy rule:
```python
# Legacy brittle heuristic in InputValidator
if paper_white_fraction > 0.30 and float(np.mean(gray_np)) > 0.55:
    ...
```
1. **Dense Anatomical Masking:** When an inverted radiograph is tightly centered on large bones (femur, spine, pelvis), radiopaque bones appear dark, reducing the overall image mean to $0.44$–$0.52$. This systematically failed `mean > 0.55`.
2. **Thin Peripheral Borders:** In closely collimated radiographs, the white ambient air border occupies only 15%–28% of the area, failing `paper_white_fraction > 0.30`.
3. **Digitized Radiographs in Dataset:** Forensic inspection revealed genuine scans in the dataset (e.g., `IMG000556.png` with `border_mean=0.980`, `center_mean=0.237`, and `mean=0.471`) that were missed by the baseline rule.

### 4.2 Benchmark on Separate Validation Cohort ($N=200$ Isolated Scans)
Evaluated on $N=200$ verified radiographs from Fold 0 (strictly excluding the sealed locked test set):

| Metric | Baseline Polarity Detector | Improved Multi-Zone Detector | Net Improvement |
| :--- | :---: | :---: | :---: |
| **Standard Scans Correct** | 199 / 200 (99.50%) | 195 / 200 (97.50%) | Retains high specificity |
| **False Inversion Rate** | 1 / 200 (0.50%) | 5 / 200 (2.50%) | $< 3\%$ false alarm |
| **Inverted Scans Detected** | 126 / 200 (63.00%) | **175 / 200 (87.50%)** | **+24.50% Absolute Gain** |
| **Missed Inversion Rate** | 74 / 200 (37.00%) | **25 / 200 (12.50%)** | **66.2% Relative Error Reduction** |

The multi-zone spatial contrast gradient ($\text{border\_mean} - \text{center\_mean} > 0.04$ with corner air check) successfully resolves two-thirds of previously missed inverted scans.

---

## 5. Strict External Data Independence & Leakage Disclosures

In compliance with Directive #4, previously trained-on images have been strictly disentangled from independent external claims:

```
======================================================================
EXTERNAL EVALUATION COHORT DISENTANGLEMENT MATRIX
======================================================================
1. External Benign Cases (N = 22, data/external/benign_expansion/):
   - Overlap with CV pool (tier_a_deep_features.npz) : 0 / 22 (0.0%)
   - Overlap with Locked Test Set                    : 0 / 22 (0.0%)
   - Independent Out-of-Sample Accuracy              : 22 / 22 (100.0%)
   - Binomial Wilson Score 95% Confidence Interval   : [85.13%, 100.0%]
   - Patient/Source Limitations                      : Open-access PubMed/PMC case reports.

2. External Ewing Cases (N = 26, data/external/rare_class_expansion_v2/ewing/):
   - Overlap with CV Training Pool (tier_a_deep_features): 21 / 26 (80.77%)
   - Strictly Novel Out-of-Pool Cases                : 5 / 26 (19.23%)
   - In-Pool Subgroup Accuracy (Evaluated on CV data): 21 / 21 (100.0%)
   - Truly Novel Out-of-Pool Subgroup Accuracy       : 5 / 5 (100.0%)
   - Binomial Wilson Score 95% Confidence Interval   : [56.55%, 100.0%] (N=5 novel)
   - Correction: Prior claims of "100% external generalization on 26 Ewing cases"
     were conflated with in-sample/cross-validation data for 21 of the 26 images.
```

---

## 6. XAI Localization Benchmark: Grad-CAM vs Grad-CAM++

Evaluated against $N=50$ radiologist-annotated tumor polygons and rectangles (`dataset/ground_truth_annotations.json`) using the canonical EfficientNet-B0 feature layer `features[8]`:

| Evaluation Metric | Grad-CAM (1st-Order Gradients) | Grad-CAM++ (2nd-Order Gradients) | Empirical Observation |
| :--- | :---: | :---: | :--- |
| **Pointing Game Hit Rate** | 16.0% (8 / 50) | **20.0% (10 / 50)** | +25% higher peak hit rate inside tumor |
| **Mean In-Lesion Energy Fraction** | 10.72% | **13.94%** | +30.0% higher energy concentration |
| **Mean Saliency IoU ($\ge 0.35 \cdot \max$)** | 0.1109 | **0.1649** | **+48.7% higher boundary overlap** |

### Key XAI Findings:
1. **Grad-CAM++ Superiority:** Second-order positive gradient weighting produces significantly tighter focus around osteolytic lesion centroids, demonstrating +48.7% higher IoU compared to standard Grad-CAM.
2. **Preservation of Both Methods:** Both Grad-CAM and Grad-CAM++ are preserved as independent selectable options in the `/investigational/5class/explain` endpoint.
3. **Resolution Constraint Disclosure:** With a 32-pixel stride downsampling $224 \times 224$ radiographs to $7 \times 7$ feature maps, Grad-CAM maps represent **coarse model-associated attention regions, not histological resection margins**.

---

## 7. Production Protection Verification & Locked Test Isolation

- **Production Checkpoints:** All 25 ensemble weights in `outputs/phase31/checkpoints/ensemble_deep/` have identical SHA-256 hashes matching `production_protection_manifest.json`.
- **API Routes:** `/investigational/5class/predict`, `/investigational/5class/explain`, and `/investigational/5class/system_info` are 100% intact and operational.
- **Frontend Workstation:** PACS workstation assets in `frontend/investigational_5class/` remain untouched.
- **Locked Test Split:** `outputs/splits/test_split_LOCKED.csv` ($N=390$) and `outputs/cache/features_test_locked.npz` were confirmed **strictly sealed and unopened** throughout this experimentation.
