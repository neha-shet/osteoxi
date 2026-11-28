# Experiment 8: Lesion Localization & Ground Truth Integrity Audit
**Document ID:** `outputs/experiment_8/LOCALIZATION_AUDIT.md`  
**Execution Date:** 2026-09-12  
**Dataset:** Musculoskeletal Plain Radiograph Cohort (BTXRD / OsteoXAI Ground Truth)  
**Status:** COMPLETED & EMPIRICALLY VERIFIED  

---

## Executive Summary

This forensic audit rigorously benchmarks lesion localization accuracy within the OsteoXAI diagnostic pipeline. Using the genuine clinician annotations from `dataset/ground_truth_annotations.json` across 1,867 annotated radiograph entries (4,642 total shape primitives), we quantitatively evaluate both the heuristic unsupervised segmentation algorithm (`_auto_segment_lesion`) and deep convolutional activation maps (Grad-CAM++ attached to EfficientNet-B0 `features[8]`).

### Core Findings:
1. **Unsupervised Auto-ROI Fails Comprehensively**: The current production heuristic (`_auto_segment_lesion`) achieves a **Mean IoU of 2.04%** and a **Median IoU of 0.24%** against true lesion margins. Across all 194 validation tumor cases, **100.0% of cases exhibit IoU < 0.25**, with 94.8% having IoU < 0.10.
2. **Grad-CAM++ Significantly Outperforms Auto-ROI**: Deep convolutional attention achieves higher focal precision, reaching a **Mean IoU of 10.38%** at $\\tau = 0.75$ and a success rate of 37.1% at $\\text{IoU} \\ge 0.10$ ($\\tau = 0.50$). However, without dedicated architectural bounding/segmentation heads, weakly-supervised CAMs remain diffuse.
3. **Primary Heuristic Failure Modes**: 39.2% of failures stem from complete omission of the lesion (Mode A: Lesion missed due to subtle intramedullary contrast), 29.9% capture excessive normal diaphyseal cortex (Mode C), and 27.8% capture only a minor peripheral fragment of the tumor (Mode B).
4. **The Normal Bone Invariance Axiom**: Normal bone radiographs contain NO lesion (`ground_truth_lesion = NONE`). Evaluating IoU/Dice on normal anatomy is medically invalid; the radiomics engine's tendency to force an ROI on normal bone introduces spurious noise that distorts baseline specificity.

---

## 1. Ground Truth Annotation Cohort Breakdown

The ground truth dataset was constructed by parsing `dataset/ground_truth_annotations.json` and mapping each entry to verified file paths in the workspace:

| Attribute | Quantitative Count | Metric / Proportion |
| :--- | :---: | :---: |
| **Total Annotation Entries** | 1,867 | 100.0% |
| **Total Individual Shapes** | 4,642 | Average 2.49 shapes/image |
| **Polygon Annotations** | 2,318 | 49.94% |
| **Rectangle / Bounding Box Annotations** | 2,324 | 50.06% |
| **Malformed Shapes (< 2 points)** | 0 | 0.00% (High Dataset Integrity) |
| **Unmatched File Keys** | 0 | 0.00% (100% Repository Alignment) |

### Class Distribution Across Annotations:
- **Osteosarcoma**: High-grade aggressive lesions characterized by cortical breakthrough, osteoid matrix mineralization, and periosteal Codman triangles / sunburst patterns.
- **Ewing's Sarcoma**: Permeative diaphyseal / metaphyseal osteolysis with multilayered "onion-skin" periosteal reaction.
- **Chondrosarcoma**: Cartilaginous matrix calcification ("popcorn" or "arcs and rings") with endosteal scalloping.
- **Benign Bone Lesion**: Well-marginated geographic osteolysis with sclerotic rim and intact cortex.
- **Normal Bone**: **ZERO annotations** (`shapes = []`). In plain radiography, normal bone possesses no neoplastic lesion. Medically and computationally, computing lesion overlap metrics (IoU/Dice) for Normal Bone is NOT APPLICABLE.

---

## 2. Quantitative Localization Benchmark (Validation Tumor Cohort)

Evaluated across **194 consecutive tumor cases** in `outputs/splits/val_split.csv` comparing binary masks against clinician-verified ground truth polygons:

| Localization Method | Mean IoU | Median IoU | IQR | IoU $\\ge$ 0.10 | IoU $\\ge$ 0.25 | IoU $\\ge$ 0.50 | IoU $\\ge$ 0.75 | Failure Rate (IoU < 0.10) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Auto ROI (`_auto_segment_lesion`)** | **2.04%** | **0.24%** | **2.54%** | **5.2%** | **0.0%** | **0.0%** | **0.0%** | **94.8%** |
| **Grad-CAM++ ($\\tau = 0.10$)** | 4.83% | 3.04% | 6.74% | 13.4% | 1.5% | 0.0% | 0.0% | 86.6% |
| **Grad-CAM++ ($\\tau = 0.25$)** | 6.82% | 3.58% | 9.62% | 26.3% | 4.6% | 0.0% | 0.0% | 73.7% |
| **Grad-CAM++ ($\\tau = 0.50$)** | 10.37% | 3.15% | 17.71% | **37.1%** | **12.9%** | 2.1% | 0.0% | 62.9% |
| **Grad-CAM++ ($\\tau = 0.75$)** | **10.38%** | 1.30% | 16.46% | 33.0% | **14.9%** | **3.6%** | **0.5%** | 67.0% |

