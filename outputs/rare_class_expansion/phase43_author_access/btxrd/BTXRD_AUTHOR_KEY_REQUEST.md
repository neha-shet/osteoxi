# FORMAL AUTHOR CLARIFICATION REQUEST
## BTXRD Dataset: Histopathological Sub-Classification Key for "other mt"

**Date of Drafting:** September 18, 2026  
**Investigator Initiative:** OsteoXAI Academic Research Initiative  
**Target Publication:** *Nature Scientific Data* (2024; 12:88; PMCID: PMC11739492)  
**Target Repository:** Figshare DOI `10.6084/m9.figshare.27865398` (CC BY 4.0)  
**Lead Authors:**  
Shuo Yao, MD / PhD Candidate  
Haoran Wang, PhD  
Co-authors & Corresponding Authors, BTXRD Consortium  
Department of Radiology / Orthopedic Surgery Research  

---

### MANDATORY GOVERNANCE FLAGS
```
USER_MUST_SEND = TRUE
EMAIL_SENT = FALSE
KEY_RECEIVED = FALSE
CURRENT_ADMITTED_FROM_BTXRD = 0
AUTOMATED_TRANSMISSION_PROHIBITED = TRUE
```

---

### LETTER OF INQUIRY

**Subject:** Academic Inquiry & Collaboration Request: Histopathological Sub-Classification Key for 45 "other mt" Radiographs in BTXRD (*Nature Scientific Data* 2024; 12:88)

Dear Dr. Yao, Dr. Wang, and BTXRD Research Team,

We are writing on behalf of the **OsteoXAI Research Initiative**, an academic research project dedicated to building transparent, clinically validated explainable AI (XAI) models for primary bone tumor identification on conventional radiographs.

We want to congratulate you and your colleagues on your publication in *Nature Scientific Data* (2024; 12:88) presenting the **BTXRD (Bone Tumor X-ray Dataset)**. Your release of 3,746 well-curated radiographs under CC BY 4.0 is an outstanding contribution to the musculoskeletal imaging community.

#### Context & Research Purpose
Our project is specifically focused on clinical validation and prototypical few-shot learning for rare primary bone malignancies—specifically **Ewing Sarcoma** and **Chondrosarcoma**. 

In inspecting `BTXRD/dataset.xlsx`, we noted that while Osteosarcoma is distinguished as its own category (297 images), other rare malignant primary bone tumors are aggregated into a single composite label: **`other mt` (45 images)**.

Because clinical AI governance requires strict histopathologic verification and patient-level deduplication to prevent multi-view train/test leakage, we cannot train or evaluate models on these 45 images under an ambiguous composite label without knowing the definitive histological diagnosis of each case.

#### Specific Request: Anonymized Sub-Classification Key
We respectfully inquire whether your research team could kindly provide an anonymized lookup table or classification key mapping the **45 `other mt` image files** (`IMG000001.jpeg`, `IMG000011.jpeg`, etc.) to:

1. **Definitive Histological Diagnosis:** (e.g., Ewing Sarcoma, Chondrosarcoma, Fibrosarcoma, Chordoma, Undifferentiated Pleomorphic Sarcoma, etc.).
2. **Patient / Study Grouping:** An anonymized subject identifier or indicator linking multiple projections (e.g., AP and lateral views) that belong to the same patient encounter.
3. **Pathology Verification Standard:** Confirmation that the diagnosis was established by histological examination (biopsy or surgical resection).

#### Academic Use & Attribution
- **Public Domain / CC BY 4.0:** We recognize that BTXRD is published under CC BY 4.0, and any guidance provided will be fully cited and credited to your paper and Figshare repository.
- **Academic Collaboration:** If your team is interested in collaborative co-authorship on our forthcoming rare-sarcoma explainability benchmark, we would be delighted to welcome you as co-authors.
- **Strict Data Governance:** The data will be used strictly for non-commercial academic research.

We attach our pre-populated table listing the 45 image identifiers, centers, ages, and anatomical sites to make mapping as convenient as possible for your team.

Thank you very much for your time, assistance, and dedication to open science in orthopedic radiology.

Warm regards,

**The OsteoXAI Core Research Team**  
*Investigator-Initiated Academic Musculoskeletal AI Research*  
*Document Ref: OSTEOXAI-PHASE43-BTXRD-KEY-01*  
