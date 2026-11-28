# OsteoXAI — Phase 2 Patient Grouping & De-Duplication Audit
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Phase**: Phase 2 Patient-Level Entity Clustering  
**Date**: September 2026  
**Status**: Authoritative Patient Grouping Audit  

---

## 1. Patient Grouping Hierarchy & Invariants

To prevent artificial dataset inflation:
```
[ PATIENT ENTITY ] (e.g. PMC13552074-PAT01)
       |
       +---> [ STUDY ENCOUNTER ] (e.g. PMC13552074-ST01)
                  |
                  +---> [ SERIES ] (e.g. SER_PREOP_XRAY)
                             |
                             +---> [ IMAGE 1: AP Projection ]
                             +---> [ IMAGE 2: Lateral Projection ]
```

**Core Invariant**:
- Multiple projections (AP, lateral, oblique) from the same patient encounter are linked to **ONE UNIQUE PATIENT**.
- Adding a lateral view to an existing AP view increases the image count by 1, but increases the patient count by **0**.

---

## 2. Updated Patient Cohort Inventory

### Ewing's Sarcoma
- **Legacy Baseline Cohort**:
  - 26 images (23 Train + 3 Val).
  - 16 verified unique patient encounters (7 multi-projection study clusters + 9 singletons).
- **Phase 2 Admitted Ingestion**:
  - `PMC13552074-PAT01`: 1 new verified patient (Pre-operative AP radiograph of proximal humerus Ewing sarcoma, biopsy confirmed).
- **Total Verified Ewing Patients**: **17 unique patients** (27 radiographs).

### Chondrosarcoma
- **Legacy Baseline Cohort**:
  - 16 images (14 Train + 2 Val).
  - 14 verified unique patient encounters (2 paired study clusters + 12 singletons).
- **Phase 2 Admitted Ingestion**:
  - `PMC13552049-PAT01`: 1 new verified patient (Pre-operative AP radiograph of proximal femur Chondrosarcoma with pathological fracture, biopsy confirmed).
- **Total Verified Chondrosarcoma Patients**: **15 unique patients** (17 radiographs).

---

## 3. Cross-Source Deduplication & Leakage Forensics

The cross-source deduplication engine evaluated pairwise perceptual Hamming distances across all cohorts:

| Candidate Asset | Class | Closest Legacy Development Image | Minimum dHash Distance | Collision Detected? | Ingestion Action |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `PMC13552074_303FF1.webp` | Ewing's Sarcoma | `IMG000031.png` (Val) | 21 bits | **NO (Independent Patient)** | Admitted to Verified Cohort |
| `PMC13552049_315FF1.webp` | Chondrosarcoma | `IMG000001.png` (Train) | 14 bits | **NO (Independent Patient)** | Admitted to Verified Cohort |
| `PMC13381017_fsurg-13-1864578-g001.jpg` | Ewing's Sarcoma | `IMG001838.png` (Train) | 19 bits | **NO (Independent Patient)** | Quarantined (Multi-Panel) |
| `PMC13526366_rjag751f3.webp` | Ewing's Sarcoma | `IMG000022.png` (Train) | 26 bits | **NO (Independent Patient)** | Quarantined (Panoramic) |
| `PMC13552156_58FF6.webp` | Ewing's Sarcoma | `CASE-EW-02.png` (Train) | 10 bits | **NO (Independent Patient)** | Rejected (Hardware) |

**Conclusion**: Minimum perceptual distance to any legacy training image is $\\ge 14$ bits for all admitted cases. Zero duplicate collisions or latent data leakage detected.
