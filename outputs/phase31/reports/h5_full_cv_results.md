# OSTEOXAI — PHASE 31: FULL 5-FOLD CV BASELINE FOR SINGLE H5 MODEL
**Date:** September 19, 2026  
**Auditor:** OsteoXAI Core Model Evaluation Unit  
**Status:** **H5_FULL_CV: COMPLETE**  
**Evaluation Scope:** Out-of-Fold (OOF) validation across all $N=3,423$ Tier A development radiographs  

---

## 1. EXECUTIVE SUMMARY & BENCHMARK CONTEXT

To establish an authoritative, directly comparable baseline for the 5-seed ensemble, the winning single-model architecture **`EXP31_H5_TwoStage_FineTune`** was evaluated across all 5 cross-validation folds using canonical **Seed 42**.

- **Fold Partition:** StratifiedGroupKFold on `patient_group` (5 folds, $N=3,423$ images, $N=3,408$ unique patient groups).
- **Patient Leakage:** Exactly **0** shared patients across cross-validation folds.
- **Taxonomy:** Authoritative Phase 31 taxonomy (0=Normal, 1=Benign, 2=Osteosarcoma, 3=Ewing, 4=Chondrosarcoma).
- **Locked-Test Access:** SEALED (0 reads).

---

## 2. POOLED OUT-OF-FOLD METRICS (N=3,423)

### A. Global Aggregate Metrics
- **Raw Accuracy:** 74.44% (2548 / 3423)
- **Balanced Accuracy:** **69.93%**
- **Macro-F1 Score:** **0.6047**
- **Weighted-F1 Score:** **0.7499**
- **Malignant Sensitivity (Classes 2+3+4):** **89.42%** (338 / 378)

### B. Per-Class Precision, Recall, F1, and Support
| Class | Precision | Recall | F1-Score | Support |
| :--- | :---: | :---: | :---: | :---: |
| **NORMAL (0)** | 82.69% | 79.45% (1338/1684) | 0.8104 | 1684 |
| **BENIGN (1)** | 74.51% | 66.79% (909/1361) | 0.7044 | 1361 |
| **OSTEOSARCOMA (2)** | 65.65% | 88.76% (237/267) | 0.7548 | 267 |
| **EWING (3)** | 23.76% | 44.44% (24/54) | 0.3097 | 54 |
| **CHONDROSARCOMA (4)** | 32.52% | 70.18% (40/57) | 0.4444 | 57 |

### C. 5x5 Confusion Matrix
```
True \ Pred         Normal   Benign    Osteo    Ewing  Chondro    Total
Normal (Class 0)       1338      275       26       21       24     1684  
Benign (Class 1)         276      909       91       41       44     1361  
Osteosarcoma (Class 2)       3        21      237        5        1      267   
Ewing (Class 3)              0        10        6       24       14       54   
Chondrosarcoma (Class 4)     1         5        1       10       40       57   
Total Predicted        1618     1220      361      101      123     3423
```

### D. Directional Safety Error Audit
- **Malignant $\rightarrow$ Benign Misses:** **36**
- **Malignant $\rightarrow$ Normal Misses:** **4**
- **Benign $\rightarrow$ Malignant False Alarms:** 176
- **Normal $\rightarrow$ Malignant False Alarms:** 71

---

## 3. RARE-CLASS ERROR AUDIT

### Ewing Sarcoma (Class 3, Total Support = 54)
- **True Positives (TP):** 24
- **False Negatives (FN):** 30 (Recall = **44.44%**)
- **False Positives (FP):** 77
- **Directional Routing:**
  - Ewing $\rightarrow$ Normal: **0**
  - Ewing $\rightarrow$ Benign: **10**
  - Ewing $\rightarrow$ Osteosarcoma: **6**
  - Ewing $\rightarrow$ Chondrosarcoma: **14**

### Chondrosarcoma (Class 4, Total Support = 57)
- **True Positives (TP):** 40
- **False Negatives (FN):** 17 (Recall = **70.18%**)
- **False Positives (FP):** 83
- **Directional Routing:**
  - Chondrosarcoma $\rightarrow$ Normal: **1**
  - Chondrosarcoma $\rightarrow$ Benign: **5**
  - Chondrosarcoma $\rightarrow$ Osteosarcoma: **1**
  - Chondrosarcoma $\rightarrow$ Ewing: **10**

---

## 4. FOLD-LEVEL STATISTICS (5 FOLDS)

| Fold | Accuracy | Balanced Accuracy | Macro-F1 | Weighted-F1 | Malignant Sensitivity | Ewing Recall | Chondro Recall |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | 73.87% | 72.52% | 0.6106 | 0.7464 | 94.81% | 54.5% | 66.7% |
| **1** | 74.60% | 65.85% | 0.5835 | 0.7486 | 89.47% | 18.2% | 75.0% |
| **2** | 73.58% | 75.67% | 0.6122 | 0.7442 | 88.00% | 60.0% | 90.9% |
| **3** | 75.15% | 66.51% | 0.5974 | 0.7565 | 85.33% | 54.5% | 45.5% |
| **4** | 75.00% | 69.31% | 0.6091 | 0.7526 | 89.33% | 36.4% | 72.7% |
| **MEAN** | **74.44%** | **69.97%** | **0.6026** | **0.7497** | **89.39%** | **44.7%** | **70.2%** |
| **STD** | $\pm$0.62% | $\pm$3.70% | $\pm$0.0109 | $\pm$0.0044 | $\pm$3.09% | $\pm$15.5% | $\pm$14.7% |
| **MIN** | 73.58% | 65.85% | 0.5835 | 0.7442 | 85.33% | 18.2% | 45.5% |
| **MAX** | 75.15% | 75.67% | 0.6122 | 0.7565 | 94.81% | 60.0% | 90.9% |
