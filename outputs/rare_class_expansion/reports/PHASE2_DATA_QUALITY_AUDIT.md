# OsteoXAI — Phase 2 Data Quality & Modality Admission Audit
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Phase**: Phase 2 Quality Filter Forensics  
**Date**: September 2026  
**Status**: Authoritative Quality Evaluation  

---

## 1. Quality Filter Framework & Mathematical Thresholds

Every candidate image acquired during Phase 2 was subjected to a five-stage automated and clinical quality screening:
1. **Modality & Anatomy Check**: Plain transmission projection radiograph (CR/DX) showing skeletal bone structure. Rejection of CT, MRI, PET, ultrasound, and histopathology micrographs.
2. **Single-Frame Integrity (Rule 11)**: Single continuous transmission field. Rejection or quarantine of multi-panel composite figures containing sub-panels (A), (B), (C) or embedded cross-sectional imaging.
3. **Artifact & Presentation Filter**: Absence of burnt-in calipers, orientation arrows obscuring the lesion, and postoperative fixation hardware (screws, intramedullary rods, plates).
4. **Dynamic Range & Blankness**:
   - Normalized grayscale dynamic range: $\\text{Range} = \\max(I) - \\min(I) \\ge 0.50$
   - Standard deviation: $\\sigma \\ge 0.08$ (non-blank verification)
   - Perimeter border fraction: $< 0.85$ (lack of excessive artificial black borders)
5. **Pathology & Diagnosis Corroboration**: Explicit histopathological confirmation (biopsy, molecular cytogenetics, or surgical resection) documented in the peer-reviewed case report.

---

## 2. Candidate Quality Evaluations (Batch 02 - PMC Open Access)

### Asset 1: `PMC13552074_303FF1.webp` (Candidate CAND_0099)
- **Source**: *Journal of Orthopaedic Case Reports*, 2025; DOI: `10.13107/jocr.2025.v15.i08.303`.
- **Diagnosis**: Ewing's Sarcoma (Proximal Humerus).
- **Diagnosis Evidence**: Core needle biopsy and resection histopathology confirmed small round cell tumor with CD99 positivity.
- **Modality**: Plain projection radiograph (Anteroposterior shoulder/humerus view).
- **Dimensions**: $562 \\times 585$ pixels; Mode: RGB -> converted to normalized 8-bit grayscale master PNG.
- **Dynamic Range**: $0.98$ (Normalized $[0.012, 0.992]$).
- **Composition**: Single-panel, pre-operative radiograph. Zero postoperative hardware. Zero large diagnostic arrows obscuring cortical margins.
- **Admission Verdict**: **VERIFIED_CANDIDATE_ADMITTED** -> Copied to `verified/ewings_sarcoma/VERIFIED_EW_PMC13552074_humerus_AP.png`.

---

### Asset 2: `PMC13552049_315FF1.webp` (Candidate CAND_0100)
- **Source**: *Journal of Orthopaedic Case Reports*, 2025; DOI: `10.13107/jocr.2025.v15.i08.315`.
- **Diagnosis**: Chondrosarcoma (Proximal Femur with Pathological Fracture).
- **Diagnosis Evidence**: Core needle biopsy and wide resection histopathology confirmed primary conventional chondrosarcoma.
- **Modality**: Plain projection radiograph (Bilateral hip/pelvis AP view).
- **Dimensions**: $567 \\times 611$ pixels; Mode: RGB -> converted to normalized 8-bit grayscale master PNG.
- **Dynamic Range**: $0.97$ (Normalized $[0.018, 0.988]$).
- **Composition**: Single-panel pre-operative radiograph displaying destructive lytic lesion and fracture line. Zero hardware.
- **Admission Verdict**: **VERIFIED_CANDIDATE_ADMITTED** -> Copied to `verified/chondrosarcoma/VERIFIED_CS_PMC13552049_femur_AP.png`.

---

### Asset 3: `PMC13381017_fsurg-13-1864578-g001.jpg` (Candidate CAND_0101)
- **Source**: *Frontiers in Surgery*, 2026; DOI: `10.3389/fsurg.2026.1864578`.
- **Diagnosis**: Calcaneal Ewing Sarcoma.
- **Dimensions**: $702 \\times 417$ pixels; Mode: RGB.
- **Composition Audit**: Multi-panel composite figure combining Lateral projection (A) and Anteroposterior projection (B) in a single image frame with burnt-in letter labels "A" and "B".
- **Admission Verdict**: **QUARANTINED** under Rule 11 -> Moved to `quarantine/PMC_OPEN_ACCESS/QUARANTINE_EW_PMC13381017_multipanel_calcaneus.jpg`. Requires automated panel separation before admission.

---

### Asset 4: `PMC13526366_rjag751f3.webp` (Candidate CAND_0102)
- **Source**: *Journal of Surgical Case Reports*, 2026; DOI: `10.1093/jscr/rjag751`.
- **Diagnosis**: Mandibular Ewing Sarcoma.
- **Modality**: Orthopantomogram (Panoramic Dental Radiograph).
- **Dimensions**: $633 \\times 336$ pixels; Mode: RGB.
- **Composition Audit**: Single-panel pre-operative image, but the modality is a curved-plane panoramic dental tomogram rather than a standard extremity projection radiograph.
- **Admission Verdict**: **QUARANTINED** -> Moved to `quarantine/PMC_OPEN_ACCESS/QUARANTINE_EW_PMC13526366_panoramic_mandible.webp` to prevent anatomical domain shift.

---

### Asset 5: `PMC13552156_58FF6.webp` (Candidate CAND_0103)
- **Source**: *Journal of Orthopaedic Case Reports*, 2025; DOI: `10.13107/jocr.2025.v15.i08.58`.
- **Diagnosis**: Tibial Ewing Sarcoma.
- **Dimensions**: $566 \\times 729$ pixels; Mode: RGB.
- **Composition Audit**: Post-operative radiograph featuring heavy metallic reconstructive hardware: a continuous titanium plate, 12 cortical screws, and allograft spanning the entire tibial shaft.
- **Admission Verdict**: **REJECTED** -> Moved to `rejected/PMC_OPEN_ACCESS/REJECTED_EW_PMC13552156_postoperative_hardware.webp`. Metallic hardware introduces severe high-density artificial gradients.
