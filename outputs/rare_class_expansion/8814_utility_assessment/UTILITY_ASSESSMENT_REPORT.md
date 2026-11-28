# OsteoXAI — 8,814-Image Dataset Utility Assessment
**Target Staging Directory:** `data/external/bone_cancer_detection_dataset/`  
**Dataset Identifier:** `ziya07/bone-cancer-detection-dataset` (Roboflow Universe `bone-cancer-detection-xa7ru`)  
**Audit Date:** September 19, 2026  
**Auditor:** OsteoXAI Quality & Governance Framework  
**Operating Mode:** ASSESSMENT ONLY — NO DELETION, NO MERGING, ZERO MODEL MODIFICATION  

---

## 1. Dataset Identity

* **Source Repository:** Kaggle dataset `ziya07/bone-cancer-detection-dataset` (uploaded May 2024).
* **Upstream Origin:** Scraped and exported via Roboflow Universe (`https://universe.roboflow.com/normal-bones/bone-cancer-detection-xa7ru`, version `v1 2024-05-04 11:22am`).
* **Staged Path:** `data/external/bone_cancer_detection_dataset/`
* **Confirmation:** Confirmed 100% identical to the previously audited `ziya07` staging package. Contains the upstream Roboflow metadata manifests (`README.roboflow.txt`, `README.dataset.txt`, and internal `_classes.csv` files across `train`, `valid`, and `test`).

---

## 2. Dataset Size & Structural Inventory

* **Total Files on Disk:** 8,817 files
* **Total Image Files:** 8,811 images (100% JPEG format, 100% 3-channel RGB mode)
* **Non-Image Files:** 6 files:
  1. `README.dataset.txt` (Roboflow project reference)
  2. `README.roboflow.txt` (Roboflow preprocessing specification)
  3. `README_SOURCE.txt` (Previous OsteoXAI source audit note)
  4. `train/_classes.csv` (Multi-class annotation table for training split)
  5. `valid/_classes.csv` (Multi-class annotation table for validation split)
  6. `test/_classes.csv` (Multi-class annotation table for test split)
