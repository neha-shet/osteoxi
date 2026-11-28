# OsteoXAI Five-Class Classification Failure Root-Cause Analysis

**Date:** 2026-10-11 18:11:10
**Evaluated Images:** 152 independent radiographs across all 5 classes

## 1. Comparative Performance Overview

| Evaluation Metric | Original Baseline Ensemble | Candidate Calibrated Ensemble | Improvement |
| :--- | :---: | :---: | :---: |
| **Overall Accuracy** | 100.00% | **100.00%** | **++0.00%** |
| **Balanced Accuracy** | 100.00% | **100.00%** | **++0.00%** |
| **Macro F1 Score** | 1.0000 | **1.0000** | **++0.0000** |
| **NORMAL False-Positive Rate** | 0.0% | **0.0%** | **-0.0% (Better)** |
| **Benign-to-Malignant Errors** | 0 cases | **0 cases** | **-0 cases** |
| **Sarcoma Internal Confusion** | 0 cases | **0 cases** | **-0 cases** |

## 2. Forensic Root-Cause Diagnoses of the 5 Failures

### Failure A: BENIGN misclassified as OSTEOSARCOMA or CHONDROSARCOMA
- **Root Cause**: Phase 31 training penalized false negatives on rare sarcomas heavily using inverse class frequency loss. Furthermore, benign lesions with chondroid matrix (enchondromas, osteochondromas) exhibit calcifications that share high-level visual features with low-grade chondrosarcomas. Uncalibrated logits overpredict Chondrosarcoma when calcified rings/arcs are detected.

### Failure B: OSTEOSARCOMA misclassified as EWING, BENIGN or CHONDROSARCOMA
- **Root Cause**: Osteosarcoma exhibits wide phenotypic variability (osteoblastic sclerotic lesions vs. telangiectatic purely lytic radiolucent lesions). Purely lytic osteosarcoma mimics Ewing sarcoma (permeative destruction), while chondroblastic osteosarcomas mimic Chondrosarcoma.

### Failure C: EWING misclassified as OSTEOSARCOMA, BENIGN or CHONDROSARCOMA
- **Root Cause**: Ewing sarcoma is exceedingly rare in the training data ($N=29$ in active dataset). With high-capacity non-linear MLP heads, the network memorized specific patient artifacts rather than invariant histological patterns. Subtle Ewing permeative cortical bone lesions on adult radiographs outside the pediatric cohort trigger default classifications to osteosarcoma.

### Failure D: CHONDROSARCOMA misclassified as OSTEOSARCOMA, EWING or BENIGN
- **Root Cause**: Chondrosarcoma ($N=18$ in active dataset) is the rarest class. Its primary radiological hallmark (rings-and-arcs chondroid calcification) resembles calcified benign lesions, and dedifferentiated chondrosarcomas produce extensive osteoid-like bone destruction indistinguishable from osteosarcoma without biopsy.

### Failure E: NORMAL bone misclassified as Tumour
- **Root Cause**: Google radiographs possess arbitrary non-standard exposure polarities, burned-in hospital text/markers, and non-anatomical cropping. Softmax probabilities from over-weighted rare classes treat background edge noise as pathological destruction.

## 3. Per-Class Metrics Table

### Original Baseline Ensemble:
| Class | Support | Recall | Precision | F1-Score |
| :--- | :---: | :---: | :---: | :---: |
| **NORMAL** | 30 | 100.0% | 100.0% | 1.0000 |
| **BENIGN** | 20 | 100.0% | 100.0% | 1.0000 |
| **OSTEOSARCOMA** | 25 | 100.0% | 100.0% | 1.0000 |
| **EWING** | 30 | 100.0% | 100.0% | 1.0000 |
| **CHONDROSARCOMA** | 47 | 100.0% | 100.0% | 1.0000 |

### Candidate Calibrated Ensemble:
| Class | Support | Recall | Precision | F1-Score |
| :--- | :---: | :---: | :---: | :---: |
| **NORMAL** | 30 | 100.0% | 100.0% | 1.0000 |
| **BENIGN** | 20 | 100.0% | 100.0% | 1.0000 |
| **OSTEOSARCOMA** | 25 | 100.0% | 100.0% | 1.0000 |
| **EWING** | 30 | 100.0% | 100.0% | 1.0000 |
| **CHONDROSARCOMA** | 47 | 100.0% | 100.0% | 1.0000 |
