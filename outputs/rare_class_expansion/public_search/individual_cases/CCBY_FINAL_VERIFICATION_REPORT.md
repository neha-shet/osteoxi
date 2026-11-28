# OsteoXAI — Final Forensic Verification of 8 CC-BY Rare-Class Candidates
**Document Identifier:** `OSTEOXAI-CCBY-VERIFY-001`  
**Operational Scope:** Meticulous source-level verification of the 8 Priority-1 candidates identified in `CCBY_ML_CANDIDATES.csv`.  
**Safeguard State:** Production Weights = FROZEN | Locked Test Set = SEALED | Datasets = UNTOUCHED | Retraining Embargo = ACTIVE | Images Downloaded = NONE  

---

## Executive Summary & Final Tally

```text
Ewing candidates:
4

Chondrosarcoma candidates:
4

FINAL APPROVED Ewing:
3

FINAL APPROVED Chondrosarcoma:
3

RIGHTS REVIEW:
1

REJECTED:
1

UNIQUE PATIENTS:
6

UNIQUE IMAGES:
8
```

---

## 1. Candidate-by-Candidate Forensic Verification

### A. Ewing Sarcoma Candidates (4 Inspected)

#### 1. CAND_EW_CCBY_001 — PMC13136729: APPROVED FOR MANUAL ACQUISITION
* **Article Title:** *Ewing sarcoma of the first metacarpal: a rare case report with thumb-sparing resection and fibular graft reconstruction*
* **Citation:** *Frontiers in Surgery*, 2026; 13:1833919. DOI: `10.3389/fsurg.2026.1833919`. PMID: `42087914`.
* **Figure & Panel:** **Figure 1** (Single-panel plain radiograph).
* **Figure Caption:** *"Preoperative radiograph showing osteolytic lesion of the first metacarpal."*
* **Patient Demographics:** 11-year-old boy (Right hand dominant).
* **Anatomical Site & Projection:** Left first metacarpal; Anteroposterior (AP) plain radiograph.
* **Histopathology Confirmation:** *"A percutaneous biopsy confirmed the diagnosis of Ewing sarcoma, showing sheets of small round blue cells consistent with this entity, supported by immunohistochemical analysis."* EWSR1 rearrangement confirmed.
* **License & Copyright:** Creative Commons Attribution License (**CC BY 4.0**). Authors retain copyright.
* **Third-Party Restriction:** **NONE.** No external copyright exclusion.
* **Patient Grouping:** `PMC13136729-PAT01` (Single patient, 1 pre-treatment radiograph).
* **Image Quality & Usability:** High diagnostic quality; sharp trabecular margins, clear osteolytic destruction and cortical thinning; no surgical hardware.
* **Verdict:** **A — APPROVED FOR MANUAL ACQUISITION**

#### 2. CAND_EW_CCBY_002 — PMC13381017: APPROVED FOR MANUAL ACQUISITION
* **Article Title:** *A cost-effective 3D-printed cement spacer reconstruction in a rare case of calcaneal Ewing sarcoma: a case report and surgical technique*
* **Citation:** *Frontiers in Surgery*, 2026; 13:1864578. DOI: `10.3389/fsurg.2026.1864578`. PMID: `42473477`.
* **Figure & Panels:** **Figure 1** (Panel A: Lateral radiograph; Panel B: AP radiograph).
* **Figure Caption:** *"Lateral (A) and anteroposterior (AP) (B) radiographs of the left calcaneus demonstrating multiple patchy radiolucent lesions involving the calcaneus."*
* **Patient Demographics:** 19-year-old female.
* **Anatomical Site & Projection:** Left calcaneus; Bi-planar paired projections (**2 images, 1 patient**).
* **Histopathology Confirmation:** *"Upon Histopathological assessment, bone biopsy confirmed ES, revealing malignant round cells and an EWSR1-FLI1 gene fusion. Immunohistochemistry revealed strong positivity for CD99, and focal, weak expression of FLI1..."*
* **License & Copyright:** Creative Commons Attribution License (**CC BY 4.0**). Authors retain copyright.
* **Third-Party Restriction:** **NONE.**
* **Patient Grouping:** `PMC13381017-PAT01` (Single patient, 2 views preserved as 1 case).
* **Image Quality & Usability:** High diagnostic quality; pre-treatment; no metallic hardware in Figure 1.
* **Verdict:** **A — APPROVED FOR MANUAL ACQUISITION** (Yields 2 views: Lateral + AP).

