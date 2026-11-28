# OsteoXAI — Comprehensive Live Demonstration Guide

**System:** OsteoXAI — Multimodal Explainable AI for Orthopedic Oncology Decision Support  
**Document Type:** Live Demonstration & Presentation Runbook  
**System Status:** Production ML Baseline FROZEN (Candidate C Archived)  
**Governance Standard:** Educational Prototyping & Clinical Research Decision Support  

---

## 1. Project Overview

OsteoXAI is an advanced multimodal Explainable AI (XAI) clinical decision-support workstation designed to assist orthopedic specialists and radiologists in evaluating primary bone neoplasms on standard plain radiographs.

Primary bone tumors—such as Osteosarcoma, Chondrosarcoma, and Ewing's Sarcoma—are rare, biologically aggressive malignancies whose subtle radiologic features often overlap with benign bone lesions (e.g., Osteochondroma, Enchondroma, Osteoid Osteoma) and normal bone anatomical variants.

### Architectural Pipeline
1. **Input Radiograph Validation:** Aspect-ratio validation, bit-depth normalization, and resolution standardization (224 x 224).
2. **Deep Vision Backbone:** Transfer-learned EfficientNet backbone extracting a 128-dimensional dense visual feature embedding vector.
3. **Radiological / Radiomic Profiling:** Quantitative texture extraction using Gray-Level Co-occurrence Matrix (GLCM) computing Haralick features (contrast, dissimilarity, homogeneity, energy, correlation, ASM) from the tumor analysis region.
4. **Multimodal Late Fusion:** Integration of deep convolutional representations with texture radiomics to produce a five-class calibrated probability distribution.
5. **Multi-Method Explainability Suite:** Real-time spatial explanation via Grad-CAM, Grad-CAM++, Guided Saliency Gradients, and LIME superpixel surrogates.
6. **Counterfactual Simulation Engine:** Dynamic what-if analysis quantifying how localized lesion modifications (density, texture homogeneity, lesion perimeter) alter diagnostic model probabilities.
7. **Clinical Consultation Report Generation:** Exportable HTML/PDF clinical audit report with human review attestation and mandatory regulatory disclaimers.

---

## 2. Startup Command

To launch the unified workstation in presentation mode:

```bash
# Recommended: Standard launcher with automatic browser opening
python run.py

# Headless / presentation terminal (does not auto-open browser):
python run.py --no-browser
```

### Server Verification
The workstation prints a clean startup banner:
```
======================================================================
                  OSTEOXAI WORKSTATION SERVER                         
======================================================================
[INFO] Local IP Address   : http://127.0.0.1:8000
[INFO] Network Address    : http://192.168.x.x:8000
[INFO] API Health Check   : http://127.0.0.1:8000/api/health
======================================================================
```

---

## 3. Local URL

- **Workstation UI:** `http://localhost:8000` (or `http://127.0.0.1:8000`)
- **API Health Endpoint:** `http://localhost:8000/api/health`
- **Clinical Report Endpoint:** `http://localhost:8000/api/report`
- **Interactive API Docs (Swagger):** `http://localhost:8000/docs`

---

## 4. Demo Prerequisites

1. **Hardware:** Standard laptop or desktop (Windows, macOS, or Linux). GPU acceleration is automatically utilized if available; CPU fallback operates seamlessly (~300–600 ms inference latency).
2. **Software:** Python 3.10+ (tested on Python 3.10, 3.11, 3.12, 3.14). Modern Chromium browser (Google Chrome, Microsoft Edge, Brave) recommended.
3. **Display Resolution:** Optimized for standard presentation displays (1920 x 1080, 1440 x 900, or 1366 x 768).
4. **Dependencies:** PyTorch, Torchvision, FastAPI, Uvicorn, Scikit-image, Pillow, NumPy, SciPy.

---

## 5. Recommended Demo Case Order

The OsteoXAI workstation includes six curated benchmark clinical demo cases covering malignant, benign, and normal bone categories:

| Order | Case ID | Anatomical Site | Expected Class | Strategic Demo Objective |
|:---:|:---|:---|:---|:---|
| **1** | `CASE-OS-01` | Distal Femur | **Osteosarcoma** | **Hero malignant case:** High model confidence, clear sunburst periosteal reaction on Grad-CAM++, high GLCM contrast, dynamic counterfactual shifts. |
| **2** | `CASE-EW-02` | Midshaft Fibula / Tibia | **Ewing's Sarcoma** | **Academic honesty case:** Demonstrates diaphyseal permeative lesion, rare-class disclosure notice, and explains class imbalance. |
| **3** | `CASE-CS-03` | Proximal Humerus | **Chondrosarcoma** | **Cartilaginous matrix case:** Rings-and-arcs chondroid calcification highlighted across saliency and Grad-CAM layers. |
| **4** | `CASE-BEN-04` | Distal Radius | **Benign Bone Lesion** | **Non-malignant tumor case:** Well-circumscribed osteolytic lesion with sclerotic rim; low urgency indicator. |
| **5** | `CASE-NORM-06` | Proximal Tibia | **Normal Bone** | **Negative baseline & reset verification:** Clear trabecular architecture, zero malignancy probabilities, demonstrates clean reset state. |
| *(Alt)* | `CASE-GCT-05` | Distal Femur Epiphysis | **Benign / GCT** | **Epiphyseal lesion case:** Shows subarticular geographic lucency. |

