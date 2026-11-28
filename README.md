# OsteoXAI: Multimodal Explainable AI for Bone Neoplasm Decision Support

OsteoXAI is an advanced multimodal Explainable AI (XAI) clinical decision-support workstation designed to assist orthopedic specialists and radiologists in evaluating primary bone lesions on standard plain radiographs.

> **MANDATORY RESEARCH & REGULATORY NOTICE:**  
> Clinical validity, regulatory clearance, and suitability for autonomous clinical diagnosis are **NOT ESTABLISHED**. OsteoXAI is an investigative AI-assisted clinical decision-support and interpretability tool intended for educational prototyping and research under qualified clinician oversight.

---

## 🚀 Quick Start Guide

Follow these verified steps to run the OsteoXAI workstation locally:

### Step 1: Install Dependencies
Ensure Python 3.10+ is installed on your system. Install the required packages:

```bash
pip install torch torchvision fastapi uvicorn scikit-image pillow numpy scipy jinja2
```

### Step 2: Start the Application
Launch the unified OsteoXAI workstation server:

```bash
# Recommended: Launches server and automatically opens workstation in default browser
python run.py

# Optional: Headless mode (server only, no automatic browser launch)
python run.py --no-browser
```

### Step 3: Open Browser
If not automatically opened, navigate to:
- **Workstation UI:** [http://localhost:8000](http://localhost:8000)
- **Interactive API Documentation:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **API Health Check:** [http://localhost:8000/api/health](http://localhost:8000/api/health)

### Step 4: Run the Clinical Demo Flow
1. On the landing page, click **"ENTER DIAGNOSTIC WORKSTATION"**.
2. Select **`CASE-OS-01`** (Distal Femur Osteosarcoma) from the left case library.
3. Observe the calibrated 5-class probability distribution, diagnostic rationale, and clinical urgency indicator.
4. Explore the **Model Attention** layers:
   - **Grad-CAM & Grad-CAM++**: Focused attention over the cortical destruction and Codman's triangle.
   - **Guided Saliency Gradients**: Edge-level mineralization and bone spiculation.
   - **LIME Superpixels**: Morphological regions supporting or opposing the classification.
   - **Comparison Wipe**: Interactive split-divider comparing raw radiograph to model heatmaps.
5. In the right sidebar, expand the **Analysis Region** card to review quantitative Haralick GLCM texture metrics (contrast, dissimilarity, homogeneity).
6. Under **Counterfactual Simulation**, adjust the **Texture Homogeneity** slider to observe dynamic real-time probability redistribution.

### Step 5: Generate AI-Assisted Clinical Report
1. Click the **"GENERATE REPORT"** button in the top navigation bar.
2. Review the four-stage validation sequence.
3. Inspect the comprehensive clinical consultation report preview, complete with patient demographics, multi-layer XAI composite figures, radiomics profile, and clinician sign-off block.

---

## 🧪 System Diagnostics & Verification

Run the automated validation suites:

```bash
# 1. Complete end-to-end demo verification (backend, cases, XAI, reports)
python verify_demo.py

# 2. Comprehensive backend unit and integration test suite
python test_system.py
```

Both commands should complete with 100% of checks passing.

---

## 🏗️ Architecture & Multimodal Pipeline

```
                     Input Plain Bone Radiograph (224x224)
                                       |
                +----------------------+----------------------+
                |                                             |
                v                                             v
     [ Deep CNN Backbone ]                       [ Radiomics Engine ]
    PyTorch EfficientNet-B0                    Quantitative Biomarkers
    - 128D Visual Feature Vector               - GLCM Haralick Contrast
    - Focused Grad-CAM / Grad-CAM++            - Dissimilarity & Homogeneity
    - Saliency Gradients & LIME                - Energy & Structural ASM
                |                                             |
                +----------------------+----------------------+
                                       |
                                       v
                          [ Multimodal Late Fusion ]
                         Calibrated Decision Head
                                       |
                                       v
                    5-Class Diagnostic Probability Distribution
          (Osteosarcoma, Ewing's, Chondrosarcoma, Benign, Normal)
                                       |
                +----------------------+----------------------+
                |                                             |
                v                                             v
     [ Real-Time Explainability ]                 [ Counterfactual Engine ]
     Grad-CAM++, Saliency, LIME                   Dynamic Morphological Shifts
```

---

## 📂 Curated Demonstration Cases

OsteoXAI includes six benchmark clinical reference cases:

| Case ID | Anatomical Site | Diagnosis Category | Clinical Highlights |
|:---|:---|:---|:---|
| `CASE-OS-01` | Distal Femur | Osteosarcoma | Aggressive cortical destruction, sunburst periosteal reaction, Codman triangle |
| `CASE-EW-02` | Midshaft Fibula / Tibia | Ewing's Sarcoma | Permeative diaphyseal osteolysis, rare-class disclosure notice |
| `CASE-CS-03` | Proximal Humerus | Chondrosarcoma | Chondroid matrix mineralization with rings-and-arcs calcification |
| `CASE-BEN-04` | Distal Radius | Benign Bone Lesion | Well-circumscribed geographic osteolysis with narrow transition zone |
| `CASE-GCT-05` | Distal Femur Epiphysis | Benign / GCT | Subarticular epiphyseal lucency extending to subchondral bone |
| `CASE-NORM-06` | Proximal Tibia | Normal Bone | Intact cortical continuity, preserved trabecular architecture, negative baseline |

---

## 🔒 ML Governance & Frozen Baseline

In accordance with strict clinical AI governance protocols:
- **Authoritative Model:** Production EfficientNet-B0 backbone (`backend/weights/bone_tumor_efficientnet.pth`) and hybrid classifier (`backend/hybrid_classifier.py`) are cryptographically frozen.
- **Candidate C Archived:** Experimental Candidate C (Focal Loss, gamma=2.0) evaluated in Experiment 12/13 remains archived in `outputs/experiment_12/checkpoints/head_candidate_C.npz` and is not deployed due to lack of Ewing out-of-sample generalization.
- **Locked Test Isolation:** Test splits (`test_split_LOCKED.csv`) remain sealed to ensure out-of-sample integrity.
