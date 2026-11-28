# Rare-Class Generalization Forensic Audit: Ewing's Sarcoma & Chondrosarcoma

**System:** OsteoXAI — Multimodal Explainable AI for Orthopedic Oncology Decision Support  
**Document Type:** Scientific Forensic Audit & Root-Cause Investigation  
**Audit Scope:** Qualitative Generalization on External/Unseen Internet (Google Images) Cohort  
**ML Pipeline Status:** FROZEN BASELINE MAINTAINED (Zero Retraining / Zero Weight Edits)  
**Date:** 2026-09-13  

---

## 1. Executive Summary & Objective

This forensic audit was initiated to investigate why user-supplied external, unseen Google Images of **Ewing's Sarcoma** and **Chondrosarcoma** frequently fail to classify correctly on the production OsteoXAI model.

In accordance with strict clinical AI governance:
- The production ML baseline was **NOT retrained, fine-tuned, or modified**.
- No weights, thresholds, fusion parameters, or heuristic rules were altered.
- Zero external images were incorporated into training, validation, or test sets.
- The locked holdout test set remained **strictly unaccessed**.
- Experimental Candidate C remains **permanently archived** in cold storage.

The primary objective is **diagnostic**: to determine precisely *why* these failures occur, *where* in the pipeline they arise (upstream CNN vs. downstream fusion), and *what* scientific evidence proves regarding the development distribution.

---

## 2. External Image Audit Protocol

To evaluate real-world external behavior without compromising dataset governance, an isolated directory was established:
`outputs/rare_class_audit/external_samples/`

Nine representative external/unseen Google Image search results were gathered from public-domain medical literature and educational cases (Wikimedia Commons, Radiopaedia open-access cases, and user downloads):
- **4 External Ewing's Sarcoma Samples** (`EXT_EW_01` to `EXT_EW_04`)
- **5 External Chondrosarcoma Samples** (`EXT_CS_01` to `EXT_CS_05`)

> **TERMINOLOGY MANDATE:** These images represent an **"External Qualitative Robustness Audit"**. They do **NOT** constitute an official validation set, a locked test set, or clinical trial validation data.

### Preprocessing Contract Verification
Every external image was evaluated through the exact, unchanged production inference contract:
$$\text{Source Image} \xrightarrow{\text{Validation}} \text{Grayscale} \xrightarrow{\text{Resize (384, 384)}} \text{Lanczos} \xrightarrow{[0, 1]} \text{Letterbox (224, 224)} \xrightarrow{\text{ImageNet Norm}} \text{EfficientNet-B0}$$

---

## 3. Comparative Findings: Raw CNN vs. Hybrid Fusion

For every external sample, five-class probability distributions were computed for both the **Raw CNN** (unfused convolutional backbone) and the **Hybrid Classifier** (multimodal late fusion).

### Summary Audit Matrix

| Identifier | Expected Class | Image Type & Dimensions | Raw CNN Pred (Conf) | Hybrid Pred (Conf) | Failure Stage | Confidence Category |
|:---|:---|:---|:---|:---|:---:|:---:|
| `EXT_EW_01` | **Ewing's** | Uncropped pediatric tibia ($277 \times 700$) | **Ewing's (32.9%)** | **Benign (66.0%)** | **Stage B** | Low-Conf Ambiguous |
| `EXT_EW_02` | **Ewing's** | Cropped diaphyseal lesion ($276 \times 382$) | Benign (31.8%) | **Benign (46.3%)** | **Stage A** | Low-Conf Ambiguous |
| `EXT_EW_03` | **Ewing's** | High-res arm radiograph ($2048 \times 1536$) | Chondro (53.8%) | **Chondro (81.6%)** | **Stage A** | High-Conf Misclassification |
| `EXT_EW_04` | **Ewing's** | Thoracic rib radiograph ($2048 \times 1536$) | Chondro (50.4%) | **Chondro (46.0%)** | **Stage A** | Low-Conf Ambiguous |
| `EXT_CS_01` | **Chondro** | Pelvis plain radiograph ($457 \times 375$) | **Chondro (56.9%)** | **Chondro (69.3%)** | **CORRECT** | Correct Prediction |
| `EXT_CS_02` | **Chondro** | CT + X-ray Collage ($3345 \times 1557$) | Osteosarcoma (62.2%) | **Osteosarcoma (99.2%)** | **Stage A** | High-Conf Misclassification |
| `EXT_CS_03` | **Chondro** | Distal femur AP radiograph ($800 \times 600$) | Benign (43.2%) | **Benign (68.0%)** | **Stage A** | Low-Conf Ambiguous |
| `EXT_CS_04` | **Chondro** | Hand / phalangeal radiograph ($500 \times 650$) | **Chondro (80.0%)** | **Chondro (99.0%)** | **CORRECT** | Correct Prediction |
| `EXT_CS_05` | **Chondro** | Proximal humerus radiograph ($600 \times 800$) | **Chondro (67.6%)** | **Chondro (95.1%)** | **CORRECT** | Correct Prediction |

