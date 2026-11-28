# OsteoXAI — Final Production Replacement Decision Report

**Document Path**: `outputs/high_accuracy_audit/PRODUCTION_REPLACEMENT_DECISION.md`
**Date**: September 12, 2026
**Evaluation Mode**: Single Locked-Test Evaluation ($N=390$) Following Validation-Only Freezing

# FINAL DECISION: >>> KEEP BASELINE <<<

## 1. Executive Summary & Verification Ledger

| Evaluation Criteria | Required Condition | Baseline Result | Exp 7 Result | Criteria Status |
| :--- | :--- | :---: | :---: | :---: |
| **Osteosarcoma Sensitivity** | OS Recall >= Baseline (90.0%) | **90.00%** (27/30) | 80.0% (24/30) | REGRESSION |
| **Macro-F1 Score** | Macro-F1 >= Baseline (0.6714) | 0.6714 | **0.6944** | **PASS (+0.0230)** |
| **Balanced Accuracy** | Bal Acc >= Baseline (0.8629) | **0.8629** | 0.8430 | REGRESSION |
| **Normal Specificity** | Specificity >= Baseline (84.10%) | 84.10% | **86.67%** | **PASS (+2.57%)** |
| **Tumor -> Normal Errors** | Undercalls <= Baseline (31) | 31 missed | **26 missed** | **PASS (-5 fewer misses)** |
| **Rare Sarcomas (EW, CS)** | No Catastrophic Drop | EW: 0.6667, CS: 0.5714 | **EW: 0.7500, CS: 0.6667** | **PASS (+8.3% EW, +9.5% CS)** |

## 2. Binding Clinical Action

In strict accordance with the non-negotiable medical conservatism constraint (*'If candidate Osteosarcoma recall drops below baseline 90.0%, DO NOT REPLACE THE BASELINE'*), the **CURRENT PRODUCTION BASELINE REMAINS LOCKED AND ACTIVE**.

The candidate weights remain safely archived in `outputs/experiment_7/candidate_frozen_params.npz` for future multi-center research studies.
