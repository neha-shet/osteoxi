# Phase 4 BTXRD Contamination Defense & Duplication Audit
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Audit Target**: Forensic Detection of BTXRD Contamination and Derivative Repositories  
**Date**: September 2026  
**Status**: 100% CONTAMINATION-FREE VERIFIED  

---

## 1. Context & Threat Definition

The primary bone tumor dataset known as **BTXRD** (*A Radiograph Dataset for the Classification, Localization, and Segmentation of Primary Bone Tumors*, Figshare DOI `10.6084/m9.figshare.27865398`) is the exact parent repository from which OsteoXAI's legacy baseline training cohort was originally derived.

Any candidate dataset that incorporates, renames, crops, augments, or derives synthetic samples from BTXRD represents an existential threat to experimental validity:
1. **Circular Training Contamination**: Retraining on repackaged BTXRD creates an illusion of dataset expansion while actually duplicating existing training samples.
2. **Evaluation Leakage**: If any BTXRD images overlap with the locked test split (`outputs/splits/test_split_LOCKED.csv`), accuracy metrics would become severely compromised.

---

## 2. Forensic Indicators of BTXRD Contamination

Phase 4 audited all candidates against the following forensic markers:
- **Filename Patterns**: Sequential zero-padded naming `IMG000000.jpeg` through `IMG001500.jpeg`.
- **JSON Annotation Schema**: Coordinate fields formatted as `{"name": "...", "points": [[x1, y1], [x2, y2], ...]}`.
- **Image Resolution Signatures**: Standardized scans padded to square dimensions with characteristic black margins.
- **SHA-256 Hashes**: Bit-for-bit identity against the 2,980 baseline training images.
- **Perceptual dHash Distance**: Hamming distance $\le 5$ bits against baseline images.

---

## 3. Screened Repositories & Audit Findings

| Candidate Repository / Asset | Observed Provenance | BTXRD Relationship | Audit Verdict |
| :--- | :--- | :--- | :--- |
| **Figshare DOI 10.6084/m9.figshare.27865398** | Direct Figshare upload of BTXRD archive | **Root Parent Dataset** | **REJECTED (Baseline Parent)** |
| **farisd16/bone-tumour-classification** | TUM ADLM course project using BTXRD bounding boxes + StyleGAN2 + Stable Diffusion | **Direct BTXRD Derivative + Synthetic Samples** | **REJECTED (Contaminated)** |
| **Mahpara396/Bone-Tumor-Radiograph-Attention** | ResNet50-Transformer classifier using BTXRD | **Direct BTXRD Derivative** | **REJECTED (Contaminated)** |
| **masterth21/DualDecoder-BoneTumor-Seg** | Dual-Decoder segmentation using BTXRD | **Direct BTXRD Derivative** | **REJECTED (Contaminated)** |
| **NikonPic/BonetumorNet** | von Schacky et al., Radiology 2021 (TUM hospital PACS) | Independent clinical cohort (No BTXRD overlap) | **REJECTED (Code only; data restricted)** |
| **CSUXY-2YY/DeepTIRP** | Central South University multi-center cohort (Xiangya PACS) | Independent clinical cohort (No BTXRD overlap) | **REJECTED (Code only; data restricted)** |
| **Europe PMC Admitted Radiographs (N=6)** | Peer-reviewed open-access single-panel cases (2024-2026) | Independent clinical case reports (Min dHash dist $\ge 18$) | **CLEARED & ADMITTED** |

---

## 4. Deduplication Collision Audit

In [`outputs/rare_class_expansion/dedup/cross_source_duplicates.csv`](file:///c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/outputs/rare_class_expansion/dedup/cross_source_duplicates.csv), all 32 cross-source audit records confirm:
- **0 duplicate collisions** between newly admitted PMC assets and the legacy baseline.
- **100% detection and rejection** of Figshare BTXRD, StyleGAN synthetic derivatives, and repackaged GitHub repositories.
- Zero contamination enters OsteoXAI's rare-class expansion cohort.
