# OsteoXAI — Phase 26 Rare-Class Acquisition Dashboard
**Document ID:** OAI-DASH-PHASE26-ACQ-001  
**Date:** 2026-09-14  
**Governance Mode:** Live Acquisition Tracking & Cohort Expansion Gate  
**Retraining Status:** **ABSOLUTE EMBARGO ACTIVE (Pending >=50 Verified Patients per Rare Class)**  
**Production Model:** UNCHANGED (Bitwise SHA-256 Hash Match)  
**Locked Test:** SEALED (Zero Evaluation, Zero Access)  

---

## 1. Authoritative Rare-Class Cohort Status

`
====================================================================================================
EWING'S SARCOMA:
  Current Verified Unique Patients:   19
  Verified Plain Radiographs:         30
  Radiographs per Patient:            1.58
  Minimum Activation Target:          50 unique patients
  Remaining Deficit to Minimum Gate:  31 unique patients
  Minimum Gate Progress:              [|||||||||||||||||||...............................] 38.0%
  Preferred Research Target:          100 unique patients
  Remaining Deficit to Preferred:     81 unique patients
  Preferred Target Progress:          [|||||||||||.........................................] 19.0%

CHONDROSARCOMA:
  Current Verified Unique Patients:   16
  Verified Plain Radiographs:         18
  Radiographs per Patient:            1.12
  Minimum Activation Target:          50 unique patients
  Remaining Deficit to Minimum Gate:  34 unique patients
  Minimum Gate Progress:              [||||||||||||||||..................................] 32.0%
  Preferred Research Target:          100 unique patients
  Remaining Deficit to Preferred:     84 unique patients
  Preferred Target Progress:          [||||||||............................................] 16.0%

COMBINED RARE-CLASS STATUS:
  Total Admitted Unique Patients:     35
  Total Admitted Radiographs:         48
  Minimum Combined Gate Target:       100 unique patients (50 EW + 50 CS)
  Overall Combined Gate Progress:     [|||||||||||||||||..................................] 35.0%
  Gate Activation Requirement:        BOTH classes must simultaneously reach >= 50
  Current Activation Verdict:         NOT READY — DATA GATE NOT REACHED
====================================================================================================
`

---

## 2. Ingress & Arrival Intake Accounting Table

When prospective data arrives from institutional collaborators, each batch is audited through scripts/rare_class_intake_validator.py and logged in this accounting register:

| Arrival Batch ID | Date Landed | Source Institution | Raw Radiographs | New Unique Patients | Duplicate Radiographs | Duplicate Patients | Pathology Confirmed | Preoperative Confirmed | Quarantined Studies | Rejected Studies | Admitted Patients | Gate Status Impact |
|:---|:---:|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **BATCH_00_BASELINE**| 2026-09 | BTXRD + Verified PMC | 48 | 35 | 0 | 0 | 35 (100%) | 48 (100%) | 0 | 0 | 35 | **Baseline Verified Cohort** |
| **BATCH_01_PENDING** | — | Awaiting Institutional Dispatch | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | Awaiting user transmission |
| **TOTALS TO DATE** | — | — | **48** | **35** | **0** | **0** | **35** | **48** | **0** | **0** | **35** | **Gate Unmet (35/100)** |

---

## 3. Strict Intake Accounting Formulas

For every future data drop into outputs/rare_class_expansion/incoming/, the following formal accounting identities must hold:

\text{Total Landed Radiographs} = \text{Admitted Radiographs} + \text{Quarantined Radiographs} + \text{Rejected Radiographs}

\text{Total Admitted Patients} = \text{Current Baseline Patients (35)} + \sum \text{Genuinely New Unique Patients}

> [!CRITICAL]
> **PATIENT COUNTING RULE:**  
> Multiple radiographic projections (AP, Lateral, Oblique) or sequential temporal views of a single patient **NEVER** increment the patient count. Only unique, non-overlapping, pathology-confirmed individual patients increment progress toward the 50-patient activation gate.

---

## 4. Retraining Embargo & Production Safety Notice

- **Current Production Model:** Authoritative and unaltered.
- **Locked Test Set:** Completely blind and sealed.
- **Model Retraining:** STRICTLY FORBIDDEN. Zero training runs may be initiated until both Ewing and Chondrosarcoma achieve $\ge 50$ unique verified patients and pass all cryptographic and pathology audits.
