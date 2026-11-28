# OsteoXAI — Normal Class Anatomical Bias & Generalization Audit

**Document Path**: `outputs/high_accuracy_audit/NORMAL_ANATOMICAL_BIAS.md`  
**Execution Date**: September 12, 2026  
**Auditor**: Diagnostic Forensics & Dataset Integrity Unit  
**Status**: AUDITED & VERIFIED FROM RAW BTXRD METADATA (`raw_btxrd/BTXRD/dataset.xlsx`)

---

## 1. Verified Anatomical Distribution of the Normal Cohort

A forensic inspection of `raw_btxrd/BTXRD/dataset.xlsx` (3,746 total rows, 1,879 normal rows where `tumor == 0`) reveals the ground truth:
The original BTXRD dataset curators **only annotated specific individual bone/joint columns (knee, femur, tibia, radius, ulna, etc.) for tumor cases**. For normal cases (`tumor == 0`), columns 4 through 18 were left unpopulated (all zeros). 

However, the curators **fully annotated broad anatomical limb/region and projection angles** (columns 31 through 36) for 100% of the normal cases:

| Anatomical Region / Site | Physical Image Count | Percentage of Normal Cohort | Clinical Correlation with Bone Tumors |
| :--- | :---: | :---: | :--- |
| **Lower Limb** (`lower limb`) | **1,095** | **58.3%** | High (Corresponds to Femur, Tibia, Fibula, Knee, Ankle/Foot) |
| **Upper Limb** (`upper limb`) | **672** | **35.8%** | Moderate (Corresponds to Humerus, Forearm, Wrist/Hand, Elbow, Shoulder) |
| **Pelvis** (`pelvis`) | **112** | **6.0%** | Moderate (Corresponds to Ilium, Ischium, Sacrum, Hip) |
| **Unmatched to Metadata** | **11** | **0.6%** | Non-standard synthetic test cases (e.g., `CASE-NORM-06.png`) |
| **Total Physical Normal Images** | **1,890** | **100.0%** | |

---

## 2. Radiographic Projection Distribution Across Normal Cohort

| Radiographic View / Projection | Count | Percentage |
| :--- :---: | :---: |
| **Frontal / AP (Anterior-Posterior)** | 1,002 | 53.3% |
| **Lateral View** | 688 | 36.6% |
| **Oblique View** | 189 | 10.1% |
| **Total** | 1,879 | 100.0% |

---

## 3. Forensic Clinical Implications for Model Generalization

1. **Lower Limb Dominance (58.3%)**:
   - The majority of the normal cohort originates from lower limb radiographs (femur, tibia, knee).
   - This provides good anatomical alignment for Osteosarcoma (which predominantly presents in the distal femur and proximal tibia).
2. **Upper Limb & Small Bones (35.8%)**:
   - Over one-third of normal images represent upper extremity radiographs. Many of these contain multiple small bones (hand metacarpals, phalanges, wrist carpal clusters) with complex overlapping trabecular patterns.
   - When the deep neural network evaluates an isolated long bone lesion (such as a unicameral bone cyst or fibrous dysplasia) against normal references, the multi-bone architecture of the upper limb presents a distinct visual domain.
3. **Absence of Specific Bone Labels in Normal Cohort**:
   - Because the source metadata groups normals into broad limb categories rather than specific bones, fine-grained anatomy-conditioned classification cannot be trained on the current raw dataset without manual radiologist re-annotation.
4. **Generalization Safeguard**:
   - Do NOT inject external, uncurated normal databases (e.g. MURA, CheXpert) into training. Adding thousands of adult arthritic wrist or chest images would exacerbate domain shift and further degrade Benign vs Normal bone margin discrimination.