### Key Diagnostic Observations:
1. **Severe Auto-Segmentation Failure**: The handcrafted heuristic `_auto_segment_lesion` has a median overlap of essentially zero (0.24%). In over 94% of images, it completely fails to place the ROI over the primary tumor margin.
2. **CAM Focus Advantage**: Grad-CAM++ at $\\tau = 0.50$–$0.75$ achieves more than **5x the spatial overlap** of Auto-ROI (10.38% vs 2.04% Mean IoU). When binarized at $\\tau = 0.75$, 14.9% of cases achieve acceptable clinical focus ($\\text{IoU} \\ge 0.25$), whereas Auto-ROI achieves 0.0%.
3. **Threshold Behavior**: Lower CAM thresholds ($\\tau = 0.10$) over-expand into non-lesional soft tissue, while high thresholds ($\\tau = 0.75$) contract to focal "hotspots" within the true nidus, maximizing peak precision at the expense of recall.

---

## 3. Failure Taxonomy Breakdown for Auto ROI

Every case failing the acceptable localization threshold ($\\text{IoU} < 0.25$) was categorized using algorithmic spatial heuristics into mutually exclusive diagnostic failure modes:

**Total Sub-threshold Cases:** 194 / 194 (100.0%)

| Failure Mode Code | Description | Case Count | Proportion | Pathophysiological / Algorithmic Cause |
| :--- | :--- | :---: | :---: | :--- |
| **Mode A** | **Lesion missed entirely** | 76 | **39.2%** | The anomaly energy equation $\\Delta I = 4.5 L + 3.0 B + 2.5 V + 2.0 G$ failed to exceed the $0.25$ peak response threshold, returning an empty mask. Occurs in purely intramedullary Ewing's or subtle mixed osteolytic tumors. |
| **Mode C** | **ROI includes excessive normal cortex** | 58 | **29.9%** | The spatial gradient operator locked onto the dense cortical margin of normal diaphyseal shaft rather than intramedullary tumor destruction. |
| **Mode B** | **Lesion partially captured** | 54 | **27.8%** | Only a small edge of the tumor was detected ($\\text{Recall} \\ge 0.20$, $\\text{IoU} < 0.25$). Radiomics extracted from this fragment miss internal matrix calcifications. |
| **Mode H** | **ROI excessively large** | 4 | **2.1%** | The thresholded mask expanded to cover $> 50\\%$ of the entire bone column, diluting focal tumor texture with diffuse cortical bone. |
| **Mode F** | **ROI captures unrelated bone segment** | 2 | **1.0%** | The centroid of the predicted ROI was displaced by $> 30\\%$ of image diagonal from the ground truth lesion (e.g. segmented proximal joint instead of distal metaphysis). |
| **Mode E** | **ROI includes soft tissue / air** | 0 | 0.0% | Fully prevented by the bone silhouette gating mask. |
| **Mode G** | **ROI too small (<100 px)** | 0 | 0.0% | Handled by minimum component thresholds. |

---

## 4. Normal Bone Anatomy & Localization

### The Normal Bone Invariance Axiom:
A clinical radiograph of normal bone contains no neoplastic lesion. Therefore:
1. **Mathematical Ground Truth**: Ground-truth lesion area is identically $0$ pixels.
2. **IoU/Dice Undefined**: Any intersection with zero ground truth yields $0/0$ (undefined) or $0$ precision.
3. **Systemic Defect**: In the current pipeline, `_auto_segment_lesion` does not know whether a case is normal or tumor. It forces an ROI on the highest-gradient anatomical feature (often the dense cortical margin, radial tuberosity, or femoral condyle), computing "lesion" radiomics for healthy bone.
4. **Clinical Implication**: In Experiment 7 and Experiment 8, this caused Normal Bone scans to generate `cortical_disruption_index = 0.898` (higher than Osteosarcoma!), creating severe false-positive malignancy evidence that had to be neutralized by an ad-hoc clinical override rule.

---

## 5. Audit Conclusions & Summary

1. `CONFIRMED`: Handcrafted heuristic localization (`_auto_segment_lesion`) is almost entirely disconnected from clinician ground-truth tumor boundaries (Mean IoU 2.04%, Failure Rate 94.8%).
2. `CONFIRMED`: Grad-CAM++ provides superior spatial saliency to the heuristic segmenter, but CAM heatmaps without explicit bounding constraints cannot replace full supervised segmentation.
3. **Critical Empirical Takeaway**: In spite of 94.8% localization failure, the baseline classifier achieves 75.52% accuracy and 97.30% Osteosarcoma recall. This empirical paradox indicates that the multimodal classifier is *not* primarily powered by focal lesion radiomics, but by the deep convolutional backbone. This directly sets up the Phase 9 Ablation and Phase 7 Correlation investigations.
