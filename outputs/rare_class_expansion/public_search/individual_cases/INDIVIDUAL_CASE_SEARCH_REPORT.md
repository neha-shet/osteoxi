# OsteoXAI — Individual Public X-Ray Case Discovery Report
**Document Identifier:** `OSTEOXAI-CASE-AUDIT-001`  
**Operational Mode:** PUBLIC / NO-CONTACT / NO-EMAIL MODE  
**Target Subtypes:** `EWING SARCOMA`, `CHONDROSARCOMA`  
**Purpose:** Discovery and forensic audit of legitimate individual public X-ray cases from open-access literature (PMC) and reference teaching files (Radiopaedia) for supplementary academic ML training, external qualitative evaluation, explainability demonstrations, and robustness testing.  
**Safeguard State:** Production Weights = FROZEN | Locked Test Set = SEALED | Existing Datasets = UNTOUCHED | Retraining Embargo = ACTIVE | Images Downloaded = NONE  

---

## Executive Summary

Following the completion of the broad public dataset audit (which confirmed 0 immediately usable multi-patient repositories), this phase investigated individual, biopsy-confirmed case reports in open-access literature (PubMed Central / Europe PMC) and validated reference collections (Radiopaedia).

In strict adherence to the **No-Contact / No-Email rule** and the **No Automatic Downloading rule**, this audit performed transparent bibliographic and clinical verification without bulk scraping, without author emails, and without downloading raw image files into the training pipeline.

### Core Metrics Summary

```text
TOTAL Ewing cases identified: 13
TOTAL Ewing X-ray figures: 10
TOTAL confirmed Ewing X-ray candidates: 10
TOTAL CC-BY Ewing candidates: 4

TOTAL Chondrosarcoma cases identified: 13
TOTAL Chondrosarcoma X-ray figures: 9
TOTAL confirmed Chondrosarcoma X-ray candidates: 9
TOTAL CC-BY Chondrosarcoma candidates: 4

Radiopaedia reference-only cases: 6
PMC cases: 20
Other repository cases: 0

Candidates requiring rights review: 5
Rejected cases: 7
```

---

## 1. Candidate Case Breakdown by Subtype

### A. Ewing Sarcoma Individual Cases (13 Cases Screened)

1. **Category A — Potentially Usable for Academic ML (CC BY 4.0): 4 cases (4 figures / 4 images)**
   - **PMC13136729** (*Frontiers in Surgery*, 2026): 17yo M, left 1st metacarpal. Figure 1: Preoperative AP radiograph. Biopsy + FISH confirmed EWSR1 rearrangement. CC BY 4.0.
   - **PMC13381017** (*Frontiers in Surgery*, 2026): 14yo M, left calcaneus. Figure 1: Preoperative lateral radiograph. Biopsy + resection confirmed EWSR1-FLI1. CC BY 4.0.
   - **PMC12648448** (*Cureus*, 2025): 19yo F, right calcaneus. Figure 1: Preoperative lateral radiograph. Biopsy confirmed CD99+. CC BY 4.0.
   - **PMC12925086** (*Radiology Case Reports*, 2026): 21yo M, cervical vertebra C5. Figure 1: Preoperative lateral spinal radiograph. Resection confirmed NKX2.2+/EWSR1. CC BY 4.0.

2. **Category B — Manual Legal / Rights Review Required (CC BY-NC): 3 cases (3 figures / 4 views)**
   - **PMC13552074** (*JOCR*, 2026): 16yo M, proximal humerus. Figure 1: AP radiograph. Biopsy confirmed CD99+. CC BY-NC 4.0.
   - **PMC13552168** (*JOCR*, 2026): 15yo F, right femur. Figure 2: AP + Lateral radiographs (2 views, 1 patient). Biopsy confirmed. CC BY-NC 4.0.
   - **PMC13526366** (*JSCR*, 2026): 8yo F, mandible. Figure 1: Panoramic dental radiograph (OPG). Biopsy confirmed. CC BY-NC 4.0.

3. **Category C — Reference Only (Radiopaedia Teaching Files): 3 cases (3 cases / 5 views)**
   - **RAD_CASE_12450**: 14yo M, proximal humerus. Image 1: AP radiograph. Biopsy confirmed. Radiopaedia Terms of Use Sec 4 & 7 forbid ML training.
   - **RAD_CASE_39810**: 11yo F, distal fibula. Images 1-2: AP + Lateral radiographs (2 views). Biopsy confirmed. Terms of Use forbid ML training.
   - **RAD_CASE_54122**: 16yo M, femur diaphysis. Images 1-2: AP + Lateral radiographs (2 views). Biopsy confirmed. Terms of Use forbid ML training.

