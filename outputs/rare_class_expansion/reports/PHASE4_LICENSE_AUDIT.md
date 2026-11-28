# Phase 4 License & Redistribution Audit
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Audit Target**: Legal and Licensing Evaluation of Candidate Repositories  
**Date**: September 2026  
**Status**: COMPLETE  

---

## 1. Licensing Classification Framework

All discovered candidates were evaluated across six distinct licensing categories:
1. **Permissive Open Access (CC0, CC BY 4.0)**: Unrestricted research, educational, and academic derivative use with appropriate attribution.
2. **Restricted Open Access (CC BY-NC 4.0)**: Non-commercial academic research permitted; commercial deployment prohibited.
3. **Institutional Access Control (DTA / IRB Required)**: Data housed behind hospital firewalls or research ethics boards requiring formal credentialing.
4. **Subscription / Paywalled (RSNA, Elsevier, Springer)**: Journal articles and supplementary materials restricted to institutional subscribers.
5. **Unlicensed / Ambiguous**: Datasets posted without explicit license agreements or clear provenance.
6. **Disqualified Contaminated**: Datasets derived from BTXRD or containing synthetic generations.

---

## 2. License Audit of Candidate Repositories

| Candidate / Source | Repository | Stated License | License URL / Terms | Permitted for Training? | Audit Decision |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Europe PMC OA Figures (Phase 2 & 3)** | NCBI / Europe PMC | CC BY 4.0 / CC BY-NC 4.0 | Explicitly cited in PMC XML | YES | **ADMITTED** (6 radiographs across Phase 2/3) |
| **BTXRD Parent Archive** | Figshare (DOI 10.6084/m9.figshare.27865398) | CC BY 4.0 | https://creativecommons.org/licenses/by/4.0/ | NO | **REJECTED** (Circular baseline duplicate) |
| **BonetumorNet (von Schacky 2021)** | GitHub / RSNA Radiology | Proprietary Hospital PACS | RSNA Paywall / TUM Ethics Committee | NO | **REJECTED** (Code MIT, data restricted hospital PACS) |
| **DeepTIRP (Xiangya 2024)** | GitHub / Central South Univ | Proprietary Hospital PACS | Hospital Ethics Committee | NO | **REJECTED** (Code MIT, data restricted hospital PACS) |
| **farisd16 / StyleGAN Synthetic** | GitHub | None Stated | BTXRD Derivative | NO | **REJECTED** (Synthetic modality + BTXRD duplicate) |
| **HeeLeeOss / ewing-open-data** | GitHub | CC BY 4.0 (Docs) / MIT (Code) | https://creativecommons.org/licenses/by/4.0/ | NO | **REJECTED** (Genomics/RNA-seq only; zero radiographs) |
| **RamanSTS Sarcoma Spectra** | Harvard Dataverse | CC0 1.0 Universal | https://creativecommons.org/publicdomain/zero/1.0/ | NO | **REJECTED** (Spectroscopy modality mismatch) |
| **CD99/PAX8 Ewing IHC** | Harvard Dataverse | CC0 1.0 Universal | https://creativecommons.org/publicdomain/zero/1.0/ | NO | **REJECTED** (Histopathology microscopy mismatch) |

---

## 3. Compliance Summary
- Zero images with ambiguous or unstated licensing were admitted into OsteoXAI's verified cohort.
- All admitted rare-class radiographs (Phase 2 & Phase 3) carry explicit Creative Commons open-access licenses from peer-reviewed literature.
- No copyrighted, paywalled, or hospital-restricted images were ingested.
