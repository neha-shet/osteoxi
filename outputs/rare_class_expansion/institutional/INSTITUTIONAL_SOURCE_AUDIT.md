# Institutional Source Audit & Feasibility Assessment
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Technical Audit of Prospective Sarcoma Centers and Data Governance Requirements  
**Date**: September 2026  
**Status**: APPROVED SOURCE AUDIT  

---

## 1. Investigation of Primary Institutional Leads

### Lead 1: Klinikum rechts der Isar, Technical University of Munich (TUM)
- **Clinical Environment:** Dedicated musculoskeletal radiology service at Klinikum rechts der Isar (Munich, Germany).
- **Investigated Corpus:** von Schacky et al., *Radiology* 2021 (DOI: `10.1148/radiol.2021204531`).
- **Investigated GitHub Repository:** `NikonPic/BonetumorNet`.
- **Dataset Composition:** 1,156 pre-operative radiographs from 1,027 patients diagnosed between 2000 and 2018 across 14 primary bone tumor subtypes.
- **Diagnostic Verification:** All cases had histological verification via biopsy or surgical resection at TUM Institute of Pathology.
- **Image Characteristics:** High-resolution digital radiographs, manual pixel-level segmentation masks (`.nrrd`), and multiclass clinical labels.
- **Access Route & Constraints:** The code is open (MIT), but the clinical image archive is strictly held on hospital PACS. Data sharing requires a formal Data Use Agreement (DUA) approved by the Ethics Committee of the School of Medicine of Technical University of Munich (approval ref 555/18 S).
- **Contamination Check:** 0% overlap with `BTXRD`. Independent German hospital patient cohort.

### Lead 2: Second Xiangya Hospital & Central South University Consortium
- **Clinical Environment:** Multi-center consortium including Second Xiangya Hospital, Xiangya Hospital, and Hunan Children's Hospital (Changsha, China).
- **Investigated Corpus:** DeepTIRP Multicenter Study 2024 (`CSUXY-2YY/DeepTIRP`).
- **Dataset Composition:** 1,992 consecutive patients (2013-2022) with pre-operative radiographs of primary bone tumors and bone infections.
- **Diagnostic Verification:** All lesions were histologically diagnosed following biopsy or surgery according to the 2020 WHO classification of bone tumors.
- **Image Characteristics:** High-resolution pre-operative plain radiographs exported as DICOM directly from PACS with manually delineated bounding-box ROIs by senior radiologists.
- **Access Route & Constraints:** Code and architecture are public, while image data is proprietary hospital PACS data desensitized under HIPAA/GDPR principles. Access requires an institutional bilateral research agreement approved by the institutional ethics board.
- **Contamination Check:** 0% overlap with `BTXRD`. Independent multi-center Chinese clinical cohort.

### Lead 3: Istituto Ortopedico Rizzoli (IRCCS), Bologna, Italy
- **Clinical Environment:** Dedicated orthopedic research hospital founded in 1896; WHO Collaborating Centre for Bone Tumors.
- **Investigated Corpus:** Campanacci Sarcoma Archive and Registry (>40,000 cases).
- **Dataset Composition:** Unrivaled longitudinal collection of primary bone sarcomas. Estimated active digital collection contains >500 Ewing's Sarcoma and >500 Chondrosarcoma plain radiograph examinations.
- **Diagnostic Verification:** Centralized reference bone tumor pathology with synoptic reporting and molecular/cytogenetic EWSR1 diagnostics.
- **Anatomical Diversity:** Full skeletal representation, including challenging axial (sacrum, spine), pelvic (acetabulum, ilium), thoracic (rib cage), and appendicular presentations.
- **Access Route & Constraints:** Formal research protocol submitted to Direzione Scientifica IRCCS and approved by CE-AVEC (Comitato Etico di Area Vasta Emilia Centro). Requires formal international Data Transfer Agreement.
- **Contamination Check:** 0% overlap with `BTXRD`. Independent historical reference registry.

---

## 2. Ethical and Regulatory Compliance Summary
1. **Zero Scraping:** No hospital firewall, portal, or private repository was bypassed or scraped.
2. **Non-Clinical Research Status:** All leads were evaluated under the strict understanding that OsteoXAI is an academic decision-support project, not an autonomous clinical diagnostic tool.
3. **Institutional Approvals:** Formal execution of DTAs/IRB approvals is legally and ethically required prior to any binary data ingestion.
