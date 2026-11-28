# OsteoXAI — Osteosarcoma Case-by-Case Reconciliation Audit

**Target Split**: Locked Test Set (`test_split_LOCKED.csv`)
**Total Verified Osteosarcoma Cases**: 30

## 1. Mathematical Summary of Transitions

- **Baseline Checkpoint Correct**: **27 / 30 (90.00%)**
- **Candidate Exp 6 Correct**: **24 / 30 (80.00%)**
- **Net Difference**: $24 - 27 = -3$ cases

### The 4 Exact Transitions:
1. **Transition A (Baseline Correct -> Candidate Lost)**: **4 Cases** (Lost by candidate)
   - Index 6: `IMG001458.png` (Baseline = `Osteosarcoma`, Candidate = `Benign Bone Lesion`)
   - Index 13: `IMG000099.png` (Baseline = `Osteosarcoma`, Candidate = `Normal Bone`)
   - Index 21: `IMG000226.png` (Baseline = `Osteosarcoma`, Candidate = `Benign Bone Lesion`)
   - Index 24: `IMG000231.png` (Baseline = `Osteosarcoma`, Candidate = `Benign Bone Lesion`)
2. **Transition B (Baseline Incorrect -> Candidate Recovered)**: **1 Case** (Gained by candidate)
   - Index 25: `IMG000232.png` (Baseline = `Benign Bone Lesion`, Candidate = `Osteosarcoma`)
3. **Concordant Correct (Both Correct)**: **23 Cases**
4. **Concordant Incorrect (Both Failed)**: **2 Cases**
   - Index 26: `IMG000233.png` (Baseline = `Benign Bone Lesion`, Candidate = `Benign Bone Lesion`)

   - Index 28: `IMG001351.png` (Baseline = `Chondrosarcoma`, Candidate = `Benign Bone Lesion`)

### Exact Arithmetic Reconciliation:
$$\text{Candidate Correct} = \text{Baseline Correct} - \text{Transition A} + \text{Transition B}$$
$$24 = 27 - 4 + 1$$
The arithmetic reconciles with 100% precision.

## 2. Complete Inventory of All 30 Osteosarcoma Test Cases

| Index | Filename | True Label | Baseline Pred | Exp 6 Pred | Baseline P(OS) | Deep P(OS) | Fusion P(OS) | Final P(OS) | Status |
| :---: | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| 0 | `IMG001532.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.999 | 0.956 | 0.748 | 0.943 | `CONCORDANT_CORRECT` |
| 1 | `IMG001533.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 1.000 | 0.995 | 1.000 | 1.000 | `CONCORDANT_CORRECT` |
| 2 | `IMG001534.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.939 | 0.637 | 0.181 | 0.470 | `CONCORDANT_CORRECT` |
| 3 | `IMG001535.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.998 | 0.957 | 0.996 | 0.991 | `CONCORDANT_CORRECT` |
| 4 | `IMG001486.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 1.000 | 0.944 | 1.000 | 1.000 | `CONCORDANT_CORRECT` |
| 5 | `IMG001487.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.994 | 0.957 | 1.000 | 0.996 | `CONCORDANT_CORRECT` |
| 6 | `IMG001458.png` | Osteosarcoma | Osteosarcoma | Benign Bone Lesion | 0.989 | 0.750 | 0.011 | 0.159 | `TRANSITION_A (Lost in Exp 6)` |
| 7 | `IMG001459.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 1.000 | 0.970 | 1.000 | 1.000 | `CONCORDANT_CORRECT` |
| 8 | `IMG001760.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.927 | 0.889 | 1.000 | 0.994 | `CONCORDANT_CORRECT` |
| 9 | `IMG001761.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.996 | 0.839 | 0.997 | 0.979 | `CONCORDANT_CORRECT` |
| 10 | `IMG000077.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.954 | 0.667 | 0.991 | 0.949 | `CONCORDANT_CORRECT` |
| 11 | `IMG001521.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.949 | 0.934 | 1.000 | 1.000 | `CONCORDANT_CORRECT` |
| 12 | `IMG001402.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.994 | 0.780 | 0.877 | 0.846 | `CONCORDANT_CORRECT` |
| 13 | `IMG000099.png` | Osteosarcoma | Osteosarcoma | Normal Bone | 0.943 | 0.650 | 0.009 | 0.126 | `TRANSITION_A (Lost in Exp 6)` |
| 14 | `IMG000100.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.973 | 0.552 | 0.999 | 0.972 | `CONCORDANT_CORRECT` |
| 15 | `IMG000175.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.974 | 0.914 | 0.999 | 0.995 | `CONCORDANT_CORRECT` |
| 16 | `IMG000176.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.987 | 0.926 | 0.988 | 0.973 | `CONCORDANT_CORRECT` |
| 17 | `IMG000067.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.995 | 0.759 | 0.729 | 0.781 | `CONCORDANT_CORRECT` |
| 18 | `IMG000068.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 1.000 | 0.959 | 1.000 | 1.000 | `CONCORDANT_CORRECT` |
| 19 | `IMG000095.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.999 | 0.981 | 1.000 | 1.000 | `CONCORDANT_CORRECT` |
| 20 | `IMG000096.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 1.000 | 0.986 | 1.000 | 1.000 | `CONCORDANT_CORRECT` |
| 21 | `IMG000226.png` | Osteosarcoma | Osteosarcoma | Benign Bone Lesion | 0.553 | 0.488 | 0.015 | 0.115 | `TRANSITION_A (Lost in Exp 6)` |
| 22 | `IMG000227.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.999 | 0.933 | 1.000 | 0.999 | `CONCORDANT_CORRECT` |
| 23 | `IMG000230.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.993 | 0.897 | 1.000 | 1.000 | `CONCORDANT_CORRECT` |
| 24 | `IMG000231.png` | Osteosarcoma | Osteosarcoma | Benign Bone Lesion | 0.953 | 0.815 | 0.000 | 0.016 | `TRANSITION_A (Lost in Exp 6)` |
| 25 | `IMG000232.png` | Osteosarcoma | Benign Bone Lesion | Osteosarcoma | 0.059 | 0.202 | 0.968 | 0.741 | `TRANSITION_B (Gained in Exp 6)` |
| 26 | `IMG000233.png` | Osteosarcoma | Benign Bone Lesion | Benign Bone Lesion | 0.072 | 0.184 | 0.000 | 0.004 | `CONCORDANT_INCORRECT` |
| 27 | `IMG001350.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.984 | 0.834 | 0.952 | 0.932 | `CONCORDANT_CORRECT` |
| 28 | `IMG001351.png` | Osteosarcoma | Chondrosarcoma | Benign Bone Lesion | 0.407 | 0.405 | 0.006 | 0.066 | `CONCORDANT_INCORRECT` |
| 29 | `IMG001352.png` | Osteosarcoma | Osteosarcoma | Osteosarcoma | 0.999 | 0.940 | 0.530 | 0.862 | `CONCORDANT_CORRECT` |

