# OsteoXAI — Phase 25: Institutional Acquisition Execution & Data Arrival Pipeline Report
**Document ID:** OAI-REP-PHASE25-ACQ-001  
**Execution Date:** 2026-09-14  
**Current Governance Authority:** Rare-Class Acquisition & Cohort Governance  
**Production Status:** UNCHANGED (Bitwise SHA-256 Hash Match)  
**Locked Test Set:** SEALED (Zero Evaluation, Zero Access)  
**Model Retraining Status:** **EMBARGO ACTIVE — DATA GATE NOT REACHED**  

---

## 1. Executive Summary & Core Acquisition Metrics

In Phase 25, the **Institutional Rare-Class Data Acquisition & Automated Intake Infrastructure** was formally established and validated. The project remains in strict adherence to the data governance firewall: **zero model training or fine-tuning** has been initiated, and the baseline production system remains authoritative.

`
====================================================================================================
AUTHORITATIVE DATA COHORT STATUS:
- Ewing's Sarcoma Verified Cohort:      19 unique patients / 30 plain radiographs
- Chondrosarcoma Verified Cohort:       16 unique patients / 18 plain radiographs
- Total Verified Cohort:                35 unique patients / 48 plain radiographs

REMAINING DEFICITS TO RETRAINING GATES:
- Minimum Activation Gate (>= 50):      Ewing: 31 remaining | Chondrosarcoma: 34 remaining
- Preferred Research Target (>= 100):   Ewing: 81 remaining | Chondrosarcoma: 84 remaining

OUTREACH & INTAKE ACTIVITY AUDIT:
- Institutional Outreach Packages:      6 Prepared (100% complete)
- Actually Sent Outreach Requests:      0 (Awaiting user manual dispatch; USER_MUST_SEND)
- Institutional Responses Received:     0
- Actual External Data Received:        0
- Newly Admitted Patients:              0
- Quarantined Incoming Studies:         0
- Rejected Incoming Studies:            0

GATE STATUS:                            NOT READY — DATA GATE NOT REACHED
====================================================================================================
`

---

## 2. Phase 25A: Outreach Package Audit

Customized institutional outreach packages have been audited in outputs/rare_class_expansion/institutional/:

1. **IRCCS Istituto Ortopedico Rizzoli (Bologna, Italy):** [EMAIL_RIZZOLI.md](outputs/rare_class_expansion/institutional/EMAIL_RIZZOLI.md)
2. **Royal National Orthopaedic Hospital (RNOH Stanmore, UK):** [EMAIL_RNOH.md](outputs/rare_class_expansion/institutional/EMAIL_RNOH.md)
3. **UT MD Anderson Cancer Center (Houston, USA):** [EMAIL_MD_ANDERSON.md](outputs/rare_class_expansion/institutional/EMAIL_MD_ANDERSON.md)
4. **Memorial Sloan Kettering Cancer Center (MSKCC, USA):** [EMAIL_MSKCC.md](outputs/rare_class_expansion/institutional/EMAIL_MSKCC.md)
5. **Klinikum rechts der Isar (TU Munich, Germany):** [EMAIL_TUM.md](outputs/rare_class_expansion/institutional/EMAIL_TUM.md)
6. **Second Xiangya Hospital (CSU, China):** [EMAIL_XIANGYA.md](outputs/rare_class_expansion/institutional/EMAIL_XIANGYA.md)

### Verification of Mandatory Elements:
Every outreach package was verified to contain:
- Institution-specific context and departmental recipient pathways.
- Explicit plain-radiograph modality constraint (pre-operative, no hardware, no casts).
- Rigorous pathology requirements (biopsy/resection confirmation, EWSR1/CD99 for Ewing; IDH1/2 histology for Chondrosarcoma).
- Patient-level grouping mandate (multi-view series mapped to single patient IDs).
- Complete de-identification compliance (HIPAA Safe Harbor / GDPR Article 9).
- Prohibition on public redistribution and commercial exploitation.
- Proposed secure transfer mechanisms (SFTP / encrypted institutional drives).
- Strict designation as USER_MUST_SEND (no autonomous email dispatch).