#### 3. CAND_EW_CCBY_003 — PMC12648448: APPROVED FOR MANUAL ACQUISITION
* **Article Title:** *Ewing’s Sarcoma of the Calcaneus*
* **Citation:** *Cureus*, 2025; 17(10):e95412. DOI: `10.7759/cureus.95412`. PMID: `41311764`.
* **Figure & Panel:** **Figure 1** (Single-panel plain radiograph).
* **Figure Caption:** *"Plain radiograph of the right heel showing a well defined, expansile lytic lesion in the calcaneus."*
* **Patient Demographics:** 30-year-old female.
* **Anatomical Site & Projection:** Right calcaneus; Lateral (LAT) plain radiograph.
* **Histopathology Confirmation:** *"An ultrasound-guided biopsy was performed. The lesion's histological examination revealed a malignant tumor made up of uniformly distributed, small, round cells. Significant membranous positivity for CD99 was identified by immunohistochemical analysis (Figure 3)."*
* **License & Copyright:** Creative Commons Attribution License (**CC BY 4.0**). Authors retain copyright.
* **Third-Party Restriction:** **NONE.**
* **Patient Grouping:** `PMC12648448-PAT01` (Single patient, 1 pre-treatment view).
* **Image Quality & Usability:** High-contrast lateral radiograph of the hindfoot; excellent bone lesion visibility; zero hardware.
* **Verdict:** **A — APPROVED FOR MANUAL ACQUISITION**

#### 4. CAND_EW_CCBY_004 — PMC12925086: RIGHTS / SCIENTIFIC REVIEW REQUIRED
* **Article Title:** *Cervical vertebra plana secondary to Ewing sarcoma: A case report*
* **Citation:** *Radiology Case Reports*, 2026; 21(4):1012. DOI: `10.1016/j.radcr.2026.01.012`. PMID: `41812903`.
* **Figure & Panel:** **Fig. 1** (Single-panel plain radiograph).
* **Figure Caption:** *"Lateral cervical radiograph showing vertebra plana of the C5 vertebral body."*
* **Patient Demographics:** 5-year-old female.
* **Anatomical Site & Projection:** Cervical spine (C5 vertebral body); Lateral (LAT).
* **Histopathology Confirmation:** CT-guided needle biopsy confirmed CD99+ and NKX2.2+ small round cells; FISH demonstrated EWSR1 gene breakaway rearrangement and RNA-based EWSR1:FLI1 fusion.
* **License Audit (CRITICAL FINDING):** The publisher statement in the article XML specifies: `https://creativecommons.org/licenses/by-nc-nd/4.0/This is an open access article under the CC BY-NC-ND license`.
* **Third-Party / Derivative Restriction:** **YES.** The **No-Derivatives (ND)** clause prohibits cropping, resizing, normalization, and derivative feature ingestion for training machine learning models.
* **Verdict:** **B — RIGHTS/SCIENTIFIC REVIEW REQUIRED** (Disqualified from automated ML training pool per Section 6 rules; retained strictly for external clinical reference).

---

### B. Chondrosarcoma Candidates (4 Inspected)

