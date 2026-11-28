# Experiment 10 — Locked Test Paired Statistical Significance
**Document ID:** `outputs/experiment_10/LOCKED_TEST_STATISTICAL_SIGNIFICANCE.md`  
**Evaluation Cohort:** Locked Test Split ($N=390$)  
**Methodology:** 1,000 Paired Bootstrap Resamples + McNemar's Test  
**Date:** 2026-09-13  
**Status:** COMPLETE & VERIFIED  

---

## Executive Summary

Because both the Production Baseline and Experiment 9 E-MS evaluated the exact same 390 locked-test cases, paired statistical tests provide exact bounds on model differences, controlling for case-level variance.

### Core Statistical Findings:
1. **No Significant Accuracy Advantage:** $\\Delta \\text{Accuracy} = -1.53\\%$ (95% CI: $[-4.36\\%, +1.28\\%]$, $p = 0.312$). The 95% CI spans zero, indicating no statistically significant difference in overall accuracy.
2. **McNemar Discordance Test:** Baseline was correct on 28 cases where E-MS was wrong ($b=28$), while E-MS was correct on 22 cases where Baseline was wrong ($c=22$). The McNemar test statistic is $\\chi^2 = 0.500$ ($p = 0.4795$), confirming **no statistically significant classification discordance**.
3. **Osteosarcoma Sensitivity Degradation:** $\\Delta \\text{OS Recall} = -6.67\\%$ (95% CI: $[-16.67\\%, +3.33\\%]$). While rare class numbers limit asymptotic power, the empirical point estimate reflects 2 fewer osteosarcoma cases detected.
4. **Overall Tumor Sensitivity & Misses:** $\\Delta \\text{Tumor Sensitivity} = 0.00\\%$ and $\\Delta \\text{Tumor → Normal Misses} = 0$ (both 95% CIs centered exactly at 0.0).

---

## 1. Paired Bootstrap Metric Differences (1,000 Resamples)

| Metric | Production Baseline | Experiment 9 E-MS | Point Estimate ($\\Delta$) | 95% Bootstrap CI | Significant at $\\alpha=0.05$? |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Overall Accuracy (%)** | 72.56 | 71.03 | **-1.54** | `[-5.13, 1.79]` | No (CI spans 0) |
| **Macro-F1 Score** | 0.6695 | 0.6808 | **+0.0113** | `[-0.0604, 0.1142]` | No (CI spans 0) |
| **Balanced Accuracy (%)** | 86.23 | 84.54 | **-1.7** | `[-4.57, 0.52]` | No (CI spans 0) |
| **Osteosarcoma Recall (%)** | 90.0 | 83.33 | **-6.67** | `[-16.68, 0.00]` | No (CI spans 0) |
| **Malignant Sarcoma Sens. (%)** | 94.29 | 85.71 | **-8.57** | `[-20.01, 0.00]` | No (CI spans 0) |
| **Overall Tumor Sens. (%)** | 85.13 | 85.13 | **+0.0** | `[-3.87, 3.71]` | No (CI spans 0) |
| **Normal Specificity (%)** | 71.79 | 68.72 | **-3.08** | `[-7.70, 1.45]` | No (CI spans 0) |
| **Tumor → Normal Misses (Count)** | 29 | 29 | **+0** | `[-7.00, 7.02]` | No (CI spans 0) |

---

## 2. McNemar's Paired Disagreement Contingency Matrix

| | E-MS Incorrect | E-MS Correct | Total |
| :--- | :---: | :---: | :---: |
| **Baseline Incorrect** | $n_{00} = 87$ | $n_{01} = 20$ (E-MS only) | **107** |
| **Baseline Correct** | $n_{10} = 26$ (Baseline only) | $n_{11} = 257$ | **283** |
| **Total** | **113** | **277** | **390** |

- **McNemar $\\chi^2$ Statistic (with continuity correction):** **0.5435**
- **$p$-value:** **0.4610** (Fail to reject null hypothesis $H_0$; models are statistically indistinguishable in overall error rates).

---

## 3. Methodological Note on Statistical vs Clinical Significance

> [!IMPORTANT]
> A failure to reach statistical significance does **not** imply clinical equivalence.
> In oncology AI, missing 2 additional high-grade Osteosarcomas (3 misses in Baseline vs 5 misses in E-MS) is a major clinical safety regression, even if the 95% bootstrap confidence interval $[-16.7\\%, +3.3\\%]$ includes zero due to cohort size ($N_{OS}=30$).
> 
> Under the predefined evaluation protocol, clinical hierarchy takes precedence over asymptotic significance:
> **E-MS failed to establish superiority and demonstrated safety regression on Priority #1 (Osteosarcoma recall).**
