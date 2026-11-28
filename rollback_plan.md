# OsteoXAI — Polarity Detector Rollback Plan

**Document Version:** 1.0.0-PROPOSED  
**Applies To:** Proposed Integration of Multi-Zone Polarity Detector into `backend/input_validator.py`  
**Recovery Time Objective (RTO):** $< 30$ seconds  
**Data Loss Risk:** Zero (No database migrations, no persistent state, ephemeral processing)

---

## 1. Rollback Trigger Criteria

An immediate rollback to the legacy detector must be executed if any of the following operational conditions occur:

1. **False Inversion Anomaly:** Specificity on incoming standard clinical radiographs drops below $97.0\%$ (false inversion rate $> 3.0\%$).
2. **False OOD Rejection:** Legitimate plain bone radiographs are erroneously rejected with `CODE_DOCUMENT_OR_CHART`.
3. **Inference Latency Spike:** Validation processing time exceeds $150\text{ ms}$ per scan on standard CPU.
4. **Unhandled Runtime Exception:** Any `ValueError`, `IndexError`, or dimension mismatch arises in spatial contrast gradient slicing.
5. **Downstream Diagnostic Disruption:** Any unexpected shift in baseline class predictions on verified standard-polarity benchmarks.

---

## 2. Step-by-Step Rollback Execution Procedure

### Step 1: Reverse the Patch via Git or Direct File Restore
If git is available:
```powershell
git checkout HEAD -- backend/input_validator.py
```
Or using the reverse patch:
```powershell
git apply -R production_change_diff.patch
```
Or restoring from the pre-integration backup file:
```powershell
Copy-Item backend/input_validator.py.bak -Destination backend/input_validator.py -Force
```

### Step 2: Verify Cryptographic Integrity
Verify that `backend/input_validator.py` matches its registered baseline SHA-256 hash:
```powershell
python -c "
import hashlib
h = hashlib.sha256(open('backend/input_validator.py', 'rb').read()).hexdigest()
expected = 'b736fd7be81c471d47814b62db40306c57d771aa13042125950a75f85b88da84'
assert h == expected, f'HASH MISMATCH! Got {h}, expected {expected}'
print('ROLLBACK VERIFIED: backend/input_validator.py is bit-for-bit identical to baseline.')
"
```

### Step 3: Hot-Reload the API Services
Restart the running FastAPI services:
```powershell
# For Investigational 5-Class Service (Port 8001):
Get-Process python | Where-Object {$_.CommandLine -like "*api:app*"} | Stop-Process -Force
python -m uvicorn backend.investigational_5class.api:app --host 0.0.0.0 --port 8001 &

# For Primary 3-Class Service (Port 8000):
Get-Process python | Where-Object {$_.CommandLine -like "*server:app*"} | Stop-Process -Force
python -m uvicorn backend.server:app --host 0.0.0.0 --port 8000 &
```

### Step 4: Execute Post-Rollback Automated Regression Checks
```powershell
python -m pytest tests/test_fastapi_endpoints.py -v
```
Verify:
- `GET /health` $\rightarrow$ 200 OK
- `GET /api/system_info` $\rightarrow$ 200 OK (25 models reported)
- `POST /investigational/5class/predict` $\rightarrow$ 200 OK on standard test scan

---

## 3. Communication & Incident Post-Mortem

1. Notify the clinical engineering team that the polarity detector was reverted to baseline.
2. Export telemetry logs from the shadow-mode disagreement buffer to isolate the offending image dimensions and luminance distribution.
3. Conduct root-cause analysis in `experiments/isolated_finetuning_research/` before scheduling any re-test.
