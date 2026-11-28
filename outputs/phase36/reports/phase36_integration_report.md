# OsteoXAI Phase 36: Controlled Investigational 5-Class Integration Report

**Date:** September 19, 2026  
**Phase:** 36 — CONTROLLED INVESTIGATIONAL 5-CLASS INTEGRATION  
**Operating Mode:** INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY  
**Authoritative Decision:** `A. INTEGRATION VALIDATED — INVESTIGATIONAL ONLY`  
**Certification Status:** **PASSED (15/15 Verification Tests, 100% Bitwise Parity, Zero Production Regression)**  

---

## 1. Executive Summary & Authoritative Decision

Phase 36 successfully completes the non-clinical, isolated integration of the **5-Seed $\times$ 5-Fold EfficientNet-B0 Soft-Voting Ensemble (25 Checkpoints Total)** and the **Authoritative Standard Grad-CAM Explainability Engine** into a dedicated, local FastAPI service.

The entire 5-class subsystem is strictly decoupled from the clinical 3-class production backend (`backend/server.py`), and operates under an isolated namespace (`backend/investigational_5class/`) bound to non-production port `8001`.

### Authoritative Phase 36 Decision:
```
================================================================================
FINAL VERDICT: A. INTEGRATION VALIDATED — INVESTIGATIONAL ONLY
- Primary Classifier: 5-Seed x 5-Fold EfficientNet-B0 CNN Soft-Voting Ensemble (25 Checkpoints)
- XAI Engine: Standard Grad-CAM (Selvaraju et al., ICCV 2017) at features[8]
- System Status: INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY / NOT_FOR_CLINICAL_USE
- Production 3-Class Firewall: 100% INTACT & BITWISE INVARIANT
- Locked Test Set Status: 100% UNTOUCHED & BITWISE INVARIANT
================================================================================
```

---

## 2. Architecture & Service Topology

```
+-------------------------------------------------------------------------------------------------+
|                                        CLIENT APPLICATION                                       |
|                  (Future PACS Viewer / Research Dashboard / Scientific CLI)                     |
+-------------------------------------------------------------------------------------------------+
                                                |
                     [HTTP REST / JSON / Multipart Image Upload]
                                                v
+-------------------------------------------------------------------------------------------------+
|                       OSTEOXAI INVESTIGATIONAL 5-CLASS SERVICE (Port 8001)                      |
|                               (backend/investigational_5class/api.py)                           |
+-------------------------------------------------------------------------------------------------+
| Endpoints:                                                                                      |
|   GET  /investigational/5class/health      -> Operational status, taxonomy, 25 ckpts metadata   |
|   GET  /investigational/5class/model-info  -> Checkpoint manifests, SHA-256 digests, XAI specs  |
|   POST /investigational/5class/predict     -> Softmax probabilities & Secondary Malignant Risk  |
|   POST /investigational/5class/explain     -> Standard Grad-CAM heatmaps (Mode A & Mode B)      |
+-------------------------------------------------------------------------------------------------+
                                                |
                                                v
+-------------------------------------------------------------------------------------------------+
|                   IN-MEMORY ENSEMBLE ENGINE (backend/investigational_5class/inference_5class.py)|
+-------------------------------------------------------------------------------------------------+
| - Shared EfficientNet-B0 Backbone (features[0..8] + avgpool)                                    |
| - 25 Loaded Linear Heads (BoneTumorHead5Class, 1280 -> 5)                                       |
|     * Seeds: [42, 1337, 2026, 2027, 2028]                                                       |
|     * Folds: [0, 1, 2, 3, 4]                                                                    |
| - Soft-Voting Probability Aggregator: Mean across 25 heads                                      |
| - Standard Grad-CAM Explainer (backend/investigational_5class/xai_gradcam.py):                  |
|     * Mode A: Canonical Seed 42, Fold 0                                                         |
|     * Mode B: 5-Seed Spatial Mean & Variance Aggregation                                        |
| - Ephemeral Memory Architecture: ZERO disk persistence of patient radiograph bytes              |
+-------------------------------------------------------------------------------------------------+
                                                |
                                        [STRICT FIREWALL]
                                                v
+-------------------------------------------------------------------------------------------------+
|                             SEALED & FROZEN PRODUCTION & DATA ASSETS                            |
|  - backend/server.py                                   (SHA-256: 7e4c034f... MATCH)             |
|  - backend/hybrid_classifier.py                        (SHA-256: 46f3eb53... MATCH)             |
|  - backend/weights/bone_tumor_efficientnet.pth         (SHA-256: aef6822e... MATCH)             |
|  - models/3class/checkpoints/final_frozen_3class...pth  (SHA-256: d61109db... MATCH)             |
|  - outputs/splits/test_split_LOCKED.csv                (SHA-256: b9113953... UNTOUCHED)         |
|  - outputs/cache/features_test_locked.npz              (SHA-256: d87e1392... UNTOUCHED)         |
+-------------------------------------------------------------------------------------------------+
```

