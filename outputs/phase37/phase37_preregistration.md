# OSTEOXAI — PHASE 37 PRE-REGISTRATION PROTOCOL
**Document:** Pre-Registered Confirmation Protocol for Clean Reserve Evaluation  
**Status:** FORMALLY LOCKED & FROZEN  
**Pre-Registration Timestamp:** 2026-09-15T23:01:00Z  
**Protocol Version:** 1.0-FROZEN  
**Mode:** STRICT CONFIRMATION / NO-TUNING  

---

## 1. Protocol Objective
Phase 36 identified `EXP_36_C3` (Clean Inverse-Frequency Weighted Head) as the leading development candidate. The objective of Phase 37 is strictly to evaluate `EXP_36_C3` against the sealed Clean Reserve cohort ($N=507$) exactly once, alongside the frozen Phase 30 production model as a pre-registered comparator, to determine whether C3's generalization holds out-of-distribution without any post-hoc tuning.

---

## 2. Frozen Candidate Specification
- **Candidate ID:** `EXP_36_C3`
- **Candidate Name:** Clean Inverse-Frequency Weighted Head
- **Checkpoint File:** `outputs/phase36/checkpoints/P36_C3_seed_42.pth`
- **Checkpoint SHA-256:** `39eed0180325540cc63ae473f3633ac6b01dd5292391f1ae34139da2192e3df3`
- **Backbone File:** `backend/weights/bone_tumor_efficientnet.pth`
- **Backbone SHA-256:** `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90`
- **Architecture:** BoneTumorEfficientNetB0 (1280D Conv GAP) + Linear(1280, 3) with Dropout(0.2)
- **Training Class Weights:** `[0.6639, 0.8230, 3.5890]`
- **Training Loss:** CrossEntropyLoss
- **Absolute Lock:** Zero modification to weights, thresholds, preprocessing, or architecture.

---

## 3. Pre-Registered Comparator Specification
- **Comparator ID:** `FROZEN_PHASE30_PRODUCTION`
- **Comparator Name:** Phase 30 Final Frozen Production Candidate
- **Checkpoint File:** `models/3class/checkpoints/final_frozen_3class_candidate.pth`
- **Checkpoint SHA-256:** `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f`
- **Architecture:** BoneTumorEfficientNetB0 + CosineMarginHead3Class (m=0.20, s=16.0)
- **Governance:** Evaluated strictly as a baseline comparator on the identical reserve images. Production model remains unmodified.

---

## 4. Reserve Cohort Specification
- **Manifest File:** `outputs/splits/phase32_clean_reserve.csv`
- **Manifest SHA-256:** `708100c57a8261ccd3fb724a97b70497408b0beb35f1d32d2961dbbb30b3f5b3`
- **Expected Sample Size:** $N = 507$
- **Cohort Status:** Sealed since Phase 32 split construction. Authorized for single evaluation pass in Phase 37.

---

## 5. Class Mapping
- `NORMAL` = 0 (`normal_bone`)
- `BENIGN` = 1 (`benign_bone_lesion`)
- `MALIGNANT` = 2 (`osteosarcoma`, `ewings_sarcoma`, `chondrosarcoma`)
- *Invariance Rule:* Never map malignant subtypes to BENIGN or NORMAL.

---

## 6. Preprocessing Pipeline
Standard production-compatible radiograph pipeline:
- Input resolution: $224 \times 224$ pixels
- Normalization: ImageNet channel mean `[0.485, 0.456, 0.406]`, std `[0.229, 0.224, 0.225]`
- Bilinear interpolation, 3-channel RGB.
- Zero custom or image-specific adjustments.

---

## 7. Endpoints
### Primary Endpoint:
- **Balanced Accuracy (BAcc)** on Clean Reserve ($N=507$), computed exactly as the unweighted arithmetic mean of class recalls:
  $$\text{BAcc} = \frac{\text{Recall}_{\text{Normal}} + \text{Recall}_{\text{Benign}} + \text{Recall}_{\text{Malignant}}}{3}$$

### Secondary Endpoints:
- Overall Accuracy
- Macro-averaged F1 Score
- Per-class precision, recall, and F1
- Directional error counts: Malignant→Benign, Malignant→Normal, Benign→Malignant, Normal→Malignant
- Expected Calibration Error (ECE, 10 equal-width bins) and Brier Multi-Class Score
- Prediction confidence statistics (overall, correct, incorrect)
- Secondary subtype analysis: Osteosarcoma, Ewing's Sarcoma, Chondrosarcoma.

---

## 8. Statistical Procedures
1. **95% Bootstrap Confidence Intervals:** 1,000 bootstrap resamples with replacement, fixed random seed = 42, computing 2.5th and 97.5th percentiles for Accuracy, Balanced Accuracy, Macro-F1, and Malignant Sensitivity.
2. **Paired Statistical Comparison:** Exact McNemar's Test (two-tailed binomial test on discordant pairs $b$ and $c$) on paired predictions between `EXP_36_C3` and `FROZEN_PHASE30_PRODUCTION`.

---

## 9. Decision Framework & Outcomes
- **Outcome A (C3 Generalizes Better):** C3 demonstrates clear superiority in balanced accuracy and malignant safety.  
  *Recommendation:* "C3 demonstrates promising external development-cohort generalization; requires formal review before any production replacement."
- **Outcome B (Comparable):** C3 and production perform similarly.  
  *Recommendation:* "Production retained; C3 remains a research candidate."
- **Outcome C (C3 Performs Worse):** Production outperforms C3.  
  *Recommendation:* "Production retained; C3 rejected or retained only for research analysis."

---

## 10. Anti-Tuning Declaration
Under this pre-registration protocol:
- Exactly ONE reserve evaluation pass is authorized.
- Zero reserve-based fine-tuning, retraining, threshold adjustment, temperature scaling, or subset cherry-picking is permitted.
- The reserve evaluation result is definitive and final for candidate `EXP_36_C3`.
