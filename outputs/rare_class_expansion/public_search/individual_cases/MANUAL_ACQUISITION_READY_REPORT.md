# OsteoXAI — Manual Acquisition Readiness Report (Verified Rare Cases)
**Document Identifier:** `OSTEOXAI-MANUAL-ACQ-001`  
**Execution Date:** September 18, 2026  
**Operational Status:** READY FOR MANUAL HUMAN ACQUISITION  
**Safeguard State:** Production Weights = FROZEN | Locked Test Set = SEALED | Existing Datasets = UNTOUCHED | Retraining Embargo = ACTIVE  

---

## Executive Summary

The source-level forensic verification of the candidate pool is complete. All 6 approved patient cases (representing 8 distinct, verified diagnostic plain radiographs) have been cataloged with full bibliographic provenance, exact figure citations, biopsy confirmations, and verified CC BY 4.0 open-access permissions.

Isolated destination staging folders and a pre-populated `IMAGE_PROVENANCE.csv` template have been initialized under `data/external/verified_rare_cases/`.

In strict accordance with project safety constraints:
- **Zero images were downloaded automatically.**
- **Zero images were merged into production datasets.**
- **Zero model training or fine-tuning occurred.**
- **Zero email or external author inquiries were dispatched.**

---

## 1. Verified Approved Candidate Inventory (6 Patients / 8 Images)

| Candidate ID | Subtype | Article Title | PMCID | DOI | Figure & Panel | Patient Demographics | Anatomical Site | Projection | Source URL | License & Rights | Patient Group |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :--- | :---: | :--- | :--- | :--- |
| `CAND_EW_CCBY_001` | Ewing sarcoma | Ewing sarcoma of the first metacarpal... | PMC13136729 | 10.3389/fsurg.2026.1833919 | Fig 1 | 11yo M | Left 1st metacarpal | AP | [PMC13136729](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13136729/) | CC BY 4.0 (Compatible) | `PMC13136729-PAT01` |
| `CAND_EW_CCBY_002` | Ewing sarcoma | A cost-effective 3D-printed cement spacer... | PMC13381017 | 10.3389/fsurg.2026.1864578 | Fig 1A | 19yo F | Left calcaneus | Lateral | [PMC13381017](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13381017/) | CC BY 4.0 (Compatible) | `PMC13381017-PAT01` |
| `CAND_EW_CCBY_002` | Ewing sarcoma | A cost-effective 3D-printed cement spacer... | PMC13381017 | 10.3389/fsurg.2026.1864578 | Fig 1B | 19yo F | Left calcaneus | AP | [PMC13381017](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13381017/) | CC BY 4.0 (Compatible) | `PMC13381017-PAT01` |
| `CAND_EW_CCBY_003` | Ewing sarcoma | Ewing’s Sarcoma of the Calcaneus | PMC12648448 | 10.7759/cureus.95412 | Fig 1 | 30yo F | Right calcaneus | Lateral | [PMC12648448](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12648448/) | CC BY 4.0 (Compatible) | `PMC12648448-PAT01` |
| `CAND_CS_CCBY_001` | Chondrosarcoma | Chondrosarcoma arising from long-standing DEH... | PMC12867468 | 10.1051/sicotj/2025057 | Fig 1B | 47yo M | Left proximal humerus | AP | [PMC12867468](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12867468/) | CC BY 4.0 (Compatible) | `PMC12867468-PAT01` |
| `CAND_CS_CCBY_002` | Chondrosarcoma | Peritoneal Sarcomatosis Secondary to Conventional... | PMC12996726 | 10.7759/cureus.103682 | Fig 1a | 27yo M | Pelvis (Left ilium) | AP | [PMC12996726](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12996726/) | CC BY 4.0 (Compatible) | `PMC12996726-PAT01` |
| `CAND_CS_CCBY_004` | Chondrosarcoma | Monomelic, Multicentric, Metachronous Primary... | PMC12508602 | 10.7759/cureus.91869 | Fig 1A | 71yo M | Left proximal tibia | AP | [PMC12508602](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12508602/) | CC BY 4.0 (Compatible) | `PMC12508602-PAT01` |
| `CAND_CS_CCBY_004` | Chondrosarcoma | Monomelic, Multicentric, Metachronous Primary... | PMC12508602 | 10.7759/cureus.91869 | Fig 2A | 71yo M | Left 1st metatarsal | AP | [PMC12508602](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12508602/) | CC BY 4.0 (Compatible) | `PMC12508602-PAT01` |

---

## 2. Infrastructure Prepared for Manual Intake

1. **Isolated Destination Folders Initialized:**
   - `data/external/verified_rare_cases/ewing/`
   - `data/external/verified_rare_cases/chondrosarcoma/`
2. **Provenance Metadata Tracking File:**
   - `data/external/verified_rare_cases/IMAGE_PROVENANCE.csv` (22 columns, pre-populated with case demographics, biopsy evidence, PMCID, and CC BY license; `local_filename` and `sha256` left blank for post-acquisition hash verification).
3. **Operational Step-by-Step Checklist:**
   - `outputs/rare_class_expansion/public_search/individual_cases/MANUAL_ACQUISITION_CHECKLIST.md`

---

## 3. Data Governance & Assigned Status

* **Assigned Status:** `STATUS = VERIFIED_EXTERNAL_RARE_CASE`
* **Split Assignment:** **UNASSIGNED / EMBARGOED.** No images are admitted to `train/`, `val/`, or `test/`. Split decisions will be made only after manual acquisition, hash verification, and explicit user authorization.
* **Locked Test Integrity:** `outputs/splits/test_split_LOCKED.csv` remains bitwise invariant and sealed.
* **Model Checkpoints:** EfficientNet-B0 and all production weights remain frozen.

---

## 4. Final Tally Metrics

```text
Ewing:
3 patients / 4 images

Chondrosarcoma:
3 patients / 4 images

Total:
6 patients / 8 images

Images downloaded automatically:
0

Images merged:
0

Training:
0

Email/contact:
0
```