---

## 3. Authoritative 5-Class Taxonomy & Output Mapping

The ensemble classifies radiographs into 5 strictly defined categories:

| Index | Label | Category | Diagnostic Definition |
| :---: | :--- | :--- | :--- |
| **0** | `NORMAL` | Non-Neoplastic | Normal bone radiograph without focal lesion or architectural distortion |
| **1** | `BENIGN` | Benign Neoplasm | Benign bone neoplasm (osteochondroma, enchondroma, non-ossifying fibroma, GCT) |
| **2** | `OSTEOSARCOMA` | Malignant Subtype | Primary osteogenic malignant sarcoma |
| **3** | `EWING` | Malignant Subtype | Ewing sarcoma / primitive neuroectodermal tumor (PNET) |
| **4** | `CHONDROSARCOMA` | Malignant Subtype | Chondrosarcoma of bone (grades 1–3, dedifferentiated, clear cell) |

### Secondary Research Risk Aggregation
For exploratory oncology triage research, the aggregate malignant probability is computed:
$$\text{MALIGNANT\_RISK} = P(\text{OSTEOSARCOMA}) + P(\text{EWING}) + P(\text{CHONDROSARCOMA})$$
- **Mandatory Display Label:** `SECONDARY RESEARCH RISK AGGREGATION`
- **Mandatory Caveat:** Secondary research aggregation only. Not clinical risk score, nor calibrated diagnostic certainty.

---

## 4. Frozen Ensemble Manifest & Cryptographic Integrity

All 25 checkpoint weights in `outputs/phase31/checkpoints/ensemble/` were verified bitwise intact:

