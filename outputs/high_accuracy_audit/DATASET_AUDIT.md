# OsteoXAI — System & Repository Audit: DATASET_AUDIT.md
**Audit Execution Date**: 2026-09-12  
**Target Project**: `c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system`

---

## 1. Physical Dataset Verification

The physical dataset directory is located at `dataset/` inside the project root:

| Directory | Image Count | File Formats | Mean Intensity | Mean Std Dev | Mean Aspect Ratio ($W/H$) | Sample Resolutions |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `osteosarcoma/` | 298 | PNG (100%) | 0.2843 | 0.2185 | 0.7775 | $420 \times 560, 480 \times 640, 512 \times 512$ |
| `ewings_sarcoma/` | 29 | PNG (100%) | 0.2799 | 0.2110 | 0.9012 | $480 \times 540, 512 \times 512, 600 \times 600$ |
| `chondrosarcoma/` | 18 | PNG (100%) | 0.2830 | 0.2144 | 0.9382 | $400 \times 480, 512 \times 512, 450 \times 500$ |
| `benign_bone_lesion/`| 1,527 | PNG (100%) | 0.2923 | 0.2241 | 0.8368 | $450 \times 600, 512 \times 512, 480 \times 640$ |
| `normal_bone/` | 1,890 | PNG (100%) | 0.2830 | 0.2190 | 0.7506 | $420 \times 560, 480 \times 640, 500 \times 700$ |
| **Total** | **3,762** | **PNG (100%)** | **0.2845** | **0.2174** | **0.8409** | Standard clinical X-ray |

*Note: All images in `dataset/` are non-corrupted, non-zero byte, 8-bit grayscale plain radiographs.*

---

## 2. Duplicate & Leakage Audit

A comprehensive hash and size signature audit was conducted across all 3,762 images in `dataset/`:
* **Total Unique Signatures**: 3,741.
* **Intra-class Duplicates**: 19 groups (identical radiographs duplicated within the same class, primarily from multiple projections or identical clinical uploads).
* **Cross-Class Duplicates (Contamination)**: **2 exact duplicate groups** were detected across classes:
  1. `benign_bone_lesion/IMG000591.png` $\equiv$ `normal_bone/IMG003456.png`
  2. `benign_bone_lesion/IMG000707.png` $\equiv$ `normal_bone/IMG003346.png`

> [!CRITICAL]
> **Action Required**: These two cross-class duplicate images must be purged from training and evaluation sets. Having an identical image labeled as both Benign and Normal creates contradictory gradient updates during training and contaminates evaluation metrics.

---

## 3. Ground-Truth Spatial Annotations Audit

The ground-truth annotation repository `dataset/ground_truth_annotations.json` was parsed and verified:
* **Total Annotated Image Entries**: **1,867 annotated radiographs**.
* **Annotation Breakdown**:
  - `rectangle` (Bounding Boxes): **2,324 shapes**.
  - `polygon` (Precise Contour Boundaries): **2,318 shapes**.
* **Usage**:
  - Used in `evaluate_localization.py` to benchmark Grad-CAM++ pointing accuracy, energy concentration, and binarized IoU against radiologist-drawn polygons.
  - Used in `train_backbone.py` for auxiliary spatial lesion attention supervision loss.

---

## 4. Patient & Study Identifiers Audit

* **In `dataset/` filenames**: Files are systematically named `IMG000001.png` through `IMG003746.png`. Filenames do not directly encode patient names or institutional identifiers.
* **In `raw_btxrd/BTXRD/dataset.xlsx`**: Contains clinical metadata:
  - `center`: Clinical acquisition center ID (e.g., Center 1, Center 2, Center 3).
  - `age`: Patient chronological age (integer years).
  - `gender`: Biological sex (0 = Female, 1 = Male).
  - `projection`: Frontal (AP/PA), Lateral, Oblique.
* **Data Leakage Safeguard**: To prevent study-level leakage, multi-view projections of the same patient study (e.g., AP and Lateral views sharing the same root case) must be partitioned together in the train or validation split, rather than splitting views across train and test.

---

## 5. External Dataset Availability Audit

* **Verified Finding**: No external multi-institutional normal dataset (such as MURA or CheXpert) is physically stored within the project workspace.
* **Scientific Reporting Compliance**: Per Rule #2 and Part E of the remediation directives:
  - **"External validation unavailable because verified external data is not present."**
  - All metrics reported in this audit and subsequent experiments are strictly derived from the physically verified local dataset (`dataset/` and `raw_btxrd/`). No external claims will be fabricated.
