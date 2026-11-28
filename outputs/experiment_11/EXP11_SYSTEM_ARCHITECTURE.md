# Experiment 11 — OsteoXAI Production System Architecture
**Document ID:** `outputs/experiment_11/EXP11_SYSTEM_ARCHITECTURE.md`  
**Evaluation Target:** Production Application Architecture  
**Date:** 2026-09-13  
**Audit Status:** COMPLETE & VERIFIED  

---

## 1. Architectural Overview & Component Map

The OsteoXAI system is structured as a modular, decoupled full-stack medical AI application comprising:
1. **Backend Server (`backend/server.py`):** FastAPI application providing asynchronous REST endpoints and hosting the clinical explainability pipeline.
2. **Input Validation Layer (`backend/input_validator.py`):** A 12-signal heuristic and statistical gating engine verifying anatomical and radiological validity before inference.
3. **Image Preprocessing (`backend/preprocessing.py`):** CLAHE contrast enhancement, aspect-ratio preserving letterboxing, grayscale conversion, and ImageNet standardization.
4. **Deep Vision Backbone (`backend/deep_backbone.py`):** EfficientNet-B0 feature extractor generating 128D latent embeddings and 5D visual probabilities.
5. **Explainable Radiomics Engine (`backend/radiomics_engine.py`):** Comprehensive 26-descriptor texture, morphological, and domain oncology extractor.
6. **Production Hybrid Classifier (`backend/hybrid_classifier.py`):** Production multimodal classifier combining 128D embeddings, scaled deep probabilities, and 12 oncology radiomic features into a geometric consensus ensemble with normal bone anchoring.
7. **Multi-Tier XAI Suite (`backend/xai_engine.py` & `backend/gradcam_pp.py`):** Grad-CAM, Grad-CAM++, Saliency, KernelSHAP, LIME superpixels, and interactive Counterfactual simulation.
8. **Clinical Reporting Engine (`backend/report_generator.py`):** Automated generation of comprehensive, self-contained HTML clinical diagnostic consultation summaries.
9. **Preset Clinical Library (`backend/clinical_cases.py`):** Curated library of benchmark cases with radiological histories and synthetic bone scan generation.
10. **PACS Workstation Frontend (`frontend/`):** HTML5/Canvas workstation with multi-layer XAI blending, window/level adjustments, radar plots, and interactive what-if sliders.

---

## 2. Complete End-to-End System Pipeline Diagram

```mermaid
flowchart TD
    subgraph Client ["Client Layer (Browser / PACS UI)"]
        UI["Web Interface (frontend/index.html + app.js)"]
        Upload["File Upload or Preset Case Selection"]
        Canvas["DICOM/Canvas Multi-Layer Blending Engine"]
        ReportModal["Clinical Report Modal & Print Preview"]
        CFSliders["Interactive Counterfactual Sliders"]
    end

    subgraph API ["API & Routing Layer (backend/server.py)"]
        FastAPI["FastAPI App (CORS, Static Files, Middleware)"]
        HealthRoute["GET /health"]
        CasesRoute["GET /api/cases"]
        AnalyzeRoute["POST /api/analyze"]
        CFRoute["POST /api/counterfactual"]
        ReportRoute["GET /api/report"]
        BenchmarkRoute["GET /api/benchmark"]
    end

    subgraph Ingestion ["Ingestion & Safety Gate"]
        Validator["InputValidator (backend/input_validator.py)"]
        AnatGate{"12-Signal Validation Passed?"}
        Reject400["HTTP 400 Bad Request (Detailed Telemetry)"]
        InvertCheck["Photonegative Detection & Inversion"]
        Preproc["Preprocessor (backend/preprocessing.py: CLAHE, Letterbox, 384x384)"]
    end

    subgraph DeepBranch ["Deep Vision Pipeline"]
        EffNet["EfficientNet-B0 (backend/deep_backbone.py)"]
        Weights[("Production Weights: bone_tumor_efficientnet.pth")]
        Embedding["128D Latent Feature Embedding"]
        DeepProbs["5D Visual Class Probabilities"]
    end

    subgraph RadBranch ["Domain Radiomics Pipeline"]
        RadEngine["RadiomicsEngine (backend/radiomics_engine.py)"]
        AutoROI["Lesion Localization & Active Contour"]
        RadExtract["26 Numerical Descriptors (GLCM, Morphology, Oncology)"]
        OncSlice["12 Oncology Features Sliced (Indices 14..25)"]
    end

    subgraph Fusion ["Multimodal Hybrid Classification"]
        Norm["Production Normalization (fusion_means, fusion_stds)"]
        LinearHead["Linear Multimodal Classifier (145D -> 5D Logits)"]
        Ensemble["Log-Linear Geometric Consensus (50% CNN + 50% Radiomics)"]
        AnchorRule{"Deep Normal >= 0.50 & Normal >= Benign?"}
        LogitBoost["Normal Anchoring Rule: log_probs[4] += 1.5"]
        Softmax["Final Probabilities & Discrete Class Decision"]
    end

    subgraph XAI ["Multi-Tier Explainability Layer"]
        CAM["Grad-CAM & Grad-CAM++ (backend/gradcam_pp.py)"]
        Saliency["Vanilla Gradient Saliency"]
        SHAP["KernelSHAP Feature Attribution (Tree/Kernel Explainer)"]
        LIME["LIME Superpixel Perturbation"]
        Concepts["Clinical Concept Extraction (Lodwick, Margins, Matrix)"]
        CFEngine["Counterfactual Simulator (backend/xai_engine.py)"]
    end

    subgraph Output ["Clinical Synthesis"]
        ReportGen["ReportGenerator (backend/report_generator.py)"]
        HTMLReport["Self-Contained Diagnostic HTML Report"]
        JSONResp["Consolidated JSON Response"]
    end

    Upload --> UI
    UI --> AnalyzeRoute
    CFSliders --> CFRoute
    UI --> ReportRoute
    UI --> CasesRoute
    UI --> BenchmarkRoute

    AnalyzeRoute --> Validator
    Validator --> AnatGate
    AnatGate -- No --> Reject400
    AnatGate -- Yes --> InvertCheck
    InvertCheck --> Preproc

    Preproc --> EffNet
    Weights --> EffNet
    EffNet --> Embedding
    EffNet --> DeepProbs

    Preproc --> RadEngine
    RadEngine --> AutoROI
    AutoROI --> RadExtract
    RadExtract --> OncSlice

    Embedding --> Norm
    DeepProbs --> Norm
    OncSlice --> Norm
    Norm --> LinearHead
    LinearHead --> Ensemble
    DeepProbs --> Ensemble
    Ensemble --> AnchorRule
    AnchorRule -- Yes --> LogitBoost
    AnchorRule -- No --> Softmax
    LogitBoost --> Softmax

    Softmax --> CAM
    Softmax --> SHAP
    Softmax --> LIME
    Softmax --> Concepts
    Preproc --> CAM
    Preproc --> Saliency

    CAM --> JSONResp
    SHAP --> JSONResp
    LIME --> JSONResp
    Concepts --> JSONResp
    Softmax --> JSONResp
    RadExtract --> JSONResp

    JSONResp --> UI
    UI --> Canvas
    CFRoute --> CFEngine --> UI
    ReportRoute --> ReportGen --> HTMLReport --> ReportModal
```

