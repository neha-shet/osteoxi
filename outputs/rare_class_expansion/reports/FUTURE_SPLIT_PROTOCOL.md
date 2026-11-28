# Future Patient-Level Splitting Protocol
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Partitioning Rules, Zero-Leakage Governance, and Statistical Limitations  
**Date**: September 2026  
**Status**: APPROVED PROTOCOL  

---

## 1. Patient-Level Splitting Principles

In musculoskeletal radiography, an individual patient frequently undergoes multiple radiographic projections (e.g. AP, Lateral, Oblique) and sequential longitudinal follow-up examinations. 

> [!CAUTION]
> **Zero Multi-View Patient Leakage Rule:**  
> All images, projections, and studies corresponding to a single unique patient identifier (`patient_id`) MUST reside entirely within ONE split partition (Train, Validation, or Held-Out Test). Splitting different views of the same patient across partitions constitutes severe data leakage that artificially inflates validation accuracy.

---

## 2. Partition Allocations

When an expanded cohort satisfying the $\ge 50$ unique patient gate is acquired, the dataset must be partitioned using stratified patient-level assignment:

| Partition | Proportion | Target Patient Count ($N=50$ Gate) | Target Patient Count ($N=100$ Gate) | Role & Access Governance |
| :--- | :---: | :---: | :---: | :--- |
| **Development Training (TRAIN)** | **~70%** | $\approx 35$ patients / class | $\approx 70$ patients / class | Model optimization, backpropagation, and loss calculation. Data augmentation permitted. |
| **Development Validation (VAL)** | **~15%** | $\approx 7-8$ patients / class | $\approx 15$ patients / class | Hyperparameter selection, checkpoint early stopping, and temperature scaling calibration. Unaugmented. |
| **Newly Acquired Held-Out Test (TEST)** | **~15%** | $\approx 7-8$ patients / class | $\approx 15$ patients / class | Final unbiased evaluation. **LOCKED AND UNTOUCHED** until all candidate models are frozen. Unaugmented. |

### Access Control Rules for the Held-Out Test Split
1. The future held-out test split must be generated strictly from newly acquired verified cases.
2. It must be written to an immutable file (e.g. `outputs/splits/future_rare_test_LOCKED.csv`) and cryptographically hashed before any training script is executed.
3. No hyperparameter tuning, model selection, or temperature scaling may access the held-out test set.

---

## 3. Stratified Partitioning Algorithm

Splitting must be implemented using deterministic stratified grouping:
1. Group all radiographs by unique `patient_id`.
2. Determine primary clinical label for each patient (majority label across series).
3. Stratify by diagnostic class and major anatomical site (Long Bones vs. Pelvis/Axial) to ensure anatomical diversity across partitions.
4. Use a deterministic random seed (e.g. `seed = 42`) and record the algorithm in `split_manifest.json`.

---

## 4. Statistical Power Limitations of Small Cohorts

The research team must document the mathematical reality of small sample sizes rather than overstating statistical significance:

```
At N = 50 unique patients per class:
- Test Split (15%): Exactly 7 to 8 patients per class.
- Impact of a single misclassification:
  * 7 / 8 correct = 87.5% recall
  * 6 / 8 correct = 75.0% recall (delta = 12.5%)
  * 5 / 8 correct = 62.5% recall (delta = 25.0%)
```

> [!WARNING]
> In an 8-patient test set, a single classification outcome changes recall by **12.5 percentage points**. Therefore, no model difference of $\pm 1$ or $2$ cases can be proclaimed statistically conclusive. All performance metrics must report **95% bootstrap confidence intervals**.
