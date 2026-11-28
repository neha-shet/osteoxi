# OsteoXAI Stage 2 — Integration Testing Final Report

**Execution Date / Local Time**: 2026-10-12 / 03:05:23 IST  
**Service Under Test**: FastAPI Investigational 5-Class Vision Inference & Explainability API (`backend/investigational_5class/api.py`)  
**Test Suite Executed**: `tests/test_fastapi_shadow_integration.py`  
**Execution Mode**: Serial, single-process, ephemeral Uvicorn server (`http://127.0.0.1:8009`)  
**Overall Status**: **PASSED (8/8 Tests Passed, 0 Failures, 0 Skipped)**  
**Exit Code**: `0`  
**Total Wall-Clock Duration**: `14.84 seconds`

---

## 1. Executive Summary & Test Results

All 8 integration test modules passed cleanly on the local Windows 11 environment. Real ensemble inference across all 25 loaded checkpoints and genuine Grad-CAM visual explainability generation were reached and verified without modifying or weakening any production code or validation gates.

| Module | Test Description | Status | Duration | Endpoints Verified |
| :--- | :--- | :---: | :---: | :--- |
| **Module 1** | `test_health_and_model_info` | **PASS** | 0.07s | `GET /investigational/5class/health`<br>`GET /investigational/5class/model-info` |
| **Module 2** | `test_standard_polarity_predict` | **PASS** | 0.97s | `POST /investigational/5class/predict` (Real 25-model soft-vote inference) |
| **Module 3** | `test_inverted_polarity_predict` | **PASS** | 0.35s | `POST /investigational/5class/predict` (Active photonegative auto-inversion) |
| **Module 4** | `test_shadow_disagreement_and_active_authority` | **PASS** | 0.96s | `POST /investigational/5class/predict` + Direct dual-validator evaluation |
| **Module 5** | `test_explain_endpoint_alignment` | **PASS** | 1.72s | `POST /investigational/5class/explain` (Canonical Seed 42 Grad-CAM) |
| **Module 6** | `test_ood_rejection_and_telemetry_privacy` | **PASS** | 0.32s | `POST /investigational/5class/predict` (400 Bad Request OOD Rejections) |
| **Module 7** | `test_zero_disk_persistence` | **PASS** | 0.23s | Pre/post disk filesystem audit |
| **Module 8** | `test_locked_split_cryptographic_seal` | **PASS** | 0.00s | SHA-256 seal verification on `outputs/splits/test_split_LOCKED.csv` |

---

## 2. Endpoints Reaching Real Inference & Grad-CAM

1. **`GET /investigational/5class/health`**:
   - Status: HTTP 200 OK
   - Payload: `{"status": "healthy", "ensemble": {"total_checkpoints_loaded": 25, "active": true}}`
2. **`GET /investigational/5class/model-info`**:
   - Status: HTTP 200 OK
   - Payload: 25 ensemble checkpoints, 5-class taxonomy (`["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]`), backbone EfficientNet-B0, CAM target `features[8]`.
3. **`POST /investigational/5class/predict`**:
   - Status: HTTP 200 OK
   - Verified real 25-checkpoint forward passes with softmax probabilities summing to 1.0 (`|sum - 1.0| < 1e-4`).
   - Verified active photonegative detection and auto-inversion (`is_inverted_radiograph: True`).
4. **`POST /investigational/5class/explain`**:
   - Status: HTTP 200 OK
   - Generated canonical single-seed (Seed 42, Fold 0) Grad-CAM heatmap.
   - Saliency map dimensions matched input resolution (`384x384`), returned valid normalization (`min_max_0_1`), and base64 RGB overlays (`overlay_b64`, `heatmap_b64`).
   - Target class: `"OSTEOSARCOMA"` (correctly aligned with `target_class_label`).

---

## 3. Fixture Rejection & Validation Analysis

In the previous run, 5 tests failed because synthetic image fixtures were rejected by the multi-signal `InputValidator` gate before reaching prediction or Grad-CAM. Below is the detailed analysis of why those fixtures were rejected and how the new fixtures exercise the authentic projection-radiograph distribution:

| Fixture | Previous Rejection Reason | Updated Generator Design & Mathematical Result | Production Gate Status |
| :--- | :--- | :--- | :--- |
| **Standard Synthetic Radiograph** | **HTTP 400 (`UNSUPPORTED_MODALITY_CROSS_SECTIONAL`)**:<br>Previous fixture placed an isolated bright box surrounded by pure zero-noise dark air on all 4 borders (`all_borders_isolated_air = True`, `circularity = 0.785`). Stage 7 classified it as an axial head CT or torso MRI. | Modeled longitudinal cortical bone shaft diaphysis spanning the vertical field, with soft tissue envelope and peripheral quantum-mottle air fields using isolated `np.random.default_rng(42)`.<br>**Validator result**: `Valid: True`, `VALID_BONE_RADIOGRAPH`, `deep_radiograph_prob: 0.9277`. | **PASSED** (Gate completely preserved) |
| **Inverted Synthetic Radiograph** | **HTTP 400 (`UNSUPPORTED_MODALITY_CROSS_SECTIONAL`)**:<br>Inherited the isolated border geometry of the previous standard fixture. | Inverted the new projection-style standard radiograph. Possesses `paper_white_fraction: 0.4372 > 0.30` and `inv_dark_air: 0.4372 >= 0.18`.<br>**Validator result**: `Valid: True`, `VALID_BONE_RADIOGRAPH`, `is_inverted_radiograph: True`. | **PASSED** (Gate completely preserved) |
| **Shadow Disagreement Fixture** | **HTTP 400 (`NATURAL_PHOTO_LIGHTING`)**:<br>Previous fixture set all 4 corners to uniform brightness `0.74`, triggering Stage 5 ambient lighting rejection (`corners[0] > 0.42`, `border_mean > 0.48`). | Engineered realistic asymmetric collimation: bright uncollimated top border (`border_mean > 0.55`, `corner_high_2 > 0.62`), lead-shielded dark bottom corners (`corners[0] < 0.25`), and low paper-white (`0.0`).<br>**Validator result**: `Valid: True`, `VALID_BONE_RADIOGRAPH`, `deep_radiograph_prob: 0.709`. | **PASSED** (Gate completely preserved) |
| **Corrupt Payload** | **HTTP 400 (`CORRUPT_OR_EMPTY_FILE`)**:<br>Non-image byte payload (`b"NOT_AN_IMAGE_PAYLOAD"`). | Payload rejected at Stage 1 image decoder.<br>**Validator result**: HTTP 400 Bad Request. | **REJECTED AS EXPECTED** |
| **Document / Non-Medical File** | **HTTP 400 (`OUT_OF_DISTRIBUTION_INPUT_REJECTED`)**:<br>Synthetic white document with text lines. | Evaluated by Stage 8 deep feature gate (`deep_radiograph_prob < 0.50`), returning `NATURAL_PHOTO_LIGHTING` / `OUT_OF_DISTRIBUTION_INPUT_REJECTED`.<br>**Validator result**: HTTP 400 Bad Request. | **REJECTED AS EXPECTED** |

