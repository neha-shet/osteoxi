# OsteoXAI — Manual Acquisition Checklist for Verified Rare-Class Cases
**Document Identifier:** `OSTEOXAI-MANUAL-ACQ-CHK-001`  
**Protocol:** STRICT MANUAL ACQUISITION ONLY (Zero automated scraping / Zero bulk downloading)  
**Total Target Cases:** 6 unique patients  
**Total Target Radiographs:** 8 distinct images (4 Ewing sarcoma, 4 Chondrosarcoma)  
**Assigned Status:** `STATUS = VERIFIED_EXTERNAL_RARE_CASE`  
**Destination Directories:**
- Ewing: `data/external/verified_rare_cases/ewing/`
- Chondrosarcoma: `data/external/verified_rare_cases/chondrosarcoma/`

---

## Instructions for the Researcher

For each of the 8 approved images below, perform the manual verification and save workflow. Do NOT use automated scrapers or bulk download scripts. Preserve original pixel matrices without resizing, re-compression, or post-processing.

---

## SECTION 1: EWING SARCOMA CANDIDATES (3 Patients / 4 Radiographs)

### Case 1: `PMC13136729-PAT01` — First Metacarpal Ewing Sarcoma (11yo Boy)
* **Article:** *Ewing sarcoma of the first metacarpal: a rare case report with thumb-sparing resection and fibular graft reconstruction* (*Frontiers in Surgery*, 2026; 13:1833919)
* **URL:** https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13136729/
* **Target Image:** **Figure 1** (Preoperative AP radiograph of left first metacarpal)
* **Target Destination:** `data/external/verified_rare_cases/ewing/EW_PMC13136729_Fig1.jpg`

Checklist:
- [ ] Open original article at https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13136729/
- [ ] Locate exact figure: **Figure 1**
- [ ] Confirm X-ray panel (Plain radiograph showing osteolytic lesion in first metacarpal; distinct from Fig 2 MRI)
- [ ] Confirm diagnosis in article text (Percutaneous biopsy: sheets of small round blue cells, CD99+, EWSR1 rearrangement)
- [ ] Confirm CC BY 4.0 license stated at bottom of article
- [ ] Confirm no third-party copyright restriction on Figure 1
- [ ] Manually save image to `data/external/verified_rare_cases/ewing/EW_PMC13136729_Fig1.jpg`
- [ ] Record original source URL in `IMAGE_PROVENANCE.csv`
- [ ] Record article/figure citation in `IMAGE_PROVENANCE.csv`
- [ ] Record patient/case grouping: `PMC13136729-PAT01`
- [ ] Preserve original file without modification

---

### Case 2: `PMC13381017-PAT01` — Calcaneal Ewing Sarcoma (19yo Female, Bi-planar)
* **Article:** *A cost-effective 3D-printed cement spacer reconstruction in a rare case of calcaneal Ewing sarcoma: a case report and surgical technique* (*Frontiers in Surgery*, 2026; 13:1864578)
* **URL:** https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13381017/
* **Patient Group:** `PMC13381017-PAT01` (**Single patient, 2 views**)

#### View 1: Figure 1 Panel A (Lateral Projection)
* **Target Destination:** `data/external/verified_rare_cases/ewing/EW_PMC13381017_Fig1A_Lateral.jpg`
Checklist:
- [ ] Open original article at https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13381017/
- [ ] Locate exact figure: **Figure 1, Panel A**
- [ ] Confirm X-ray panel (Lateral projection of left calcaneus showing radiolucent lesion; distinct from Fig 2 MRI and Fig 5 post-op hardware)
- [ ] Confirm diagnosis in article text (Bone biopsy: malignant round cells, CD99+, EWSR1-FLI1 fusion)
- [ ] Confirm CC BY 4.0 license
- [ ] Confirm no third-party restriction
- [ ] Manually save Panel A to `data/external/verified_rare_cases/ewing/EW_PMC13381017_Fig1A_Lateral.jpg`
- [ ] Record original source URL
- [ ] Record citation
- [ ] Record patient grouping: `PMC13381017-PAT01`
- [ ] Preserve original file without modification

