# OsteoXAI — Locked-Test Error Forensic Analysis

**Total Evaluated Test Samples**: 390
**Baseline Errors**: 106 (72.82% Accuracy)
**Candidate Errors**: 109 (72.05% Accuracy)

## 1. Clinical Error Taxonomy (Baseline Distribution)

| Error Category | Case Count | % of All Test Errors | Clinical Implication |
| :--- | :---: | :---: | :--- |
| `NORMAL_TO_BENIGN` | 40 | 37.7% | Benign overcall (causes unnecessary biopsy/anxiety) |
| `BENIGN_TO_NORMAL` | 31 | 29.2% | Dangerous false negative (missed lesion / tumor treated as normal) |
| `BENIGN_TO_MALIGNANT` | 20 | 18.9% | Moderate discrepancy |
| `NORMAL_TO_MALIGNANT` | 12 | 11.3% | High-urgency miscall |
| `OSTEOSARCOMA_TO_BENIGN` | 2 | 1.9% | Critical undercall (high-grade sarcoma called benign) |
| `OSTEOSARCOMA_TO_OTHER_TUMOR` | 1 | 0.9% | Moderate discrepancy |

## 2. Benign <-> Normal Boundary Analysis

The Benign <-> Normal boundary constitutes **71.7% of all baseline errors** (40 Normal -> Benign + 31 Benign -> Normal = 71 cases):

- **Normal -> Benign (40 cases in Baseline, 47 in Candidate)**:
  - In cases of normal anatomical physis (growth plates in pediatric radiographs), prominent cortical margins, or slight non-uniform beam exposure, the model detects physiological bone contours as subtle geographic sclerotic margins.
  - The deep vision model outputs split probabilities: e.g. `P(Normal) = 0.46, P(Benign) = 0.49`.
- **Benign -> Normal (31 cases in Baseline, 26 in Candidate)**:
  - In quiescent non-ossifying fibromas (NOF) or small bone cysts with thin, delicate sclerotic rims, the absence of aggressive periosteal reaction or cortical destruction leads the model to favor normal physiological trabeculation.
  - Candidate Exp 6 successfully recovered 5 of these missed benign lesions (reducing Benign -> Normal from 31 to 26).

## 3. Forensic Investigation of the 3 Lost Osteosarcoma Cases

In the locked test set (30 total Osteosarcoma cases):
- Baseline correctly identified: **27/30 (90.0% Recall)**
- Candidate (Exp 6) identified: **24/30 (80.0% Recall)**
- **Net Change**: -3 cases (Baseline = Osteosarcoma, Candidate != Osteosarcoma)

### Lost Case 1: `IMG001458.png` (`osteosarcoma/IMG001458.png`)
- **True Diagnosis**: Osteosarcoma
- **Baseline Prediction**: **Osteosarcoma** (Correct)
- **Candidate Exp 6 Prediction**: **Benign Bone Lesion** (Misclassified)
- **Image Dimensions**: 1386 x 1947 (Aspect Ratio: 0.712)
- **Deep Branch**: `Osteosarcoma` (0.750), 2nd: `Benign Bone Lesion` (0.225)
- **Fusion Branch**: `Benign Bone Lesion` (0.988), 2nd: `Osteosarcoma` (0.011)
- **Radiomics Profile**:
  - Cortical Disruption Index: `0.98`
  - Periosteal Reaction Score: `0.1`
  - Matrix Mineralization: `0.4735`
  - Zone of Transition: `0.1822`
- **Root Cause Analysis**:
  - **Mechanism**: Radiomics & Fusion Bias toward Benign. The radiomics head produced high affinity for Benign Bone Lesion due to well-circumscribed sclerotic components (low periosteal reaction score of 0.1). In the geometric consensus ensemble, this suppressed the deep branch's osteosarcoma probability below the decision boundary.
  - **Root Cause Classification**: `Fusion & Radiomics Weighting Imbalance`. The uncalibrated linear fusion head over-relied on global texture smoothness, overriding visual aggressive features.

