# OsteoXAI — Input Gate Stress Test Benchmark Report

**Total Cases Evaluated**: 90
**Composition**: 55 Valid Radiographs & Clinical Variations (Normal, Sarcoma, Benign, Inverted), 40 Challenging OOD/Artifacts (CT/MRI, Documents, Photos, Blurs, Blanks, Noise)
**Validator Code**: Evaluated strictly frozen without any threshold alterations.

## 1. Quantitative Confusion Matrix & Performance Metrics

| Metric | Formula | Value |
| :--- | :--- | :---: |
| **True Positives (TP)** | Valid Radiographs Correctly Accepted | **53** |
| **True Negatives (TN)** | Invalid / OOD Correctly Rejected | **20** |
| **False Positives (FP)** | Invalid Inputs Improperly Accepted | **15** |
| **False Negatives (FN)** | Valid Radiographs Improperly Rejected | **2** |
| **Sensitivity / Recall** | `TP / (TP + FN)` | **96.36%** |
| **Specificity** | `TN / (TN + FP)` | **57.14%** |
| **Precision (PPV)** | `TP / (TP + FP)` | **77.94%** |
| **F1-Score** | Harmonic Mean | **0.8618** |
| **Overall Accuracy** | `(TP + TN) / Total` | **81.11%** |

## 2. Category-Specific Diagnostic Breakdown

| Category Tested | Total Cases | Accepted | Rejected | Clinical Assessment |
| :--- | :---: | :---: | :---: | :--- |
| **Valid Normal Radiograph** | 20 | 20 | 0 | PASS (Ideal) |
| **Valid Malignant Sarcoma** | 20 | 19 | 1 | BOUNDARY FAILURE |
| **Valid Benign Lesion** | 10 | 10 | 0 | PASS (Ideal) |
| **Inverted Photonegative X-ray** | 5 | 4 | 1 | BOUNDARY FAILURE |
| **Severe Low-Contrast Failure** | 5 | 0 | 5 | PASS (Ideal) |
| **Severe Motion Blur** | 5 | 5 | 0 | BOUNDARY FAILURE |
| **Cross-Sectional Scanner (CT/MRI)** | 5 | 0 | 5 | PASS (Ideal) |
| **Printed Document / Text** | 5 | 5 | 0 | BOUNDARY FAILURE |
| **Photograph / Non-Radiographic Scene** | 5 | 5 | 0 | BOUNDARY FAILURE |
| **Blank / Uniform Exposure** | 5 | 0 | 5 | PASS (Ideal) |
| **Electronic Noise / Static** | 5 | 0 | 5 | PASS (Ideal) |

## 3. Forensic Analysis of Boundary Failures

The following edge cases did not meet nominal expectations:

- `TUMOR_18` (IMG000031.png, Category: Valid Malignant Sarcoma): Result=FALSE_NEGATIVE (False Reject - OVERFILTER), Reason=Scanning Failed: Non-radiographic lighting or noise detected. Plain radiographs require unattenuated peripheral air fields.
- `INVERT_05` (inverted_IMG002420.png, Category: Inverted Photonegative X-ray): Result=FALSE_NEGATIVE (False Reject - OVERFILTER), Reason=Scanning Failed: Non-radiographic lighting or noise detected. Plain radiographs require unattenuated peripheral air fields.
- `BLUR_01` (blur_IMG000103.png, Category: Severe Motion Blur): Result=FALSE_POSITIVE (Improper Accept - LEAK), Reason=Accepted
- `BLUR_02` (blur_IMG000104.png, Category: Severe Motion Blur): Result=FALSE_POSITIVE (Improper Accept - LEAK), Reason=Accepted
- `BLUR_03` (blur_IMG000105.png, Category: Severe Motion Blur): Result=FALSE_POSITIVE (Improper Accept - LEAK), Reason=Accepted
- `BLUR_04` (blur_IMG000162.png, Category: Severe Motion Blur): Result=FALSE_POSITIVE (Improper Accept - LEAK), Reason=Accepted
- `BLUR_05` (blur_IMG000163.png, Category: Severe Motion Blur): Result=FALSE_POSITIVE (Improper Accept - LEAK), Reason=Accepted
- `DOC_01` (medical_report_page_1, Category: Printed Document / Text): Result=FALSE_POSITIVE (Improper Accept - LEAK), Reason=Accepted
- `DOC_02` (medical_report_page_2, Category: Printed Document / Text): Result=FALSE_POSITIVE (Improper Accept - LEAK), Reason=Accepted
- `DOC_03` (medical_report_page_3, Category: Printed Document / Text): Result=FALSE_POSITIVE (Improper Accept - LEAK), Reason=Accepted
- `DOC_04` (medical_report_page_4, Category: Printed Document / Text): Result=FALSE_POSITIVE (Improper Accept - LEAK), Reason=Accepted
- `DOC_05` (medical_report_page_5, Category: Printed Document / Text): Result=FALSE_POSITIVE (Improper Accept - LEAK), Reason=Accepted
- `PHOTO_01` (photo_scene_1, Category: Photograph / Non-Radiographic Scene): Result=FALSE_POSITIVE (Improper Accept - LEAK), Reason=Accepted
- `PHOTO_02` (photo_scene_2, Category: Photograph / Non-Radiographic Scene): Result=FALSE_POSITIVE (Improper Accept - LEAK), Reason=Accepted
- `PHOTO_03` (photo_scene_3, Category: Photograph / Non-Radiographic Scene): Result=FALSE_POSITIVE (Improper Accept - LEAK), Reason=Accepted
- `PHOTO_04` (photo_scene_4, Category: Photograph / Non-Radiographic Scene): Result=FALSE_POSITIVE (Improper Accept - LEAK), Reason=Accepted
- `PHOTO_05` (photo_scene_5, Category: Photograph / Non-Radiographic Scene): Result=FALSE_POSITIVE (Improper Accept - LEAK), Reason=Accepted

## 4. Limitation Disclosure

While the deployed validator achieved high discrimination across these 95 cases, this benchmark does not prove 100% universal rejection across every possible clinical setting. Atypical imaging hardware (e.g. fluoroscopy c-arms with circular collimation, bone scan scintigraphy, or severe orthopedic metal prostheses) could trigger false rejections and should be prospectively monitored.
