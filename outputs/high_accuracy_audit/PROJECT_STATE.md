# OsteoXAI — System & Repository Audit: PROJECT_STATE.md
**Audit Execution Date**: 2026-09-12  
**Platform**: Windows / Python 3.14.6 x64 / PyTorch 2.13.0+cpu  
**Source Code Root**: `c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system`

---

## 1. Executive Summary of Project State

OsteoXAI is an end-to-end musculoskeletal oncology diagnostic platform designed for plain bone radiographs. The repository contains a complete working application composed of:
1. **PyTorch Deep Vision Backbone**: `EfficientNet-B0` with projection embedding and two classification heads (binary and multi-class).
2. **Quantitative Radiomics Engine**: Extracts 26 Haralick, morphological, and bone oncology biomarkers with an autonomous lesion segmenter.
3. **Multimodal Hybrid Classifier**: 145-dimensional feature fusion head (128D deep embedding + 5D deep visual probabilities + 12D oncology radiomics) with a log-linear geometric consensus ensemble.
4. **Multi-Tier Explainability (XAI)**: Native Grad-CAM, Grad-CAM++, guided saliency, SHAP waterfall attributions, LIME SLIC superpixel segmentation, MSK clinical concept translation, and interactive counterfactual simulation.
5. **Interactive Web PACS Workstation**: Glassmorphic dark radiology viewer built in HTML5/CSS/Vanilla JS Canvas with real-time layer blending, Window/Level adjustments, medical colormaps, radar charts, and automated HTML/PDF clinical report generation.
6. **FastAPI Backend Server**: REST API providing `/api/analyze`, `/api/cases`, `/api/counterfactual`, `/api/report`, `/api/benchmark`, and `/health`.

---

## 2. Inventory of Repository Components

| Component | Source File | Status & Verified Functionality |
| :--- | :--- | :--- |
| **Deep Backbone** | `backend/deep_backbone.py` | Operational. Pretrained weights `backend/weights/bone_tumor_efficientnet.pth` (5,658,859 parameters) load strictly. |
| **Grad-CAM++** | `backend/gradcam_pp.py` | Operational. Exact 1st, 2nd, 3rd order gradient computation hooked at `features[8]`. |
| **Radiomics Engine** | `backend/radiomics_engine.py` | Operational. Extracts 26 features across intensity, Haralick GLCM, morphology, and MSK biomarkers. |
| **Hybrid Classifier** | `backend/hybrid_classifier.py` | Operational. 145D multimodal fusion vector with log-linear consensus and normal gating. |
| **Canonical Preprocessing** | `backend/preprocessing.py` | Operational. Aspect-ratio preserving letterboxing (224x224) with inverse coordinate mapping. |
| **XAI Engine** | `backend/xai_engine.py` | Operational. Coordinates Grad-CAM, Grad-CAM++, Saliency, SHAP, LIME, and counterfactuals. |
| **Report Generator** | `backend/report_generator.py` | Operational. Outputs multi-page clinical HTML diagnostic reports with embedded base64 heatmaps. |
| **Clinical Cases** | `backend/clinical_cases.py` | Operational. 6 benchmark preset cases with procedural medical radiograph generation. |
| **Server & API** | `backend/server.py` | Operational. FastAPI serving endpoints with 6-stage anti-spoofing input validation. |
| **PACS UI** | `frontend/app.js`, `index.html` | Operational. HTML5 canvas, Window/Level, colormaps, telemetry HUD, Chart.js radar & SHAP waterfall. |
| **Streamlit App** | `streamlit_app.py` | Operational. Alternative lightweight research interface. |
| **Testing Suite** | `test_system.py` | Passed. End-to-end integration test passes with 100% success. |

---

## 3. Discrepancies Between Documentation and Reality

The empirical repository audit revealed significant differences between the markdown documentation and the actual filesystem:

1. **Dataset Image Counts**:
   - *Documentation claimed*: 5,458 images (2,002 Osteosarcoma, 22 Ewing's, 25 Chondrosarcoma, 1,529 Benign, 1,880 Normal).
   - *Actual filesystem count*: **3,762 images** (298 Osteosarcoma, 29 Ewing's Sarcoma, 18 Chondrosarcoma, 1,527 Benign Bone Lesions, 1,890 Normal Bone). The actual count directly matches the official Figshare BTXRD dataset (3,746 cases + 16 benchmark cases).
2. **Pathology Source in Raw BTXRD**:
   - In `raw_btxrd/BTXRD/dataset.xlsx`, there are only two primary malignant labels: `osteosarcoma` (297) and `other mt` (45).
   - `ewings_sarcoma` and `chondrosarcoma` in `dataset/` were mapped from `other mt` based on anatomical bone site in `download_and_setup_btxd.py`.
3. **Duplicate Cross-Class Files**:
   - 2 exact duplicate image pairs exist across `benign_bone_lesion` and `normal_bone`:
     - `IMG000591.png` (Benign) == `IMG003456.png` (Normal)
     - `IMG000707.png` (Benign) == `IMG003346.png` (Normal)
4. **Input Validation Vulnerabilities**:
   - Non-radiographic documents, uniform noise, and blank images are correctly rejected by the current heuristics.
   - However, non-bone cross-sectional scans (e.g., Brain MRI, Head CT) pass through the current validation heuristic because they possess dark background air and circular/elliptical structures with bone-like intensity thresholds.

---

## 4. Current Baseline Quantitative Performance

Evaluated on $N = 227$ stratified real radiograph samples across all 5 classes using the existing checkpoint:
* **Overall Accuracy**: **82.38%**
* **Macro F1-Score**: **0.8440**
* **Balanced Accuracy**: **0.8300**
* **Normal Bone Recall**: **86.67%** (52 / 60)
* **Normal Bone Specificity**: **88.62%** (148 / 167)
* **Normal Bone False Positive Rate**: **11.38%**
* **Key Confusion Zone**: 17 Benign Lesions were predicted as Normal Bone, and 7 Normal Bones were predicted as Benign Lesions. This accounts for **75.0% of all system errors**.
