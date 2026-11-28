# OsteoXAI: Final Project Abstract

> **Freeze Notice:**  
> All results reported here are derived from the frozen OsteoXAI investigational system and authoritative Phase 42 evidence package. No model retraining or sealed-test evaluation was performed during document preparation.

**Authoritative Operational Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Evaluation Date:** September 20, 2026  

---

### Abstract

**Background:** Plain transmission radiography remains the universal first-line imaging modality for suspected bone neoplasms, yet radiographic interpretation is complicated by overlapping lytic and sclerotic morphologies, rare tumor prevalence, and the black-box nature of deep neural networks. There is a critical need for interpretable, computer-assisted research frameworks that provide verifiable spatial explanations alongside multi-class predictions.

**Methods:** We present OsteoXAI, an investigational research system for five-class bone tumor classification (`NORMAL`, `BENIGN`, `OSTEOSARCOMA`, `EWING SARCOMA`, `CHONDROSARCOMA`). The primary predictive engine employs a 25-checkpoint soft-voting ensemble of EfficientNet-B0 backbones trained across five random seeds and five patient-level cross-validation folds on 3,423 development radiographs from 3,408 unique patient groups. To inspect neural decision dynamics, OsteoXAI integrates a tri-method explainable AI suite—comprising corrected Standard Grad-CAM, Image LIME, and Sampled KernelSHAP-style superpixel attribution—delivered within a PACS-style web research workstation.

**Results:** In pooled out-of-fold cross-validation, the ensemble achieved an overall accuracy of 75.75%, balanced accuracy of 72.15%, macro-F1 of 0.6332, weighted-F1 of 0.7610, and a secondary research malignant sensitivity of 90.21%, with individual recalls of 81.06% (Normal), 67.52% (Benign), 90.26% (Osteosarcoma), 50.00% (Ewing), and 71.93% (Chondrosarcoma). Saliency evaluations demonstrated stable multi-seed Grad-CAM agreement ($r = 0.7772$), verified LIME surrogate fidelity ($R^2 = 0.3137$), and coalition convergence ($r = 1.0000$).

**Limitations:** Core limitations include constrained rare-sarcoma sample sizes, lower Ewing sensitivity (50.00%), absence of independent lesion-localization ground truth, and approximate coalition sampling. OsteoXAI is strictly an investigational research prototype, has not been clinically validated, and does not provide clinical diagnostic decisions.
