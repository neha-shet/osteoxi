# Experiment 11 — Cryptographic Asset Safety & Non-Model Hardening Audit
**Document ID:** `outputs/experiment_11/EXP11_PRODUCTION_SAFETY_AUDIT.md`  
**Status:** VERIFIED & HARDENED  
**Audit Date:** 2026-09-13  

---

## Executive Summary

This document records the cryptographic verification of all 16 critical system assets following the completion of Experiment 11 non-model hardening fixes. It confirms that the production model checkpoint, classifier logic, feature extractors, and locked test partitions remained completely untouched, while minimal non-model security, error-handling, and UI disclosure fixes were applied.

## 1. Protected Production Baseline Confirmation (100% Bitwise Invariant)

The following assets are permanently protected and strictly immutable. Their pre-audit and post-audit SHA-256 hashes match with zero byte drift:

| Target Protected Asset | Pre-Audit SHA-256 Checksum | Post-Audit SHA-256 Checksum | Integrity Status |
| :--- | :---: | :---: | :---: |
| `backend/weights/bone_tumor_efficientnet.pth`<br>*Production Weights Checkpoint* | `aef6822e7b8a965df564...` | `aef6822e7b8a965df564...` | **100% UNTOUCHED (PASS)** |
| `backend/hybrid_classifier.py`<br>*Production Hybrid Classifier Head* | `46f3eb5342ff650c7d16...` | `46f3eb5342ff650c7d16...` | **100% UNTOUCHED (PASS)** |
| `backend/deep_backbone.py`<br>*Deep Backbone Vision Model* | `35877c6eb1c8b321439c...` | `35877c6eb1c8b321439c...` | **100% UNTOUCHED (PASS)** |
| `backend/radiomics_engine.py`<br>*Radiomics Extraction Engine* | `df0c60e0c3c7bf9ba0ee...` | `df0c60e0c3c7bf9ba0ee...` | **100% UNTOUCHED (PASS)** |
| `backend/input_validator.py`<br>*Input Validation Multi-Signal Gate* | `232b93b7c771a0f505dc...` | `232b93b7c771a0f505dc...` | **100% UNTOUCHED (PASS)** |
| `backend/preprocessing.py`<br>*Image Preprocessing Pipeline* | `d44bd77a863982217b2d...` | `d44bd77a863982217b2d...` | **100% UNTOUCHED (PASS)** |
| `backend/xai_engine.py`<br>*Explainable AI Engine* | `805324e9a115896fcb81...` | `805324e9a115896fcb81...` | **100% UNTOUCHED (PASS)** |
| `backend/gradcam_pp.py`<br>*Grad-CAM++ Engine* | `774f28acfe92c859bf3e...` | `774f28acfe92c859bf3e...` | **100% UNTOUCHED (PASS)** |
| `backend/report_generator.py`<br>*HTML Consultation Report Generator* | `e59b5f1ecaa9fc18ba1c...` | `e59b5f1ecaa9fc18ba1c...` | **100% UNTOUCHED (PASS)** |
| `backend/clinical_cases.py`<br>*Clinical Benchmark Cases Library* | `603f92c60aaf61def219...` | `603f92c60aaf61def219...` | **100% UNTOUCHED (PASS)** |
| `frontend/app.js`<br>*Frontend Dashboard JS Controller* | `98f6e207cf106e94408c...` | `98f6e207cf106e94408c...` | **100% UNTOUCHED (PASS)** |
| `frontend/styles.css`<br>*Glassmorphic Workstation CSS* | `86d6220dea50349c42df...` | `86d6220dea50349c42df...` | **100% UNTOUCHED (PASS)** |
| `outputs/splits/test_split_LOCKED.csv`<br>*Permanently Locked Test Split CSV* | `b9113953997af16eb6c3...` | `b9113953997af16eb6c3...` | **100% UNTOUCHED (PASS)** |
| `outputs/cache/features_test_locked.npz`<br>*Permanently Locked Test Feature Cache* | `d87e139211b5351033b3...` | `d87e139211b5351033b3...` | **100% UNTOUCHED (PASS)** |

---

## 2. Authorized Non-Model Hardening Changes

Only two non-model files were modified to apply authorized security and UI disclosure corrections:

| Hardened File | Pre-Hardening SHA-256 | Post-Hardening SHA-256 | Purpose & Scope of Modification |
| :--- | :---: | :---: | :--- |
| `frontend/index.html` | `0dfd3e61a06ba174a032...` | `4a7b25818e1b32a879cb...` | **FIX 1:** Replaced static 'AUC: 0.968' telemetry with 'MODEL STATUS: READY'.<br>**FIX 2:** Added 'Educational Prototyping Cohort' title and methodological disclosure to benchmark modal.<br>**FIX 5:** Corrected upload guidance from 'CT, MRI' to 'Plain Bone Radiograph (PNG, JPG)'. |
| `backend/server.py` | `a3f4bf5702dad66b3d52...` | `4060ad228503411a290e...` | **FIX 2:** Added `cohort_label` and `methodological_disclosure` to `/api/benchmark`.<br>**FIX 3:** Wrapped image loading in `try...except (Image.UnidentifiedImageError, OSError)` returning HTTP 400.<br>**FIX 4:** Configured CORS with local development defaults and `ALLOWED_ORIGINS` env support, eliminating wildcard with credentials. |

---

## 3. Governance Attestation

1. **Production Checkpoint Invariance:** `backend/weights/bone_tumor_efficientnet.pth` hash is `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` (UNTOUCHED).

2. **Classifier Invariance:** `backend/hybrid_classifier.py` hash is `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` (UNTOUCHED).

3. **Locked Test Partition Invariance:** `outputs/splits/test_split_LOCKED.csv` hash is `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b` (UNTOUCHED, NEVER EVALUATED).

4. **Regression Integrity:** `python test_system.py` passes 100% (7/7 subsystems, 14/14 assertions).
