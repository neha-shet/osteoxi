# OsteoXAI Dataset Retention Decision: `ziya07/bone-cancer-detection-dataset`

**Staging Directory:** `data/external/bone_cancer_detection_dataset/`  
**Evaluation Date:** September 19, 2026  
**Status:** AUDIT COMPLETE — PENDING USER CONFIRMATION  

---

## FORMAL RETENTION DETERMINATION

# `DELETE ENTIRE DATASET`

---

## 1. Executive Justification

Retaining the 8,814 files (~213 MB) in `data/external/bone_cancer_detection_dataset/` presents severe clinical, methodological, and engineering liabilities:

1. **Zero Rare-Class Value:** Exactly **0** verified Ewing Sarcoma and **0** verified Chondrosarcoma cases exist.
2. **Catastrophic Label Contamination:** Cross-referencing against BTXRD ground truth proved that **2,346 benign bone tumors** and **92 malignant sarcomas** are mislabeled as **`normal`** bone.
3. **Severe Aspect-Ratio Distortion:** 100% of images (8,811) were forcibly stretched non-isotropically to $640 	imes 640$, distorting cortical bone geometry.
4. **Massive Duplication & Leakage:** 2,438 images are duplicates of BTXRD, and 1,059 internal duplicate groups leak across train/val/test splits.
5. **Active Pipeline Contamination Hazard:** Staging 8,814 corrupt files inside `data/external/` creates permanent operational risk that an automated glob, preprocessing pipeline, or training routine could accidentally ingest contaminated labels.
6. **Zero Legal Chain-of-Title:** Scraped amalgamation of hospital PACS (BTXRD) and Stanford MURA under contradictory CC0 / CC BY 4.0 re-uploads.

---

## 2. Alternative Options Considered & Rejected

* **`RETAIN ENTIRE DATASET` — REJECTED:** Scientifically indefensible. Ingesting this dataset would immediately ruin model accuracy and safety.
* **`RETAIN SELECTED SUBSET` — REJECTED:** Zero sub-cohorts meet Tier A/B quality or possess verified pathology provenance.
* **`RETAIN FOR RESEARCH/ROBUSTNESS ONLY` — REJECTED:** While technically readable, an isolated 20-image synthetic fixture can fulfill engineering/OOD test needs without keeping 8,814 contaminated files.

---

## 3. Immediate Governance Directive

> [!CAUTION]
> **DO NOT DELETE THE DATASET YET.**
> In strict accordance with user governance instructions, no deletion commands have been executed. The dataset remains staged in `data/external/bone_cancer_detection_dataset/` until the user formally reviews this assessment and authorizes physical deletion.