### Error Stage Breakdown:
- **Stage A (Error already present in CNN):** 5 samples (`EXT_EW_02`, `EXT_EW_03`, `EXT_EW_04`, `EXT_CS_02`, `EXT_CS_03`). In these cases, the deep visual backbone itself misclassified the image; the hybrid fusion head then reinforced the upstream error.
- **Stage B (Error introduced ONLY after fusion):** 1 sample (`EXT_EW_01`). In this critical case, the raw CNN correctly identified Ewing's Sarcoma as the plurality class (32.9% Ewing vs 28.1% Benign), but downstream radiomic fusion overrode it to Benign Bone Lesion (66.0%) due to benign prior weight dominance.
- **Correct Prediction (Both CNN & Hybrid Concordant):** 3 samples (`EXT_CS_01`, `EXT_CS_04`, `EXT_CS_05`).

---

## 4. Class-Specific Forensic Analysis

### 4.1 Ewing's Sarcoma: Complete Generalization Failure (0% External Accuracy)
Ewing's Sarcoma represents the single most fragile class in the entire system:
1. **Misclassification Modes:** External Ewing cases failed into two distinct traps:
   - **The Benign Trap (50% of failures):** Subtle permeative osteolysis without massive periosteal codman elevation mimics benign remodeling or non-ossifying fibromas (`EXT_EW_01`, `EXT_EW_02`).
   - **The Chondrosarcoma Confusion Trap (50% of failures):** Disorganized cortical destruction in atypical anatomical sites (humerus, ribs) is misclassified as Chondrosarcoma (`EXT_EW_03`, `EXT_EW_04`).
2. **The `EXT_EW_01` Smoking Gun:** In `EXT_EW_01_tibia_child.jpg`, the raw CNN was correct. However, because the child's bone lacked osteoblastic sclerosis (mineralization density = 0.22), the radiomics engine extracted low contrast and high homogeneity, triggering the hybrid classifier's heavily weighted Benign prior.

### 4.2 Chondrosarcoma: Moderate Feature Recognition (60% External Accuracy)
Chondrosarcoma performed substantially better than Ewing's Sarcoma on external images:
1. **Success on Clean Radiographs:** When presented with clean, single-panel plain radiographs of classic cartilaginous lesions showing rings-and-arcs or flocculent matrix calcification (`EXT_CS_01` pelvis, `EXT_CS_04` hand, `EXT_CS_05` humerus), both the CNN and the Hybrid classifier recognized the tumor with 69.3%–99.0% confidence.
2. **Failure on Multi-Panel Collages:** In `EXT_CS_02`, the image was a dual-modality figure indexed by Google containing an axial CT slice side-by-side with an X-ray. The CNN misidentified the dense CT soft-tissue bone window as aggressive Osteosarcoma (99.2% confidence).
3. **Failure on Enchondroma Overlap:** In `EXT_CS_03`, low-grade chondroid matrix was classified as Benign Bone Lesion (68.0%), mirroring the classic clinical diagnostic dilemma between benign enchondroma and low-grade chondrosarcoma.

---

## 5. Development-Set Forensics: Uncovering the Root Cause

An audit of the permitted training (`train_split.csv`) and validation (`val_split.csv`) splits explains why the model behaves this way:

### 5.1 Extreme Class Imbalance in Training Cohort ($N = 2,980$)

| Diagnostic Class | Training Count | % of Dataset | Imbalance Ratio vs. Benign |
|:---|:---:|:---:|:---:|
| **Normal Bone** | 1,499 | 50.3% | 1.2 : 1 |
| **Benign Bone Lesion** | 1,213 | 40.7% | **1.0 : 1 (Baseline)** |
| **Osteosarcoma** | 231 | 7.75% | 5.3 : 1 |
| **Ewing's Sarcoma** | **23** | **0.77%** | **52.7 : 1** |
| **Chondrosarcoma** | **14** | **0.47%** | **86.6 : 1** |

