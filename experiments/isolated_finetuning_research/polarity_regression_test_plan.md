# OsteoXAI — Polarity Detector Automated Regression Test Plan

**Document Version:** 1.0.0-PROPOSED  
**Target Component:** `backend/input_validator.py` (Stage 4 Multi-Zone Contrast Gradient Gate)  
**Verification Scope:** Pre-deployment automated test harness ensuring zero regression in plain radiograph validity, document rejection, and 5-class inference stability.

---

## 1. Automated Test Suite Architecture

The regression harness consists of 6 automated test modules implemented in a standalone test script `tests/test_polarity_detector_regression.py`:

```
========================================================================================
TEST HARNESS HIERARCHY
========================================================================================
1. TestStandardRadiographSpecificity (N = 200 verified plain radiographs)
   -> Asserts false_inversion_rate <= 2.50% (specificity >= 97.50%).
   -> Asserts zero false document/chart rejections.

2. TestInvertedRadiographSensitivity (N = 200 synthetic/digitized inverted radiographs)
   -> Asserts missed_inversion_rate <= 15.00% (detection >= 85.00%).
   -> Asserts that detected inverted scans pass Stage 5 (dark air) and Stage 6 (osseous profile).

3. TestNonRadiographRejection (N = 50 non-medical images: documents, charts, natural photos)
   -> Asserts 100% rejection with CODE_DOCUMENT_OR_CHART or CODE_NATURAL_SCENE.
   -> Asserts that white-background documents are NEVER inverted and passed to classifier.

4. TestIdempotentSingleInversionGuarantee
   -> Asserts that an inverted radiograph is inverted exactly once during request lifecycle.
   -> Asserts that both /api/predict and /api/explain receive the identical preprocessed tensor.

5. TestEndToEndAPIResponseContract
   -> Runs FastAPI TestClient on /investigational/5class/predict and /explain.
   -> Asserts HTTP 200 OK, valid JSON structure, 5 non-null probabilities summing to 1.0.

6. TestLockedTestSplitIsolation
   -> Cryptographically verifies SHA-256 of outputs/splits/test_split_LOCKED.csv.
   -> Confirms locked test set was NEVER accessed during regression tests.
========================================================================================
```

---

## 2. Test Execution Commands & Pass/Fail Criteria

### Automated Command:
```powershell
python -m pytest tests/test_polarity_detector_regression.py -v --tb=short
```

### Quantitative Acceptance Gates:

| Test Identifier | Measured Attribute | Minimum Threshold | Target Objective | Fail Action |
| :--- | :--- | :---: | :---: | :--- |
| `POL-REG-01` | Standard Scan Specificity | $\ge 97.0\%$ | $\ge 97.5\%$ | **BLOCK RELEASE** |
| `POL-REG-02` | Inverted Scan Sensitivity | $\ge 85.0\%$ | $\ge 87.5\%$ | **BLOCK RELEASE** |
| `POL-REG-03` | Document/Chart Rejection | $100.0\%$ | $100.0\%$ | **BLOCK RELEASE** |
| `POL-REG-04` | Duplicate Inversion Count | **Exactly 0** | **0** | **BLOCK RELEASE** |
| `POL-REG-05` | Downstream Prediction Shift on Standard Scans | $\le 1.0\%$ | $0.0\%$ | **BLOCK RELEASE** |
| `POL-REG-06` | Locked Test Hash Integrity | **Identical SHA-256** | **Identical** | **BLOCK RELEASE** |

---

## 3. Detailed Test Specifications

### Module 1: `TestStandardRadiographSpecificity`
- **Dataset:** 200 verified clinical radiographs from Fold 0 (`tier_a_deep_features.npz`).
- **Assertion:**
  ```python
  def test_standard_polarity_specificity(self):
      false_inversions = 0
      for img in standard_cohort:
          is_valid, code, msg, telemetry = validator.evaluate(img)
          assert is_valid, f"Valid radiograph was rejected with code {code}"
          if telemetry.get("is_inverted_radiograph", False):
              false_inversions += 1
      false_inv_rate = false_inversions / len(standard_cohort)
      assert false_inv_rate <= 0.025, f"False inversion rate {false_inv_rate:.2%} exceeds 2.50% ceiling"
  ```

### Module 2: `TestInvertedRadiographSensitivity`
- **Dataset:** Exact inverted counterparts of the 200 validation radiographs (`ImageOps.invert()`).
- **Assertion:**
  ```python
  def test_inverted_polarity_sensitivity(self):
      detected = 0
      for inv_img in inverted_cohort:
          is_valid, code, msg, telemetry = validator.evaluate(inv_img)
          assert is_valid, f"Inverted radiograph was rejected with code {code}"
          if telemetry.get("is_inverted_radiograph", False):
              detected += 1
      detection_rate = detected / len(inverted_cohort)
      assert detection_rate >= 0.85, f"Detection rate {detection_rate:.2%} falls below 85.0% threshold"
  ```

### Module 3: `TestIdempotentSingleInversionGuarantee`
- **Verification:** Audits `_validate_and_load_image()` in `api.py`:
  - When an image is detected as inverted, verify:
    $$\text{ImageOps.invert}(\text{ImageOps.invert}(I)) = I$$
    Confirm that `_validate_and_load_image` inverts the image exactly once before returning it to the caller.
  - Verify that neither `get_ensemble().predict()` nor `get_multi_xai().generate_all_xai_maps()` performs a second inversion.

### Module 4: `TestEndToEndAPIResponseContract`
- **Client:** `fastapi.testclient.TestClient(app)`.
- **Payloads:**
  1. Standard PNG plain radiograph.
  2. Photonegative inverted radiograph.
  3. Non-radiographic document image.
- **Assertions:**
  - Standard & Inverted: HTTP 200, JSON schema contains `predicted_class`, `confidence`, and `probabilities` with keys `['normal', 'benign', 'osteosarcoma', 'ewing', 'chondrosarcoma']`.
  - Non-radiographic: HTTP 400 with `OUT_OF_DISTRIBUTION_INPUT_REJECTED`.

---

## 4. Test Environment Isolation & Safety

1. **Read-Only Test Execution:** All regression tests run against read-only copies of validation images. No images are modified or written to disk.
2. **Zero Network Calls:** Tests run entirely offline using local weights and Python libraries.
3. **No GPU Requirement:** All tests execute on CPU using standard PyTorch and PIL.