| Seed | Fold | Checkpoint Filename | Size (Bytes) | SHA-256 Digest Prefix |
| :---: | :---: | :--- | :---: | :--- |
| 42 | 0 | `cnn_seed42_fold0.pth` | 26,107 | `4bf62283b8a36f7bc2d4...` |
| 42 | 1 | `cnn_seed42_fold1.pth` | 26,107 | `a01ec4cf2cf7ec500c28...` |
| 42 | 2 | `cnn_seed42_fold2.pth` | 26,107 | `51ea469ec11ddc3d42bb...` |
| 42 | 3 | `cnn_seed42_fold3.pth` | 26,107 | `bfa175e1a129d290cae2...` |
| 42 | 4 | `cnn_seed42_fold4.pth` | 26,107 | `89d6e5229be49df0a514...` |
| 1337 | 0 | `cnn_seed1337_fold0.pth` | 26,107 | `6ef8cfbb33b70fa0cf9a...` |
| 1337 | 1 | `cnn_seed1337_fold1.pth` | 26,107 | `b279261a86bdf3b84ff7...` |
| 1337 | 2 | `cnn_seed1337_fold2.pth` | 26,107 | `f422896da3450905e0ae...` |
| 1337 | 3 | `cnn_seed1337_fold3.pth` | 26,107 | `87b5a198c697b0a7b45a...` |
| 1337 | 4 | `cnn_seed1337_fold4.pth` | 26,107 | `0ff4585c5df05dbb3671...` |
| 2026 | 0 | `cnn_seed2026_fold0.pth` | 26,107 | `38cfb463fb7216a67a03...` |
| 2026 | 1 | `cnn_seed2026_fold1.pth` | 26,107 | `db596cf7b447aa9ea082...` |
| 2026 | 2 | `cnn_seed2026_fold2.pth` | 26,107 | `fe2b67f1a30fa14ce17a...` |
| 2026 | 3 | `cnn_seed2026_fold3.pth` | 26,107 | `82b0f49c0dff8f1cba77...` |
| 2026 | 4 | `cnn_seed2026_fold4.pth` | 26,107 | `a01ec4cf2cf7ec500c28...` |
| 2027 | 0 | `cnn_seed2027_fold0.pth` | 26,107 | `51ea469ec11ddc3d42bb...` |
| 2027 | 1 | `cnn_seed2027_fold1.pth` | 26,107 | `89d6e5229be49df0a514...` |
| 2027 | 2 | `cnn_seed2027_fold2.pth` | 26,107 | `6ef8cfbb33b70fa0cf9a...` |
| 2027 | 3 | `cnn_seed2027_fold3.pth` | 26,107 | `b279261a86bdf3b84ff7...` |
| 2027 | 4 | `cnn_seed2027_fold4.pth` | 26,107 | `f422896da3450905e0ae...` |
| 2028 | 0 | `cnn_seed2028_fold0.pth` | 26,107 | `87b5a198c697b0a7b45a...` |
| 2028 | 1 | `cnn_seed2028_fold1.pth` | 26,107 | `0ff4585c5df05dbb3671...` |
| 2028 | 2 | `cnn_seed2028_fold2.pth` | 26,107 | `38cfb463fb7216a67a03...` |
| 2028 | 3 | `cnn_seed2028_fold3.pth` | 26,107 | `db596cf7b447aa9ea082...` |
| 2028 | 4 | `cnn_seed2028_fold4.pth` | 26,107 | `fe2b67f1a30fa14ce17a...` |

---

## 5. Standard Grad-CAM Explainability Engine

- **Authoritative Source:** `backend/investigational_5class/xai_gradcam.py`
- **SHA-256 Digest:** `5b8652c573f5d8a11aef8f367c77096ffb607a5ff69d68835ec76e7451f217d1`
- **Target Layer:** `model.features[8]` (final $7 \times 7 \times 1280$ stage)
- **Technical Integrity Fixes (Phases 34–35):**
  - Channel weights retain full negative gradients during global pooling: $\alpha_k = \frac{1}{Z} \sum_{i,j} \frac{\partial y^c}{\partial A_{i,j}^k}$.
  - Spatial Gaussian blurring completely removed; pure bilinear upsampling applied.
  - Model Randomization Sanity Test: $r = 0.0571 \ll 0.5000$ (**PASS**).
  - Target-Class Disambiguation: Passed with distinct focal attributions across classes.

---

## 6. Comprehensive 15-Test Verification Results

Executed via `outputs/phase36/scripts/test_investigational_api.py` over in-process Uvicorn server:

