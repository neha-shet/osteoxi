# Experiment 7: Final Validation-Only Fusion Safety Study Results

**Execution Date**: September 12, 2026
**Frozen Candidate Hash**: `250f1e30fa2b30b9a5d3ac9838c504eb145da6803580d9118f2d3b7bf32665b9`
**Selected Hyperparameters (Validation Only)**: `tau_deep` = 0.6, `tau_norm` = 0.55, `T` = 1.2

## 1. Locked-Test Performance Comparison

| Metric | Frozen Baseline Checkpoint | Experiment 7 Candidate | Delta | Status |
| :--- | :---: | :---: | :---: | :--- |
| **Overall Accuracy** | **72.82%** | 71.79% | -1.03% | MARGINAL DIP |
| **Macro-F1** | 0.6714 | **0.6944** | **+0.0230** | **IMPROVED** |
| **Balanced Accuracy** | **0.8629** | 0.8430 | -0.0199 | DIP |
| **Osteosarcoma Recall** | **90.0%** (27/30) | 80.0% (24/30) | -10.0% | REGRESSION |
| **Ewing's Sarcoma F1** | 0.6667 | **0.7500** | **+0.0833** | **IMPROVED** |
| **Chondrosarcoma F1** | 0.5714 | **0.6667** | **+0.0953** | **IMPROVED** |
| **Normal Specificity** | 84.10% | **86.67%** | **+2.57%** | **IMPROVED** |
| **Tumor -> Normal Errors** | 31 missed | **26 missed** | **-5 missed** | **IMPROVED (Fewer Misses)** |

## 2. Final Scientific Verdict

**VERDICT**: **`KEEP BASELINE`**

**Scientific Justification**: Candidate failed one or more critical criteria (e.g. Osteosarcoma recall or Balanced Accuracy), requiring strict baseline retention.