---

## 6. 3-Minute Demo Flow

*Designed for fast hackathon judging rounds or lightning academic sessions.*

1. **0:00–0:20 — The Problem:** Open on Hero landing screen. State that primary bone cancers are rare and devastating, where early differentiation between malignant and benign lesions prevents amputation or fatal delays.
2. **0:20–0:45 — Enter Workstation:** Click **"ENTER DIAGNOSTIC WORKSTATION"**. Highlight the dark-mode clinical UI, interactive anatomical skeleton, and preset benchmark library.
3. **0:45–1:15 — Case Analysis (`CASE-OS-01`):** Select `CASE-OS-01` (Distal Femur Osteosarcoma). Point out immediate classification (**Osteosarcoma**), calibrated probability distribution (90%+ Osteosarcoma), and HIGH CLINICAL URGENCY badge.
4. **1:15–1:50 — Explainable AI (XAI):** Toggle through the layer controls:
   - **Grad-CAM / Grad-CAM++:** Shows focus on aggressive periosteal elevation (Codman triangle).
   - **Comparison Wipe:** Drag the slider across the canvas to compare original radiograph with deep heatmaps.
5. **1:50–2:15 — Radiomics & Analysis Region:** Open the Analysis Region panel to show quantitative GLCM texture metrics (Haralick contrast, dissimilarity, homogeneity) grounding the visual prediction.
6. **2:15–2:35 — Counterfactual Simulation:** Drag the **Density** or **Texture Homogeneity** slider. Show live probability recalculation: simulate sclerosis reduction and observe probability redistribution.
7. **2:35–2:50 — AI-Assisted Clinical Report:** Click **"GENERATE REPORT"**. Show the comprehensive diagnostic consultation report preview with human sign-off section.
8. **2:50–3:00 — Responsible AI & Safety:** Point out the mandatory regulatory notice: *"AI-assisted decision-support under clinician oversight; autonomous diagnosis is NOT established."*

---

## 7. 5-Minute Detailed Demo Flow

*Designed for comprehensive academic symposiums, mentor evaluations, or investor deep-dives.*

1. **0:00–0:45 — Introduction & Clinical Motivation:**
   - Explain the diagnostic hurdle: bone tumors represent <1% of all neoplasms, yet delayed diagnosis of osteosarcoma drops 5-year survival precipitously.
   - Introduce the hybrid paradigm: deep convolutional features combined with interpretable radiological texture radiomics.
2. **0:45–1:30 — Workstation Architecture & Navigation:**
   - Click **"ENTER DIAGNOSTIC WORKSTATION"**.
   - Show interactive SVG anatomical skeleton: click on the Femur or Tibia to automatically filter and load corresponding regional cases.
   - Mention the 6 benchmark demo cases.
3. **1:30–2:30 — Deep Dive on Malignant Presentation (`CASE-OS-01`):**
   - Select `CASE-OS-01`.
   - Discuss model output: class probabilities, diagnostic rationale text, and clinical triage urgency.
   - Explain the dual-stream feature extraction: 128D visual embeddings + GLCM Haralick texture metrics.
4. **2:30–3:30 — Multi-Modal Explainability & Comparison Wipe:**
   - Demonstrate Grad-CAM, Grad-CAM++, Guided Saliency Gradients, and LIME superpixels.
   - Activate the interactive Comparison Wipe tool; smoothly sweep the divider to prove the model attends to true osteolytic destruction rather than soft-tissue borders or collimator markers.
5. **3:30–4:15 — Counterfactual What-If Reasoning:**
   - Explain why radiologists mistrust black-box systems: *"What would change the model's mind?"*
   - Adjust the lesion homogeneity and perimeter sliders. Show how the counterfactual engine computes the minimum perturbation necessary to transition the prediction from Osteosarcoma to Benign.
6. **4:15–4:45 — Diagnostic Report & Clinical Governance:**
   - Trigger the AI-Assisted Clinical Report modal.
   - Highlight the structured layout: patient demographics, anatomical landmarks, class probabilities, attention figures, and clinician attestation block.
7. **4:45–5:00 — Academic Honesty, Ewing's Limitation & Conclusion:**
   - Select `CASE-EW-02` to show the rare-class disclosure panel.
   - Conclude with strict clinical governance: OsteoXAI empowers clinicians through transparent interpretability without overclaiming autonomous readiness.