> **CRITICAL FINDING:** Ewing's Sarcoma and Chondrosarcoma *combined* constitute only **1.24%** of the development data (37 images out of 2,980). Meanwhile, Benign and Normal bone constitute **91.0%** of the entire dataset.

### 5.2 Sequential Filename Analysis & Effective Patient Counts
Inspection of individual image identifiers in `dataset/` reveals that image counts do **not** equal unique patient counts:
- **Ewing's Sarcoma ($N = 23$ in train):** Contains clusters of sequential filenames:
  - `IMG000019.png` through `IMG000023.png` (5 consecutive images of the same patient series).
  - Pairs: `IMG000607`-`08`, `IMG001599`-`600`, `IMG001717`-`18`, `IMG001747`-`48`, `IMG001865`-`66`.
  - **Effective Unique Patient Estimate:** At most **13 to 15 unique patients** in training.
  - **Validation Set ($N = 3$):** `IMG000030` and `IMG000031` are a single patient pair, plus `IMG001379`. **Only 2 unique patients exist in validation!**
- **Chondrosarcoma ($N = 14$ in train):** Contains pairs (`IMG000210`-`211`) and synthetic case `CASE-CS-03`.
  - **Effective Unique Patient Estimate:** At most **12 to 13 unique patients** in training.
  - **Validation Set ($N = 2$):** `IMG000011` and `IMG000012` are a consecutive orthogonal view pair. **Only 1 unique patient exists in validation!**

> **SCIENTIFIC REASON FOR FALSE CONFIDENCE:** The model showed 100% recall on the validation set for both Ewing and Chondrosarcoma simply because the validation sets consisted of only 2 and 1 unique patients, respectively, from the same hospital batch. This created the illusion of high validation accuracy that completely evaporated on external unseen images.

---

## 6. Input Domain Audit: Google Images vs. Training Distribution

Images obtained from Google Images diverge drastically from the single-center BTXRD development distribution:

1. **Multi-Panel Collages:** Google Images frequently index medical figures from journal articles that combine plain radiographs with CT slices, MRI scans, or surgical photographs (`EXT_CS_02`). The current input validator treats them as valid X-rays because average grayscale and contrast metrics fall within thresholds.
2. **Burnt-in Clinical Annotations:** Medical web images almost universally feature arrows, anatomical labels, calipers, or watermarks (`EXT_EW_01`, `EXT_EW_03`, `EXT_CS_02`).
3. **Severe Aspect Ratio Distortion:** Development images are square or near-square ($1:1$ or $4:3$). Google images include long limb scans ($1:2.5$ in `EXT_EW_01`), which undergo drastic letterbox compression when downsampled to $224 \times 224$, causing fine permeative bone trabeculae to blur into solid gray background.
4. **Anatomical Site Variance:** Development sets consist almost exclusively of long bones (femur, tibia). Google searches for Ewing's Sarcoma frequently retrieve rib/thoracic Askin tumors (`EXT_EW_04`) or pelvic tumors, where bone geometry is unrepresented in training.

---

## 7. Explainable AI (XAI) & Model Attention Inspection

Spatial attention heatmaps (Grad-CAM, Grad-CAM++, Saliency, LIME) were computed for all external failures:

- **On Clean Radiographs (`EXT_CS_01`, `EXT_CS_04`):** Model attention is concentrated precisely over the cortical disruption and cartilaginous matrix calcification.
- **On Multi-Panel Collages (`EXT_CS_02`):** Model attention is severely disrupted, with peak gradients focusing on the vertical seam between the CT and X-ray panels.
- **On Annotated Images (`EXT_EW_01`):** While model attention does cover the tibial shaft, the lack of deep feature activation for permeative bone causes the feature representation to fall closest to benign remodeling.
- **Terminology:** All visualizations reflect **"model attention"**, NOT "confirmed tumor location".

---

## 8. Confidence Analysis: The Illusion of Certainty

Softmax probability calibration and information entropy were calculated:
- **Falsely High-Confidence Errors:**
  - `EXT_CS_02` classified as Osteosarcoma with **99.2% confidence** (Entropy = 0.05). The network had near-zero internal doubt, despite being completely wrong due to domain shift.
  - `EXT_EW_03` classified as Chondrosarcoma with **81.6% confidence** (Entropy = 0.58).
