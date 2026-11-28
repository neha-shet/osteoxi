# BTXRD HISTOPATHOLOGY KEY SPECIFICATION
## Data Schema for "other mt" Sub-Classification Mapping

**Target Subset:** 45 Radiographs marked `other mt = 1` in `BTXRD/dataset.xlsx`  
**License:** CC BY 4.0  
**Status:** SPECIFICATION LOCKED  

---

### 1. REQUIRED LOOKUP TABLE FORMAT

| Column Header | Description | Permitted Values |
| :--- | :--- | :--- |
| `image_id` | Original BTXRD file name | e.g., `IMG000001.jpeg` |
| `histopathologic_diagnosis` | Exact gold-standard pathology | `Ewing Sarcoma`, `Chondrosarcoma`, `Osteosarcoma (Atypical)`, `Fibrosarcoma`, `Chordoma`, `UPS`, `Other Malignant` |
| `histologic_subtype` | Specific histological variant | e.g., `Conventional Central Chondrosarcoma`, `Dedifferentiated Chondrosarcoma`, `Classic Ewing`, etc. |
| `patient_group_id` | Anonymized subject link | e.g., `BTXRD_MT_PT_01` (links multi-view projections of same subject) |
| `pathology_confirmed` | Biopsy / surgical histology verification | `YES` / `NO` |
| `pre_treatment` | Imaging performed before surgical excision or chemotherapy | `YES` / `NO` |

---

### 2. OSTEOXAI ADMISSION PROTOCOL UPON RECEIPT
1. **Admitted as Ewing Sarcoma:** ONLY IF `histopathologic_diagnosis` is definitively confirmed as Ewing Sarcoma AND `pathology_confirmed == YES` AND `pre_treatment == YES`.
2. **Admitted as Chondrosarcoma:** ONLY IF `histopathologic_diagnosis` is definitively confirmed as Chondrosarcoma AND `pathology_confirmed == YES` AND `pre_treatment == YES`.
3. **Excluded / Non-Rare Class:** If classified as Osteosarcoma, Fibrosarcoma, Chordoma, or soft-tissue sarcoma, the image will NOT be admitted to the rare-class cohort (may be utilized in general negative/control pools).
4. **Patient-Level Deduplication:** Radiographs sharing a `patient_group_id` will be merged into **one patient entity**.
