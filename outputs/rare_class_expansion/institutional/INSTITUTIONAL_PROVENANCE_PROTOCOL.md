# Institutional Data Provenance & Chain of Custody Protocol
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Data Provenance Standards, Anonymization Auditing, and Chain of Custody  
**Date**: September 2026  
**Status**: APPROVED PROTOCOL  

---

## 1. End-to-End Chain of Custody Architecture

Every externally ingested institutional dataset must follow a strict cryptographic and procedural chain of custody:

```
[Institutional PACS / Source Archive]
   │  (De-identification & DICOM Anonymization at Source)
   ▼
[Encrypted Transfer via Secure Institutional SFTP / Cloud Storage]
   │  (Verification of Transfer Manifest & Checksums)
   ▼
[Institutional Quarantine Staging Area]
   │  (Directory: data/rare_class_expansion/institutional_quarantine/)
   ▼
[12-Point Admission Checklist Verification]
   ├── Fails Any Check ──► [Move to rejected/ or quarantine/ with Incident Log]
   └── Passes All 12   ──► [Promote to VERIFIED_ADMISSION_CANDIDATE]
```

---

## 2. Cryptographic Provenance Tracking

For every admitted radiograph package, record:
1. **Source Institution Identifier** (e.g. `INST-TUM-001`).
2. **Original Acquisition Date/Year** (if permitted by DUA).
3. **Source DICOM SOP Instance UID** (hashed or pseudo-anonymized).
4. **Local Cryptographic SHA-256 Checksum** computed immediately upon receipt.
5. **Local 64-bit Perceptual Hash (`dHash`)** for cross-source collision checking.
6. **Ingestion Timestamp & Operator ID**.

---

## 3. HIPAA & GDPR De-Identification Standards

All ingested institutional plain radiographs must be audited for complete removal of Protected Health Information (PHI):
- **Pixel-Level Scrubbing:** Visual inspection to confirm no burned-in patient names, hospital accession numbers, or birthdates in the image matrix.
- **Header Sanitization:** DICOM headers must be scrubbed of all 18 HIPAA identifiers.
- **De-Identification Tool Verification:** Sources must confirm usage of standardized de-identification software (e.g. CTP - Clinical Trial Processor, Orthanc anonymizer, or DicomCleaner).