---

## 3. Phase 25B: Outreach Tracking Dashboard

In accordance with strict anti-fabrication governance, all outreach statuses are tracked in [outputs/rare_class_expansion/institutional/OUTREACH_STATUS.md](outputs/rare_class_expansion/institutional/OUTREACH_STATUS.md):

| ID | Institution | Feasibility | Target Ewing | Target Chondro | Current State | Notes |
|:---:|:---|:---:|:---:|:---:|:---:|:---|
| **INST_01** | **Istituto Ortopedico Rizzoli** | 98/100 | >= 25 | >= 25 | USER_MUST_SEND | Draft verified; awaiting user dispatch |
| **INST_02** | **Royal National Orthopaedic Hospital**| 91/100 | >= 20 | >= 15 | USER_MUST_SEND | Draft verified; awaiting user dispatch |
| **INST_03** | **UT MD Anderson Cancer Center** | 90/100 | >= 15 | >= 35 | USER_MUST_SEND | Draft verified; awaiting user dispatch |
| **INST_04** | **Memorial Sloan Kettering (MSKCC)** | 87/100 | >= 35 | >= 15 | USER_MUST_SEND | Draft verified; awaiting user dispatch |
| **INST_05** | **Klinikum rechts der Isar (TUM)** | 90/100 | >= 20 | >= 20 | USER_MUST_SEND | Draft verified; awaiting user dispatch |
| **INST_06** | **Second Xiangya Hospital (CSU)** | 89/100 | >= 30 | >= 30 | USER_MUST_SEND | Draft verified; awaiting user dispatch |

- **Actual Requests Submitted:** 0
- **Actual Responses Received:** 0
- **Data Agreements Executed:** 0

---

## 4. Phase 25C: Data Drop Staging Buffer

To ensure that newly arriving external studies can never contaminate development or test data before passing cryptographic and clinical verification, a three-tier intake staging buffer was created:

`
outputs/rare_class_expansion/
├── incoming/       <-- Initial landing buffer for all prospective external DICOM/PNG files
├── quarantine/     <-- Isolation buffer for near-duplicates, unverified pathology, or ambiguous projections
└── admitted/       <-- Cleared, de-identified studies ready for patient registry indexing
`
*Direct ingestion of unvalidated external files into the training partition is structurally blocked.*

---

## 5. Phase 25D: Automated Intake Validator Suite

The automated validation tool [scripts/rare_class_intake_validator.py](scripts/rare_class_intake_validator.py) was implemented and verified. It systematically audits incoming studies across **24 distinct parameters**:

