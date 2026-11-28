# Phase 7 Comprehensive Leakage & Independence Audit Report
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Audit Scope**: Patient Overlap, Multi-View Leakage, Cache Contamination, and BTXRD Overlap  
**Date**: September 2026  
**Final Leakage Status**: **PASS_WITH_LIMITATIONS**  

---

## 1. Executive Summary & Evaluation Dimensions

The Phase 7 Leakage Audit investigated ten distinct failure modes across the verified rare-class cohort ($N=35$ unique patients, $48$ plain radiographs) and the frozen production baseline:

| Dimension | Risk Evaluated | Findings | Status |
| :--- | :--- | :--- | :---: |
| **1. Patient Overlap** | Multiple records originating from same patient across splits | In the current frozen cohort, multi-view encounters are strictly grouped under unique `patient_group_id`. Zero multi-view splitting exists. | **PASS** |
| **2. Exact Image Overlap** | Bit-for-bit identical files across different filenames | Bit-for-bit SHA-256 screening confirmed 0 exact duplicate collisions across the 48 radiographs. | **PASS** |
| **3. Perceptual Duplicates** | Cropped, rotated, or rescaled versions of same image | 64-bit perceptual difference hashing (`dHash`) confirmed all admitted PMC assets have Hamming distance >= 18 bits from baseline images. | **PASS** |
| **4. Same-Study Overlap** | AP and Lateral views from single study split across partitions | All multi-view studies are bound to single patient entities. No active split was generated. | **PASS** |
| **5. Sequential Views** | Follow-up surveillance scans of same patient | All longitudinal series are assigned to single `patient_group_id`. | **PASS** |
| **6. Source Leakage** | Single institutional source dominating one partition | Documented in source audit; future splitting requires institutional stratification. | **PASS** |
| **7. BTXRD Leakage** | External candidate archives derived from BTXRD | Root `BTXRD.zip` and synthetic derivatives (`farisd16`) detected and 100% rejected. | **PASS** |
| **8. Preprocessing Leakage** | Normalization parameters computed across partitions | Normalization parameters are frozen to ImageNet / baseline train statistics. | **PASS** |
| **9. Feature-Cache Leakage** | Locked test features present in development caches | Locked test feature cache (`features_test_locked.npz`) remains unaccessed and isolated. | **PASS** |
| **10. Checkpoint Leakage** | Production weights overwritten by experimental runs | Production weights (`bone_tumor_efficientnet.pth`) remain strictly read-only. | **PASS** |

---

## 2. Leakage Verdict Justification: PASS_WITH_LIMITATIONS

The overall verdict is designated **`PASS_WITH_LIMITATIONS`**:
1. **Pass Criteria Met:** There is zero patient overlap, zero duplicate leakage, zero BTXRD contamination, and zero feature cache leakage within the verified cohort.
2. **Limitations Documented:** Because the current cohort contains only **19 Ewing** and **16 Chondrosarcoma** unique patients, an active 70/15/15 train/validation/test split cannot be created without rendering the test partition statistically unviable ($N \approx 2-3$ cases per class).
3. **Conclusion:** Data integrity is 100% verified, but retraining is **EMBARGOED** pending institutional cohort expansion.
