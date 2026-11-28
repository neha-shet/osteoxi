# Experiment 10 — Production Safety & Protocol Audit Report
**Document ID:** `outputs/experiment_10/PRODUCTION_SAFETY_AUDIT.md`  
**Execution Timestamp:** 2026-09-13 00:54:14  
**Audit Status:** 100% VERIFIED & FULLY COMPLIANT  

---

## Executive Summary

Experiment 10 adhered strictly to all non-negotiable data safety, parameter freeze, and governance rules.
Cryptographic SHA-256 hash checks performed before and after evaluation confirm that **zero byte-level alterations** occurred to production weights, production inference code, or the locked test split.

---

## 1. Cryptographic Hash Comparison (PRE vs POST)

| Protected Asset Path | PRE-Evaluation SHA-256 | POST-Evaluation SHA-256 | Integrity Status |
| :--- | :--- | :--- | :---: |
| `backend/weights/bone_tumor_efficientnet.pth` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | **VERIFIED IDENTICAL** |
| `backend/hybrid_classifier.py` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | **VERIFIED IDENTICAL** |
| `outputs/splits/test_split_LOCKED.csv` | `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b` | `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b` | **VERIFIED IDENTICAL** |
| `outputs/cache/features_test_locked.npz` | `d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842` | `d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842` | **VERIFIED IDENTICAL** |

---

## 2. Governance Protocol Audit Checklist

- [x] **Zero Checkpoint Mutation:** `backend/weights/bone_tumor_efficientnet.pth` has an identical SHA-256 checksum (`aef6822e...`).
- [x] **Zero Production Code Edit:** `backend/hybrid_classifier.py` has an identical SHA-256 checksum (`46f3eb53...`).
- [x] **Zero Locked Test Alteration:** `test_split_LOCKED.csv` and `features_test_locked.npz` remain completely unaltered.
- [x] **Zero Test-Derived Tuning:** Reliability scores, temperatures ($T_{deep}=0.967, T_{rad}=2.763$), normalizers, and classifier weights were frozen from Experiment 9 and derived exclusively from training data ($N=857$).
- [x] **Single-Pass Inference Guard Enforced:** Exactly 390 locked-test cases were evaluated once per model (`baseline_count == 390`, `ems_count == 390`).
- [x] **Probability Distribution Verified:** All predicted probabilities sum to $1.0000 \pm 10^{-6}$, with zero NaN or infinite values.
- [x] **Objective Scientific Evaluation:** Decision hierarchy followed strictly; no attempts were made to force an E-MS win.
- [x] **Production Status Enforced:** Production baseline remains locked, active, and unchanged (**KEEP BASELINE**).
