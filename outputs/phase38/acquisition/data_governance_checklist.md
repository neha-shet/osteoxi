# OSTEOXAI — DATA GOVERNANCE & DUA ADMISSION CHECKLIST
**Document ID:** OAI-GOV-CHK-2026-V1  
**Purpose:** Mandatory pre-admission criteria for incoming institutional rare-class imaging data.

---

## Checklist of Mandatory Governance Criteria
Every prospective dataset or institutional submission must satisfy 100% of the following requirements before entering the OsteoXAI repository:

- [ ] **1. Institutional Authorization & Data Use Agreement (DUA):**
  - Fully executed bilateral Data Transfer Agreement (DTA) or Institutional Data Use Agreement.
  - Documented authorization from the contributing institution's Data Protection Officer / Legal Counsel.

- [ ] **2. Ethics / Institutional Review Board (IRB) Clearance:**
  - Documented IRB protocol approval or formal institutional exemption for retrospective de-identified imaging research.

- [ ] **3. Full De-Identification Verification:**
  - Automated scrub and manual inspection of DICOM headers: tags `(0010,0010)`, `(0010,0020)`, `(0008,0050)`, etc., fully purged.
  - Optical verification of image pixel data to ensure zero burned-in patient names, dates, or institutional banners.

- [ ] **4. Patient Group Identifier Integrity:**
  - Pseudonymized `patient_group_id` provided to link multiple projections from the same individual without exposing patient identity.

- [ ] **5. Pathology Evidence Tier Classification:**
  - Tier A (Biopsy Histopathology + Molecular Markers)
  - Tier B (Surgical Resection Histopathology)
  - Tier C (Radiology Expert Consensus)
  - *Tier D (Unverified crowdsourced labels) strictly rejected from training.*

- [ ] **6. Quality & Modality Conformance:**
  - Verified plain radiography (DR/CR). CT, MRI, ultrasound, gross pathology, and histological slides rejected.
  - Minimum resolution >= 512x512 pixels, non-zero dynamic range, uncorrupted file headers.

- [ ] **7. Deduplication & Cross-Cohort Isolation:**
  - Screened against existing clean train, clean val, clean reserve, and historical cohorts using SHA-256 and perceptual candidate filtering.
  - Verified zero overlap with sealed confirmation splits.

- [ ] **8. Data Retention, Security & Deletion Policy:**
  - Encrypted storage at rest (AES-256) and in transit (TLS 1.3).
  - Explicit institutional protocol for secure data destruction upon study completion if required by DUA.