1. File integrity (non-truncated file size > 1KB)
2. Image readability (valid PIL/Torch RGB array decoding)
3. Plain radiograph modality (monochromatic channel variance < 15.0)
4. Bone-anatomy plausibility (tissue silhouette ratio 0.10–0.98, dynamic range > 0.15)
5. Single-panel acquisition (edge projection peak count < 4)
6. No multi-panel grid collage
7. No UI screenshot borders or text banners
8. No CT / cross-sectional circular field-of-view aperture
9. No pure synthetic random noise (gradient norm < 0.10)
10. SHA-256 cryptographic hash computation
11. Difference perceptual hash (dHash) computation
12. Exact duplicate check against training, validation, and locked test metadata
13. Near-duplicate check (Hamming distance threshold <= 3)
14. Anonymized patient identifier presence (patient_group_id)
15. Target diagnosis verification (Ewing\'s Sarcoma or Chondrosarcoma)
16. Formal pathology evidence status (PATHOLOGY_CONFIRMED)
17. Preoperative clinical status (PRE_OPERATIVE)
18. Radiographic projection designation (AP, Lateral, Oblique)
19. Skeletal anatomical site specification
20. Source institution record
21. Source dataset tier verification (Tier A/B/C permitted; Tier D prohibited)
22. Data-use licensing verification
23. De-identification certification (COMPLIANT_ANONYMIZED)
24. Provenance record completeness

### Validation Test Suite Execution:
- **Positive Control (alid_bone_control.png):** Result = **PASS** (Decision: All 24 criteria met).
- **Negative Control (xial_ct_simulation.png):** Result = **REJECT** (Decision: Axial CT cross-sectional acquisition detected).

---

## 6. Phase 25E: Patient-Level Counting Audit

Patient counts are strictly separated from radiograph counts. Multi-view studies are bound to single patient entities:

| Metric | Ewing\'s Sarcoma | Chondrosarcoma | Combined Rare Cohort |
|:---|:---:|:---:|:---:|
| **Unique Verified Patients** | **19** | **16** | **35** |
| **Verified Radiographs** | **30** | **18** | **48** |
| **Radiographs per Patient** | 1.58 | 1.12 | 1.37 |
| **Distinct Skeletal Sites** | 19 distinct sites | 13 distinct sites | 32 distinct sites |
| **Pathology-Confirmed Patients** | 19 / 19 (100.0%) | 16 / 16 (100.0%) | 35 / 35 (100.0%) |
| **Preoperative Radiographs** | 30 / 30 (100.0%) | 18 / 18 (100.0%) | 48 / 48 (100.0%) |
| **Progress to Min Gate ($\\ge 50$)** | **38.0% (31 remaining)** | **32.0% (34 remaining)** | **35.0% (65 remaining)** |
| **Progress to Preferred ($\\ge 100$)**| **19.0% (81 remaining)** | **16.0% (84 remaining)** | **17.5% (165 remaining)** |

---

## 7. Phase 25F–G: Contamination Protection & Provenance Architecture

1. **Firewall Invariance:** Every admitted radiograph in [outputs/rare_class_expansion/IMAGE_PROVENANCE_REGISTER.csv](outputs/rare_class_expansion/IMAGE_PROVENANCE_REGISTER.csv) is indexed with its SHA-256 and perceptual dHash.
2. **Locked Test Isolation:** Locked test metadata is used strictly for hash collision detection. Locked test image content and diagnostic labels remain unexposed and unread.
3. **Tier D Exclusion:** Kaggle repackaged datasets or unknown internet scrape derivatives are strictly barred from training admission.

---

## 8. Phase 25I–J: Retraining Embargo & Post-Flight Integrity Verification

Because the activation gate ($\\ge 50$ unique verified patients per rare class) has **NOT** been reached:
- **RETRAINING REMAINS EMBARGOED.** Zero model training was executed.
- All four protected baseline SHA-256 hashes were re-verified bitwise invariant:

| Protected Asset | Expected SHA-256 Hash | Observed Hash | Verification Status |
|:---|:---|:---:|:---:|
| ackend/weights/bone_tumor_efficientnet.pth | ef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90 | ef6822e... | **MATCH (INVARIANT)** |
| ackend/hybrid_classifier.py | 46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c | 46f3eb53... | **MATCH (INVARIANT)** |
| outputs/splits/test_split_LOCKED.csv | 9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b | 9113953... | **MATCH (INVARIANT)** |
| outputs/cache/features_test_locked.npz | d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842 | d87e1392... | **MATCH (INVARIANT)** |

---

## 9. Final Authoritative Governance Status

`
PRODUCTION BASELINE:       UNCHANGED
LOCKED TEST SET:           SEALED
RETRAINING PIPELINE:       EMBARGO ACTIVE (PENDING DATA ARRIVAL)
EWING'S SARCOMA COHORT:    19 UNIQUE PATIENTS (31 REMAINING TO GATE)
CHONDROSARCOMA COHORT:     16 UNIQUE PATIENTS (34 REMAINING TO GATE)
NEW DATA ARRIVALS:         0
DATA ACQUISITION GATE:     NOT READY — DATA GATE NOT REACHED
CLINICAL VALIDITY:         NOT ESTABLISHED
`
