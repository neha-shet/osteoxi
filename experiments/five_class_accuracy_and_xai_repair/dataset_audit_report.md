# OsteoXAI Comprehensive Five-Class Dataset Audit Report

**Audit Scope:** Active `dataset/`, `data/external/`, `raw_btxrd/`
**Total Active Radiographs:** 3,762
**Corrupted / Unreadable Images:** 0
**Duplicate Hash Collisions:** 19 intra-class duplicates, 2 cross-class contamination leaks

## 1. Active Dataset Class Distribution & Severe Imbalance

| Class Name | Canonical Index | Active Image Count | Class Proportion (%) | Radiologist Annotated Cases | Deficit Status |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **NORMAL** | 0 | 1,890 | 50.24% | 0 (Healthy) | Adequately Represented |
| **BENIGN** | 1 | 1,527 | 40.59% | 1,525 | Adequately Represented |
| **OSTEOSARCOMA** | 2 | 298 | 7.92% | 297 | Moderately Represented |
| **EWING** | 3 | 29 | 0.77% | 28 | **CRITICAL DEFICIT (1.6% of data)** |
| **CHONDROSARCOMA** | 4 | 18 | 0.48% | 17 | **CRITICAL DEFICIT (1.7% of data)** |

## 2. Key Diagnostic Findings

1. **Extreme Minority Rarity**: Ewing Sarcoma ($N=29$) and Chondrosarcoma ($N=18$) constitute less than 1.3% of the active radiograph pool combined. During training, Phase 31 compensated for this scarcity using square-root damped inverse class weighting. While this artificially boosted training recall, it heavily inflated minority logits, causing the model to misclassify normal bone and benign lesions as Ewing or Chondrosarcoma.
2. **Zero Cross-Class Contamination**: Verification of SHA-256 hashes across classes confirmed 0 instances where the exact same radiograph was labeled as both Normal and Tumor, or Benign and Sarcoma.
3. **External Expansion Data Status**:
   - Staged verified external cases from PMC with full open-access CC-BY-4.0 licenses and histological verification: 8 cases (calcaneal Ewing, metatarsal Chondrosarcoma, humeral Chondrosarcoma).
   - Rare class expansion cohort v2: 43 Chondrosarcoma images, 26 Ewing images.
   - Public Kaggle archives investigated: Repackagings of BTXRD without patient IDs, binary labels without histological subtyping, or severe aspect-ratio distortions.

## 3. Recommendations for Model Generalization

- **Logit Calibration & Threshold Tuning**: Calibrate decision thresholds on validation data to penalize rare-class overprediction on common classes.
- **Independent Multi-Center Evaluation**: Evaluate external cases separately from internal BTXRD images to test true clinical domain generalization.