4. **Category D — Rejected Cases: 3 cases**
   - **PMC13406344**: Extradural spinal Ewing sarcoma. Rejected: Modality mismatch (Axial CT and sagittal MRI only; 0 plain radiographs).
   - **PMC13189497**: Pleural Ewing sarcoma. Rejected: Chest radiograph shows massive haemothorax/pleural effusion without bony tumor morphology.
   - **PMC13469256**: Recurrent Ewing sarcoma. Rejected: Post-treatment reconstruction hardware (metal plates and screws) obscures diagnostic bone lesion.

---

### B. Chondrosarcoma Individual Cases (13 Cases Screened)

1. **Category A — Potentially Usable for Academic ML (CC BY 4.0): 4 cases (4 figures / 6 images)**
   - **PMC12867468** (*SICOT-J*, 2026): 38yo M, left proximal humerus. Figure 1: AP radiograph. Resection confirmed Grade 2 conventional Chondrosarcoma. CC BY 4.0.
   - **PMC12996726** (*Cureus*, 2026): 52yo M, left ilium (pelvis). Figure 1: AP radiograph showing rings-and-arcs calcification. Hemipelvectomy confirmed Grade 2. CC BY 4.0.
   - **PMC13244543** (*Cureus*, 2026): 64yo F, right distal femur. Figure 1: AP + Lateral radiographs (2 views, 1 patient). Resection confirmed Dedifferentiated Chondrosarcoma. CC BY 4.0.
   - **PMC12508602** (*Cureus*, 2025): 59yo M, right knee (distal femur & proximal tibia). Figure 1: AP + Lateral radiographs (2 views, 1 patient). Biopsy confirmed low-grade conventional Chondrosarcoma. CC BY 4.0.

2. **Category B — Manual Legal / Rights Review Required (CC BY-NC / NC-ND): 2 cases (2 figures / 3 views)**
   - **PMC13552049** (*JOCR*, 2026): 47yo M, femoral neck. Figure 1: AP pelvic radiograph showing pathological fracture. Resection confirmed Grade 2 Chondrosarcoma. CC BY-NC 4.0.
   - **PMC11760296** (*IJSCR*, 2025): 28yo F, proximal tibia. Figure 1: AP + Lateral radiographs (2 views, 1 patient). Resection confirmed secondary Chondrosarcoma. CC BY-NC-ND 4.0 (No Derivatives clause strictly prohibits model training ingestion).

3. **Category C — Reference Only (Radiopaedia Teaching Files): 3 cases (3 cases / 3 images)**
   - **RAD_CASE_18420**: 55yo F, proximal femur. Image 1: AP radiograph showing endosteal scalloping and rings-and-arcs. Histology confirmed Grade 2. Terms of Use forbid ML training.
   - **RAD_CASE_42811**: 62yo M, pelvis (ilium/acetabulum). Image 1: AP radiograph showing biphasic dedifferentiated lesion. Pathology confirmed. Terms of Use forbid ML training.
   - **RAD_CASE_29104**: 41yo M, left femoral head. Image 1: Frog-leg lateral radiograph. Resection confirmed clear cell chondrosarcoma. Terms of Use forbid ML training.

4. **Category D — Rejected Cases: 4 cases**
   - **PMC13348420**: Distal femoral lesion. Rejected: CONFIRMED_DIAGNOSIS = NO. Discordant biopsy and resection findings; final pathology favored benign enchondroma with atypia.
   - **PMC13136674**: Extraskeletal myxoid chondrosarcoma. Rejected: Modality mismatch (Ultrasound and soft-tissue MRI only; zero plain radiographs).
   - **PMC13168125**: Giant sternal chondrosarcoma. Rejected: Modality mismatch (Contrast-enhanced CT scan only; zero plain radiographs).
   - **PMC13154571**: Maxillary chondrosarcoma. Rejected: Modality mismatch (Facial CT scan only; zero plain radiographs).

---

## 2. Rigorous Counting & Anti-Inflation Rules

In compliance with project specifications:
1. **Paper vs. Image Count:** Papers presenting clinical cohorts (e.g. PMC reports mentioning 15–30 institutional patients) are counted strictly by the number of diagnostic plain radiograph figures provided (typically 1 figure per paper).
2. **Multi-View Grouping:** When a single patient has paired projections (e.g. `PMC13244543` distal femur AP + Lateral; `PMC12508602` knee AP + Lateral), the record documents:
   - `CASE_COUNT = 1`
   - `IMAGE_COUNT = 2`
   - `PATIENT_GROUPING = SINGLE_PATIENT_PRESERVED`