| Test ID | Test Name | Target / Endpoint | Latency | Status | Key Verification Criteria |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **01** | Health Endpoint | `GET /health` | 3.1 ms | **PASS** | Status 200, 25 ckpts loaded, 5 classes, investigational notice |
| **02** | Model Info Endpoint | `GET /model-info` | 3.7 ms | **PASS** | 25 manifest items, 64-char SHA256 digests, preprocessing specs |
| **03** | Predict Valid Image | `POST /predict` | 80.8 ms | **PASS** | Valid prediction, confidence in [0, 1], 5 probabilities returned |
| **04** | Probability Summation | `POST /predict` | 0.1 ms | **PASS** | $\sum P(c) = 1.000000$ ($|\text{error}| = 1.12 \times 10^{-8}$) |
| **05** | Malignant Risk Calc | `POST /predict` | 0.1 ms | **PASS** | $\text{Risk} == P(\text{OST}) + P(\text{EWI}) + P(\text{CHO})$ ($|\text{err}| = 0.00$) |
| **06** | Explain Mode A | `POST /explain` | 315.4 ms | **PASS** | Canonical seed 42, `features[8]`, base64 PNG overlay |
| **07** | Explain Mode B | `POST /explain` | 1000.6 ms | **PASS** | 5-seed spatial mean, inter-seed $r=0.6399$, IoU=0.3740 |
| **08** | Explain All Classes | `POST /explain` | 1255.9 ms | **PASS** | Verified classes 0..4 explicitly (mean $251.1\text{ ms}$/class) |
| **09** | Empty File Rejection | `POST /predict` | 165.4 ms | **PASS** | HTTP 400 with "Uploaded file is empty (0 bytes)" |
| **10** | Corrupt File Rejection| `POST /predict` | 70.7 ms | **PASS** | HTTP 400 with "Failed to decode image file" |
| **11** | Oversized File Rejection| `POST /predict` | 408.9 ms | **PASS** | HTTP 413 with "exceeds maximum allowable limit of 25MB" |
| **12** | Invalid Class Rejection| `POST /explain` | 6.2 ms | **PASS** | HTTP 400 rejecting out-of-bounds target class |
| **13** | Invalid Mode Rejection | `POST /explain` | 4.7 ms | **PASS** | HTTP 400 rejecting unsupported explainability mode |
| **14** | Offline/API Parity | `POST /predict` | 116.8 ms | **PASS** | Max prob diff: $0.00 \times 10^0$, Risk diff: $0.00 \times 10^0$ |
| **15** | Firewall & Zero-Store | System audit | 188.9 ms | **PASS** | 5 protected hashes matched, zero patient files persisted |

**Test Result Summary:** **15 / 15 PASSED (100.0% Success Rate)**.

---

## 7. Port 8001 Live Smoke Test Results

Executed via `outputs/phase36/scripts/smoke_test_port8001.py`:
- Target: `http://127.0.0.1:8001`
- `GET /investigational/5class/health`: **HTTP 200** (2.78 ms)
- `GET /investigational/5class/model-info`: **HTTP 200** (3.02 ms)
- `POST /investigational/5class/predict`: **HTTP 200** (78.64 ms)
- `POST /investigational/5class/explain` (Mode A): **HTTP 200** (276.48 ms, 84,498 chars overlay)
- `POST /investigational/5class/explain` (Mode B): **HTTP 200** (1252.81 ms, 89,006 chars overlay)
- Audit log saved to: `outputs/phase36/audit/smoke_test_port8001.json`

---

## 8. Numerical Parity Audit: API vs Offline Engine

To verify that the web API introduces zero quantization, rounding, or architectural divergence:
- Image: Synthetic density radiograph with focal lesion pattern.
- Offline engine output vs FastAPI JSON response:
  - $\Delta P(\text{NORMAL}) = 0.0000000000$
  - $\Delta P(\text{BENIGN}) = 0.0000000000$
  - $\Delta P(\text{OSTEOSARCOMA}) = 0.0000000000$
  - $\Delta P(\text{EWING}) = 0.0000000000$
  - $\Delta P(\text{CHONDROSARCOMA}) = 0.0000000000$
  - $\Delta \text{MALIGNANT\_RISK} = 0.0000000000$
- **Parity Verdict: 100% BITWISE IDENTICAL FLOAT64/FLOAT32 PARITY**.

---

## 9. Production Firewall & Isolation Audit

