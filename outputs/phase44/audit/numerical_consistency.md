# Phase 44: Numerical Consistency & Cross-Phase Provenance Audit

**Project:** OsteoXAI — Explainable Bone Tumor Diagnostic Intelligence System  
**Audit Target:** Cross-Document Numerical Audit between Phase 42 Evidence Package and Phase 43 Deliverables  
**Operational Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Audit Date:** September 20, 2026  

---

## 1. Master Numerical Cross-Verification Matrix

All empirical metrics in the final Phase 43 deliverables were checked against the authoritative source of truth: `outputs/phase42/reports/final_evidence_package.md` and `outputs/phase42/audit/phase42_evidence_manifest.json`.

```
+================================================================================================================+
|                                    NUMERICAL CROSS-DOCUMENT PARITY AUDIT                                       |
+================================================================================================================+
| Metric Identifier                 Phase 42 Reference  Phase 43 Documented Value  Discrepancy (Δ)  Status       |
| -------------------------------------------------------------------------------------------------------------- |
| Primary Overall Accuracy          75.75%              75.75%                     0.00%            EXACT MATCH  |
| Balanced Accuracy                 72.15%              72.15%                     0.00%            EXACT MATCH  |
| Macro-F1 Score                    0.6332              0.6332                     0.0000           EXACT MATCH  |
| Support-Weighted F1 Score         0.7610              0.7610                     0.0000           EXACT MATCH  |
| Secondary Malignant Sensitivity   90.21%              90.21%                     0.00%            EXACT MATCH  |
| Ewing Sarcoma Recall              50.00%              50.00%                     0.00%            EXACT MATCH  |
| Chondrosarcoma Recall             71.93%              71.93%                     0.00%            EXACT MATCH  |
| Total Development Radiographs     3,423               3,423                      0                EXACT MATCH  |
| Unique Patient Cohorts            3,408               3,408                      0                EXACT MATCH  |
| Class 0 Support (Normal)          1,684               1,684                      0                EXACT MATCH  |
| Class 1 Support (Benign)          1,361               1,361                      0                EXACT MATCH  |
| Class 2 Support (Osteosarcoma)    267                 267                        0                EXACT MATCH  |
| Class 3 Support (Ewing)           54                  54                         0                EXACT MATCH  |
| Class 4 Support (Chondrosarcoma)  57                  57                         0                EXACT MATCH  |
| Grad-CAM Deletion AUC             0.2852              0.2852                     0.0000           EXACT MATCH  |
| Grad-CAM Insertion AUC            0.3410              0.3410                     0.0000           EXACT MATCH  |
| LIME Deletion AUC                 0.3027              0.3027                     0.0000           EXACT MATCH  |
| LIME Insertion AUC                0.3551              0.3551                     0.0000           EXACT MATCH  |
| KernelSHAP Deletion AUC           0.2757              0.2757                     0.0000           EXACT MATCH  |
| KernelSHAP Insertion AUC          0.3764              0.3764                     0.0000           EXACT MATCH  |
| Grad-CAM Inter-Seed Mean r        0.7772              0.7772                     0.0000           EXACT MATCH  |
| Grad-CAM Inter-Seed Median r      0.7906              0.7906                     0.0000           EXACT MATCH  |
| Grad-CAM Top-20% Saliency IoU     0.5620              0.5620                     0.0000           EXACT MATCH  |
| Automated Software Test Passes    67 / 67             67 / 67                    0                EXACT MATCH  |
+================================================================================================================+
```

---

## 2. Document-by-Document Consistency Verification

1. **`final_project_report.md`:** All 24 core metrics verified. Class counts, out-of-fold metrics, confusion matrix values, XAI comparison benchmarks, and validation counts match Phase 42 bit-for-bit.
2. **`final_abstract.md`:** 75.75% accuracy, 72.15% balanced accuracy, 0.6332 Macro-F1, 0.7610 Weighted-F1, 90.21% malignant sensitivity, 3,423 radiographs, 3,408 patient groups, and 50.00% Ewing recall verified.
3. **`final_methodology.md`:** 3,423 radiographs, 3,408 patient groups, 5-class breakdown, $N=120$ perturbation budgets, and $224 \times 224$ dimensions verified.
4. **`final_results.md`:** Complete tables for dataset composition, model performance, confusion matrix, Grad-CAM evaluation, LIME/SHAP metrics, standardized XAI comparison, and engineering validation verified.
5. **`final_presentation_content.md`:** All 15 slides verified; zero discrepancy with report metrics.
6. **`final_demo_script.md`:** Timed script contains exact probability values (Chondrosarcoma 85.3%, Osteosarcoma 5.4%, Normal 4.0%, Benign 2.8%, Ewing 2.4%, Malignant Risk 93.1%) and latencies matching test data.
7. **`final_viva_preparation.md`:** All 32 technical defense answers cite exact authoritative numbers.

---

## 3. Discrepancy Findings & Rectifications

- **Detected Metric Discrepancies:** 0
- **Unauthorized Metric Alterations:** 0
- **Alternative Rounding Drift:** 0
- **Numerical Consistency Verdict:** `100% BITWISE & NUMERICAL PARITY (PASS)`
