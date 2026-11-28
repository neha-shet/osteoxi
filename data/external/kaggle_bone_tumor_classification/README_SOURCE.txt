================================================================================
OSTEoXAI EXTERNAL DATASET SOURCE AUDIT: KAGGLE BONE TUMOR CLASSIFICATION
================================================================================

1. PROVENANCE & IDENTIFICATION:
- Reported in recent literature (e.g. Mehmet Akif Çifçi, "Confidence-Aware Decision-Level
  Fusion of Unpaired Radiographic and Histopathological Images for Osteosarcoma
  Classification", Applied Sciences 16(13):6512, June 2026; and IEEE Access 2026) as
  a "Bone Tumor Classification" dataset containing ~180 images across 3 tumor classes:
  Osteosarcoma, Chondrosarcoma, and Ewing Sarcoma.
- Primary Kaggle Repositories Audited:
  * `shukdevdatta/btxrd-bone-tumor-9-class-annotated` (1.15 GB, 9 classes, MIT)
  * `kefaet03/bone-tumor-classification` (2.39 GB zip / 4.2 GB uncompressed, Unknown)
  * `mohamedmgdan/bone-tumor-x-ray-with-object-detection` (844 MB, Apache 2.0)
  * `mohamedmgdan/x-ray-merg` (1.05 GB, Roboflow + BTXRD merge)
  * `musakhanalabazy/bone-tumor-dataset` (360 MB, YOLO format BTXRD derivative)
  * `hazemalaa14/bone-tumor-x-ray-for-yolo-object-detection` (364 MB, YOLO BTXRD)
  * `janakigovindaraj/knee-cancer-classification` (907 MB, 15,047 MRI slices, CC0)
  * TCIA Osteosarcoma H&E histology uploads (`gauravupadhyay0312/osteosarcoma`,
    `tarunperisetti/datasettcia`, `kavishreeps/sarcoma-prediction`): 1,144 WSI tiles.

2. FORENSIC AUDIT & BTXRD TRACE:
- Every single public Kaggle bone tumor radiograph dataset identified is an uncurated mirror,
  repackaging, or YOLO derivative of the Bone Tumor X-ray Radiograph Dataset (BTXRD,
  Figshare DOI: 10.6084/m9.figshare.27865398) or a Roboflow binary scrape.
- In the official BTXRD, rare tumors (Ewing Sarcoma, Chondrosarcoma, Fibrosarcoma, Chordoma)
  are pooled into 45 aggregate "other mt" images. None of the Kaggle mirrors provide
  verified, independent ground-truth histology labels separating Ewing and Chondrosarcoma.
- In Çifçi (2026), the author explicitly acknowledged:
  * Zero persistent patient identifiers exist in the Kaggle radiograph subset.
  * Zero tissue-viability annotations exist.
  * Inherent risk of patient-level data leakage across random splits.
  * The radiograph branch was only viable as a "weak prior" rather than a clinical classifier.

3. LICENSE & LEGAL:
- Third-party re-uploads range from MIT to Apache 2.0 to Unknown. However, the underlying
  provenance derives from BTXRD / Figshare, where commercial/training re-licensing without
  original patient consent trails cannot be verified.

4. EXPANSION POTENTIAL FOR OSTEoXAI:
- Verified Ewing Sarcoma Images Added: 0
- Verified Chondrosarcoma Images Added: 0
- Unique Patients Added: 0

5. AUDIT STATUS:
NOT SUITABLE / DO NOT USE
(100% duplicate of BTXRD; zero new verified rare-class cases; severe patient-leakage risk)
