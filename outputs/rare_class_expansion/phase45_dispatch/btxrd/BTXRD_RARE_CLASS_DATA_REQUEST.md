# Formal Academic Data Clarification Request: BTXRD Rare-Class Unpooling
**Target Consortium:** BTXRD Research Consortium  
**Corresponding Authors:** Dr. Shuo Yao & Dr. Haoran Wang  
**Institutions:** Department of Orthopedics / Radiology, The First Affiliated Hospital of Guangxi Medical University, Baise People's Hospital, Affiliated Hospital of Youjiang Medical College for Nationalities  
**Target Publication:** *Scientific Data* (2024) 12:88; PMCID: PMC11739492  
**Dataset Repository:** Figshare DOI `10.6084/m9.figshare.27865398` (CC BY 4.0)  

---

## 1. Context & Research Background
The **OsteoXAI Research Initiative** is an investigator-initiated academic study investigating transparent, explainable machine-learning (XAI) models for primary bone tumor identification and localization from planar digital radiographs.

Deep learning systems in musculoskeletal oncology encounter severe generalizability bottlenecks when classifying rare malignant bone tumors, specifically **Ewing Sarcoma** and **Chondrosarcoma**. In OsteoXAI, we are developing concept bottleneck models, prototypical metric spaces, and radiomics cross-attention architectures to address these rare entities. To establish publication-grade clinical validation, our protocol requires reaching a threshold of **≥50 histopathologically verified, unique patients per subtype**.

We commend the BTXRD authors for releasing 3,746 well-annotated radiographs under CC BY 4.0. In inspecting `BTXRD/dataset.xlsx`, we identified that while Osteosarcoma (297 images) is individually identified, other rare primary malignant bone tumors are pooled into a single composite class: **`other mt` (45 images)**. Additionally, benign entities are grouped under `other bt`.

---

## 2. Current Pooled Labels in BTXRD

| Current BTXRD Label | Image Count | Image IDs | Potential Rare Subtype | Information Needed from Author |
| :--- | :---: | :--- | :--- | :--- |
| **`other mt`** (Other Malignant Tumors) | **45** | `IMG000001`, `IMG000011`, `IMG000012`, `IMG000019`–`IMG000023`, `IMG000026`, `IMG000030`, `IMG000031`, `IMG000032`, `IMG000210`, `IMG000211`, `IMG000220`, `IMG000221`, `IMG000223`, `IMG000607`, `IMG000608`, `IMG000880`, `IMG001379`, `IMG001390`, `IMG001406`, `IMG001413`, `IMG001438`–`IMG001441`, `IMG001445`, `IMG001460`, `IMG001461`, `IMG001481`, `IMG001482`, `IMG001484`, `IMG001485`, `IMG001490`, `IMG001509`, `IMG001511`, `IMG001512`, `IMG001514`, `IMG001515`, `IMG001524`, `IMG001525`, `IMG001527` | Ewing Sarcoma, Chondrosarcoma, Fibrosarcoma, Chordoma, Undifferentiated Pleomorphic Sarcoma (UPS), or other | 1. Specific histopathologic diagnosis<br>2. Diagnostic confirmation tier<br>3. Patient-level grouping identifier hash |
| **`other bt`** (Other Benign Tumors) | Pooled | Multiple BTXRD IDs | Enchondroma, Chondroblastoma, Osteoid Osteoma, ABC, UBC, Fibrous Dysplasia | Clarification of category diagnostic definition and whether rare cartilage lesions are present |

---

## 3. Specific Requested Fields
We do not request to re-download image files (which we already possess under CC BY 4.0). We respectfully request an anonymized tabular key providing:

1. **`image_id`**: Original BTXRD radiograph filename (e.g. `IMG000001.jpeg`).
2. **`original_diagnosis`**: Diagnostic terminology recorded in institutional pathology records.
3. **`histopathological_subtype`**: Specific histological entity (e.g. `Conventional Chondrosarcoma`, `Ewing Sarcoma`, `Periosteal Chondrosarcoma`, `Dedifferentiated Chondrosarcoma`, `Fibrosarcoma`, etc.).
4. **`tumor_category`**: Broad classification category (`Malignant`, `Benign`, `Intermediate`).
5. **`anatomical_site`**: Specific anatomical bone and location.
6. **`patient_or_case_identifier_hash`**: Non-identifying unique subject hash (e.g. `PT_HASH_01`) linking AP, lateral, or multi-view projections belonging to the same individual.
7. **`diagnostic_confirmation`**: Confirmation tier:
   - `histopathologically confirmed` (biopsy or surgical specimen)
   - `radiologically diagnosed`
   - `clinically diagnosed`
   - `unknown`

---

## 4. Privacy, Academic Ethics & Governance
- **No Direct Identifiers:** No names, national IDs, medical record numbers, phone numbers, or addresses are requested or permitted.
- **Academic Research Only:** Data will be used exclusively for open non-commercial academic machine learning and explainability research.
- **Citation & Co-Authorship:** Full attribution and citation will be provided to the *Scientific Data* publication. In addition, formal co-authorship on resulting rare-sarcoma explainability publications will be extended to participating BTXRD investigators.
