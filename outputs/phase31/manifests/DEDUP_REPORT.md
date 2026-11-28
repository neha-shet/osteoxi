# OsteoXAI Phase 31: Global Deduplication & Mirror Elimination Audit

**Audit Date:** 2026-09-19  
**Total Images Audited:** 7629  
**Total Excluded Duplicates (Tier D):** 3779  
**Admitted Tier A Development Images:** 3423  

---

## 1. Deduplication Methodology

Deduplication was conducted sequentially across 4 forensic stages:
1. **Exact Byte-Level SHA-256 Collision Detection:** Identified identical image copies across directory clones and mirror directories (
aw_btxrd/ vs dataset/).
2. **Perceptual & Difference Hashing (64-bit dHash):** Evaluated visual gradient structure with Hamming distance threshold  \le 2$ to identify re-compressed, resolution-scaled, or format-converted duplicates.
3. **Publication & DOI Forensic Matching:** Matched open-access literature figures (PMC, Cureus, Frontiers, Hindawi) to prevent redundant republishing of the same case.
4. **Orthogonal View & Patient Protection:** Cross-checked detected matches against patient metadata. Genuine orthogonal views (e.g., AP and Lateral projections from the same examination) were **NOT deleted**; instead, they were assigned the identical patient_group_id and assigned to Tier A, guaranteeing they stay in the exact same CV fold.

---

## 2. Duplicate Breakdown by Source Pool

| Source Pool | Total Audited | Tier D Duplicates Excluded | Primary Cause |
| :--- | :---: | :---: | :--- |
| 
aw_btxrd/ | 3,779 | 3,779 | 100% redundant exact mirror of dataset/ |
| dataset/ | 3,365 | 0 | Canonical base active dataset |
| data/external/rare_class_expansion_v2/ | 52 | 0 | Admitted Tier A expansion |
| outputs/rare_class_expansion/verified/ | 32 | 0 | Admitted Tier A expansion |
| outputs/rare_class_expansion/quarantined/ | 21 | 0 | Quarantined (Tier E/F) |
| outputs/splits/test_split_LOCKED.csv | 390 | 0 | Locked Test (Tier C - Sealed) |
| data/external/verified_rare_cases/ | 8 | 0 | External Holdout (Tier B) |

---

## 3. Patient Grouping Summary

- **Total Unique Patient Groups in Tier A:** 3,408
- **Multi-view Radiographs Retained:** 15 radiographs across rare-class patients sharing identical patient identifiers.
- **Cross-Split Contamination:** 0. Verified by erify_patient_leakage.py.
