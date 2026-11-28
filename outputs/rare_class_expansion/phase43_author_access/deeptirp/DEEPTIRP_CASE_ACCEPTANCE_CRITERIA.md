# DEEPTIRP INCOMING CASE ACCEPTANCE CRITERIA
## 16-Point Forensic Quality Gate for Rare-Class Admission

**Scope:** External candidate cases received from DeepTIRP Consortium  
**Governance:** Zero Tolerance for Diagnostic or Modality Mismatch  
**Status:** ACTIVE  

---

An incoming DeepTIRP candidate image shall be admitted into the **OsteoXAI Verified Rare-Class Cohort** ONLY IF all 16 criteria are satisfied simultaneously:

1. **Human Patient:** Verified human clinical case (veterinary or phantom data disqualified).
2. **Primary Bone Tumor:** Originates primarily in the osseous skeleton (soft-tissue sarcomas with secondary bone erosion disqualified).
3. **Target Histology:** Specifically confirmed as **Ewing Sarcoma** or **Chondrosarcoma** (unrelated benign mimickers or osteosarcoma disqualified).
4. **Modality Purity:** Plain planar projection radiograph (conventional X-ray / CR / DX). Reject CT scouts, CT axial slices, MRIs, PET scans, ultrasound, or fluoroscopy.
5. **Legitimate Research Access:** Transferred under executed academic Material Transfer Agreement (MTA) or formal corresponding-author authorization.
6. **Defensible Provenance:** Contributing center, acquisition date range, and institutional review ethics documented.
7. **Pathology Verification:** Definitively verified by histopathological examination of biopsy or surgical resection specimen.
8. **Pre-Treatment Baseline:** Radiograph acquired prior to tumor resection, radiation therapy, or systemic chemotherapy.
9. **Patient Deduplication:** Unique patient identifier provided, enabling verifiable grouping across multiple views.
10. **Hardware-Free:** Diagnostic anatomy completely free of orthopedic hardware, intramedullary nails, resection prostheses, or dense surgical packing.
11. **No CT/MRI Substitution:** No cross-sectional imaging accepted as planar radiographs under any circumstances.
12. **No Path/Clinical Photos:** No gross pathology photographs, histological photomicrographs, or patient clinical photographs.
13. **No Composite Montages:** Single radiographic view per file. Composite multi-modality or multi-panel images disqualified unless cleanly separated without interpolation artifacts.
14. **Non-Veterinary:** Confirmed human origin.
15. **No Duplication Against OsteoXAI Baseline:** Cryptographic SHA-256 and perceptual difference hashing confirms zero duplicate overlap with existing 34 Ewing and 32 Chondrosarcoma patients.
16. **Valid Research License / MTA:** Terms permit academic AI training, validation, and benchmarking.

### DISQUALIFICATION PROTOCOL
If ANY single criterion is not definitively verified:
- `admission_status` = `REJECTED` or `QUARANTINED`
- Specific failure code recorded in `DEEPTIRP_ACQUISITION_REGISTER.csv`
- Count toward the $\ge 50$ research gate: **0**
