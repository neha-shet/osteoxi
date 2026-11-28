# OSTEOXAI — FUTURE MULTI-CENTER RETRAINING PLAN
**Protocol ID:** OAI-PLAN-RETAIN-2026-V1  
**Status:** EMBARGOED PENDING DATA GATE ACTIVATION  
**Gate Condition:** Activation requires >= 50 verified unique patients per rare class (Ewing & Chondrosarcoma).

---

## 1. Multi-Center Cohort Architecture
Upon satisfaction of the Minimum Retraining Gate (>=50 unique Ewing patients, >=50 unique Chondrosarcoma patients), the future retraining dataset will be partitioned strictly at the **patient level**:

$$\text{Total Dataset} = 70\% \text{ Training} \;\cup\; 15\% \text{ Validation/Tuning} \;\cup\; 15\% \text{ Independent Multi-Center Test}$$

### Strict Partitioning Invariants:
1. **Zero Patient Splitting:** Multiple radiographic projections from the same patient encounter (e.g. AP, Lateral, Oblique) will reside exclusively within a single partition.
2. **Guaranteed Rare-Class Evaluation Support:**
   - Validation split: Minimum >= 10 unique patients per rare class (Preferred >= 15).
   - Test split: Minimum >= 10 unique patients per rare class (Preferred >= 15).
3. **Institutional Independence:** The test partition will consist exclusively of patients from institutions completely disjoint from those in the training cohort (true external generalizability).

---

## 2. Multi-Model Benchmark Suite
The future retraining study will benchmark four competitive models using an identical pre-registered evaluation protocol:
1. **Frozen Phase 30 Baseline:** Current production model (Cosine Margin Head).
2. **Phase 36 C3:** Current clean development candidate (Inverse-Frequency Weighted Head).
3. **Fresh Clean Baseline:** Re-trained baseline without rare-class expansion.
4. **Rare-Class-Expanded Candidate:** Model trained on the expanded, pathology-verified multi-center cohort.

---

## 3. Evaluation Endpoints & Decision Criteria
- **Primary Endpoint:** Balanced Accuracy across the 3 classes on the external multi-center test set.
- **Secondary Endpoints:**
  - Malignant Sensitivity (target >= 85.0%)
  - Critical Misses (Malignant→Benign errors <= 5.0%)
  - Rare-Class Subtype Sensitivity (Ewing >= 75.0%, Chondrosarcoma >= 75.0%)
  - Expected Calibration Error (ECE <= 0.08)
  - Benign Over-Triage Rate (Benign→Malignant <= 10.0%)

---

## 4. Anti-Tuning & Integrity Protocol
- Sealed external test set will be cryptographically locked with pre-registered SHA-256 manifest.
- Single-pass evaluation on external test; zero iterative hyperparameter tuning.
- Software regression suite (`python test_system.py`) mandatory prior to any deployment consideration.
