================================================================================
OSTEoXAI EXTERNAL DATASET SOURCE AUDIT: RADIOPAEDIA CASE COLLECTIONS
================================================================================

1. PROVENANCE & IDENTIFICATION:
- Platform: Radiopaedia.org (peer-reviewed educational radiology repository).
- Identified Reference Cohort: Approximately 84 primary bone tumor cases:
  * Ewing sarcoma: ~29 cases
  * Chondrosarcoma: ~25 cases
  * Osteosarcoma: ~30 cases

2. TERMS OF USE & LICENSE AUDIT (CRITICAL):
- License: Individual cases contributed to Radiopaedia are licensed under Creative Commons
  Non-Commercial licenses: either CC BY-NC-SA (Attribution-NonCommercial-ShareAlike) or
  CC BY-NC-ND (Attribution-NonCommercial-NoDerivatives).
- Terms of Use (Section 4 & Section 7):
  * Content is strictly provided for individual personal educational and clinical reference.
  * Automated bulk harvesting, scraping, crawling, or downloading is EXPLICITLY PROHIBITED.
  * Use of images to train, validate, or benchmark artificial intelligence or machine
    learning models without an explicit written enterprise data license agreement with
    Radiopaedia Australia Pty Ltd is STRICTLY PROHIBITED.
  * The "No Derivatives" (ND) restriction on many cases legally prohibits image resizing,
    cropping, intensity normalization, or feature transformation as derivative works.

3. CLINICAL & IMAGING QUALITY:
- Modality Heterogeneity: Many cases are cross-sectional CT or MRI; plain radiographs are
  often limited to single projection views or scout views.
- Compression & Artifacts: Severe lossy JPEG compression; text, measurement calipers,
  and anatomical arrows burned directly into the image pixel matrix.
- Verification: Variable pathology confirmation; some cases are presumptive radiological
  diagnoses rather than biopsy-confirmed histopathology.

4. EXPANSION POTENTIAL FOR OSTEoXAI:
- Usable for Model Training: 0 (Strict legal and licensing prohibition)
- Usable for Isolated Qualitative Reference: Permitted via browser viewing only.

5. AUDIT STATUS:
VALIDATION ONLY / POTENTIAL REFERENCE ONLY — DO NOT USE FOR TRAINING
(Terms of Use strictly prohibit bulk scraping and ML training ingestion without license)
