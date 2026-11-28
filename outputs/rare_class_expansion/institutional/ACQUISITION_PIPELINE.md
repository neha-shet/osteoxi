# Institutional Data Acquisition Pipeline Specification
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: 14-Stage Progression Architecture from Prospective Lead to Retraining Gate  
**Date**: September 2026  
**Status**: APPROVED ACQUISITION PIPELINE  

---

## 1. End-to-End Progression Architecture

```
[Stage 1: PROSPECTIVE_LEAD]
   │  Identify sarcoma center with documented radiograph cohort.
   ▼
[Stage 2: CONTACT_READY]
   │  Verify official contact page, principal investigator, and research scope.
   ▼
[Stage 3: USER_MUST_SEND]
   │  User dispatches standardized outreach packet and data request form.
   ▼
[Stage 4: REQUEST_SUBMITTED]
   │  Formal proposal logged with institutional ethics/research office.
   ▼
[Stage 5: RESPONSE_RECEIVED]
   │  Institution responds; establish collaboration parameters and feasibility.
   ▼
[Stage 6: DATA_ACCESS_APPROVED]
   │  IRB protocol approved; Data Transfer Agreement (DTA/DUA) fully executed.
   ▼
[Stage 7: DATA_RECEIVED]
   │  Encrypted de-identified dataset transferred to project research workstation.
   ▼
[Stage 8: QUARANTINE BUFFER]
   │  Files staged exclusively in data/rare_class_expansion/institutional_quarantine/.
   ▼
[Stage 9: PROVENANCE & DUA AUDIT]
   │  Verify institutional chain of custody, transfer manifest, and PHI removal.
   ▼
[Stage 10: PATHOLOGY & MODALITY AUDIT]
   │  Confirm 100% biopsy/resection ground truth; verify plain radiographs (CR/DX).
   ▼
[Stage 11: PATIENT GROUPING & DEDUPLICATION]
   │  Map multi-view series to patient_group_id; confirm dHash >= 18 bits vs. BTXRD.
   ▼
[Stage 12: VERIFIED ADMISSION]
   │  Admit compliant cases as VERIFIED_ADMISSION_CANDIDATE in master register.
   ▼
[Stage 13: 50/50 COHORT GATE CHECK]
   │  Evaluate: Is Ewing >= 50 unique patients AND Chondro >= 50 unique patients?
   ├── NO  ──► [STATUS: NOT READY — Retraining Embargo Active]
   └── YES ──► [Stage 14: Phase 7 Refresh & Pre-Training Activation]
```

---

## 2. Strict Quarantine & Ingress Rules
1. **Isolated Buffer:** Newly received institutional data must enter `data/rare_class_expansion/institutional_quarantine/`.
2. **Zero Direct Promotion:** Incoming files must **NEVER** be copied directly into `dataset/`, `train/`, `validation/`, or production directories.
3. **Audit Gates:** A dataset must pass all 12 checkpoints of `INSTITUTIONAL_ADMISSION_CHECKLIST.md` before transitioning from quarantine to verified status.
4. **No Premature Training:** Reaching $\ge 50$ unique patients does not trigger immediate training. It unlocks Phase 7 data freezing and blinded split generation.
