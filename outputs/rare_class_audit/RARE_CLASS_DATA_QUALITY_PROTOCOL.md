# RARE-CLASS DATA QUALITY & CURATION PROTOCOL
## 14-Point Pre-Ingestion Verification Framework
**Project:** OsteoXAI Diagnostic Decision-Support System  
**Academic Context:** College Capstone / Academic Research Project  
**Status:** Frozen Production System — Pre-Ingestion Quality Specification for Future Cohorts

---

## 1. Quality Protocol Overview

The presence of multi-panel figures (`EXT_CS_02`), cropped lesion patches without bone context (`EXT_EW_02`), and patient-level clustering in the BTXRD repository demonstrated that rigorous curation is essential. 

Any prospective bone tumor image must pass the following **14-point validation gate** before being eligible for inclusion in any future dataset split.

```
PRE-INGESTION QUALITY PIPELINE:
[Candidate Image]
       │
       ▼
 [1-4. Duplicate & Sequential Checks] ───► Duplicates Excluded
       │
       ▼
 [5. Patient Separation] ───────────────► Multiple views bound to SAME split
       │
       ▼
 [6-10. Modality & Visual Purity] ──────► Collages / Annotations Rejected
       │
       ▼
 [11-14. Resolution & Pathology] ───────► Low-res / Unverified Rejected
       │
       ▼
 [Validated Ingestion Candidate]
```

---

## 2. The 14-Point Quality Gate

### 1. Patient-Level Deduplication
- **Mandate:** Every individual subject must possess a unique, immutable master patient ID. Multiple radiographs belonging to the same patient (longitudinal follow-ups, orthogonal projections, or pre-/post-operative images) must be identified and linked.

### 2. Cryptographic Duplicate Detection
- **Mandate:** Compute SHA-256 and MD5 hashes across the raw pixel byte stream of every candidate image. Any exact bitwise match against existing training, validation, or test sets results in **immediate rejection**.

### 3. Perceptual Duplicate Detection
- **Mandate:** Compute perceptual hashes (Difference Hash - dHash and Perceptual Hash - pHash, 64-bit) to detect re-compressed, rescaled, contrast-adjusted, or format-shifted duplicates.
- **Threshold:** A normalized Hamming distance $\le 4$ bits triggers mandatory manual inspection; $\le 2$ bits triggers automated duplicate rejection.

### 4. Sequential-View Detection
- **Mandate:** Serial scans acquired during the same examination session (e.g., consecutive frame numbers `IMG000019`–`IMG000023`) must be programmatically flagged as a sequential series from a single encounter.

### 5. Patient-Level Split Separation (Non-Negotiable)
- **Mandate:** **All radiographs of a given patient MUST reside in the same split.** Under no circumstances may an AP projection of Patient X be assigned to Training while the Lateral projection is placed into Validation or Test. Cross-split patient leakage completely invalidates generalization metrics.

### 6. Image Modality Verification
- **Mandate:** Candidate images must represent projection radiography (plain X-rays). Automated cross-entropy modality filters must reject:
  - Computed Tomography (CT) axial/coronal slices.
  - Magnetic Resonance Imaging (MRI) sequences (T1, T2, STIR).
  - Bone scintigraphy / PET scans.
  - Histopathological whole-slide micrographs.
  - Gross surgical specimens or clinical photography.

### 7. Plain X-Ray Quality Verification
- **Mandate:** The radiograph must exhibit physiological radiographic density: clear differentiation between radiopaque cortical bone, trabecular medullary space, and radiolucent surrounding soft-tissue envelope. Inverted or negative radiographs must be normalized prior to feature extraction.

### 8. Hard Removal of CT / X-Ray Collages
- **Mandate:** Figures combining cross-sectional imaging with plain radiographs (e.g., dual-panel journal figures like `EXT_CS_02`) must be **permanently rejected**. They violate convolutional spatial invariance and produce catastrophic CNN misclassifications.

### 9. Removal of Screenshots & Multi-Panel Layouts
- **Mandate:** Exclude figures extracted from PDF publications that contain inset graphs, multiple anatomical regions, or surrounding white borders. Cropping sub-panels is permissible **only** if the resulting crop preserves the complete anatomical compartment (joint-to-joint).

### 10. Removal of Excessive Annotations
- **Mandate:** Radiographs containing heavy burned-in pedagogical annotations (e.g., bold arrows pointing to the Codman triangle, circular measurement calipers over the lesion, or large textual diagnostic labels) must be rejected. The CNN must learn tumor morphology, not radiologist markings. Small peripheral anatomical markers ('R' / 'L') are acceptable if situated $>4\%$ from the lesion border.

### 11. Resolution & Bit-Depth Requirements
- **Mandate:** Minimum acceptable matrix size is **$512 \times 512$ native pixels**. Upsampling images smaller than $384 \times 384$ is strictly prohibited. Grayscale bit-depth must be $\ge 8$-bit ($256$ intensity levels), with $12$-bit or $16$-bit DICOM preferred.

### 12. Pathology Verification Gate
- **Mandate:** Every malignant case (Ewing's, Chondrosarcoma, Osteosarcoma) must be tied to a documented surgical biopsy report or definitive clinical tumor board consensus. Presumptive or unconfirmed radiographic diagnoses are disqualified.

### 13. Metadata Provenance & Audit Trail
- **Mandate:** The acquisition source, date of ingestion, scanning institution, and curation reviewer ID must be permanently recorded in an immutable ledger (`data_provenance_manifest.json`).

### 14. Objective Exclusion Rules
- Immediate disqualification if any of the following apply:
  - Hardware / foreign body artifact covering $>25\%$ of the tumor bed (e.g., extensive internal fixation plates, intramedullary rods, total joint arthroplasty).
  - Extreme motion artifact rendering cortical margins indiscernible.
  - Severely clipped anatomical margins where neither adjacent joint is visible.
  - Post-chemotherapy / post-radiation radiographs showing extensive necrosis unless explicitly tagged for therapy-monitoring sub-studies.
