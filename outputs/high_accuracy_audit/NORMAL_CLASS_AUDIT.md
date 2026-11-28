# OsteoXAI — System & Repository Audit: NORMAL_CLASS_AUDIT.md
**Audit Execution Date**: 2026-09-12  
**Target Project**: `c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system`

---

## 1. Physical Normal Class Data Profile

* **Storage Location**: `dataset/normal_bone/`
* **Total Image Count**: **1,890 images**.
* **File Format**: PNG ($100\%$), 8-bit single-channel grayscale equivalent.
* **Resolution Range**: From $280 \times 400$ to $1200 \times 1600$; mean aspect ratio ($W/H$) is **0.7506** (predominantly vertical long bone radiographs).
* **Mean Pixel Intensity**: $0.2830 \pm 0.052$.
* **Mean Standard Deviation**: $0.2190 \pm 0.038$.
* **Mean Dark Air Fraction**: $0.245$ (substantial unattenuated background air around extremities).

---

## 2. Anatomical Distribution & Provenance

Inspection of the primary clinical catalog `raw_btxrd/BTXRD/dataset.xlsx`:
* **Anatomical Metadata Status**: **UNKNOWN (100% of Normal Cases)**.
  - In BTXRD, positive tumor cases received specific anatomical column tags (`femur`, `tibia`, `fibula`, `humerus`, `radius`, `ulna`, `hand`, `foot`, `hip bone`).
  - Conversely, control radiographs (`tumor == 0`, 1,879 cases) were left untagged across anatomical bone columns.
  - Qualitative visual inspection of the normal cohort confirms representation across:
    - Lower extremity: Distal femur, proximal tibia/fibula, ankle, foot.
    - Upper extremity: Humerus, radius/ulna, wrist, hand.
    - Pelvis and hip joints.
* **Per Rule #2 & Part C Directive**: Because individual bone anatomical tags are not officially encoded in the dataset metadata, they are scientifically classified as **UNKNOWN** rather than inventing artificial labels.

---

## 3. Normal Class Baseline Performance Metrics

Derived from the empirical evaluation of $N = 227$ stratified real clinical radiographs:

$$\text{Normal Recall (Sensitivity)} = \frac{\text{TP}_{\text{normal}}}{\text{TP}_{\text{normal}} + \text{FN}_{\text{normal}}} = \frac{52}{52 + 8} = \mathbf{86.67\%}$$

$$\text{Normal Specificity} = \frac{\text{TN}_{\text{normal}}}{\text{TN}_{\text{normal}} + \text{FP}_{\text{normal}}} = \frac{148}{148 + 19} = \mathbf{88.62\%}$$

$$\text{Normal False Positive Rate} = \frac{\text{FP}_{\text{normal}}}{\text{FP}_{\text{normal}} + \text{TN}_{\text{normal}}} = \frac{19}{19 + 148} = \mathbf{11.38\%}$$

* **Normal $\to$ Tumor Errors**: **8** (1 Osteosarcoma, 7 Benign Bone Lesions).
* **Tumor $\to$ Normal Errors**: **19** (1 Ewing's Sarcoma, 1 Chondrosarcoma, 17 Benign Bone Lesions).

---

## 4. Root Causes of Normal vs. Tumor Confusion

Detailed error analysis reveals four primary biomechanical and radiographic mechanisms causing confusion between Normal bone and bone tumors:

1. **Epiphyseal Physis & Growth Plates**:
   - Radiographs of pediatric or adolescent patients contain open radiolucent cartilaginous growth plates (e.g., distal femoral or proximal tibial physis).
   - The radiomics engine occasionally perceives these linear radiolucencies as focal osteolytic lesions, elevating the cortical disruption index and causing a false Benign Bone Lesion classification.
2. **Complex Articular Overlap & Tuberosities**:
   - Normal physiological prominences (greater/lesser trochanters, tibial tuberosities, radial styloids, overlapping carpal/tarsal bones) display localized sclerotic trabecular density.
   - Without adequate spatial context, the CNN features and texture metrics can misinterpret these normal architectural variations as sclerotic benign osteomas or osteochondromas.
3. **Subtle Geographic Margins in Benign Lesions**:
   - Latent benign bone lesions (e.g., small non-ossifying fibromas, inactive enchondromas, stable osteochondromas) preserve an intact cortex and exhibit sharp, sclerotic borders.
   - Their global radiomic signatures closely mirror healthy bone, leading the model to predict Normal Bone (accounting for the 17 Benign $\to$ Normal errors).
4. **Data Contamination (Cross-Class Duplicates)**:
   - The existence of identical images in both `benign_bone_lesion` and `normal_bone` (`IMG000591` vs `IMG003456`, and `IMG000707` vs `IMG003346`) creates a direct contradictory signal during gradient optimization.

---

## 5. Requirements for Normal Class Remediation

To achieve higher accuracy without fabricating labels or weakening tumor sensitivity:
1. **Purge Cross-Class Duplicates**: Remove contaminated duplicate pairs immediately.
2. **Dedicated Normal-vs-Lesion Objective**: Retrain the backbone and fusion classifier with an explicit two-stage loss formulation (Binary Normal vs. Lesion loss + Multi-class Subtype loss).
3. **Hard-Negative Mining on Normal**: Include difficult normal cases (open growth plates, complex joint projections) in the hard-negative training queue.
4. **Calibrated Physiological Gating**: Refine the operating threshold $\tau^*$ to optimize balanced accuracy across both Normal recall and Benign recall.