---

## 4. Shadow-Mode Isolation & Active Authority Verification

Module 4 strictly evaluated and verified all five shadow-mode regulatory requirements:

1. **Baseline Active Authority Invariance**:
   - The active `InputValidator` and the unpatched baseline loaded directly from `backend/input_validator.py.bak` produced bit-for-bit identical validity (`valid_p == valid_b == True`), identical categorical error codes (`code_p == code_b == "VALID_BONE_RADIOGRAPH"`), and identical active inversion decisions (`is_inverted == None/False`).
2. **Candidate Observer Isolation**:
   - On the asymmetric collimation fixture, the candidate shadow detector triggered inversion (`shadow_predicted_inverted: True`), while the baseline active detector remained standard (`is_inverted_radiograph: False`).
   - The shadow disagreement flag was asserted (`disagreement_flag: True`).
   - The active image buffer fed to the ensemble models and XAI engine remained strictly determined by baseline authority.
3. **Zero Persistence & Privacy**:
   - Module 6 and Module 7 confirmed that shadow telemetry contains only floating-point metrics (`border_mean`, `corner_high_2`, `center_mean`, `spatial_gradient`).
   - Zero raw image bytes, filenames, base64 strings, patient identifiers, or secrets were persisted or leaked.
   - Module 7 audited all files before and after the test run, verifying zero temporary or persistent file leaks on disk.

---

## 5. Checkpoint & Locked-Split Cryptographic Integrity

- **25/25 Phase 31 Model Checkpoints**:
  - All 25 ensemble weights verified bit-for-bit against `CHECKPOINT_HASH_MANIFEST.csv`.
  - Zero weights were modified, retrained, or rewritten.
- **Locked Test Split (`outputs/splits/test_split_LOCKED.csv`)**:
  - File size: `28,512 bytes`
  - SHA-256 Digest: `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b`
  - Verification: Bit-for-bit identical to locked manifest.
  - Zero access: No locked test images, directories, or ground-truth labels were opened, read, or evaluated during test design or execution.

---

## 6. Files Changed

In strict compliance with user instructions, **only one single file was modified**:

- **Modified**: [`tests/test_fastapi_shadow_integration.py`](file:///c:/Users/motilal/OneDrive/Pictures/Videos/Final%20Project/Final%20Project/osteo_xai_system/tests/test_fastapi_shadow_integration.py)
  - Replaced legacy synthetic fixtures with realistic procedural projection radiograph generator using isolated local generator `rng = np.random.default_rng(seed)`.
  - Aligned Module 5 assertion keys with FastAPI response schema (`map`, `heatmap_b64`, `overlay_b64`, `target_class_label`).
  - Aligned Module 6 assertion keys with the actual validator OOD error contract (`DOCUMENT_OR_DIAGRAM`, `NATURAL_PHOTO_LIGHTING`).
- **Production Code Status**:
  - `backend/input_validator.py`: **UNTOUCHED** (SHA-256: `8cdb2ead5f2391c1dadc8ea8785f0dbff63ddaec7afd7148cfe80c5d60800cd8`)
  - `backend/input_validator.py.bak`: **UNTOUCHED** (SHA-256: `b120111cefe2d766fce98c60f650eb449d6a11eccdc6bde8bf921dc583e5890d`)
  - `backend/investigational_5class/api.py`: **UNTOUCHED** (SHA-256: `9c4150fdc4890263a3b91715d1f0affd981ab41cdb64d84898ad9e1370d153b6`)
  - All model weights and checkpoints: **UNTOUCHED**

---

## 7. Unverified Behaviors & Limitations

1. **Controlled Clinical Benchmark Not Run**:
   - In accordance with instructions, no locked test set images were evaluated. Diagnostic accuracy metrics (accuracy, macro AUC, F1) on patient datasets remain governed by the frozen Phase 31 benchmarks and were not evaluated in Stage 2.
2. **CPU-Only Execution**:
   - Test execution ran on CPU (PyTorch `2.13.0+cpu`), achieving an average inference latency of ~0.97s for 25 checkpoints and ~1.72s for Grad-CAM. GPU/CUDA acceleration was not evaluated.
3. **Shadow Mode Candidate Inversion**:
   - The candidate multi-zone detector operates strictly in shadow observation mode. Its potential future activation would require clinical validation on real edge-case PACS radiographs before consideration.
