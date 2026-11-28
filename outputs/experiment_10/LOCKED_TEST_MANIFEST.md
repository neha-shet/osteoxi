# Experiment 10 — Locked Test Dataset Manifest
**Document ID:** `outputs/experiment_10/LOCKED_TEST_MANIFEST.md`  
**Evaluation Cohort:** LOCKED TEST SPLIT (Unseen Test Data)  
**Creation Date:** 2026-09-13  
**Integrity Status:** 100% VERIFIED & VALIDATED  

---

## 1. Cohort Summary

- **Total Test Cases ($N_{test}$):** **390**
- **Source Split CSV:** `outputs/splits/test_split_LOCKED.csv`
- **Cached Feature NPZ:** `outputs/cache/features_test_locked.npz`
- **Label Alignment:** Perfect 1-to-1 match across all 390 cases
- **Missing or Corrupt Cases:** **0** (All 390 feature vectors present and complete)

---

## 2. Class Distribution & Taxonomy

The class distribution adheres strictly to the canonical 5-class bone tumor taxonomy:

| Class Index | Canonical Class Name | Oncology Category | Sample Count ($N$) | Proportion (%) | Cumulative (%) |
| :---: | :--- | :--- | :---: | :---: | :---: |
| **0** | **Osteosarcoma** | Malignant Bone Sarcoma | **30** | 7.69% | 7.69% |
| **1** | **Ewing's Sarcoma** | Malignant Bone Sarcoma | **3** | 0.77% | 8.46% |
| **2** | **Chondrosarcoma** | Malignant Bone Sarcoma | **2** | 0.51% | 8.97% |
| **3** | **Benign Bone Lesion** | Non-Malignant Neoplasm | **160** | 41.03% | 50.00% |
| **4** | **Normal Bone** | Healthy Non-Neoplastic | **195** | 50.00% | 100.00% |

---

## 3. High-Level Clinical Grouping

| Clinical Group | Included Classes | Total Cases ($N$) | Proportion (%) |
| :--- | :--- | :---: | :---: |
| **Malignant Sarcomas** | Osteosarcoma (0), Ewing's (1), Chondrosarcoma (2) | **35** | **8.97%** |
| **All Tumor Lesions** | Classes 0, 1, 2, 3 (Including Benign) | **195** | **50.00%** |
| **Normal Bone** | Class 4 | **195** | **50.00%** |

---

## 4. Integrity and Readiness Attestation
1. **Zero Prior Exposure:** This dataset has remained completely untouched throughout Experiments 6, 7, 8, and 9.
2. **Feature Completeness:** Exactly 390 vectors of shape `(145,)` and deep probabilities of shape `(5,)` are verified.
3. **Inference Readiness:** Evaluation will proceed under a single-pass guard guaranteeing exactly one forward prediction per model per case.
