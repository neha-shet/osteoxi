================================================================================
OSTEoXAI EXTERNAL DATASET SOURCE AUDIT: 884-IMAGE PRIMARY BONE TUMOR DATASET
================================================================================

1. PROVENANCE & IDENTIFICATION:
- Publication: Hu et al., "Deep learning for the multi-class classification of primary
  bone tumors on radiographs" (Bone-CNN).
- Reported Cohort: 884 radiographs across 9 histologically confirmed primary bone-tumor
  classes (Osteosarcoma, Chondrosarcoma, Ewing sarcoma, Giant cell tumor, Fibrosarcoma,
  Osteoblastoma, Osteochondroma, Hemangioma, Chordoma).
- Claimed Repository / DOI: Originally claimed DOI `10.6084/m9.figshare.25148336`.

2. DOWNLOAD STATUS & FORENSIC INVESTIGATION:
- Status: NOT PUBLICLY DOWNLOADABLE.
- Verification: The claimed Figshare DOI returns HTTP 404 NOT FOUND.
- Evolution & Lineage: In December 2024 / January 2025, the research team expanded their
  archive and published the "Bone Tumor X-ray Radiograph Dataset" (BTXRD) at Figshare DOI
  `10.6084/m9.figshare.27865398` (1,029 radiographs).
- Rare-Class Suppression: In the released BTXRD, the authors did NOT release separate
  classes for Ewing sarcoma and Chondrosarcoma; instead, they pooled all rare tumors
  into a single aggregate class termed "other mt" (45 radiographs).
- Author-Controlled Access Path: In OsteoXAI Phase 43/44, a formal dispatch package was
  engineered (`outputs/rare_class_expansion/phase44_dispatch/btxrd/`) requesting the
  unpooled ground-truth sub-histology labels directly from corresponding author Dr. Hu.
- As a standalone public 884-image download with separable Ewing and Chondrosarcoma
  radiographs, no file archive exists online.

3. LICENSE:
- None publicly attached to the non-existent 884 Figshare endpoint. BTXRD is released under
  CC BY 4.0, but withholding rare sub-histologies.

4. EXPANSION POTENTIAL FOR OSTEoXAI:
- Verified Ewing Sarcoma Images Added: 0 (pending author response to Phase 44 dispatch)
- Verified Chondrosarcoma Images Added: 0 (pending author response to Phase 44 dispatch)

5. AUDIT STATUS:
NOT DOWNLOADABLE
(Figshare DOI 404; superseded by BTXRD where rare classes are pooled into 'other mt')
