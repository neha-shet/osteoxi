# OSTEOXAI — DATA GOVERNANCE & DUA CHECKLIST
**Phase:** 39  
**Scope:** Institutional Intake & Research Ethics Compliance  

### A. Pre-Transfer Institutional Requirements
- [ ] **Data Use Agreement (DUA) / MTA:** Fully executed between sending institution and research consortium.
- [ ] **Ethics / IRB Review:** Documented IRB determination (e.g. Exempt under 45 CFR § 46.104(d)(4) for retrospective de-identified data or institutional ethics committee clearance).
- [ ] **Jurisdiction-Neutral Privacy Adherence:** Compliance verified with HIPAA (USA), GDPR (EU), or local statutory privacy codes.
- [ ] **De-Identification Protocol:** Removal of all 18 HIPAA Safe Harbor direct identifiers and removal of DICOM text overlays.

### B. Ingestion & Security Controls
- [ ] **Quarantine Directory Enforcement:** All incoming transfers routed strictly to `outputs/phase39/acquisition/incoming/`.
- [ ] **Isolation from Clean Splits:** Zero merging into `phase32_clean_train.csv`, `phase32_clean_val.csv`, or `phase32_clean_reserve.csv`.
- [ ] **Cryptographic Verification:** SHA-256 and normalized array hashing executed upon file arrival.
- [ ] **Patient ID Pseudonymization:** Verification that no hospital accession or social security numbers are stored.

### C. Downstream Research Governance
- [ ] **No Commercial Redistribution:** Data reserved exclusively for open academic scientific investigation.
- [ ] **Model Sharing Restrictions:** No weights fine-tuned on external holdouts will be exported without multi-institutional sign-off.
- [ ] **Attribution:** Mandatory citation and formal acknowledgement of contributing academic clinical centers.
