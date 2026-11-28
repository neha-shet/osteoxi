# OsteoXAI — Rare-Class Data Acquisition Readiness Report
**Document ID:** OAI-REP-ACQ-STATUS-001  
**Date:** 2026-09-14  
**Governance Authority:** Institutional Rare-Class Data Expansion & Acquisition Gate  
**Production Status:** UNCHANGED (Protected SHA-256 hashes bitwise invariant)  
**Locked Test Status:** SEALED (Zero exposure)  
**Current Retraining Status:** **NOT READY — DATA GATE NOT REACHED**  

---

## 1. Executive Summary & Live Acquisition Tracking (Phase 25H)

| Tracking Dimension | Current Authoritative Count / Status | Governance Directive |
|:---|:---:|:---|
| **CURRENT VERIFIED COHORT** | **35 unique patients** (48 radiographs) | Baseline verified rare-class cohort |
| **NEWLY RECEIVED DATA** | **0 radiographs** | Awaiting institutional transmission |
| **ADMITTED DATA** | **0 new radiographs** | Admitted cohort remains 48 radiographs |
| **QUARANTINED DATA** | **0 radiographs** | Incoming and quarantine buffers active |
| **REJECTED DATA** | **0 radiographs** | Direct entry to training prohibited |
| **EWING UNIQUE PATIENTS** | **19 unique patients** (30 radiographs) | 100% pathology-confirmed |
| **CHONDROSARCOMA UNIQUE PATIENTS**| **16 unique patients** (18 radiographs) | 100% pathology-confirmed |
| **GAP TO 50 (MINIMUM GATE)** | Ewing: **31 remaining** \| Chondrosarcoma: **34 remaining** | **RETRAINING EMBARGO ACTIVE** |
| **GAP TO 100 (PREFERRED TARGET)**| Ewing: **81 remaining** \| Chondrosarcoma: **84 remaining** | Target for high-power multicenter trial |
| **ACTIVE INSTITUTIONAL REQUESTS** | **0 sent** (6 prepared under USER_MUST_SEND) | Transmission awaiting human user dispatch |
| **DATA RECEIVED** | **0 studies** | Zero external data received |
| **RETRAINING STATUS** | **NOT READY — DATA GATE NOT REACHED** | Minimum 50/50 gate unmet |

---

## 2. Quantitative Progress Toward Rare-Class Targets

`
====================================================================================================
EWING'S SARCOMA COHORT PROGRESS:
Current Verified Cohort:  19 unique patients (30 radiographs)
Minimum Activation Gate:  50 unique patients [|||||||||||||||||||...............................] 38.0%
Remaining to Min Gate:    31 unique patients
Preferred Research Target:100 unique patients [|||||||||||.........................................] 19.0%
Remaining to Preferred:   81 unique patients

CHONDROSARCOMA COHORT PROGRESS:
Current Verified Cohort:  16 unique patients (18 radiographs)
Minimum Activation Gate:  50 unique patients [||||||||||||||||..................................] 32.0%
Remaining to Min Gate:    34 unique patients
Preferred Research Target:100 unique patients [||||||||............................................] 16.0%
Remaining to Preferred:   84 unique patients

COMBINED RARE-CLASS STATUS:
Total Admitted Cohort:    35 unique patients (48 radiographs)
Minimum Combined Gate:    100 unique patients (50 EW + 50 CS)
Overall Gate Completion:  35.0%
====================================================================================================
`

---

## 3. Data Intake Buffer & Automated Validation Suite

To ensure absolute protection against data leakage, duplicate inflation, and unverified imaging modalities:

1. **Three-Tier Ingress Buffering:**
   - outputs/rare_class_expansion/incoming/ — Initial quarantine intake point.
   - outputs/rare_class_expansion/quarantine/ — Holding area for near-duplicates, unverified pathology, or ambiguous projections.
   - outputs/rare_class_expansion/admitted/ — Fully verified studies ready for patient-level registration.
2. **Automated 24-Point Intake Validator:**
   - Script: scripts/rare_class_intake_validator.py
   - Automatically evaluates file integrity, plain radiograph modality, bone silhouette plausibility, single-panel geometry (no collages/screenshots), CT/MRI circular aperture exclusion, cryptographic SHA-256 and perceptual dHash duplicate collision, de-identification, and pathology verification.
   - Outputs: PASS, QUARANTINE, or REJECT.

---

## 4. Retraining Firewall & Governance Mandate

Because the current cohort ($ Ewing, $ Chondrosarcoma) has **NOT** reached the mandatory activation gate ($\ge 50$ unique verified patients per rare class):

> **ABSOLUTE MODEL RETRAINING EMBARGO REMAINS ACTIVE.**
> - **DO NOT TRAIN** any new candidate models.
> - **DO NOT FINE-TUNE** EfficientNet backbones.
> - **DO NOT INITIALIZE** experimental training runs.
> - **DO NOT ACCESS** the locked test set.
> - **DO NOT COMPENSATE** for missing data using synthetic generative oversampling.

---

## 5. Authoritative Governance Status

`
PRODUCTION BASELINE:       UNCHANGED
LOCKED TEST SET:           SEALED
D7 CANDIDATE:              FROZEN DEVELOPMENT CANDIDATE
RETRAINING PIPELINE:       EMBARGO ACTIVE (PENDING DATA ARRIVAL)
DATA INTAKE INFRASTRUCTURE:ACTIVE (AUTOMATED VALIDATOR VERIFIED)
EWING'S SARCOMA COHORT:    19 UNIQUE PATIENTS (31 REMAINING TO GATE)
CHONDROSARCOMA COHORT:     16 UNIQUE PATIENTS (34 REMAINING TO GATE)
NEW DATA ARRIVALS:         0
ACQUISITION READINESS:     NOT READY — DATA GATE NOT REACHED
CLINICAL VALIDITY:         NOT ESTABLISHED
`