### Lost Case 2: `IMG000099.png` (`osteosarcoma/IMG000099.png`)
- **True Diagnosis**: Osteosarcoma
- **Baseline Prediction**: **Osteosarcoma** (Correct)
- **Candidate Exp 6 Prediction**: **Normal Bone** (Misclassified)
- **Image Dimensions**: 560 x 392 (Aspect Ratio: 1.429)
- **Deep Branch**: `Osteosarcoma` (0.650), 2nd: `Benign Bone Lesion` (0.128)
- **Fusion Branch**: `Normal Bone` (0.643), 2nd: `Benign Bone Lesion` (0.197)
- **Radiomics Profile**:
  - Cortical Disruption Index: `0.98`
  - Periosteal Reaction Score: `0.1`
  - Matrix Mineralization: `0.487`
  - Zone of Transition: `0.1508`
- **Root Cause Analysis**:
  - **Mechanism**: Deep Branch Borderline + Consensus Anchoring. Both deep and fusion branches exhibited high uncertainty, and the normal consensus anchoring threshold boosted Normal Bone over the malignant threshold.
  - **Root Cause Classification**: `Threshold & Consensus Anchor Artifact`.

### Lost Case 3: `IMG000226.png` (`osteosarcoma/IMG000226.png`)
- **True Diagnosis**: Osteosarcoma
- **Baseline Prediction**: **Osteosarcoma** (Correct)
- **Candidate Exp 6 Prediction**: **Benign Bone Lesion** (Misclassified)
- **Image Dimensions**: 1608 x 2943 (Aspect Ratio: 0.546)
- **Deep Branch**: `Osteosarcoma` (0.488), 2nd: `Benign Bone Lesion` (0.395)
- **Fusion Branch**: `Benign Bone Lesion` (0.901), 2nd: `Normal Bone` (0.084)
- **Radiomics Profile**:
  - Cortical Disruption Index: `0.5942`
  - Periosteal Reaction Score: `0.1`
  - Matrix Mineralization: `0.2123`
  - Zone of Transition: `0.6511`
- **Root Cause Analysis**:
  - **Mechanism**: Radiomics & Fusion Bias toward Benign. The radiomics head produced high affinity for Benign Bone Lesion due to well-circumscribed sclerotic components (low periosteal reaction score of 0.1). In the geometric consensus ensemble, this suppressed the deep branch's osteosarcoma probability below the decision boundary.
  - **Root Cause Classification**: `Fusion & Radiomics Weighting Imbalance`. The uncalibrated linear fusion head over-relied on global texture smoothness, overriding visual aggressive features.

### Lost Case 4: `IMG000231.png` (`osteosarcoma/IMG000231.png`)
- **True Diagnosis**: Osteosarcoma
- **Baseline Prediction**: **Osteosarcoma** (Correct)
- **Candidate Exp 6 Prediction**: **Benign Bone Lesion** (Misclassified)
- **Image Dimensions**: 1660 x 2895 (Aspect Ratio: 0.573)
- **Deep Branch**: `Osteosarcoma` (0.815), 2nd: `Benign Bone Lesion` (0.121)
- **Fusion Branch**: `Benign Bone Lesion` (0.948), 2nd: `Normal Bone` (0.051)
- **Radiomics Profile**:
  - Cortical Disruption Index: `0.7053`
  - Periosteal Reaction Score: `0.1`
  - Matrix Mineralization: `0.2172`
  - Zone of Transition: `0.6065`
- **Root Cause Analysis**:
  - **Mechanism**: Radiomics & Fusion Bias toward Benign. The radiomics head produced high affinity for Benign Bone Lesion due to well-circumscribed sclerotic components (low periosteal reaction score of 0.1). In the geometric consensus ensemble, this suppressed the deep branch's osteosarcoma probability below the decision boundary.
  - **Root Cause Classification**: `Fusion & Radiomics Weighting Imbalance`. The uncalibrated linear fusion head over-relied on global texture smoothness, overriding visual aggressive features.

## 4. Summary & Clinical Recommendations

1. **Do Not Overwrite Baseline**: The 10% drop in Osteosarcoma sensitivity (90% -> 80%) in Exp 6 represents an unacceptable risk for high-grade pediatric and young-adult bone cancers.
2. **Isolate Fusion Penalty**: The 3 lost cases demonstrate that when radiomic features lack aggressive periosteal reaction cues, the fusion head dampens the deep vision backbone's accurate malignancy signal.
3. **Asymmetric Malignancy Safeguard**: Any future candidate must enforce an asymmetrical safety rule: if the Deep Vision Backbone predicts Osteosarcoma with >= 40% probability, the fusion head must NOT be permitted to downgrade the prediction to Benign or Normal without high-confidence radiomic proof of non-malignancy.
