# MD ANDERSON CANCER CENTER — DATA USE AGREEMENT APPLICATION
## Department of Orthopaedic Oncology & Sarcoma Center / Office of Technology Transfer

**PROJECT TITLE:** Multimodal Deep Learning for Chondrosarcoma Histological Subtype Recognition on Plain Radiography  
**APPLICATION DATE:** September 2026  
**SUBMISSION TARGET:** Orthopaedic Oncology Research Office / Office of Technology Transfer, UT MD Anderson Cancer Center, 1515 Holcombe Blvd, Houston, TX 77030 (`sarcoma-research@mdanderson.org` / `transferoffice@mdanderson.org`)  
**REGULATORY FRAMEWORK:** HIPAA Safe Harbor De-Identification (45 CFR § 164.514(b)), Institutional Data Use Agreement (DUA), UT System Research Compliance  
**STATUS:** `STATUS: USER_MUST_SEND = TRUE` — *Formal submission through MD Anderson Technology Transfer Office.*

---

### 1. CLINICAL BACKGROUND & OBJECTIVE
Chondrosarcoma of bone displays significant biological heterogeneity ranging from indolent low-grade lesions to highly lethal dedifferentiated and mesenchymal variants. Clinical triage hinges upon subtle plain radiographic features (chondroid matrix "popcorn" calcifications, deep endosteal scalloping >2/3 cortical depth, cortical breakthrough, and soft-tissue extension).

The **OsteoXAI Research Group** is constructing an explainable AI system capable of differentiating chondrosarcomas from osteosarcomas and benign enchondromas on plain radiographs.
* Current verified Chondrosarcoma research cohort: **32 unique patients** (Deficit: **18 patients** to reach the $\ge 50$ research gate).
* Current verified Ewing Sarcoma research cohort: **34 unique patients** (Deficit: **16 patients**).

MD Anderson Cancer Center has the world's largest clinical experience in complex chondrosarcomas. We submit this DUA application to obtain a de-identified retrospective plain radiograph cohort to power our rare-class multi-center validation.

---

### 2. SPECIFICATION OF REQUESTED DATA
1. **Target Diagnosis:**
   - Primary Chondrosarcoma of bone (Grade 1, Grade 2, Grade 3, Dedifferentiated, Mesenchymal, Clear Cell).
   - Ewing Sarcoma of bone (pediatric/adult primary presentations).
2. **Target Sample Size:**
   - **Chondrosarcoma:** 30 to 45 unique patients (~45–70 diagnostic planar radiographs).
   - **Ewing Sarcoma:** 20 to 30 unique patients (~30–45 radiographs).
3. **Modality & Views:**
   - Pre-operative baseline digital plain radiographs (CR/DX) in standard DICOM format.
   - Standard orthogonal views (AP and Lateral projections).
4. **Metadata Elements (De-identified):**
   - Patient Research Pseudonym (e.g. `MDA-CS-001`).
   - Histological diagnosis and tumor grade confirmed by MD Anderson Musculoskeletal Pathology.
   - Patient age at initial presentation (binned if requested), biological sex, primary bone site.

---

### 3. DATA SECURITY & COMPLIANCE
- **HIPAA Safe Harbor Compliance:** All 18 HIPAA identifiers removed prior to data transfer.
- **Institutional DUA:** Executed between UT MD Anderson Cancer Center and Applicant Institution.
- **Prohibitions:** Data will be utilized strictly for non-commercial machine learning research. No secondary sharing, no commercial licensing, and no re-identification attempts.

---
**Investigator Signature:**  
Principal Investigator, OsteoXAI Project  
Status: `STATUS: USER_MUST_SEND = TRUE`
