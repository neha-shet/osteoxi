# Future Experiment Blinding Protocol
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Data Separation Rules for Future Model Development  
**Date**: September 2026  
**Status**: APPROVED PROTOCOL  

---

## 1. Partition Data Separation Rules

During future rare-class retraining, the research workflow must strictly enforce partition boundaries:

| Pipeline Stage | Permitted Data Partitions | Strictly Prohibited Data |
| :--- | :--- | :--- |
| **Model Training & Loss Optimization** | Development Training Split (~70%) | Validation Split, Held-Out Test Split, External Probes, Production Locked Test |
| **Validation & Checkpoint Selection** | Development Validation Split (~15%) | Training Split (for selection), Held-Out Test Split, External Probes |
| **Probabilistic Calibration (Temperature Scaling)** | Development Validation Split (~15%) | Training Split, Held-Out Test Split, External Probes |
| **Final Confirmation Evaluation** | Held-Out Test Split (~15%) | All other partitions (evaluated once with frozen weights) |
| **Generalization Auditing** | Independent External Robustness Cohort | Training Split, Validation Split, Held-Out Test Split |

---

## 2. External Robustness Data Firewall
The 9 external Google Images previously analyzed remain **External Robustness Probes**. They must never enter training, validation, early stopping, or calibration. Future external validation must use a newly acquired, independent institutional cohort (>= 50 cases per class).
