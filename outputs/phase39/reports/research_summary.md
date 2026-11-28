# OSTEOXAI — RESEARCH SUMMARY & SCIENTIFIC RATIONALE
## The Critical Imperative for Multi-Center Rare-Class Data Expansion

**Document ID:** OsteoXAI-RS-P39  
**Phase:** 39  
**Topic:** Methodological Rationale for Halting Model Retraining in Favor of Data Acquisition  

---

### 1. Why Rare-Class Expansion is Scientifically Required
Deep convolutional neural networks require representative training distributions to formulate robust geometric decision boundaries. In the historical OsteoXAI dataset, rare bone cancers represent an extreme minority of cases:
- **Ewing's Sarcoma:** 19 unique patients (30 radiographs)
- **Chondrosarcoma:** 16 unique patients (18 radiographs)
- **Dominant Classes:** 1,658 Normal, 1,416 Benign, 268 Osteosarcoma

When deep backbones (e.g. EfficientNet) are optimized on cohorts containing only 12–20 rare cases, optimization landscapes are dominated by sample-specific noise, detector artifacts, and patient anatomy rather than pathognomonic lesion features.

### 2. Why Small-Sample Cross-Validation Yields False Clinical Confidence
Phase 34 and Phase 35 forensic investigations proved that the apparent 100% sensitivity of the frozen B2 checkpoint on Clean Validation was an artifact of 86.3% historical training data overlap. When evaluated on genuinely out-of-sample external pilot cases ($N=9$), the model correctly classified 5/5 Chondrosarcomas but achieved **0/4 (0%) on Ewing's Sarcoma**. Iterative hyperparameter tuning cannot overcome a fundamental lack of biological variation.

### 3. The Necessity of Multi-Center Data
Radiographic images reflect significant institutional domain shift: differing X-ray tube potentials, anti-scatter grids, digital detector phosphors, and reconstruction kernels. An algorithm trained on a single hospital's archive risks latching onto detector signatures rather than tumor biology. True generalization requires prospective multi-institutional cohorts.

### 4. Why the Production Baseline Remains Frozen
Until the minimum research threshold ($\ge 50$ patients/class) is fulfilled through legitimate institutional transfers, the frozen Phase 30 production model remains bitwise locked. OsteoXAI prioritizes clinical evidence integrity over cosmetic metric inflation.