* **Total Disk Consumption:** 223,412,163 bytes (213.06 MB)
* **Directory Structure:**
  ```
  data/external/bone_cancer_detection_dataset/
  |-- train/                  # 7,057 images + _classes.csv (7,058 files)
  |-- valid/                  # 882 images + _classes.csv (883 files)
  |-- test/                   # 872 images + _classes.csv (873 files)
  |-- audit/                  # 0 files (empty staging folder)
  |-- extracted/              # 0 files (empty staging folder)
  |-- metadata/               # 0 files (empty staging folder)
  |-- original/               # 0 files (empty staging folder)
  |-- README.dataset.txt
  |-- README.roboflow.txt
  `-- README_SOURCE.txt
  ```
* **Image Geometry & Format:**
  * Resolution: Exactly $640 	imes 640$ pixels across all 8,811 images ($100.0\%$).
  * Preprocessing Applied Upstream: Forced non-isotropic stretching (`Resize to 640x640 (Stretch)`) with EXIF orientation stripping.
* **Available Label Taxonomy:**
  * Strictly Binary: `cancer` (3,863 images) vs `normal` (4,948 images).
  * Sub-histology Labels: **ZERO** (0). No columns, labels, or annotations exist for Osteosarcoma, Ewing Sarcoma, Chondrosarcoma, or Benign lesions.

---

## 3. Existing Known Problems

Previous preliminary audits established critical methodological and clinical flaws:

1. **Non-Isotropic Aspect Ratio Distortion:**
   All radiographs were forcibly stretched into square $640 	imes 640$ canvases by Roboflow. This non-uniform distortion alters bone cortical thickness, periosteal reaction geometry (e.g. Codman triangle angles, onion-skin lamellation spacing), and trabecular architecture, rendering radiomic features clinically unphysiological.
2. **Massive Internal Duplication & Split Leakage:**
   Of the 8,811 images, there are only 5,303 unique base filenames. Over 3,500 images are internal duplicates or re-encoded variants created by Roboflow export passes. 1,059 duplicate hash groups leak across `train`, `valid`, and `test` splits.
3. **Severe BTXRD Overlap:**
   2,438 images are exact resized derivatives of the Bone Tumor X-ray Radiograph Dataset (BTXRD, Figshare DOI: 10.6084/m9.figshare.27865398), which is already present in higher native resolution in the primary OsteoXAI dataset.
4. **Catastrophic Clinical Label Contamination:**
   Cross-referencing the 2,438 BTXRD-derived images against the official BTXRD clinical ground-truth register reveals that **2,346 benign bone tumors** (osteochondromas, giant cell tumors, bone cysts) and **92 malignant bone tumors** (76 osteosarcomas, 16 other malignant tumors) were scraped and labeled as **`normal`** by the upstream uploader.

---

## 4. Remaining Unique Scientific Value

**Finding:** **ZERO (0) Unique Scientific Value.**

A granular audit of the non-BTXRD subset (~6,373 images) was performed to determine whether any untainted, unique clinical information exists:
* **`bone-cancer_train/val` series (2,543 images):** Generic web scrapes with arbitrary binary `cancer` labels. Zero patient identifiers, zero clinical reports, zero biopsy confirmation.
* **`image-no...normal` series (1,474 images):** Scraped from a separate "normal-bones" Roboflow project; lacks patient provenance, clinical indication, or confirmation of non-malignancy.
* **Non-Musculoskeletal & Anatomical Out-of-Scope Contamination:**
  * 61 Chest radiographs (containing lungs, ribs, clavicles, cardiac silhouette) labeled as bone cancer.
  * 202 Hand/finger/elbow radiographs scraped from Stanford MURA (arthritis/fracture study, not oncology).
* **Conclusion:** None of the images offer verifiable pathology ground truth. Integrating any part of this dataset would inject severe noise and diagnostic contamination into the OsteoXAI pipeline.

---

## 5. Ewing Sarcoma Candidates

* **Identifiable Candidates with Valid Provenance:** **0 (ZERO)**
* **Filename String Analysis:**
  85 images contain the string `ewing` in their original filename (e.g., `femur_ewing_10_PNG.rf....jpg`).
* **Clinical Provenance Audit of the 85 Filename Matches:**
  1. In `_classes.csv`, all 85 images are labeled strictly with generic `cancer: 1, normal: 0`. No Ewing subtype label exists in the metadata.
  2. Zero biopsy reports, zero immunohistochemistry (CD99 diffuse membranous positivity), and zero molecular/FISH (EWSR1 rearrangement) confirmations exist.
  3. Zero patient identifiers or clinical demographic records exist.
  4. All 85 images were subjected to non-isotropic $640 	imes 640$ stretching, distorting permeative cortical lytic patterns.
* **Assessment:** In accordance with Section 3.B governance directives (*"Do NOT count generic cancer, generic bone tumor, or visually suspected tumors as Ewing... Only count if source metadata/provenance actually supports it; if none, say zero"*), the count of valid Ewing Sarcoma candidates is **0**.

---

## 6. Chondrosarcoma Candidates

* **Identifiable Candidates with Valid Provenance:** **0 (ZERO)**
* **Filename String Analysis:**
  69 images contain the string `chondrosarcoma` (spelled `femure_chondrosarcoma_...`) in their filename.
* **Clinical Provenance Audit of the 69 Filename Matches:**
  1. In `_classes.csv`, all 69 images are labeled strictly with generic `cancer: 1, normal: 0`.
  2. Zero histopathological grading (Grade 1, 2, or 3), zero chondroid matrix confirmation (calcified "rings-and-arcs"), and zero surgical resection reports exist.
  3. Zero patient identifiers exist; unknown patient overlap across train/valid/test.
  4. All 69 images were subjected to destructive $640 	imes 640$ non-isotropic stretching.
* **Assessment:** The count of valid Chondrosarcoma candidates is **0**.

---

## 7. Normal / Benign Utility

* **Usability for Supervised Normal/Benign Training:** **COMPLETELY UNUSABLE / TOXIC**
* **Findings:**
  1. The "normal" class in `ziya07` contains **2,346 biopsy-confirmed benign tumors** and **92 confirmed malignant bone cancers** (76 osteosarcomas, 16 other sarcomas) from BTXRD.
  2. If an AI model is trained or evaluated on this "normal" class, it is penalized for detecting real bone tumors and rewarded for labeling overt osteolytic destruction as healthy bone.
  3. The "normal-bones" series (1,474 images) lacks clinical documentation confirming the absence of occult lesions or pediatric developmental variants.
* **Conclusion:** The normal and benign data in this dataset are severely contaminated and pose an extreme hazard to diagnostic sensitivity.

---

## 8. Auxiliary & Robustness Utility

* **Assessment:** **PARTIALLY USABLE FOR RESEARCH / STRESS-TESTING ONLY**
* **Potential Non-Training Applications:**
  1. **Negative Validation / Out-of-Distribution (OOD) Gate Stress-Testing:**
     The 61 chest radiographs and non-isotropically distorted images could serve as negative challenge probes to test whether the production Input Validation Gate correctly quarantines aspect-ratio distorted or non-limb radiographs.
  2. **Deduplication Algorithm Benchmarking:**
     Because the dataset contains 1,059 known internal duplicate groups and 2,438 BTXRD duplicates, it represents a synthetic ground-truth testbed for benchmarking perceptual hashing (pHash, dHash) and feature cosine similarity deduplication pipelines.
  3. **High-Throughput Batch Loader Benchmarking:**
     8,811 uncorrupted JPEGs can be used to benchmark multi-threaded PyTorch DataLoader I/O throughput.
* **Strict Constraint:** These auxiliary uses must remain 100% decoupled from supervised training, validation metrics, or clinical reporting.

---

## 9. Data Pipeline & Engineering Testing

* **Assessment:** **POTENTIALLY USEFUL AS A MINIMAL ENGINEERING FIXTURE**
* **Technical Integrity:**
  * Corrupted images: 0 / 8,811 (100% valid JPEG byte streams).
  * Image loading, decoding, and tensor conversion run without exceptions.
* **Recommendation:**
  While the technical files are readable, retaining 8,817 files (213 MB) on disk merely for loader testing is unnecessary. A minimal, quarantined 20-image synthetic or dummy fixture achieves the identical software testing objective without consuming 213 MB or risking cross-directory glob contamination.

---

## 10. Legal & Provenance Review

* **Upstream Attribution:**
  * Kaggle uploader: `ziya07` (account declared CC0: Public Domain).
  * Roboflow Universe author: `normal-bones` / "Roboflow user" (declared CC BY 4.0).
* **Legal Chain-of-Title Defects:**
  1. **Unconsented Scraping of Protected Clinical Cohorts:** Over 2,400 images were scraped from BTXRD. BTXRD originates from Chinese clinical hospital PACS systems under specific academic research terms. The Roboflow/Kaggle uploaders did not hold copyright or patient authorization to re-license hospital diagnostic scans under CC0 or CC BY 4.0.
  2. **Stanford MURA Infiltration:** MURA images are strictly licensed by Stanford University for non-commercial academic evaluation with redistribution prohibitions. Scraping MURA images into a public CC0 Kaggle repo violates upstream institutional terms.
* **Legal Verdict:** **TECHNICALLY HARVESTED BUT LEGALLY UNTRUSTWORTHY**. Ineligible for commercial or open redistribution within OsteoXAI.

---

## 11. Categorization & Recommended Retention Strategy

In accordance with Section 5 governance classification:

| Category | Description | Count in `ziya07` | Action |
| :--- | :--- | :--- | :--- |
| **Category 1 — SAFE TO RETAIN** | Documented, verified, legitimate training data | **0 images** | None |
| **Category 2 — RESEARCH/ROBUSTNESS ONLY** | Non-training stress testing, duplicate benchmarks | **Optional 50-image subset** | Quarantine |
| **Category 3 — DUPLICATE / REDUNDANT** | Redundant copies of existing BTXRD images | **2,438 images** | Delete Candidate |
| **Category 4 — CONTAMINATED / UNTRUSTWORTHY** | Benign/malignant tumors labeled as normal, chest X-rays | **6,373 images** | Delete Candidate |
| **Category 5 — DELETE CANDIDATE** | Zero scientific or engineering value | **8,814 files (bulk)** | **DELETE CANDIDATE** |

---

## 12. Final Decision

* **Supervised 5-Class Training:** **NOT USABLE**
* **Rare-Class (Ewing / Chondrosarcoma) Expansion:** **NOT USABLE (0 Valid Candidates)**
* **External Validation Cohort:** **NOT USABLE**
* **Scientific Ground-Truth Value:** **ZERO (0)**
* **Active Pipeline Contamination Risk:** **CRITICAL / SEVERE**

### Formal Recommendation:
**`DELETE ENTIRE DATASET`**

*(Operational Directive: In accordance with project instructions, **DO NOT DELETE THE DATASET NOW**. The physical deletion command will be issued only after formal user review of this report).*
