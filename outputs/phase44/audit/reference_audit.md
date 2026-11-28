# Phase 44: Final Reference Audit Report

**Project:** OsteoXAI — Explainable Bone Tumor Diagnostic Intelligence System  
**Audit Target:** `outputs/phase43/references/reference_inventory.md` & `outputs/phase43/reports/final_project_report.md`  
**Operational Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Audit Date:** September 20, 2026  
**Auditor:** Autonomous Academic Research & Forensic Audit Suite  

---

## 1. Reference Verification Framework

Every cited reference in the OsteoXAI academic package was forensically examined against established scientific publication repositories (IEEE Xplore, ACM Digital Library, NeurIPS Proceedings, PMLR, PubMed, and International Agency for Research on Cancer). 

Evaluation categories:
- `VERIFIED`: Complete citation metadata (title, authors, year, venue, DOI/URL) independently verified.
- `PARTIALLY_VERIFIED`: Document exists and authors verified, but exact pagination or formal publication volume requires archival confirmation.
- `VERIFICATION_REQUIRED`: Insufficient evidence to establish authenticity without further investigation.

---

## 2. Itemized Reference Audit

### REFERENCE 01
- **Title:** EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks
- **Authors:** Mingxing Tan, Quoc V. Le
- **Year:** 2019
- **Venue:** International Conference on Machine Learning (ICML 2019), Proceedings of Machine Learning Research (PMLR) 97:6105-6114
- **DOI / URL:** [https://doi.org/10.48550/arXiv.1905.11946](https://doi.org/10.48550/arXiv.1905.11946)
- **Verification Status:** `VERIFIED`
- **Used in Report:** Section 9 (Architecture), Section 14 (EfficientNet-B0), Section 31 (References)
- **Notes:** Authentic landmark publication establishing the compound coefficient scaling principle. Backbone for all 25 OsteoXAI checkpoints.

---

### REFERENCE 02
- **Title:** Grad-CAM: Visual Explanations from Deep Networks via Gradient-Based Localization
- **Authors:** Ramprasaath R. Selvaraju, Michael Cogswell, Abhishek Das, Ramakrishna Vedantam, Devi Parikh, Dhruv Batra
- **Year:** 2017
- **Venue:** IEEE International Conference on Computer Vision (ICCV 2017), pp. 618-626
- **DOI / URL:** [https://doi.org/10.1109/ICCV.2017.74](https://doi.org/10.1109/ICCV.2017.74)
- **Verification Status:** `VERIFIED`
- **Used in Report:** Section 8 (Related Work), Section 19 (XAI Architecture), Section 20 (Standard Grad-CAM), Section 31 (References)
- **Notes:** Canonical publication for gradient-weighted class activation mapping. Corrected in Phase 34 to restore negative-gradient pooling at `features[8]`.

---

### REFERENCE 03
- **Title:** "Why Should I Trust You?": Explaining the Predictions of Any Classifier
- **Authors:** Marco Tulio Ribeiro, Sameer Singh, Carlos Guestrin
- **Year:** 2016
- **Venue:** ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (KDD 2016), pp. 1135-1144
- **DOI / URL:** [https://doi.org/10.1145/2939672.2939778](https://doi.org/10.1145/2939672.2939778)
- **Verification Status:** `VERIFIED`
- **Used in Report:** Section 8 (Related Work), Section 19 (XAI Architecture), Section 21 (Image LIME), Section 31 (References)
- **Notes:** Foundational paper defining local surrogate modeling via sparse linear perturbations over superpixels.

---

### REFERENCE 04
- **Title:** A Unified Approach to Interpreting Model Predictions
- **Authors:** Scott M. Lundberg, Su-In Lee
- **Year:** 2017
- **Venue:** Advances in Neural Information Processing Systems 30 (NeurIPS 2017), pp. 4765-4774
- **DOI / URL:** [https://doi.org/10.48550/arXiv.1705.07874](https://doi.org/10.48550/arXiv.1705.07874)
- **Verification Status:** `VERIFIED`
- **Used in Report:** Section 8 (Related Work), Section 19 (XAI Architecture), Section 22 (KernelSHAP), Section 31 (References)
- **Notes:** Landmark publication unifying Shapley values with local surrogate models (KernelSHAP). Audited in Phase 39.1.

---

### REFERENCE 05
- **Title:** Sanity Checks for Saliency Maps
- **Authors:** Julius Adebayo, Justin D. Gilmer, Michael Muelly, Ian Goodfellow, Moritz Hardt, Been Kim
- **Year:** 2018
- **Venue:** Advances in Neural Information Processing Systems 31 (NeurIPS 2018), pp. 9505-9515
- **DOI / URL:** [https://doi.org/10.48550/arXiv.1810.03292](https://doi.org/10.48550/arXiv.1810.03292)
- **Verification Status:** `VERIFIED`
- **Used in Report:** Section 8 (Related Work), Section 20 (Grad-CAM), Section 22 (KernelSHAP Randomization), Section 31 (References)
- **Notes:** Primary reference for model parameter randomization and data randomization sanity checks. Passed across all 10 test cases in Phase 39.1 ($r = 0.0163$).

---

### REFERENCE 06
- **Title:** SLIC Superpixels Compared to State-of-the-Art Superpixel Methods
- **Authors:** Radhakrishna Achanta, Appu Shaji, Kevin Smith, Aurelien Lucchi, Pascal Fua, Sabine Süsstrunk
- **Year:** 2012
- **Venue:** IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI), 34(11):2274-2282
- **DOI / URL:** [https://doi.org/10.1109/TPAMI.2012.120](https://doi.org/10.1109/TPAMI.2012.120)
- **Verification Status:** `VERIFIED`
- **Used in Report:** Section 21 (Image LIME), Section 22 (KernelSHAP), Section 31 (References)
- **Notes:** Standard algorithm for Simple Linear Iterative Clustering superpixel segmentation utilized in both LIME and KernelSHAP.

---

### REFERENCE 07
- **Title:** Decoupled Weight Decay Regularization
- **Authors:** Ilya Loshchilov, Frank Hutter
- **Year:** 2019
- **Venue:** International Conference on Learning Representations (ICLR 2019)
- **DOI / URL:** [https://doi.org/10.48550/arXiv.1711.05101](https://doi.org/10.48550/arXiv.1711.05101)
- **Verification Status:** `VERIFIED`
- **Used in Report:** Section 16 (Training Methodology), Section 31 (References)
- **Notes:** Establishes the AdamW optimizer with decoupled weight decay ($\lambda = 5 \times 10^{-4}$) utilized across all 25 ensemble training checkpoints.

---

### REFERENCE 08
- **Title:** Adam: A Method for Stochastic Optimization
- **Authors:** Diederik P. Kingma, Jimmy Ba
- **Year:** 2015
- **Venue:** International Conference on Learning Representations (ICLR 2015)
- **DOI / URL:** [https://doi.org/10.48550/arXiv.1412.6980](https://doi.org/10.48550/arXiv.1412.6980)
- **Verification Status:** `VERIFIED`
- **Used in Report:** Section 16 (Training Methodology), Section 31 (References)
- **Notes:** Foundational stochastic gradient optimization algorithm.

---

### REFERENCE 09
- **Title:** WHO Classification of Tumours of Soft Tissue and Bone (5th Edition)
- **Authors:** WHO Classification of Tumours Editorial Board
- **Year:** 2020
- **Venue:** World Health Organization International Agency for Research on Cancer (IARC), Lyon, France
- **ISBN / URL:** ISBN 978-92-832-4502-5
- **Verification Status:** `VERIFIED`
- **Used in Report:** Section 10 (Dataset Cohort), Section 13 (5-Class Taxonomy), Section 31 (References)
- **Notes:** Authoritative international medical reference standard defining the histological and radiographic diagnostic criteria for bone neoplasms.

---

### REFERENCE 10
- **Title:** Computational Radiomics System to Decode the Radiographic Phenotype
- **Authors:** Joost J.M. van Griethuysen, Andriy Fedorov, Chintan Parmar, Ahmed Hosny, Nicole Aucoin, Vivek Narayan, Renato G.H. Beets-Tan, Jean-Christophe Fillion-Robin, Steve Pieper, Hugo J.W.L. Aerts
- **Year:** 2017
- **Venue:** Cancer Research, 77(21):e104-e107
- **DOI / URL:** [https://doi.org/10.1158/0008-5472.CAN-17-0339](https://doi.org/10.1158/0008-5472.CAN-17-0339)
- **Verification Status:** `VERIFIED`
- **Used in Report:** Section 8 (Related Work), Section 31 (References)
- **Notes:** Primary reference for PyRadiomics feature extraction utilized in the Phase 31 multimodal ablation study.

---

### REFERENCE 11
- **Title:** Scikit-learn: Machine Learning in Python
- **Authors:** Fabian Pedregosa, Gaël Varoquaux, Alexandre Gramfort, Vincent Michel, Bertrand Thirion, Olivier Grisel, Mathieu Blondel, Peter Prettenhofer, Ron Weiss, Vincent Dubourg, Jake Vanderplas, Alexandre Passos, David Cournapeau, Matthieu Brucher, Matthieu Perrot, Édouard Duchesnay
- **Year:** 2011
- **Venue:** Journal of Machine Learning Research (JMLR), 12:2825-2830
- **DOI / URL:** [https://jmlr.org/papers/v12/pedregosa11a.html](https://jmlr.org/papers/v12/pedregosa11a.html)
- **Verification Status:** `VERIFIED`
- **Used in Report:** Section 12 (Patient Splitting), Section 31 (References)
- **Notes:** Primary reference for `StratifiedGroupKFold` used to enforce zero cross-fold patient leakage.

---

## 3. Summary of Verification Findings

- **Total References Audited:** 11
- **Verified References:** 11 / 11 (100.0%)
- **Partially Verified References:** 0
- **Verification Required References:** 0
- **Fabricated References / Fake DOIs:** 0
- **Audit Verdict:** `PASS`
