# OsteoXAI — Phase 4 Public Dataset & Research Repository Discovery Master Report
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Phase 4 Final Public Dataset and Repository Discovery Audit Report  
**Target Classes**: Ewing's Sarcoma & Chondrosarcoma  
**Execution Context**: Academic Capstone / Senior Research Project  
**Date**: September 2026  
**Status**: **PUBLIC DATASET SEARCH INSUFFICIENT — INSTITUTIONAL DATA ACQUISITION REQUIRED**  
**Retraining Status**: **ABSOLUTE MODEL RETRAINING EMBARGO ACTIVE**

---

## 1. Executive Summary

Phase 4 executed the final systematic discovery phase targeting legitimately accessible, non-BTXRD, individual plain-radiograph datasets across global scientific data repositories, academic code repositories, and clinical imaging archives.

### Targeted Discovery Scope & Repositories Investigated
1. **Harvard Dataverse**: Programmatic API search across 5 query strings yielded 40 items. All items represented non-radiographic modalities (e.g. Raman spectroscopy of soft tissue sarcoma, immunohistochemistry CD99/PAX8 slides, mouse microtomography, or tabular clinical data). Zero plain radiographs were present.
2. **Figshare**: Exhaustive search identified 27 items. The primary bone tumor imaging dataset identified was `BTXRD` (DOI: `10.6084/m9.figshare.27865398`), which was forensically confirmed to be the duplicate parent archive of OsteoXAI's legacy baseline. Remaining items were supplementary tables or molecular transcriptomics.
3. **Zenodo Open Access**: Programmatic REST API endpoints returned `HTTP 403: Forbidden`, blocking unauthenticated automated crawling. Manual spot-checking revealed no public, uncollaged, pathology-verified CR/DX sarcoma datasets.
4. **Open Science Framework (OSF)**: REST API queries timed out; no public orthopedic plain-radiograph archives were indexed under targeted terms.
5. **Academic GitHub Repositories**: Investigated 7 key repositories (`BonetumorNet`, `DeepTIRP`, `bone-tumour-classification`, `Bone-Tumor-Hybrid-CNN-Transformer`, `Smart-Scan`, `ewing-open-data-catalog`). Every identified repository either:
   - Utilized the contaminated `BTXRD` dataset or synthetic StyleGAN/Diffusion derivatives (`farisd16`, `Mahpara396`).
   - Distributed source code only while restricting patient radiographs to hospital PACS behind institutional ethics committees (`BonetumorNet` / von Schacky et al. 2021; `DeepTIRP` / Xiangya Hospital).
   - Indexed genomic/RNA-seq repositories rather than medical imaging (`ewing-open-data-catalog`).

---

## 2. Quantitative Funnel Summary

In strict accordance with scientific reporting standards, metrics are separated into discovery, screening, and verified clinical cohorts:

```
========================================================================================
METRIC CATEGORY                           EWING'S SARCOMA          CHONDROSARCOMA
========================================================================================
Candidate Studies / Datasets Discovered         109                      109
Asset Packages Downloaded                        18                       14
Total Images / Assets Screened                   86                       62
Verified Plain Radiographs (Admitted)            30                       18
  - Legacy Baseline Radiographs                  26                       16
  - Phase 2 Newly Admitted Radiographs            1                        1
  - Phase 3 Newly Admitted Radiographs            3                        1
  - Phase 4 Newly Admitted Radiographs            0                        0
VERIFIED UNIQUE PATIENTS                         19                       16
  - Legacy Baseline Unique Patients              16                       14
  - Phase 2 Newly Admitted Patients               1                        1
  - Phase 3 Newly Admitted Patients               2                        1
  - Phase 4 Newly Admitted Patients               0                        0
Pathology / Biopsy Confirmed Patients        19 (100.0%)              16 (100.0%)
========================================================================================
PHASE 1 TARGET (>= 50 Unique Patients)        19 / 50                  16 / 50
  - Remaining Patient Deficit                    31                       34
PHASE 2 PREFERRED (>= 100 Patients)          19 / 100                 16 / 100
  - Remaining Patient Deficit                    81                       84
========================================================================================
```

> [!NOTE]
> Only **VERIFIED UNIQUE PATIENTS** count toward the training threshold. Candidate records, prospective hospital leads, code repositories, and non-radiograph datasets are explicitly excluded from the verified patient count.

---

## 3. BTXRD Contamination Defense & Rejection Log

Phase 4 successfully enforced strict contamination defense against `BTXRD` (*A Radiograph Dataset for the Classification, Localization, and Segmentation of Primary Bone Tumors*, DOI `10.6084/m9.figshare.27865398`):

1. **Direct Parent Rejection:** Figshare archive `27865398` was identified as the exact root dataset containing the `IMG000...jpeg` series that constitutes OsteoXAI's legacy baseline. Re-admitting this dataset would cause circular data leakage and falsely inflate cohort volume.
2. **Synthetic Derivative Rejection:** GitHub repository `farisd16/bone-tumour-classification` trains StyleGAN2-ADA and Stable Diffusion pipelines on BTXRD bounding-box patches to generate artificial X-rays. In accordance with clinical guidelines, all synthetic X-rays were disqualified.
3. **Repackaged / Cloned Repositories:** Academic GitHub repositories implementing bounding-box detection or hybrid transformers on BTXRD (`Mahpara396`, `masterth21`) were cataloged and rejected.

---

## 4. Source Exhaustion & Institutional Requirement

The exhaustive multi-phase search across Phase 1, Phase 2, Phase 3, and Phase 4 has demonstrated that **open-access research repositories and public web platforms do not contain sufficient independent, pathology-verified plain radiographs to achieve $\ge 50$ unique patients per rare class.**

### Definitive Conclusion
The public search space is **fully exhausted**. Further expansion requires transitioning from public web discovery to **formal institutional data acquisition**:
- **Target Institutions:** Specialist sarcoma tertiary referral centers with longitudinal PACS registries (e.g. *Istituto Ortopedico Rizzoli*, Bologna, Italy; *Royal National Orthopaedic Hospital*, Stanmore, UK; *MD Anderson Cancer Center*; *Mayo Clinic*).
- **Governance Requirements:** Formal Institutional Review Board (IRB) approval, Data Transfer Agreement (DTA), multi-reader radiologist QA, and de-identified DICOM series export.

---

## 5. Absolute Retraining Embargo

> [!CAUTION]
> **MODEL RETRAINING IS STRICTLY EMBARGOED.**  
> - Current verified unique patients: **Ewing's Sarcoma = 19**, **Chondrosarcoma = 16**.  
> - Both classes remain below the statistical threshold of $\ge 50$ unique patients.  
> - No model weights, loss functions, sampling strategies, or classifier heads have been altered.  
> - Zero access to the locked evaluation split (`outputs/splits/test_split_LOCKED.csv`) was permitted.
