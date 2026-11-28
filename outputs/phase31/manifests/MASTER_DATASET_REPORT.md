# OsteoXAI Phase 31: Master Dataset Inventory & Consolidation Report
**Date**: September 19, 2026  
**Scope**: Complete Project-Wide Image Discovery & 9-Tier Classification  

---

## 1. Global Inventory & Tier Distribution

Total discovered files across all project locations: **7629**

| Tier | Tier Name | Image Count | Description |
| :---: | :--- | :---: | :--- |
| **A** | Active Development Eligible | **3423** | Verified plain radiographs admitted into 5-class training/CV pool |
| **B** | External Holdout | **8** | Pre-designated external validation set (`data/external/verified_rare_cases/`) |
| **C** | Locked Test | **390** | Permanently sealed test partition (`test_split_LOCKED.csv`) |
| **D** | Duplicate | **3779** | Bitwise or near-identical duplicate across sources or mirrors |
| **E** | Uncertain Provenance | **21** | Lacks complete peer-reviewed diagnostic chain of custody |
| **F** | Wrong Modality / Non-Diagnostic | **7** | CT, MRI, in vitro, histology, or non-plain film |
| **G** | Invalid / Corrupted | **0** | Unreadable by PIL or sub-diagnostic spatial dimensions |
| **H** | Postoperative / Hardware | **1** | Images dominated by prostheses, plates, or cement spacers |
| **I** | Benign Mimic / Wrong Label | **0** | Benign lesions mislabeled as malignant, neuroblastoma, or veterinary |
| **TOTAL** | **All Discovered Records** | **7629** | Complete global audit |

---

## 2. Admitted Development Pool (Tier A) Breakdown

Only **Tier A** radiographs enter the 5-class development and training pipeline:

| Class Index | Class Name | Malignant Subtype | Radiographs | Unique Patient Groups |
| :---: | :--- | :--- | :---: | :---: |
| **0** | **NORMAL** | Normal | **1684** | **1684** |
| **1** | **BENIGN** | Benign Bone Lesion | **1361** | **1361** |
| **2** | **OSTEOSARCOMA** | Osteosarcoma | **267** | **267** |
| **3** | **EWING** | Ewing Sarcoma | **54** | **47** |
| **4** | **CHONDROSARCOMA** | Chondrosarcoma | **57** | **49** |
| **TOTAL** | **DEVELOPMENT POOL** | — | **3423** | **3408** |

---

## 3. Governance & Anti-Contamination Verification
- **Locked Test (Tier C, N=390)**: 100% isolated. Zero overlap with Tier A development pool.
- **External Holdout (Tier B, N=8)**: Preserved as unadulterated external validation holdout.
- **Bitwise Deduplication**: Exact SHA-256 and pHash/dHash checks eliminated mirror files and reprint duplicates.
- **Patient Grouping**: All multi-view radiographs (AP/Lateral) assigned to identical patient groups.
