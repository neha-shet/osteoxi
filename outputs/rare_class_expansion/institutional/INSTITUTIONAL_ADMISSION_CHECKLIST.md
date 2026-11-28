# Institutional Dataset Admission Checklist
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: 12-Point Mandatory Quarantine Verification Checklist  
**Date**: September 2026  
**Status**: APPROVED GATEKEEPER CHECKLIST  

---

Before any newly received dataset can be transferred from `data/rare_class_expansion/institutional_quarantine/` into verified candidate status, **ALL TWELVE CHECKPOINTS MUST PASS**:

- [ ] **Check 01: Legal & DUA Verification**  
  *Is an executed Institutional Review Board (IRB) approval and Data Use Agreement (DUA) on file?*
- [ ] **Check 02: Provenance Authenticity**  
  *Is the data origin traced to a legitimate tertiary clinical sarcoma institution?*
- [ ] **Check 03: Modality Conformance**  
  *Are all files genuine plain radiographs (`CR`/`DX`)? Reject any CT, MRI, PET, or synthetic scans.*
- [ ] **Check 04: Diagnostic Verification**  
  *Is the diagnosis confirmed by histology, biopsy, or molecular analysis (not image appearance)?*
- [ ] **Check 05: Patient-Level Grouping**  
  *Are multi-view examinations (AP/Lateral) mapped to a unique, consistent `patient_id`?*
- [ ] **Check 06: Pre-Operative Status**  
  *Are the radiographs pre-operative views of the native lesion? Flag/quarantine postoperative reconstructions.*
- [ ] **Check 07: BTXRD Contamination Defense**  
  *Did perceptual difference hashing (`dHash`) confirm minimum Hamming distance $\ge 18$ bits against BTXRD?*
- [ ] **Check 08: Exact Duplicate Screening**  
  *Did SHA-256 hash cross-checks confirm zero collisions with the existing baseline?*
- [ ] **Check 09: Image Matrix Quality**  
  *Is spatial resolution $\ge 1024 \times 1024$ without severe blur, heavy compression, or cropping?*
- [ ] **Check 10: Multi-Panel Collage Rejection**  
  *Are all images single-panel uncollaged plain radiographs?*
- [ ] **Check 11: Anonymization Verification**  
  *Are DICOM headers and pixel matrices 100% free of burned-in patient names or PHI?*
- [ ] **Check 12: Independent Provenance Recording**  
  *Is the source institution recorded in `INSTITUTIONAL_ACQUISITION_REGISTER.csv`?*

> [!CAUTION]
> If any checkpoint fails, the dataset remains in **QUARANTINE**. No unverified cases may ever be transferred into training candidates.