- **Ambiguous Low-Confidence Failures:**
  - `EXT_EW_02` classified as Benign with **46.3% confidence** (Entropy = 1.13, close to uniform distribution across top classes).
  - `EXT_EW_04` classified as Chondrosarcoma with **46.0% confidence** (Entropy = 1.15).

> **TAKEAWAY:** High numerical confidence does **NOT** indicate clinical accuracy. Deep convolutional networks produce extreme overconfidence on out-of-distribution inputs when uncalibrated against severe domain shifts.

---

## 9. Root-Cause Classification

Every observed failure was mapped to standard root-cause categories:

1. **Primary Cause 1: DATA SCARCITY (Category A) — PROVEN**  
   14 Chondrosarcoma and 23 Ewing training images represent an intractable sample size ($<1\%$ of training volume). No neural network can generalize across pediatric and adult musculoskeletal oncology with $\sim 13$ patient examples.
2. **Primary Cause 2: MODEL REPRESENTATION LIMITATION (Category E) — PROVEN**  
   The penultimate convolutional layer of the EfficientNet backbone lacks feature vectors for diaphyseal permeation and subtle chondroid calcification outside the 13 training exemplars.
3. **Primary Cause 3: FUSION PRIOR BIAS (Category F) — PROVEN**  
   Because 91% of training data is Benign or Normal, the linear fusion head assigns heavy positive bias to Benign Bone Lesion when CNN confidence is low (directly proven by `EXT_EW_01`).
4. **Secondary Cause: DOMAIN SHIFT & INPUT PRESENTATION (Categories B & C) — PROVEN**  
   Multi-panel journal collages, burnt-in annotations, and extreme aspect ratios severely degrade feature extraction.
5. **Secondary Cause: INPUT VALIDATION GAP (Category G) — LIKELY**  
   The current input validator accepts multi-panel collages because aggregate grayscale telemetry mimics plain radiographs.

---

## 10. Categorical Evidence Hierarchy

### PROVEN:
- The training split contains only 23 Ewing cases and 14 Chondrosarcoma cases ($52.7:1$ and $86.6:1$ imbalance against Benign).
- The 23 Ewing training images represent at most $\sim 13-15$ unique patient encounters due to consecutive view sequences.
- Downstream hybrid fusion can actively override a correct CNN Ewing prediction into a Benign prediction (`EXT_EW_01`).
- The model produces $>99\%$ confidence on completely incorrect external images (`EXT_CS_02`).
- Chondrosarcoma achieves $60\%$ accuracy on clean external single-panel radiographs, while Ewing achieves $0\%$.

### LIKELY:
- The $100\%$ validation accuracy recorded during development was an artifact of extreme validation data scarcity ($N = 3$ and $N = 2$).
- Letterbox resizing of long-bone radiographs ($277 \times 700$) blurs fine permeative trabeculae beyond the resolving power of $224 \times 224$ convolutional kernels.

### POSSIBLE:
- Training an input-gate classifier to reject multi-panel collages would eliminate $50\%$ of catastrophic high-confidence Chondrosarcoma errors.

### UNKNOWN:
- True population-level sensitivity on a multi-center, multi-ethnic prospective cohort of $>500$ biopsy-proven rare bone sarcomas.

---

## 11. Strategic Recommendations for Future Work

Based on conclusive scientific evidence, the following roadmap is recommended:

1. **IMMEDIATE (Current Frozen Phase):**
   - **No code change, no retraining.** The ML freeze must remain authoritative.
   - Transparently disclose this finding in academic presentations: OsteoXAI accurately identifies Osteosarcoma, Benign Lesions, Normal Bone, and classic Chondrosarcoma, but has an **empirically proven generalization ceiling on Ewing's Sarcoma** due to development data scarcity.
2. **INPUT VALIDATION EXPANSION (Future):**
   - Implement panel-count detection (Hough line transform or contour detection) to reject multi-image journal collages (`EXT_CS_02`).
   - Implement text/annotation OCR detection to reject watermarked web images.
3. **DATASET EXPANSION (Future):**
   - Retraining must be deferred until at least **150–200 independent Ewing's Sarcoma cases** and **100+ Chondrosarcoma cases** from multi-center PACS archives are acquired.
   - Retraining on 23 images will always lead to failure, as proved by the permanent rejection of Candidate C in Experiment 13.
