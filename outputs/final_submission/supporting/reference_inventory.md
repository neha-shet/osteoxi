# OsteoXAI: Authoritative Literature Reference Inventory

> **Freeze Notice:**  
> All results reported here are derived from the frozen OsteoXAI investigational system and authoritative Phase 42 evidence package. No model retraining or sealed-test evaluation was performed during document preparation.

**Authoritative Operational Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Evaluation Date:** September 20, 2026  

---

## 1. Verified Core Literature References

All citations cataloged below correspond to verified, peer-reviewed publications and international medical guidelines cited throughout the OsteoXAI project codebase, model cards, and audit reports. Zero references have been fabricated.

---

### Reference 1: Convolutional Architecture & Scaling
- **Title:** EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks
- **Authors:** Mingxing Tan, Quoc V. Le
- **Year:** 2019
- **Venue:** International Conference on Machine Learning (ICML 2019), PMLR 97:6105-6114
- **DOI / URL:** [https://doi.org/10.48550/arXiv.1905.11946](https://doi.org/10.48550/arXiv.1905.11946)
- **Where Used in Project:** Backbone convolutional architecture for the 5-class research classifier (`BoneTumorEfficientNetB0`).

---

### Reference 2: Gradient-Weighted Saliency Explanation
- **Title:** Grad-CAM: Visual Explanations from Deep Networks via Gradient-Based Localization
- **Authors:** Ramprasaath R. Selvaraju, Michael Cogswell, Abhishek Das, Ramakrishna Vedantam, Devi Parikh, Dhruv Batra
- **Year:** 2017
- **Venue:** IEEE International Conference on Computer Vision (ICCV 2017), pp. 618-626
- **DOI / URL:** [https://doi.org/10.1109/ICCV.2017.74](https://doi.org/10.1109/ICCV.2017.74)
- **Where Used in Project:** Standard Grad-CAM implementation (`backend/investigational_5class/xai_gradcam.py`) targeted at `model.features[8]`.

---

### Reference 3: Local Interpretable Model-Agnostic Explanations
- **Title:** "Why Should I Trust You?": Explaining the Predictions of Any Classifier
- **Authors:** Marco Tulio Ribeiro, Sameer Singh, Carlos Guestrin
- **Year:** 2016
- **Venue:** ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (KDD 2016), pp. 1135-1144
- **DOI / URL:** [https://doi.org/10.1145/2939672.2939778](https://doi.org/10.1145/2939672.2939778)
- **Where Used in Project:** Image LIME local surrogate engine (`backend/investigational_5class/xai_lime.py`).

---

### Reference 4: Unified Game-Theoretic Attribution (KernelSHAP)
- **Title:** A Unified Approach to Interpreting Model Predictions
- **Authors:** Scott M. Lundberg, Su-In Lee
- **Year:** 2017
- **Venue:** Advances in Neural Information Processing Systems 30 (NeurIPS 2017), pp. 4765-4774
- **DOI / URL:** [https://doi.org/10.48550/arXiv.1705.07874](https://doi.org/10.48550/arXiv.1705.07874)
- **Where Used in Project:** Sampled KernelSHAP superpixel attribution engine (`backend/investigational_5class/xai_shap.py`).

---

### Reference 5: Saliency Map Sanity Benchmarks
- **Title:** Sanity Checks for Saliency Maps
- **Authors:** Julius Adebayo, Justin D. Gilmer, Michael Muelly, Ian Goodfellow, Moritz Hardt, Been Kim
- **Year:** 2018
- **Venue:** Advances in Neural Information Processing Systems 31 (NeurIPS 2018), pp. 9505-9515
- **DOI / URL:** [https://doi.org/10.48550/arXiv.1810.03292](https://doi.org/10.48550/arXiv.1810.03292)
- **Where Used in Project:** Parameter randomization sanity benchmark in Phase 34, Phase 39, and Phase 39.1.

---

### Reference 6: Superpixel Image Segmentation (SLIC)
- **Title:** SLIC Superpixels Compared to State-of-the-Art Superpixel Methods
- **Authors:** Radhakrishna Achanta, Appu Shaji, Kevin Smith, Aurelien Lucchi, Pascal Fua, Sabine Süsstrunk
- **Year:** 2012
- **Venue:** IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI), 34(11):2274-2282
- **DOI / URL:** [https://doi.org/10.1109/TPAMI.2012.120](https://doi.org/10.1109/TPAMI.2012.120)
- **Where Used in Project:** Image segmentation layer for LIME and KernelSHAP ($K=32$, $M=30\text{--}36$ superpixels).

---

### Reference 7: Optimization & Weight Decay Regularization
- **Title:** Decoupled Weight Decay Regularization
- **Authors:** Ilya Loshchilov, Frank Hutter
- **Year:** 2019
- **Venue:** International Conference on Learning Representations (ICLR 2019)
- **DOI / URL:** [https://doi.org/10.48550/arXiv.1711.05101](https://doi.org/10.48550/arXiv.1711.05101)
- **Where Used in Project:** AdamW optimizer specification across all 5 ensemble training seeds.

---

### Reference 8: Stochastic Optimization Algorithms
- **Title:** Adam: A Method for Stochastic Optimization
- **Authors:** Diederik P. Kingma, Jimmy Ba
- **Year:** 2015
- **Venue:** International Conference on Learning Representations (ICLR 2015)
- **DOI / URL:** [https://doi.org/10.48550/arXiv.1412.6980](https://doi.org/10.48550/arXiv.1412.6980)
- **Where Used in Project:** Base optimization baseline.

---

### Reference 9: Clinical Bone Neoplasm Classification
- **Title:** WHO Classification of Tumours of Soft Tissue and Bone (5th Edition)
- **Authors:** WHO Classification of Tumours Editorial Board
- **Year:** 2020
- **Venue:** World Health Organization International Agency for Research on Cancer (IARC), Lyon, France
- **ISBN / URL:** ISBN 978-92-832-4502-5
- **Where Used in Project:** Clinical ground truth taxonomy definition for osteosarcoma, Ewing sarcoma, chondrosarcoma, and benign osteocartilaginous lesions.

---

### Reference 10: PyRadiomics Feature Extraction
- **Title:** Computational Radiomics System to Decode the Radiographic Phenotype
- **Authors:** Joost J.M. van Griethuysen, Andriy Fedorov, Chintan Parmar, Ahmed Hosny, Nicole Aucoin, Vivek Narayan, Renato G.H. Beets-Tan, Jean-Christophe Fillion-Robin, Steve Pieper, Hugo J.W.L. Aerts
- **Year:** 2017
- **Venue:** Cancer Research, 77(21):e104-e107
- **DOI / URL:** [https://doi.org/10.1158/0008-5472.CAN-17-0339](https://doi.org/10.1158/0008-5472.CAN-17-0339)
- **Where Used in Project:** 28 shape, first-order, and GLCM texture features in Phase 31 multimodal ablation.

---

### Reference 11: Cross-Validation & Group Stratification Standards
- **Title:** Scikit-learn: Machine Learning in Python
- **Authors:** Fabian Pedregosa, Gaël Varoquaux, Alexandre Gramfort, Vincent Michel, Bertrand Thirion, Olivier Grisel, Mathieu Blondel, Peter Prettenhofer, Ron Weiss, Vincent Dubourg, Jake Vanderplas, Alexandre Passos, David Cournapeau, Matthieu Brucher, Matthieu Perrot, Édouard Duchesnay
- **Year:** 2011
- **Venue:** Journal of Machine Learning Research (JMLR), 12:2825-2830
- **DOI / URL:** [https://jmlr.org/papers/v12/pedregosa11a.html](https://jmlr.org/papers/v12/pedregosa11a.html)
- **Where Used in Project:** `StratifiedGroupKFold` implementation guaranteeing patient-level fold isolation.