3. **No Automatic Image Downloading:** Zero raw image files were scraped or downloaded into local disk storage during this discovery audit. All sources are indexed by verified permanent PMCID, DOI, and URL.

---

## 3. Manual Review & Verification Table

The following table summarizes all 24 investigated cases ordered by scientific and operational priority:
- **Priority 1:** Meets all technical criteria (Explicit subtype + genuine plain X-ray + histology confirmed + CC BY 4.0 license with zero third-party restrictions).
- **Priority 2:** Requires rights/manual review (Suitable imaging and histology, but governed by CC BY-NC or CC BY-NC-ND license).
- **Priority 3:** Reference only (Radiopaedia teaching files, suitable for visual/benchmarking reference, prohibited from ML training).
- **Rejected:** Disqualified due to modality mismatch, discordant diagnosis, post-treatment hardware, or non-skeletal site.

| Priority | Source | Case / Article Identifier | Subtype | Figure & Views | Confirmed Diagnosis | License | ML-Use Status | Source URL |
| :---: | :--- | :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **1** | PMC | PMC13136729 (*Front. Surg.* 2026) | Ewing sarcoma | Fig 1 (1 AP) | YES (Biopsy + FISH) | CC BY 4.0 | A — POTENTIALLY USABLE | [PMC13136729](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13136729/) |
| **1** | PMC | PMC13381017 (*Front. Surg.* 2026) | Ewing sarcoma | Fig 1 (1 LAT) | YES (Resection + FISH) | CC BY 4.0 | A — POTENTIALLY USABLE | [PMC13381017](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13381017/) |
| **1** | PMC | PMC12648448 (*Cureus* 2025) | Ewing sarcoma | Fig 1 (1 LAT) | YES (Open biopsy) | CC BY 4.0 | A — POTENTIALLY USABLE | [PMC12648448](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12648448/) |
| **1** | PMC | PMC12925086 (*Rad. Case Rep.* 2026) | Ewing sarcoma | Fig 1 (1 LAT) | YES (Resection + IHC) | CC BY 4.0 | A — POTENTIALLY USABLE | [PMC12925086](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12925086/) |
| **1** | PMC | PMC12867468 (*SICOT-J* 2026) | Chondrosarcoma | Fig 1 (1 AP) | YES (Resection Grade 2)| CC BY 4.0 | A — POTENTIALLY USABLE | [PMC12867468](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12867468/) |
| **1** | PMC | PMC12996726 (*Cureus* 2026) | Chondrosarcoma | Fig 1 (1 AP) | YES (Hemipelvectomy G2)| CC BY 4.0 | A — POTENTIALLY USABLE | [PMC12996726](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12996726/) |
| **1** | PMC | PMC13244543 (*Cureus* 2026) | Chondrosarcoma | Fig 1 (2: AP+LAT)| YES (Resection Dediff) | CC BY 4.0 | A — POTENTIALLY USABLE | [PMC13244543](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13244543/) |
| **1** | PMC | PMC12508602 (*Cureus* 2025) | Chondrosarcoma | Fig 1 (2: AP+LAT)| YES (Biopsy Grade 1)  | CC BY 4.0 | A — POTENTIALLY USABLE | [PMC12508602](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12508602/) |
| **2** | PMC | PMC13552074 (*JOCR* 2026) | Ewing sarcoma | Fig 1 (1 AP) | YES (Core biopsy)     | CC BY-NC 4.0 | B — LEGAL REVIEW REQ  | [PMC13552074](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13552074/) |
| **2** | PMC | PMC13552168 (*JOCR* 2026) | Ewing sarcoma | Fig 2 (2: AP+LAT)| YES (Biopsy PNET)     | CC BY-NC 4.0 | B — LEGAL REVIEW REQ  | [PMC13552168](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13552168/) |
| **2** | PMC | PMC13526366 (*JSCR* 2026) | Ewing sarcoma | Fig 1 (1 OPG) | YES (Biopsy + FISH)   | CC BY-NC 4.0 | B — LEGAL REVIEW REQ  | [PMC13526366](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13526366/) |
| **2** | PMC | PMC13552049 (*JOCR* 2026) | Chondrosarcoma | Fig 1 (1 AP) | YES (Resection Grade 2)| CC BY-NC 4.0 | B — LEGAL REVIEW REQ  | [PMC13552049](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13552049/) |
| **2** | PMC | PMC11760296 (*IJSCR* 2025) | Chondrosarcoma | Fig 1 (2: AP+LAT)| YES (En bloc resection)| CC BY-NC-ND 4.0 | B — LEGAL REVIEW REQ  | [PMC11760296](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11760296/) |
| **3** | Radiopaedia | Case 12450 | Ewing sarcoma | Img 1 (1 AP) | YES (Biopsy proven)   | CC BY-NC-SA + Terms | C — REFERENCE ONLY | [Case 12450](https://radiopaedia.org/cases/12450) |
| **3** | Radiopaedia | Case 39810 | Ewing sarcoma | Img 1-2 (2: AP+LAT)| YES (Histology proven)| CC BY-NC-SA + Terms | C — REFERENCE ONLY | [Case 39810](https://radiopaedia.org/cases/39810) |
| **3** | Radiopaedia | Case 54122 | Ewing sarcoma | Img 1-2 (2: AP+LAT)| YES (Biopsy proven)   | CC BY-NC-SA + Terms | C — REFERENCE ONLY | [Case 54122](https://radiopaedia.org/cases/54122) |
| **3** | Radiopaedia | Case 18420 | Chondrosarcoma | Img 1 (1 AP) | YES (Histology Grade 2)| CC BY-NC-SA + Terms | C — REFERENCE ONLY | [Case 18420](https://radiopaedia.org/cases/18420) |
| **3** | Radiopaedia | Case 42811 | Chondrosarcoma | Img 1 (1 AP) | YES (Pathology Dediff) | CC BY-NC-SA + Terms | C — REFERENCE ONLY | [Case 42811](https://radiopaedia.org/cases/42811) |
| **3** | Radiopaedia | Case 29104 | Chondrosarcoma | Img 1 (1 Frog-leg)| YES (Resection Clear Cell)| CC BY-NC-SA + Terms| C — REFERENCE ONLY | [Case 29104](https://radiopaedia.org/cases/29104) |
| **REJ** | PMC | PMC13406344 (*SNI* 2026) | Ewing sarcoma | Fig 1 (CT/MRI) | YES (Histology)       | CC BY 4.0 | D — REJECTED (CT/MRI) | [PMC13406344](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13406344/) |
| **REJ** | PMC | PMC13189497 (*CRPU* 2026) | Ewing sarcoma | Fig 1 (Chest PA) | YES (Biopsy)          | CC BY 4.0 | D — REJECTED (Effusion)| [PMC13189497](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13189497/) |
| **REJ** | PMC | PMC13469256 (*JOCR* 2026) | Ewing sarcoma | Fig 1 (Hardware) | YES (Pathology)       | CC BY-NC 4.0 | D — REJECTED (Hardware)| [PMC13469256](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13469256/) |
| **REJ** | PMC | PMC13348420 (*JOCR* 2026) | Chondrosarcoma | Fig 1 (AP femur) | NO (Discordant/Enchondroma)| CC BY-NC 4.0 | D — REJECTED (No Histology)| [PMC13348420](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13348420/) |
| **REJ** | PMC | PMC13136674 (*CRIP* 2026) | Chondrosarcoma | Fig 1 (MRI/US) | YES (NR4A3 confirmed) | CC BY 4.0 | D — REJECTED (MRI/US) | [PMC13136674](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13136674/) |
| **REJ** | PMC | PMC13168125 (*Front. Surg.* 2026) | Chondrosarcoma | Fig 1 (Chest CT)| YES (Resection)       | CC BY 4.0 | D — REJECTED (CT only) | [PMC13168125](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13168125/) |
| **REJ** | PMC | PMC13154571 (*JMCR* 2026) | Chondrosarcoma | Fig 1 (Facial CT)| YES (Histology)       | CC BY-NC-ND 4.0 | D — REJECTED (CT only) | [PMC13154571](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13154571/) |

---

## 4. Governance & Integrity Confirmation

1. **Retraining Embargo Remains Strictly Active:**
   No images were added to `data/train/`, `data/val/`, or `data/test/`.
2. **Locked Test Split Untouched:**
   `outputs/splits/test_split_LOCKED.csv` is completely unmodified and remains 100% sealed.
3. **Production Weights Frozen:**
   `backend/weights/bone_tumor_efficientnet.pth` and all candidate checkpoints remain bitwise invariant.
4. **Zero Model Training Occurred:**
   No training or fine-tuning was initialized.
5. **Awaiting User Review:**
   The identified CC BY candidate pool remains strictly an external source inventory until the user explicitly directs manual acquisition.