#### 5. CAND_CS_CCBY_001 — PMC12867468: APPROVED FOR MANUAL ACQUISITION
* **Article Title:** *Chondrosarcoma arising from long-standing Dysplasia Epiphysealis Hemimelica of the proximal humerus: A case report*
* **Citation:** *SICOT-J*, 2026; 12:57. DOI: `10.1051/sicotj/2025057`. PMID: `41632888`.
* **Figure & Panel:** **Figure 1 (Panel B)**. (Panel 1A is the baseline benign Trevor's disease at age 17; Panel 1B is the diagnostic malignant transformation at age 47).
* **Figure Caption:** *"(B) Anteroposterior plain radiograph of the left shoulder revealing the bulky, bilobed, incongruent osteocartilagenous overgrowth of the proximal humeral epiphysis... Rings and arcs, calcifications, and osteolytic foci were evident in the proximal metaphysis."*
* **Patient Demographics:** 47-year-old male.
* **Anatomical Site & Projection:** Left proximal humerus; Anteroposterior (AP) plain radiograph.
* **Histopathology Confirmation:** Surgical resection specimen histopathology (Figure 6) confirmed compact bone infiltration by a chondroid neoplasm, hyaline cartilage lobules, and Grade 2 Chondrosarcoma with cellular atypia and binucleated neoplastic cells.
* **License & Copyright:** Creative Commons Attribution License (**CC BY 4.0**). Published by EDP Sciences.
* **Third-Party Restriction:** **NONE.**
* **Patient Grouping:** `PMC12867468-PAT01` (Single patient; Panel 1B is the confirmed Chondrosarcoma image).
* **Image Quality & Usability:** High quality; classic pathognomonic rings-and-arcs chondroid matrix calcifications; pre-treatment.
* **Verdict:** **A — APPROVED FOR MANUAL ACQUISITION** (Panel 1B).

#### 6. CAND_CS_CCBY_002 — PMC12996726: APPROVED FOR MANUAL ACQUISITION
* **Article Title:** *Peritoneal Sarcomatosis Secondary to Conventional Chondrosarcoma: A Case Report*
* **Citation:** *Cureus*, 2026; 18(2):e103682. DOI: `10.7759/cureus.103682`. PMID: `41859598`.
* **Figure & Panel:** **Figure 1 (Panel a)** (Panels 1b-1f are CT and histology).
* **Figure Caption:** *"(a) Anteroposterior plain radiograph of the pelvis showing a large centrally located pelvic mass with multiple punctate and amorphous intralesional calcifications, consistent with a chondroid matrix (arrow)..."*
* **Patient Demographics:** 27-year-old male.
* **Anatomical Site & Projection:** Pelvis (Left ilium/pelvic cavity); Anteroposterior (AP) plain radiograph.
* **Histopathology Confirmation:** Biopsy demonstrated S-100+ chondroid neoplasm; internal hemipelvectomy resection specimen confirmed Grade 2 conventional Chondrosarcoma (Figures 1d-1f).
* **License & Copyright:** Creative Commons Attribution License (**CC BY 4.0**). Authors retain copyright.
* **Third-Party Restriction:** **NONE.**
* **Patient Grouping:** `PMC12996726-PAT01` (Single patient, Panel 1a).
* **Image Quality & Usability:** Clear pelvic radiograph demonstrating characteristic 'popcorn' chondroid stippling; pre-treatment.
* **Verdict:** **A — APPROVED FOR MANUAL ACQUISITION** (Panel 1a).

#### 7. CAND_CS_CCBY_003 — PMC13244543: REJECTED
* **Article Title:** *Dedifferentiation of Metastatic Recurrent Chondrosarcoma of the Right Distal Femur Into High-Grade Sarcoma Favouring Leiomyosarcoma: A Report of a Rare Case With Review of Literature*
* **Citation:** *Cureus*, 2026; 18(3):e108543. DOI: `10.7759/cureus.108543`. PMID: `42266314`.
* **Figure Audited:** **Figure 2**. (Figure 1 is PET-CT).
* **Figure Caption:** *"Anteroposterior plain radiograph of the right lower limb (March 2025) showing the post-operative reconstruction following limb-salvage surgery performed in 2023. A modular distal femoral endoprosthetic replacement is in situ, comprising an intramedullary stem extending into the femoral diaphysis and a hinged total knee replacement component articulating with the proximal tibia. Tumour recurrence involved the entire right femur... A pathological comminuted fracture of the proximal femoral shaft with posterosuperior displacement of the distal fragment and anterior angulation of the proximal prosthesis tip is evident."*
* **Rejection Reason (CRITICAL HARDWARE ARTIFACT):**
  1. The figure is a **post-operative radiograph dominated by a massive modular titanium distal femoral endoprosthesis and hinged knee replacement**.
  2. The authors explicitly state that the original preoperative MRI and radiographs from 2023 were lost and could not be retrieved from institutional archives.
  3. Ingesting this image into a deep learning classifier would induce severe shortcut learning (associating metallic hinges/rods with Chondrosarcoma).
* **Verdict:** **C — REJECTED**

#### 8. CAND_CS_CCBY_004 — PMC12508602: APPROVED FOR MANUAL ACQUISITION
* **Article Title:** *Monomelic, Multicentric, Metachronous Primary Chondrosarcoma of the Lower Limb: A Case Report*
* **Citation:** *Cureus*, 2025; 17(9):e91869. DOI: `10.7759/cureus.91869`. PMID: `41080313`.
* **Figure & Panels:** **Figure 1 (Panel A)** and **Figure 2 (Panel A)**.
* **Figure Caption:** *"Figure 1: Anteroposterior radiograph of bilateral knees (A) shows a lytic lesion with irregular margins and sclerosis in the medial condyle of the tibia (red arrow)... Figure 2: Previous radiographs from 2018 show (A) an AP view and (B) an oblique view of the foot, revealing a well-defined, lytic, expansile lesion in the first metatarsal..."*
* **Patient Demographics:** 71-year-old male.
* **Anatomical Site & Projection:** Left proximal tibia (Fig 1A: AP view) and Left first metatarsal (Fig 2A: AP view).
* **Histopathology Confirmation:** En bloc wide resection of proximal tibia confirmed Grade 2 conventional Chondrosarcoma with atypical chondrocytes and myxoid matrix (Figure 4); index metatarsal lesion confirmed Grade 2.
* **License & Copyright:** Creative Commons Attribution License (**CC BY 4.0**). Authors retain copyright.
* **Third-Party Restriction:** **NONE.**
* **Patient Grouping:** `PMC12508602-PAT01` (Single patient; provides 2 distinct anatomical tumor presentations: proximal tibia AP and metatarsal AP).
* **Image Quality & Usability:** Clean diagnostic pre-treatment radiographs; no metallic implants in Figs 1A & 2A.
* **Verdict:** **A — APPROVED FOR MANUAL ACQUISITION** (Figure 1A & Figure 2A).

---

## 2. Final Verification Summary Table

| Candidate ID | Subtype | Source (PMCID) | Figure | Histology Evidence | License | Pre-Treatment | Hardware | Category | Unique Patients | Unique Images |
| :--- | :--- | :--- | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `CAND_EW_CCBY_001` | Ewing | PMC13136729 | Fig 1 | Biopsy + CD99+ + EWSR1 | CC BY 4.0 | YES | NONE | **A — APPROVED** | 1 | 1 |
| `CAND_EW_CCBY_002` | Ewing | PMC13381017 | Fig 1 (A+B)| Biopsy + CD99+ + EWSR1-FLI1| CC BY 4.0 | YES | NONE | **A — APPROVED** | 1 | 2 |
| `CAND_EW_CCBY_003` | Ewing | PMC12648448 | Fig 1 | Biopsy + CD99+ | CC BY 4.0 | YES | NONE | **A — APPROVED** | 1 | 1 |
| `CAND_EW_CCBY_004` | Ewing | PMC12925086 | Fig 1 | Biopsy + NKX2.2+ + EWSR1 | **CC BY-NC-ND**| YES | NONE | **B — REVIEW REQ** | 0 | 0 |
| `CAND_CS_CCBY_001` | Chondro | PMC12867468 | Fig 1B | Resection Grade 2 | CC BY 4.0 | YES | NONE | **A — APPROVED** | 1 | 1 |
| `CAND_CS_CCBY_002` | Chondro | PMC12996726 | Fig 1a | Hemipelvectomy Grade 2 | CC BY 4.0 | YES | NONE | **A — APPROVED** | 1 | 1 |
| `CAND_CS_CCBY_003` | Chondro | PMC13244543 | Fig 2 | Resection Dedifferentiated | CC BY 4.0 | NO | **ENDOPROSTHESIS**| **C — REJECTED** | 0 | 0 |
| `CAND_CS_CCBY_004` | Chondro | PMC12508602 | Fig 1A, 2A| Resection Grade 2 | CC BY 4.0 | YES | NONE | **A — APPROVED** | 1 | 2 |
| **TOTALS** | — | — | — | — | — | — | — | **6 APPROVED / 1 REVIEW / 1 REJ** | **6 PATIENTS** | **8 IMAGES** |

---

## 3. Strict Project Safeguard Confirmation

1. **NO DOWNLOADS PERFORMED:**
   No images were downloaded or stored locally. All candidates remain documented strictly by external bibliographic pointers.
2. **NO DATA MERGED:**
   `data/train/`, `data/val/`, and `data/test/` remain 100% untouched.
3. **NO SPLITS MODIFIED:**
   `outputs/splits/test_split_LOCKED.csv` is bitwise invariant and sealed.
4. **NO RETRAINING / TUNING:**
   Production weights (`backend/weights/bone_tumor_efficientnet.pth`) and model architectures remain frozen.
5. **AWAITING USER APPROVAL:**
   The 6 Approved Candidates (6 unique patients, 8 unique images) are staged in this source register only, awaiting explicit user instruction before manual acquisition.
