# Munich / Freiburg Access Execution Checklist
**Governance Level:** Inter-Institutional Research Data Transfer (GDPR Art. 89)  
**Status:** READY FOR HUMAN RESEARCHER INITIATION  

---

### Phase 1: Pre-Transmission Review
- [ ] Principal Investigator reviews `MUNICH_FREIBURG_ACCESS_REQUEST.md`.
- [ ] Verify recipient contact information (radiology@mri.tum.de, sarkomzentrum@mri.tum.de).
- [ ] Ensure no automated scripts attempt network transmission.
- [ ] Confirm that requesting institution's academic credentials and affiliation are populated in the email template.

### Phase 2: Transmission & Engagement
- [ ] Human researcher manually sends `MUNICH_FREIBURG_REQUEST_EMAIL.txt` via academic email.
- [ ] Log transmission timestamp in `RARE_CLASS_EXPANSION_TRACKER.csv`.
- [ ] Await response from TUM research office / PIs (allow 10–14 business days).

### Phase 3: Contractual & Ethical Execution
- [ ] Receive TUM / Freiburg institutional Data Transfer Agreement (DTA) draft.
- [ ] Review DTA terms with institutional legal counsel (confirm non-commercial academic ML research permission).
- [ ] Secure institutional ethics / IRB reciprocal approval if requested by TUM Ethikkommission.
- [ ] Execute bilateral DTA (institutional authorized signatories).

### Phase 4: Secure Data Receipt & Staging
- [ ] Receive encrypted data package via secure institutional SFTP or secure transmission link.
- [ ] Deposit raw encrypted archive directly into `data/external/munich_freiburg_bone_tumor/original/` without unzipping into main data.
- [ ] Verify archive checksum and integrity.
- [ ] Run isolated forensic audit in `data/external/munich_freiburg_bone_tumor/audit/`.
- [ ] Require explicit user review and approval before any pipeline integration.
