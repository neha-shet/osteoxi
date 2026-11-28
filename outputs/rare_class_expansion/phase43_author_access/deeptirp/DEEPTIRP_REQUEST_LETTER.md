# FORMAL DATA ACCESS & RESEARCH COLLABORATION REQUEST
## DeepTIRP Multicenter Primary Bone Tumor Radiograph Cohort

**Date of Drafting:** September 18, 2026  
**Investigator Initiative:** OsteoXAI Academic Research Initiative  
**Target Repository:** Zenodo Record `10.5281/zenodo.13858807` / *npj Precision Oncology* (2025; 9:72)  
**Lead Corresponding Author:**  
Prof. Chao Tu, MD, PhD (`tuchao@csu.edu.cn`)  
Dr. Haodong Xu, MD (`xuhaodong@csu.edu.cn`)  
Department of Orthopaedics / Musculoskeletal Tumor Center  
The Second Xiangya Hospital of Central South University  
Changsha, Hunan 410011, China  

---

### MANDATORY GOVERNANCE FLAGS
```
USER_MUST_SEND = TRUE
EMAIL_SENT = FALSE
DATA_RECEIVED = FALSE
MTA_STATUS = PENDING_DISPATCH
AUTOMATED_TRANSMISSION_PROHIBITED = TRUE
```

---

### LETTER OF INQUIRY

**Subject:** Academic Data Request & Collaboration Inquiry: Preoperative Radiographs of Rare Bone Sarcomas (Ewing Sarcoma & Chondrosarcoma) from DeepTIRP

Dear Professor Tu, Dr. Xu, and DeepTIRP Research Consortium Members,

We are writing to you on behalf of the **OsteoXAI Research Consortium**, an academic initiative investigating explainable, trustworthy artificial intelligence systems for musculoskeletal oncology. We have studied with immense admiration your landmark publication in *npj Precision Oncology* (2025; 9:72), titled *"Deep learning-based system for diagnosis of primary bone tumors and tumor-like lesions on plain radiographs,"* along with the accompanying Zenodo data record (`10.5281/zenodo.13858807`).

Your multicenter collection of 1,992 primary bone lesions represents one of the most meticulously curated and histopathologically validated radiographic repositories in international orthopedic literature.

#### Background & Scientific Justification
While deep learning models achieve excellent diagnostic discrimination on common lesions (e.g., osteosarcoma, osteochondroma), clinical deployment in sarcoma referral centers is severely challenged by ultra-rare malignant entities—most notably **Ewing Sarcoma** and **Chondrosarcoma**. In OsteoXAI, we are evaluating prototypical metric learning, radiomics cross-attention, and concept bottleneck explanations specifically designed to maintain high sensitivity without sacrificing specificity on these rare histology subtypes.

To benchmark and validate these explainability architectures against true patient-level variance without overfitting, our research framework mandates reaching an evidentiary threshold of **≥50 histologically confirmed, unique human patient cases** per rare class.

#### Specific Data Request
In accordance with your journal Data Availability statement (*"All requests for academic use will be evaluated concerning institutional policies, and data can only be shared for non-commercial academic usage with a formal material transfer agreement"*), we respectfully request access to a de-identified research subset:

1. **Ewing Sarcoma:**
   - **Target Cohort Size:** Preoperative plain radiographs from **minimum 16 unique patients** (or the complete eligible Ewing sarcoma cohort within DeepTIRP).
   - **Confirmation:** Histopathologically/biopsy confirmed Ewing sarcoma (WHO 2020 classification).
   - **Imaging Modality:** Pre-treatment planar radiographs (AP, lateral, and/or oblique views).
2. **Chondrosarcoma:**
   - **Target Cohort Size:** Preoperative plain radiographs from **minimum 18 unique patients** (or the complete eligible chondrosarcoma cohort within DeepTIRP).
   - **Confirmation:** Histopathologically confirmed conventional, dedifferentiated, clear cell, or mesenchymal chondrosarcoma.
   - **Imaging Modality:** Pre-treatment planar radiographs.
3. **If Cohort Deficits Differ:** If either subgroup contains fewer cases than requested above, we respectfully request the **maximum available eligible cohort** meeting the pre-treatment plain radiograph criteria.

#### Required Accompanying Metadata Linkage
To ensure clinical integrity and prevent multi-view train/test data leakage:
- **Anonymized Patient/Study Linkage:** A consistent synthetic subject ID linking multiple radiographic views belonging to the same patient.
- **Histological Ground Truth:** Specific diagnosis and subtype per WHO 2020.
- **Pre-Treatment Verification:** Explicit confirmation that radiographs reflect baseline diagnostic presentation prior to definitive resection, radiation, or reconstructive hardware placement.
- **Anatomical Site & Projection:** Skeletal location (e.g., proximal femur, ilium, distal femur) and projection (AP, Lateral).

#### Data Governance, Compliance & Academic Ethics
- **Strict Non-Commercial Academic Use:** The data will be utilized exclusively for academic non-commercial research in AI explainability.
- **Zero Protected Health Information (PHI):** All images and metadata must be fully de-identified in strict compliance with Chinese Personal Information Protection Law (PIPL) and international HIPAA/GDPR de-identification standards.
- **Material Transfer Agreement (MTA):** Our sponsoring university/institution is prepared to execute your standard Institutional Material Transfer Agreement (MTA) or Data Use Agreement (DUA).
- **Academic Attribution & Authorship:** Full academic citation of your *npj Precision Oncology* paper and Zenodo repository will be provided, and collaborative co-authorship will be formally extended to your research team in all resulting peer-reviewed publications.

We thank you for your time, consideration, and leadership in musculoskeletal oncology AI. We look forward to your guidance regarding the formal MTA execution process.

Respectfully submitted,

**The OsteoXAI Core Research Consortium**  
*Investigator-Initiated Academic Musculoskeletal AI Research*  
*Document Ref: OSTEOXAI-PHASE43-DEEPTIRP-REQ-01*  