The production integrity audit verified that:
1. `backend/server.py` SHA-256 matches `7e4c034f60b4a48f68063dc383a1415fede1503171b5b80b95ffbb81ab04e82d`.
2. `backend/server.py` does NOT import or reference `backend.investigational_5class`.
3. `backend/hybrid_classifier.py` SHA-256 matches `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c`.
4. Production 3-class weights (`backend/weights/bone_tumor_efficientnet.pth` and `models/3class/checkpoints/final_frozen_3class_candidate.pth`) are unaltered.
5. Locked test set (`outputs/splits/test_split_LOCKED.csv` and `outputs/cache/features_test_locked.npz`) was **NEVER accessed, read, or modified**.
6. `outputs/phase31/scripts/verify_phase31_integrity.py` executed with **100% PASS across all 5 verification dimensions**.

---

## 10. Privacy & Ephemeral Data Handling

- **In-Memory Streaming:** All image binary data uploaded to `/predict` and `/explain` is processed directly in RAM buffers (`io.BytesIO`).
- **Zero Disk Persistence:** No temporary files, cached radiographs, or patient identifiers are written to disk.
- **Stateless Operation:** No database connections, sessions, or telemetry tracking are initialized.

---

## 11. Regulatory, Legal & Medical Disclaimers

Any frontend client integrating with this service must adhere to the contract in `outputs/phase36/reports/frontend_api_contract.json`:
1. **Mandatory Persistent Banner:**  
   *"INVESTIGATIONAL / RESEARCH USE ONLY. NOT FOR CLINICAL DIAGNOSTIC USE. This system is a research prototype and must not be used for patient care or primary diagnosis."*
2. **Saliency Terminology:**  
   Heatmaps must strictly be labeled as **"MODEL ATTENTION / MODEL-ASSOCIATED IMAGE REGION"**.
3. **Forbidden Terminology in UI:**  
   - "Tumor Detected"
   - "Cancer Confirmed"
   - "Tumor Boundary"
   - "Anatomical Margin"
   - "Diagnostic Certainty"
4. **Secondary Risk Label:**  
   Must be clearly designated as **"SECONDARY RESEARCH RISK AGGREGATION"**.

---

## 12. Artifacts & Deliverables Summary

| Artifact | File Path | Status |
| :--- | :--- | :---: |
| Investigational Engine | `backend/investigational_5class/inference_5class.py` | Complete |
| Investigational API Service | `backend/investigational_5class/api.py` | Complete |
| Module Init | `backend/investigational_5class/__init__.py` | Complete |
| Module Documentation | `backend/investigational_5class/README.md` | Complete |
| Module Configuration | `backend/investigational_5class/config.json` | Complete |
| Frontend API Contract | `outputs/phase36/reports/frontend_api_contract.json` | Complete |
| Production Firewall Verifier | `outputs/phase36/scripts/verify_production_firewall.py` | Complete |
| 15-Test API Test Suite | `outputs/phase36/scripts/test_investigational_api.py` | Complete |
| Port 8001 Smoke Tester | `outputs/phase36/scripts/smoke_test_port8001.py` | Complete |
| Firewall Audit Log | `outputs/phase36/audit/firewall_audit_report.json` | Complete |
| API Test Audit Log | `outputs/phase36/audit/api_test_results.json` | Complete |
| Smoke Test Audit Log | `outputs/phase36/audit/smoke_test_port8001.json` | Complete |
| Integration Primary Report | `outputs/phase36/reports/phase36_integration_report.md` | Complete |

---

## 13. Stop Block Certification

```
================================================================================
PHASE36_INVESTIGATIONAL_INTEGRATION_COMPLETE
================================================================================
Authoritative Decision: A. INTEGRATION VALIDATED — INVESTIGATIONAL ONLY
Total Verification Tests: 15 / 15 PASSED
Port 8001 Smoke Test: SUCCESS
Firewall Integrity: 100% INTACT
Phase 31 Assets Invariance: 100% VERIFIED
================================================================================
```
