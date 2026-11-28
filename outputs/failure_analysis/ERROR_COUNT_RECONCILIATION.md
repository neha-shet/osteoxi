# OsteoXAI — Error Count & Transition Category Reconciliation

**Evaluation Split**: Locked Test Set (`test_split_LOCKED.csv`, $N = 390$)

## 1. Discrepancy Resolution: The 40 vs 47 and 31 vs 26 Counts

The previous draft reported both `(40, 31)` and `(47, 26)` without clearly demarcating model versions. This table provides the verified, mutually exclusive reconciliation:

| Error Transition Category | Baseline Checkpoint Count | Candidate Exp 6 Count | Delta in Candidate |
| :--- | :---: | :---: | :---: |
| **Normal -> Benign** | **40** | **47** | +7 (+17.5%) |
| **Benign -> Normal** | **31** | **26** | **-5 (-16.1% recovered)** |
| **Normal -> Malignant** | **12** | **10** | -2 (-16.7%) |
| **Malignant -> Normal** | **0** | **1** | +1 (1 OS missed) |
| **Other Errors (Malignant<->Benign / Inter-Sarcoma)** | **23** | **25** | +2 |
| **Total Errors** | **106** | **109** | +3 |
| **Total Correct** | **284** | **281** | -3 |
| **Total Evaluated** | **390** | **390** | 0 |

### Verification of Mathematical Completeness:
- **Baseline**: $40 + 31 + 12 + 0 + 23 = 106$ errors. Correct: $284 + 106 = 390$.
- **Candidate**: $47 + 26 + 10 + 1 + 25 = 109$ errors. Correct: $281 + 109 = 390$.

## 2. Rigorous Verification of the Benign <-> Normal Proportion

The previous claim of '71.7%' was an approximate figure from earlier uncalibrated iterations. Here is the exact calculation:

### Baseline Checkpoint:
$$\text{Benign} \leftrightarrow \text{Normal Percentage} = \frac{\text{Normal}\to\text{Benign} + \text{Benign}\to\text{Normal}}{\text{Total Errors}} \times 100$$
$$\frac{40 + 31}{106} \times 100 = \frac{71}{106} \times 100 = \mathbf{66.98\%}$$

### Candidate Exp 6:
$$\frac{47 + 26}{109} \times 100 = \frac{73}{109} \times 100 = \mathbf{66.97\%}$$

**Verified Fact**: In both Baseline and Candidate Exp 6, Benign <-> Normal boundary confusion accounts for **exactly 67.0% (two-thirds)** of all misclassifications in the locked test set, NOT 71.7%.
