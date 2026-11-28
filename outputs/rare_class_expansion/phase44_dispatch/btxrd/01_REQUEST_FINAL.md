# FORMAL AUTHOR CLARIFICATION REQUEST: BTXRD CONSORTIUM
## Histopathological Key for 45 "other mt" Radiographs (*Nature Scientific Data* 2024; 12:88)

**Target Recipient:** Shuo Yao & Haoran Wang (BTXRD Research Group)  
**Governance Framework:** Academic CC BY 4.0 Sub-Classification Clarification  
**Academic Target:** Figshare DOI `10.6084/m9.figshare.27865398` / PMCID: PMC11739492  

---

### MANDATORY GOVERNANCE FLAGS
```
USER_MUST_SEND = TRUE
AUTOMATED_SENDING = FALSE
DO NOT SEND EMAILS AUTOMATICALLY
```

---

### LETTER FOR HUMAN RESEARCHER TRANSMISSION

**Subject:** Academic Clarification Request: Histopathological Sub-Classification Key for 45 "other mt" Radiographs in BTXRD (*Nature Scientific Data* 2024; 12:88)

Dear Dr. Yao, Dr. Wang, and BTXRD Research Colleagues,

We are writing to you on behalf of the **OsteoXAI Research Initiative**, an investigator-initiated academic engineering study focused on developing explainable machine learning architectures for bone-tumor characterization from conventional planar radiographs.

We want to commend you on your publication in *Nature Scientific Data* (2024; 12:88) presenting the **BTXRD** benchmark. Your release of 3,746 well-annotated radiographs under CC BY 4.0 is an invaluable contribution to academic musculoskeletal oncology research.

#### Purpose of Our Inquiry
In OsteoXAI, our research specifically investigates prototypical metric learning and concept bottleneck explainability for rare primary bone malignancies, primarily **Ewing Sarcoma** and **Chondrosarcoma**.

In inspecting the official `BTXRD/dataset.xlsx` table, we identified that while common entities like osteosarcoma (297 images) are individually categorized, other rare primary malignant bone tumors are grouped into a single composite class: **`other mt` (45 images)**.

To rigorously benchmark explainable ML algorithms without introducing diagnostic label ambiguity or multi-view data leakage across splits, we cannot train or test on these 45 images under an unstratified label.

#### Specific Request: Anonymized Sub-Classification Key
We are **not** requesting to download the imaging dataset again. Instead, we respectfully inquire whether your team can provide an anonymized lookup mapping for the **45 `other mt` radiographs** (`IMG000001.jpeg`, `IMG000011.jpeg`, etc.) indicating:
1. **Definitive Histological Diagnosis:** The specific pathological subtype (e.g., Ewing Sarcoma, Chondrosarcoma, Fibrosarcoma, Chordoma, or other tumor).
2. **Patient / Study Grouping:** An anonymized subject identifier linking multiple radiographic projections belonging to the same individual encounter.
3. **Pathology Verification:** Confirmation that diagnoses were established via gold-standard histopathology (biopsy or surgical resection).

#### Academic Collaboration & Data Terms
- **Strictly Academic, Non-Commercial Research:** Data will be used solely for open academic engineering research.
- **Full Attribution & Citation:** Your *Nature Scientific Data* paper and Figshare repository will be prominently cited.
- **Collaborative Co-Authorship:** We would be delighted to welcome your team as co-authors on our resulting rare-sarcoma benchmark publication.
- **No Patient Identifiers:** No identifiable patient information is requested or will be accepted.

We have attached a pre-populated lookup table (`BTXRD_CLASSIFICATION_REGISTER.csv`) listing all 45 image IDs, center codes, ages, and anatomical sites to make this review as effortless as possible.

Thank you very much for your time, consideration, and leadership in open musculoskeletal imaging.

Sincerely,

**OsteoXAI Core Research Consortium**  
*Investigator-Initiated Academic Musculoskeletal AI Research*  