---

## 3. Directory Layout & Key File Mapping

| Directory / File | Description | Primary Role |
| :--- | :--- | :--- |
| `backend/server.py` | FastAPI Application Server | Main entrypoint for all REST endpoints, CORS, static file serving. |
| `backend/deep_backbone.py` | EfficientNet-B0 Vision Architecture | Extracts 128D penultimate embeddings and 5D class probabilities. |
| `backend/weights/` | Serialized Checkpoint Directory | Contains frozen `bone_tumor_efficientnet.pth` (40.9 MB). |
| `backend/hybrid_classifier.py` | Production Multimodal Classifier | 145D multimodal concatenation, normalization, and geometric consensus. |
| `backend/radiomics_engine.py` | Comprehensive Radiomics Suite | Computes 26 numerical descriptors across intensity, GLCM, morphology, and oncology. |
| `backend/input_validator.py` | Pre-Inference Quality & Anatomical Gate | 12-signal heuristic engine evaluating brightness, contrast, entropy, and bone edge densities. |
| `backend/preprocessing.py` | Image Conditioning Pipeline | CLAHE, aspect-ratio letterboxing, and normalization. |
| `backend/xai_engine.py` | Master Explainability Coordinator | Orchestrates SHAP, LIME, Saliency, Clinical Concepts, and Counterfactuals. |
| `backend/gradcam_pp.py` | Convolutional Activation Visualizer | Computes Grad-CAM and Grad-CAM++ feature attribution heatmaps. |
| `backend/clinical_cases.py` | Clinical Benchmark Library | Preset clinical cases and procedural bone scan rendering. |
| `backend/report_generator.py` | Diagnostic Report Generator | Generates standalone HTML medical consultations with embedded charts. |
| `frontend/index.html` | Web PACS Interface Layout | Diagnostic workstation DOM structure, control panels, and modals. |
| `frontend/app.js` | Client-Side Controller | Canvas multi-layer blending, Chart.js graphs, and API communication. |
| `frontend/styles.css` | Clinical Theme Stylesheet | Modern dark-mode PACS aesthetic with high-contrast medical visual cues. |
| `run.py` | Local Launcher Script | Environment orchestration and Uvicorn process initialization. |
| `test_system.py` | End-to-End Regression Suite | Validates core pipeline components without requiring live network sockets. |
| `Dockerfile` & `docker-compose.yml` | Containerized Deployment Configs | Production deployment specifications for containerized environments. |
