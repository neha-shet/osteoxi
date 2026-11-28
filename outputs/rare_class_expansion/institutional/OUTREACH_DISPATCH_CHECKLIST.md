# OsteoXAI Institutional Outreach Dispatch Checklist

**Purpose:** Operational checklist for the human researcher prior to dispatching outreach emails to international sarcoma centers.  
**Governing Rule:** No contact may be claimed as sent, acknowledged, or agreed until the physical action has occurred and documented evidence is logged.

---

## Pre-Dispatch Verification Checklist

For each target institution:

1. [ ] **Review Email Copy:** Verify that the email draft (`EMAIL_[INSTITUTION].md`) is customized to the specific department, hospital, or research group.
2. [ ] **Verify Non-Clinical Context:** Confirm that the email clearly states the software is for academic machine learning research only (no autonomous diagnosis, non-clinical).
3. [ ] **Confirm Zero PHI Request:** Ensure no patient-identifiable data is requested. Only de-identified pre-treatment plain radiographs with pathology confirmation.
4. [ ] **Attach Research Documentation (Optional / If Requested):**
   - [ ] Research Proposal Summary (from `OUTREACH_PACKAGE.md` Part 2)
   - [ ] Technical Specification & Data Request Form (`DATA_REQUEST_FORM.md`)
   - [ ] Data Transfer Agreement Template (`OUTREACH_PACKAGE.md` Part 5)
5. [ ] **Dispatch Email:** Send email from official academic/institutional email address.
6. [ ] **Record Date Sent:** Immediately log the exact date and time in `INSTITUTIONAL_CONTACT_REGISTER.csv`.
7. [ ] **Record Exact Recipient:** Record the specific email address(es) used for transmission.
8. [ ] **Update Pipeline Status:** Update `contact_status` from `USER_MUST_SEND` to `SENT — WAITING`.
9. [ ] **Log Communication Records:** Save transmission receipts or confirmation headers in the project archive.
10. [ ] **Enforce Admission Firewall:** Never mark data as received or add new cases to the training manifest until files pass the 17-stage admission gate.

---

## Target Institution Status Matrix

| Institution | Country | Email File | Recipient Route | Status | Date Sent |
| :--- | :---: | :---: | :--- | :---: | :---: |
| **Istituto Ortopedico Rizzoli** | Italy | `EMAIL_RIZZOLI.md` | `direzione.scientifica@ior.it; urp@ior.it` | `USER_MUST_SEND` | Pending |
| **Royal National Orthopaedic Hospital** | UK | `EMAIL_RNOH.md` | `rnoh.research@nhs.net; rnoh.infogov@nhs.net` | `USER_MUST_SEND` | Pending |
| **UT MD Anderson Cancer Center** | USA | `EMAIL_MD_ANDERSON.md` | `sarcoma-research@mdanderson.org` | `USER_MUST_SEND` | Pending |
| **Memorial Sloan Kettering (MSKCC)** | USA | `EMAIL_MSKCC.md` | `techdev@mskcc.org; pediatricsarcoma@mskcc.org` | `USER_MUST_SEND` | Pending |
| **Klinikum rechts der Isar (TUM)** | Germany | `EMAIL_TUM.md` | `radiologie@mri.tum.de` | `USER_MUST_SEND` | Pending |
| **Second Xiangya Hospital (CSU)** | China | `EMAIL_XIANGYA.md` | `zhaosq2023@csu.edu.cn` | `USER_MUST_SEND` | Pending |
