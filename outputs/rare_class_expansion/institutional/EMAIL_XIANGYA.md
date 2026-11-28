# Institutional Outreach Package: Second Xiangya Hospital of Central South University (CSU, Changsha, China)

**Target Institution:** Second Xiangya Hospital of Central South University (CSU, Changsha, China)  
**Recipient Address:** `musculoskeletal_tumor@csu.edu.cn; orthopaedics@xiangya2.net`  
**Subject Line:** `Research Collaboration Inquiry: Plain Radiograph Diagnostic Generalization in Rare Bone Sarcomas`  
**Status:** `USER_MUST_SEND`  
**Governance:** MUST BE SENT MANUALLY BY HUMAN RESEARCHER. ZERO AUTONOMOUS DISPATCH.  

---

## 1. Executive Research Outreach Letter

Dear Colleagues at the Orthopaedic Oncology and Radiology Research Directorate,

We are writing to you from the **OsteoXAI Academic Research Initiative**. Our work focuses on developing explainable machine learning decision-support algorithms for primary bone tumor evaluation on plain projection radiographs.

We are contacting your esteemed center to respectfully inquire regarding potential pathways for non-commercial academic research collaboration or data-sharing under formal institutional oversight. Given the Department of Musculoskeletal Oncology at Second Xiangya Hospital's extensive clinical volume in primary bone neoplasms, your collaboration would be uniquely transformative in establishing genuine rare-class diagnostic generalization.

### Scientific Motivation & Project Description:
Primary osteosarcoma represents the majority of public bone tumor datasets. Conversely, rare malignant entities—specifically **Ewing's Sarcoma** and **Chondrosarcoma**—suffer from severe sample scarcity across international cohorts. Our computational research demonstrates that models trained on imbalanced datasets fail to generalize on rare classes. We are conducting an institutional cohort expansion seeking to assemble $\ge 50$ unique verified patients per rare class to systematically resolve deep feature representation bottlenecks without compromising sensitivity on common lesions.

---

## 2. Precise Specifications of Requested Data

We respectfully inquire about accessing fully de-identified retrospective plain radiographs meeting the following rigorous inclusion criteria:

1. **Plain Radiograph Modality Requirement:**
   - Pre-treatment, pre-operative plain projection radiographs only (AP, Lateral, Oblique).
   - Standard DICOM or lossless PNG format.
   - Strictly NO cross-sectional CT or MRI slices, fluoroscopy clips, or photographic collages.
   - Pre-operative status is mandatory (free of surgical hardware, internal fixation plates, casts, or post-radiation necrosis).

2. **Pathology Verification Requirement:**
   - Mandatory histopathological or cytogenetic confirmation for every admitted patient:
     - **Ewing's Sarcoma:** Biopsy- or surgical resection-confirmed diagnosis with documented EWSR1 translocation, CD99 immunohistochemical positivity, or formal molecular sarcoma MDT report.
     - **Chondrosarcoma:** Biopsy- or resection-confirmed diagnosis with formal histological grading (Grade I–III, dedifferentiated, clear cell, or mesenchymal).
   - Zero cases with unverified, suspected, or ambiguous diagnostic labels.

3. **Patient-Level Grouping Requirement:**
   - Patient-level anonymized identifiers must be provided so that all radiographs (AP, Lateral, serial views) from the same individual remain bound to a single patient entity.
   - Multiple views from a single patient will strictly NOT be counted as multiple patients.

4. **Duplicate & Overlap Exclusion Requirement:**
   - All candidate images will be screened via SHA-256 and perceptual hash against public biobanks (TCIA, BTXRD) to guarantee mutual exclusivity and eliminate duplicate cases.

5. **De-Identification & Regulatory Compliance:**
   - Complete de-identification compliance with HIPAA Safe Harbor / GDPR Article 9 standards.
   - All burned-in text banners, patient names, medical record numbers, and clinical acquisition dates must be entirely expunged prior to transmission.

6. **Secure Transfer & Data Transfer Agreement (DTA) Requirement:**
   - We are fully prepared to execute a formal bilateral **Data Transfer Agreement (DTA)** under your institution's ethics committee or Institutional Review Board (IRB) governance.
   - Data transfer via secure institutional SFTP, Globus, or encrypted media.
   - Non-redistribution guarantee: Data will be stored on an encrypted, access-controlled institutional server and will NEVER be shared, mirrored, or commercialized.

---

## 3. Human Researcher Action Checklist

- [ ] **Review Recipient:** Verify primary sarcoma research coordinator / department chair email.
- [ ] **Review Request:** Confirm exact requested counts (>= 25 Ewing, >= 25 Chondrosarcoma).
- [ ] **Institutional Clearance:** Obtain user institution's sign-off for DTA execution.
- [ ] **Manual Transmission:** Send email from official institutional account. Status: `USER_MUST_SEND`.
- [ ] **Record Ingress:** Log transmission timestamp and contact in `OUTREACH_STATUS.md`.

---
*OsteoXAI Research Initiative — Department of Biomedical Engineering & Musculoskeletal Oncology*  
*Contact:* [User Institutional Email]  
