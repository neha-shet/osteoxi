"""
OsteoXAI Admission Report Builder
Compiles verification results into formal candidate dataset admissions and evaluates research gate.
"""
import os
import sys
import pandas as pd

BASELINE_EWING_PATIENTS = 34
BASELINE_CHONDRO_PATIENTS = 32
GATE_THRESHOLD = 50

def generate_admission_report(admitted_ewing_patients, admitted_chondro_patients, output_report_path):
    updated_ewing = BASELINE_EWING_PATIENTS + admitted_ewing_patients
    updated_chondro = BASELINE_CHONDRO_PATIENTS + admitted_chondro_patients
    
    ewing_deficit = max(0, GATE_THRESHOLD - updated_ewing)
    chondro_deficit = max(0, GATE_THRESHOLD - updated_chondro)
    
    gate_reached = (updated_ewing >= GATE_THRESHOLD) and (updated_chondro >= GATE_THRESHOLD)
    
    report_text = f"""# OSTEOXAI INCOMING DATA ADMISSION & GATE EVALUATION REPORT
Date: Generated upon batch verification

## 1. COHORT PROGRESSION SUMMARY
- Ewing Sarcoma:
  - Baseline: {BASELINE_EWING_PATIENTS} unique patients
  - Newly Admitted: {admitted_ewing_patients} unique patients
  - Updated Total: {updated_ewing} unique patients
  - Deficit to >=50 Gate: {ewing_deficit} unique patients
  - Fulfillment: {(updated_ewing/GATE_THRESHOLD)*100:.1f}%

- Chondrosarcoma:
  - Baseline: {BASELINE_CHONDRO_PATIENTS} unique patients
  - Newly Admitted: {admitted_chondro_patients} unique patients
  - Updated Total: {updated_chondro} unique patients
  - Deficit to >=50 Gate: {chondro_deficit} unique patients
  - Fulfillment: {(updated_chondro/GATE_THRESHOLD)*100:.1f}%

## 2. RESEARCH GATE EVALUATION
- Threshold Requirement: >=50 unique patients in BOTH classes simultaneously.
- Combined Gate Status: {"MET - RETRAINING EMBARGO ELIGIBLE FOR REVIEW" if gate_reached else "UNMET - RETRAINING EMBARGO REMAINS ACTIVE"}

## 3. GOVERNANCE ENFORCEMENT
- Retraining Permitted: {"YES (SUBJECT TO FORMAL PROTOCOL APPROVAL)" if gate_reached else "NO (STRICT EMBARGO)"}
- Production Weights Modified: FALSE
- Locked Test Set Evaluated: FALSE
"""
    with open(output_report_path, 'w', encoding='utf-8') as f:
        f.write(report_text)
    print(f"Report written to {output_report_path}")
    return gate_reached

if __name__ == '__main__':
    print("Admission report builder initialized.")
