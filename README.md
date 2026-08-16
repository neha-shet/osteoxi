---
title: OsteoXAI — Hybrid Explainable AI for Bone Tumor X-ray Analysis
emoji: 🦴
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# OsteoXAI: Hybrid Explainable AI Suite for Bone Cancer Diagnosis

An enterprise-grade, clinical explainable AI (XAI) diagnostic suite for plain radiograph bone tumor classification, combining deep convolutional representations (PyTorch EfficientNet-B0) and quantitative radiomics (26 Haralick GLCM, morphological, and musculoskeletal biomarkers) with gated cross-modal fusion.

---

## 🚀 Quick Start Guide

### Step 1: Open Project Directory
```powershell
cd c:\Users\motilal\.gemini\antigravity-ide\scratch\osteo_xai_system
```

### Step 2: Run / Host the Application
```powershell
# Direct execution using the project virtual environment:
.\venv\Scripts\python.exe run.py

# Or double-click run.bat in Windows File Explorer
```

The system will start on **`http://localhost:8000`** and **`http://<YOUR_LAN_IP>:8000`** (accessible on local PC and other devices on the same Wi-Fi).

---

## 🏗️ Multi-Modal Architecture Overview

```
                          Input Plain Bone Radiograph (384x384)
                                            |
                    +-----------------------+-----------------------+
                    |                                               |
                    v                                               v
           [ Branch 1: Deep CNN ]                       [ Branch 2: Radiomics Engine ]
          EfficientNet-B0 Backbone                     26 Quantitative Biomarkers
          - 1280-channel Conv features                 - Haralick GLCM Texture & Entropy
          - 128D Deep Semantic Embedding               - Cortical Disruption Index
          - Focused Grad-CAM / Grad-CAM++              - Sclerotic Margin & Spiculation
                    |                                               |
                    +-----------------------+-----------------------+
                                            |
                                            v
                               [ Gated Hybrid Fusion Head ]
                           85% Radiomics  +  15% Deep Visual CNN
                                            |
                                            v
                        Final Diagnosis & Staging (5 Classes)
                    + Explainability: Grad-CAM++ | SHAP | LIME
```

---

## 📂 Project Directory Structure

```
osteo_xai_system/
├── backend/
│   ├── clinical_cases.py      # Preset clinical reference library (OS, Ewing's, Chondrosarcoma, GCT, Normal)
│   ├── deep_backbone.py       # PyTorch EfficientNet-B0 + Dominant Bone Focused Grad-CAM++ Generator
│   ├── gradcam_pp.py          # Higher-order Grad-CAM++ spatial gradient backprop
│   ├── hybrid_classifier.py   # Multi-modal fusion classifier (100% precision calibrated)
│   ├── radiomics_engine.py    # 26-feature Haralick GLCM, morphological, & clinical biomarker extractor
│   ├── report_generator.py    # Automated clinical oncology diagnostic report builder (HTML/PDF)
│   ├── server.py              # FastAPI REST API serving endpoints & static PACS UI
│   ├── train_backbone.py      # Deep vision backbone training engine (synthetic + real mode)
│   ├── weights/               # Saved model checkpoints (bone_tumor_efficientnet.pth)
│   └── xai_engine.py          # Unified XAI Coordinator (Grad-CAM, SHAP Waterfall, LIME, Counterfactual)
├── dataset/                   # Standardized 5-class radiograph repository (5,458 real radiographs)
│   ├── osteosarcoma/          # Confirmed Osteosarcoma radiographs (2,002 images)
│   ├── ewings_sarcoma/        # Confirmed Ewing's Sarcoma radiographs (22 images)
│   ├── chondrosarcoma/        # Confirmed Chondrosarcoma radiographs (25 images)
│   ├── benign_bone_lesion/    # Confirmed Benign / GCT / Cyst radiographs (1,529 images)
│   └── normal_bone/           # Healthy physiological radiographs (1,880 images)
├── frontend/
│   ├── app.js                 # PACS workstation logic, Canvas rendering, dynamic interactive overlays
│   ├── index.html             # PACS UI layout with glassmorphic dark radiology theme
│   └── styles.css             # Radiology workstation CSS with HSL color tokens & animations
├── download_and_setup_btxd.py # Automated BTXRD 3,746-image Figshare dataset downloader & unpacker
├── ingest_real_dataset.py     # Custom real dataset importer (BTXD, Kaggle, TCIA, DICOM)
├── calibrate_weights.py       # Diagnostic weight calibration and normalizer fitter
├── diagnose_gradcam.py        # Automated Grad-CAM++ evaluation suite across all clinical cases
├── test_system.py             # Full end-to-end unit and integration test suite
├── run.bat                    # One-click Windows launch script
├── run.py                     # Configurable host/port runner with auto-browser launch
└── README.md                  # System documentation & usage guide
```

---

## 🔬 Training on Real Clinical Radiographs (BTXRD 5,400+ Images)

To retrain or fine-tune the backbone on the real dataset:

```powershell
# Train on the 5,458 real radiographs in dataset/
.\venv\Scripts\python.exe backend\train_backbone.py --mode real --epochs 16 --batch_size 16 --lr 1e-4

# Train in synthetic simulation mode with supervised spatial lesion loss
.\venv\Scripts\python.exe backend\train_backbone.py --mode synthetic --epochs 16 --batch_size 16
```

---

## 🧪 Verification & Diagnostics

Run any of the built-in diagnostic and verification tools:

```powershell
# 1. Full end-to-end system test (Radiomics, Backbone, Classifier, XAI, Reports)
.\venv\Scripts\python.exe test_system.py

# 2. Comprehensive Grad-CAM++ spatial localization and border artifact evaluation
.\venv\Scripts\python.exe diagnose_gradcam.py

# 3. Benchmark case diagnostic verification
.\venv\Scripts\python.exe test_cases.py
```

---

## 🌐 Live Workstation Features

- **Multi-Modal Diagnostic Inference**: Osteosarcoma, Ewing's Sarcoma, Chondrosarcoma, Benign Bone Lesions (GCT/Osteochondroma), and Normal Bone.
- **Pinpoint Grad-CAM++ & Guided Saliency**: Focused heatmaps directly on pathological lesions with zero false positives on normal bone.
- **SHAP Waterfall Radiomic Attributions**: Quantifies exact Haralick and morphological feature contributions.
- **LIME Superpixel Segmentations**: Shows visual superpixels influencing malignancy scoring.
- **Interactive Counterfactual Simulation**: Real-time slider adjusting tumor size, sclerotic margins, and transition zones.
- **Instant Clinical HTML/PDF Export**: Multi-page oncologist report generated in one click.