#### View 2: Figure 1 Panel B (Anteroposterior Projection)
* **Target Destination:** `data/external/verified_rare_cases/ewing/EW_PMC13381017_Fig1B_AP.jpg`
Checklist:
- [ ] In same article, locate **Figure 1, Panel B**
- [ ] Confirm X-ray panel (Anteroposterior projection of left calcaneus/hindfoot)
- [ ] Confirm same patient as Panel A (`PMC13381017-PAT01`)
- [ ] Confirm CC BY 4.0 license
- [ ] Confirm no third-party restriction
- [ ] Manually save Panel B to `data/external/verified_rare_cases/ewing/EW_PMC13381017_Fig1B_AP.jpg`
- [ ] Record original source URL
- [ ] Record citation
- [ ] Record patient grouping: `PMC13381017-PAT01` (Paired view)
- [ ] Preserve original file without modification

---

### Case 3: `PMC12648448-PAT01` — Calcaneus Ewing Sarcoma (30yo Female)
* **Article:** *Ewing’s Sarcoma of the Calcaneus* (*Cureus*, 2025; 17:e95412)
* **URL:** https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12648448/
* **Target Image:** **Figure 1** (Lateral radiograph of right heel)
* **Target Destination:** `data/external/verified_rare_cases/ewing/EW_PMC12648448_Fig1.jpg`

Checklist:
- [ ] Open original article at https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12648448/
- [ ] Locate exact figure: **Figure 1**
- [ ] Confirm X-ray panel (Plain radiograph showing expansile lytic lesion in calcaneus; distinct from Fig 2 MRI and Fig 4 CT)
- [ ] Confirm diagnosis in article text (Core biopsy: small round cells, CD99 diffuse membranous positivity)
- [ ] Confirm CC BY 4.0 license
- [ ] Confirm no third-party restriction
- [ ] Manually save image to `data/external/verified_rare_cases/ewing/EW_PMC12648448_Fig1.jpg`
- [ ] Record original source URL
- [ ] Record citation
- [ ] Record patient grouping: `PMC12648448-PAT01`
- [ ] Preserve original file without modification

---

## SECTION 2: CHONDROSARCOMA CANDIDATES (3 Patients / 4 Radiographs)

### Case 4: `PMC12867468-PAT01` — Proximal Humerus Chondrosarcoma (47yo Male)
* **Article:** *Chondrosarcoma arising from long-standing Dysplasia Epiphysealis Hemimelica of the proximal humerus: A case report* (*SICOT-J*, 2026; 12:57)
* **URL:** https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12867468/
* **Target Image:** **Figure 1, Panel B** (Preoperative AP radiograph of malignant transformation at age 47)
* **Target Destination:** `data/external/verified_rare_cases/chondrosarcoma/CS_PMC12867468_Fig1B.jpg`

Checklist:
- [ ] Open original article at https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12867468/
- [ ] Locate exact figure: **Figure 1, Panel B** (Ensure Panel B is selected, which shows the malignant chondrosarcoma presentation at age 47, rather than historical baseline Panel A at age 17)
- [ ] Confirm X-ray panel (AP plain radiograph of left shoulder showing rings-and-arcs chondroid matrix calcifications; distinct from Figs 2-3 CT/MRI and Fig 7 post-op prosthesis)
- [ ] Confirm diagnosis in article text (Surgical resection specimen: Grade 2 conventional Chondrosarcoma with compact bone infiltration and atypia, Fig 6)
- [ ] Confirm CC BY 4.0 license (EDP Sciences)
- [ ] Confirm no third-party restriction
- [ ] Manually save Panel B to `data/external/verified_rare_cases/chondrosarcoma/CS_PMC12867468_Fig1B.jpg`
- [ ] Record original source URL
- [ ] Record citation
- [ ] Record patient grouping: `PMC12867468-PAT01`
- [ ] Preserve original file without modification

---

### Case 5: `PMC12996726-PAT01` — Pelvic Chondrosarcoma (27yo Male)
* **Article:** *Peritoneal Sarcomatosis Secondary to Conventional Chondrosarcoma: A Case Report* (*Cureus*, 2026; 18:e103682)
* **URL:** https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12996726/
* **Target Image:** **Figure 1, Panel a** (Preoperative AP pelvic radiograph)
* **Target Destination:** `data/external/verified_rare_cases/chondrosarcoma/CS_PMC12996726_Fig1a.jpg`

