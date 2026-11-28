# RARE-CLASS GENERALIZATION RESEARCH FINDING
## Academic Summary & Project Defense Findings
**Project:** OsteoXAI Diagnostic Decision-Support System  
**Academic Context:** College Capstone / Senior Thesis Project  
**Author:** ML Engineering & Forensic Audit Team  
**Status:** Completed Forensic Finding — Academic Documentation

---

## 1. Authoritative Core Research Finding

> **"The current forensic audit establishes that rare-class diagnostic limitations in plain radiography are driven primarily by deep convolutional representation constraints and extreme sample scarcity, rather than a systemic failure of the multimodal geometric fusion stage."**

---

## 2. Epistemic Evidence Framework

To maintain scientific integrity during project defense, all claims are rigorously classified into three epistemic categories:

```
EPISTEMIC HIERARCHY:
├── PROVEN: Directly measured and mathematically verified during the audit.
├── LIKELY: Supported by multiple converging observations; causally plausible.
└── UNKNOWN: Cannot be answered from current evidence; requires prospective study.
```

### PROVEN (Directly Measured & Verified):
1. **Fusion Invariance on In-Distribution Data:** Across all $N=42$ in-distribution rare-class cases (26 Ewing's Sarcoma, 16 Chondrosarcoma across Train and Validation), multimodal fusion altered **zero** correct decisions ($0$ suppression events, $100\%$ retention).
2. **Upstream Vision Failure Dominance:** Across all in-distribution rare-class misclassifications (5 Ewing, 2 Chondrosarcoma), **$100\%$ of errors originated in the deep CNN representation** prior to the fusion layer.
3. **External Domain-Shift Suppression:** Under severe domain shift on unseen web radiographs, fusion *can* override marginal CNN predictions (`EXT_EW_01`: CNN Ewing $32.9\% \to$ Hybrid Benign $66.0\%$).
4. **Validation Sample Size Distortion:** Perfect historical validation recall ($100\%$ on Ewing, $100\%$ on Chondro) was an artifact of tiny sample sizes ($N=3$ and $N=2$) and patient-level clustering, which crumbled under unseen external testing.
5. **High-Confidence Misclassifications:** The production classifier exhibits high confidence ($>65\%$) on rare-class failure cases, proving that numerical probability cannot be equated with clinical diagnostic certainty.

### LIKELY (Strongly Supported Empirical Inferences):
1. **Prior Bias Under Ambiguity:** The $80:1$ training imbalance creates a natural Bayesian pull toward majority classes (Benign Bone Lesion) when the vision backbone produces low-confidence, diffuse probabilities ($<40\%$).
2. **Anatomical Subsite Confounding:** The CNN backbone misclassifies Ewing's Sarcoma presenting in non-tubular bones (e.g., thoracic Askin tumor in `EXT_EW_04`) because the training set predominantly contained diaphyseal tibia/femur radiographs.
3. **Cartilaginous Visual Mimicry:** The misclassification of low-grade Chondrosarcoma as Benign (`EXT_CS_03`) reflects genuine histopathological and radiological overlap with benign enchondroma, which is challenging even for board-certified radiologists on plain radiographs.

### UNKNOWN (Open Scientific Questions):
1. **Population Clinical Sensitivity:** The true prospective sensitivity of OsteoXAI across diverse patient demographics and hospital scanner ecosystems cannot be determined without multi-center clinical trials ($N \ge 100$ per subtype).
2. **Backbone Convergence Threshold:** The exact number of unique patient encounters required for EfficientNet-B0 to form a robust, scanner-invariant small-round-cell representation remains unknown.

---

## 3. Explicit Academic Boundary Disclaimers

For academic evaluation and college defense presentations, the following disclaimers are mandatory:

- **NOT CLINICALLY VALIDATED:** OsteoXAI is an educational and engineering research prototype. It is not approved by the FDA, CE, or CDSCO as Software as a Medical Device (SaMD).
- **NO MEDICAL DIAGNOSTIC CLAIMS:** The system must never be presented as an autonomous diagnostic agent.
- **NO MEMORIZATION CLAIMS WITHOUT PROOF:** While patient clustering was documented, we do not claim global dataset memorization because majority-class validation performance generalises across 388 holdout images.