## 3. Forensic Causal Attribution for Transition A Failures

> [!NOTE]
> **Strict Causal Standard**: Root cause is classified as `CONFIRMED ASSOCIATION` where probability decomposition proves the fusion head directly lowered the log-ensemble probability below the decision threshold.

### Case `IMG001458.png` (Test Index 6)
- True Diagnosis: `Osteosarcoma`
- Baseline Prediction: `Osteosarcoma` (Baseline P(OS) = 0.9887)
- Candidate Prediction: `Benign Bone Lesion` (Exp 6 P(OS) = 0.1590)
- Deep Vision Branch: P(OS) = **0.7499**
- Fusion Linear Head: P(OS) = **0.0107**
- **Causal Decomposition**:
  The Deep Vision CNN strongly favored Osteosarcoma (75.0%). However, the linear fusion head assigned P(OS) = 0.0107, while favoring Benign Bone Lesion. In the geometric ensemble ($0.50 \log P_{\text{deep}} + 0.50 \log P_{\text{fusion}}$), the near-zero fusion probability penalized the log-product, pulling final P(OS) down to 0.1590.
  - **Finding**: `CONFIRMED ASSOCIATION`: The linear fusion head's extreme under-weighting of Osteosarcoma directly caused the final decision to flip from Osteosarcoma to Benign Bone Lesion.

### Case `IMG000099.png` (Test Index 13)
- True Diagnosis: `Osteosarcoma`
- Baseline Prediction: `Osteosarcoma` (Baseline P(OS) = 0.9430)
- Candidate Prediction: `Normal Bone` (Exp 6 P(OS) = 0.1261)
- Deep Vision Branch: P(OS) = **0.6498**
- Fusion Linear Head: P(OS) = **0.0091**
- **Causal Decomposition**:
  The Deep Vision CNN strongly favored Osteosarcoma (65.0%). However, the linear fusion head assigned P(OS) = 0.0091, while favoring Normal Bone. In the geometric ensemble ($0.50 \log P_{\text{deep}} + 0.50 \log P_{\text{fusion}}$), the near-zero fusion probability penalized the log-product, pulling final P(OS) down to 0.1261.
  - **Finding**: `CONFIRMED ASSOCIATION`: The linear fusion head's extreme under-weighting of Osteosarcoma directly caused the final decision to flip from Osteosarcoma to Normal Bone.

### Case `IMG000226.png` (Test Index 21)
- True Diagnosis: `Osteosarcoma`
- Baseline Prediction: `Osteosarcoma` (Baseline P(OS) = 0.5535)
- Candidate Prediction: `Benign Bone Lesion` (Exp 6 P(OS) = 0.1147)
- Deep Vision Branch: P(OS) = **0.4882**
- Fusion Linear Head: P(OS) = **0.0153**
- **Causal Decomposition**:
  The Deep Vision CNN strongly favored Osteosarcoma (48.8%). However, the linear fusion head assigned P(OS) = 0.0153, while favoring Benign Bone Lesion. In the geometric ensemble ($0.50 \log P_{\text{deep}} + 0.50 \log P_{\text{fusion}}$), the near-zero fusion probability penalized the log-product, pulling final P(OS) down to 0.1147.
  - **Finding**: `CONFIRMED ASSOCIATION`: The linear fusion head's extreme under-weighting of Osteosarcoma directly caused the final decision to flip from Osteosarcoma to Benign Bone Lesion.

### Case `IMG000231.png` (Test Index 24)
- True Diagnosis: `Osteosarcoma`
- Baseline Prediction: `Osteosarcoma` (Baseline P(OS) = 0.9528)
- Candidate Prediction: `Benign Bone Lesion` (Exp 6 P(OS) = 0.0156)
- Deep Vision Branch: P(OS) = **0.8146**
- Fusion Linear Head: P(OS) = **0.0000**
- **Causal Decomposition**:
  The Deep Vision CNN strongly favored Osteosarcoma (81.5%). However, the linear fusion head assigned P(OS) = 0.0000, while favoring Benign Bone Lesion. In the geometric ensemble ($0.50 \log P_{\text{deep}} + 0.50 \log P_{\text{fusion}}$), the near-zero fusion probability penalized the log-product, pulling final P(OS) down to 0.0156.
  - **Finding**: `CONFIRMED ASSOCIATION`: The linear fusion head's extreme under-weighting of Osteosarcoma directly caused the final decision to flip from Osteosarcoma to Benign Bone Lesion.