Checklist:
- [ ] Open original article at https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12996726/
- [ ] Locate exact figure: **Figure 1, Panel a** (Panels 1b-1f are CT and histology)
- [ ] Confirm X-ray panel (AP plain radiograph of pelvis showing large popcorn chondroid calcification)
- [ ] Confirm diagnosis in article text (Hemipelvectomy resection specimen: Grade 2 conventional Chondrosarcoma)
- [ ] Confirm CC BY 4.0 license
- [ ] Confirm no third-party restriction
- [ ] Manually save Panel a to `data/external/verified_rare_cases/chondrosarcoma/CS_PMC12996726_Fig1a.jpg`
- [ ] Record original source URL
- [ ] Record citation
- [ ] Record patient grouping: `PMC12996726-PAT01`
- [ ] Preserve original file without modification

---

### Case 6: `PMC12508602-PAT01` — Multicentric Chondrosarcoma (71yo Male, 2 Presentations)
* **Article:** *Monomelic, Multicentric, Metachronous Primary Chondrosarcoma of the Lower Limb: A Case Report* (*Cureus*, 2025; 17:e91869)
* **URL:** https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12508602/
* **Patient Group:** `PMC12508602-PAT01` (**Single patient, 2 pre-treatment presentations**)

#### Presentation 1: Figure 1 Panel A (Proximal Tibia Presentation)
* **Target Destination:** `data/external/verified_rare_cases/chondrosarcoma/CS_PMC12508602_Fig1A_Tibia.jpg`
Checklist:
- [ ] Open original article at https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12508602/
- [ ] Locate exact figure: **Figure 1, Panel A**
- [ ] Confirm X-ray panel (Bilateral knee AP radiograph showing proximal medial tibial condyle lytic lesion with sclerosis; distinct from Figs 1B-1G MRI/PET-CT and Fig 3 post-op prosthesis)
- [ ] Confirm diagnosis in article text (En bloc wide resection of tibia: Grade 2 conventional Chondrosarcoma)
- [ ] Confirm CC BY 4.0 license
- [ ] Confirm no third-party restriction
- [ ] Manually save Panel A to `data/external/verified_rare_cases/chondrosarcoma/CS_PMC12508602_Fig1A_Tibia.jpg`
- [ ] Record original source URL
- [ ] Record citation
- [ ] Record patient grouping: `PMC12508602-PAT01`
- [ ] Preserve original file without modification

#### Presentation 2: Figure 2 Panel A (First Metatarsal Presentation)
* **Target Destination:** `data/external/verified_rare_cases/chondrosarcoma/CS_PMC12508602_Fig2A_Metatarsal.jpg`
Checklist:
- [ ] In same article, locate **Figure 2, Panel A**
- [ ] Confirm X-ray panel (AP plain radiograph of left foot showing expansile lytic lesion in first metatarsal before excision)
- [ ] Confirm same patient as Figure 1 (`PMC12508602-PAT01`)
- [ ] Confirm diagnosis in article text (Wide excision of first metatarsal: Grade 2 Chondrosarcoma)
- [ ] Confirm CC BY 4.0 license
- [ ] Confirm no third-party restriction
- [ ] Manually save Panel A to `data/external/verified_rare_cases/chondrosarcoma/CS_PMC12508602_Fig2A_Metatarsal.jpg`
- [ ] Record original source URL
- [ ] Record citation
- [ ] Record patient grouping: `PMC12508602-PAT01` (Metatarsal presentation)
- [ ] Preserve original file without modification

---

## SECTION 3: POST-ACQUISITION VERIFICATION

After all 8 files have been manually saved:
1. Compute SHA256 checksum for each saved file.
2. Fill `local_filename` and `sha256` columns in `data/external/verified_rare_cases/IMAGE_PROVENANCE.csv`.
3. Verify image resolutions and visual fidelity.
4. Keep images in `data/external/verified_rare_cases/` in isolated staging (`STATUS = VERIFIED_EXTERNAL_RARE_CASE`).
5. Await explicit approval before making any training, validation, or test split assignments.
