# OSTEOXAI: ONE-PAGE RAPID DEFENSE CHEAT SHEET
## Key Project Metrics, Architectures & Defense Anchors for Viva Day
**Printable Summary Sheet** | *OsteoXAI Senior Capstone Academic Project*  

---

### 1. Project Identity & Problem
- **Project:** OsteoXAI — Explainable AI for Bone Tumor Classification from Plain Radiographs.
- **Problem:** Primary bone tumors (Osteosarcoma, Ewing's, Chondrosarcoma) have overlapping radiographic appearances and extreme real-world rarity, making automated diagnosis prone to false alarms and black-box opacity.

---

### 2. Five Diagnostic Categories
- `Class 0`: **Osteosarcoma** *(High-grade malignant osteoid-producing bone cancer)*
- `Class 1`: **Ewing's Sarcoma** *(Permeative small round cell diaphyseal malignancy)*
- `Class 2`: **Chondrosarcoma** *(Malignant cartilaginous matrix neoplasm)*
- `Class 3`: **Benign Bone Lesion** *(Non-malignant: osteochondroma, enchondroma, bone cyst, NOF)*
- `Class 4`: **Normal Bone** *(Healthy physiological skeletal architecture)*

---

### 3. Verified Dataset Numbers (BTXRD Repository)
- **Clean Repository:** **3,758 verified plain radiographs** (4 cross-class duplicates quarantined from 3,762).
- **Class Breakdown:** Normal: 1,890 ($50.3\%$) | Benign: 1,527 ($40.6\%$) | Osteosarcoma: 298 ($7.9\%$) | Ewing's: 29 ($0.77\%$) | Chondrosarcoma: 18 ($0.48\%$).
- **Partitions:** Train = **2,980** | Validation = **388** | Isolated Locked Test = **390**.
- **Rare Class Reality:** Training split contains only **23 Ewing** and **14 Chondrosarcoma** images ($1.24\%$ combined).

---

### 4. Technical Architecture Pipeline
- **Preprocessing:** Grayscale conversion $\to$ Lanczos-4 resize to $384 \times 384 \to$ range $[0, 1] \to$ letterbox pad to $224 \times 224 \to$ ImageNet normalization.
- **Deep Vision CNN:** EfficientNet-B0 (5.3M params) with final layer `features[8]` (1280 channels) $\to$ **128D compact embedding**.
- **Radiomics Engine:** **26 engineered features** (8 first-order statistics, 6 Haralick GLCM textures, 6 morphology descriptors, 6 bone oncology markers).
- **Multimodal Fusion:** **145D vector** ($128\text{D deep} + 5\text{D class probs} \times 2 + 12\text{D oncology radiomics}$) $\to$ standardized linear head $\to$ **Log-linear geometric consensus ensemble** ($50\%$ CNN $+ 50\%$ fusion head).
- **Input Validator:** Automated screening for non-radiographs, CT/MRI collages, inverted scans, and corrupted uploads.
- **Explainable AI (XAI):** Grad-CAM, Grad-CAM++, LIME superpixels, SHAP radiomic attribution, and gradient Saliency maps.

---

### 5. Locked-Test Benchmark Metrics ($N=390$)
- **Overall Tumor Sensitivity:** **85.13%** (166 / 195 tumor-bearing radiographs detected)
- **Osteosarcoma Recall:** **90.00%** (27 / 30 high-grade osteosarcomas correctly identified)
- **Normal Bone Specificity:** **71.79%** (140 / 195 normal bone radiographs correctly cleared)
- **Tumor $\to$ Normal Misses:** **29 cases** (Primary clinical false negative metric)
- **Balanced Accuracy:** **86.23%** | **Macro-F1:** **0.6695**
- **ECE (Calibration Error):** **0.1499** | **Brier Score:** **0.4434**
- **Ewing Recall (100%) & Chondro Recall (100%):** **SAMPLE SIZE CAVEAT:** Based on only 3 and 2 test images; cannot establish broad population generalization.

---

### 6. Rare-Class Forensic Audit Findings ($N=9$ External Web Images)
- **External Performance:** Chondrosarcoma = $3/5$ correct ($60\%$); Ewing's Sarcoma = $0/4$ correct ($0\%$).
- **Root Cause Ablation:** 5 of 6 failures originated **upstream in the deep CNN representation** (confusing thoracic Askin tumors or multi-modality CT collages). Exactly 1 case (`EXT_EW_01`) showed fusion suppression from Ewing (32.9%) to Benign (66.0%).
- **Key Thesis Finding:** *"Rare-class generalization is an upstream data scarcity problem, not a multimodal fusion failure."*

---

### 7. Governance Decisions & Defense Anchors
- **Candidate C Rejected:** Experimental focal-loss model was rejected because it degraded Osteosarcoma recall from 90% to 83.3% and increased tumor misses from 29 to 34. Safety-first governance preserved the baseline.
- **No Hardcoded Hacks:** Ad-hoc heuristic rules for rare classes were strictly rejected to prevent clinical false alarms.
- **Production Baseline Frozen:** 100% cryptographic SHA-256 hash match on all weights and inference code.

---

### 8. Core Limitations & Future Roadmap
- **Limitations:** Extreme class imbalance ($80:1$), small rare-class test counts, susceptibility to out-of-distribution scanner shifts, and lack of paired histological staging metadata.
- **Future Work:** Curation of $\ge 100$ biopsy-confirmed unique patients per rare class with strict patient-level split grouping before any model retraining.

---

### 9. Mandatory Regulatory Disclaimer
> **"OsteoXAI is an academic engineering capstone prototype developed for educational and experimental research. Clinical validity, regulatory clearance, and suitability for autonomous clinical diagnosis are NOT ESTABLISHED. Human specialist review is mandatory."**
