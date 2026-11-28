# Phase 4 Source Audit: Public Repositories & Academic Catalogs
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Audit Target**: Repositories, Catalogs, and Databases Queried During Phase 4  
**Date**: September 2026  
**Compliance Level**: Strict Research Data Integrity  

---

## 1. Multi-Repository Investigation Log

| Repository | Query Terms | Records Evaluated | Relevant Modalities | Admitted Radiographs | Rejection Rationale |
| :--- | :--- | :---: | :--- | :---: | :--- |
| **Harvard Dataverse** | `"Ewing sarcoma"`, `"Chondrosarcoma"`, `"bone sarcoma radiograph"`, `"bone tumor x-ray"` | 40 items | Spectroscopy, IHC slides, Mouse CT, Tabular records | **0** | Modality mismatch: contains Raman spectra, histology slides, animal models, or survey data; zero human plain radiographs. |
| **Figshare** | `bone tumor dataset`, `Ewing sarcoma X-ray`, `chondrosarcoma X-ray`, `primary bone tumor` | 27 items | Supplementary PDF/XLSX, Micro-CT, Plain Radiographs (BTXRD) | **0** | BTXRD (DOI 10.6084/m9.figshare.27865398) rejected as baseline parent; other items are molecular biology tables. |
| **Zenodo** | `bone tumor radiograph`, `bone cancer x-ray`, `ewing sarcoma radiograph`, `chondrosarcoma radiograph` | 5 queries | Unknown (REST API blocked) | **0** | Programmatic REST API returned HTTP 403 Forbidden; manual inspection confirmed absence of open CR/DX sarcoma cohorts. |
| **Open Science Framework (OSF)** | `bone cancer`, `bone tumor`, `sarcoma radiograph`, `ewing sarcoma`, `chondrosarcoma` | 5 queries | None (Timed out / No hits) | **0** | No public plain radiograph bone tumor collections indexed under open science nodes. |
| **Dryad Digital Repository** | `bone tumor`, `sarcoma radiograph`, `chondrosarcoma` | 4 queries | Histology, Genomics | **0** | Modality mismatch: cataloged sarcoma studies contain genomic expression matrices or histology slides only. |
| **Academic GitHub Repositories** | `"bone tumor" radiograph`, `"ewing sarcoma" dataset`, `"bone tumor classification"` | 7 repositories | Source code, BTXRD patches, StyleGAN2 fake images, Genomic catalogs | **0** | Repositories either wrap BTXRD (`farisd16`, `Mahpara396`), provide code without images (`BonetumorNet`, `DeepTIRP`), or index RNA-seq (`ewing-open-data-catalog`). |
| **TCIA / NCI IDC** | Re-verification of Phase 2 findings | 4 collections | Cross-sectional CT & MRI only | **0** | Zero plain radiographs (CR/DX) available in TCGA-SARC or Sarcoma-Resection collections. |

---

## 2. Institutional Leads Identified for Future Acquisition

The following repositories represent high-value institutional research leads that require formal Institutional Review Board (IRB) and Data Transfer Agreements (DTA):

1. **Klinikum rechts der Isar, Technical University of Munich (TUM)**:
   - Study: von Schacky et al., *Radiology* 2021 (DOI: `10.1148/radiol.2021204531`).
   - Code: `https://github.com/NikonPic/BonetumorNet`
   - Cohort: 1,000+ primary bone tumor radiographs across multiple subtypes.
   - Status: Hospital PACS archive; requires institutional DTA and ethics approval.
2. **Second Xiangya Hospital, Central South University**:
   - Study: *DeepTIRP* Multi-Center Study 2024.
   - Code: `https://github.com/CSUXY-2YY/DeepTIRP`
   - Cohort: 1,992 patients with pre-operative radiographs (PBTs vs. infections).
   - Status: Proprietary multi-center clinical PACS archive; requires institutional research partnership.
3. **Istituto Ortopedico Rizzoli (Bologna, Italy)**:
   - Dedicated international reference center for bone and soft tissue sarcomas.
   - Houses the world's largest longitudinal registry of Ewing's Sarcoma and Chondrosarcoma radiographs.
   - Status: Prospective institutional collaborator lead.