---

## 8. XAI Demonstration Sequence

When demonstrating explainability, follow this specific progression:

1. **Original Radiograph:** Display the raw grayscale radiograph. Point out the suspected lesion area to the audience.
2. **Grad-CAM++:** Activate Grad-CAM++. Explain that this layer weights positive gradients to map class-discriminative feature activations directly over the cortical breach.
3. **Guided Saliency Gradients:** Switch to Saliency. Highlight high-frequency edge gradients indicating bone spiculation and Codman's triangle.
4. **LIME (Local Interpretable Model-agnostic Explanations):** Switch to LIME. Point out superpixel segmentation boundaries that either support (green) or oppose (red) the malignant prediction.
5. **Interactive Split Wipe:** Turn on the Wipe Divider. Drag from left to right to demonstrate perfect pixel-level spatial registration between the radiograph anatomy and the XAI activation maps.

---

## 9. Counterfactual Demonstration

Explain the counterfactual simulation as a clinical reasoning test:
- **Concept:** Counterfactuals ask: *"What morphological adjustments would be required for the model to classify this lesion as Benign or Low-Grade?"*
- **Live Action:**
  1. Navigate to the **COUNTERFACTUAL SIMULATION** panel in the right sidebar.
  2. Increase the **Texture Homogeneity** slider to simulate a uniform, non-infiltrative benign matrix.
  3. Observe the immediate drop in Osteosarcoma confidence and the rise in Benign Bone Lesion probability.
  4. Click **Reset Perturbations** to instantly restore the original baseline analysis.

---

## 10. Report Demonstration

1. Click the **"GENERATE REPORT"** button in the top action bar.
2. Observe the multi-stage research validation overlay:
   - *Assembling Multimodal Feature Vectors...*
   - *Compiling XAI Attention Maps & Heatmaps...*
   - *Validating Research Attestation & Disclaimers...*
   - *Finalizing AI-Assisted Clinical Report...*
3. The report iframe renders a print-ready consultation document containing:
   - Institutional header & scan timestamp
   - Five-class probability breakdown
   - Multi-layer XAI composite figures
   - Quantitative radiomic profile
   - Mandatory human sign-off block with signature lines

---

## 11. Safety Explanation

Always articulate OsteoXAI's three safety pillars during any presentation:

1. **Human-in-the-Loop Mandate:** OsteoXAI is strictly an investigative decision-support tool. It never renders an autonomous medical judgment.
2. **Prominent Uncertainty & Calibrated Probabilities:** High numerical softmax outputs are never equated with clinical certainty. The system discloses class confidence with calibrated distributions.
3. **Mandatory Regulatory Attestation:** Prominently featured on the workstation topbar, report modal, and exported documents:
   > *"Clinical validity, regulatory clearance, and suitability for autonomous clinical diagnosis are NOT ESTABLISHED. OsteoXAI is an investigative AI-assisted clinical decision-support and interpretability tool intended for research under qualified clinician oversight."*

---

## 12. Known Limitations & Academic Defensibility

Be proactive and transparent about system limitations:

- **Ewing's Sarcoma Representation:** Ewing's Sarcoma represents a known rare class in the development data (~23 cases vs. >1,200 benign cases; ~52.7:1 imbalance). In Experiment 13 locked testing, Candidate C (Focal Loss) was scientifically evaluated and rejected because it failed to generalize without degrading osteosarcoma recall. Production baseline was intentionally retained to prevent tumor false-negatives.
- **2D Plain Radiograph Input:** Radiographs lack 3D volumetric depth. Definitive staging requires cross-sectional CT/MRI and histopathological biopsy.
- **Single-Center Retrospective Development:** The historical benchmark cohort (N = 1,441) serves as an educational prototyping benchmark, not multi-center prospective validation.

---

## 13. Troubleshooting

| Symptom | Cause | One-Step Remediation |
|:---|:---|:---|
| **Port 8000 already in use** | A prior server instance is active. | Run `Get-Process python | Stop-Process` (PowerShell) or launch on alternative port: `uvicorn backend.server:app --port 8001`. |
| **Blank canvas on case load** | Browser cached previous asset. | Click `+ New Scan` (or click brand logo) to execute clean workstation reset, then re-select case. |
| **XAI layer slow to render** | CPU computation of LIME superpixels. | Allow 1–2 seconds for LIME/SHAP calculation. Grad-CAM and Grad-CAM++ render in <100ms. |
| **Report modal shows blank frame** | Browser popup/iframe restriction. | Direct navigation to `http://localhost:8000/api/report` displays the full report. |

---

## 14. Shutdown Procedure

To cleanly terminate the workstation session:
1. In the terminal window running `python run.py`, press `Ctrl + C`.
2. The Uvicorn server will perform a graceful shutdown and release port 8000.
3. Close the browser tab.
