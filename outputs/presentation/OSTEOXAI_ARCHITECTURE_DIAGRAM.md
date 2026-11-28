# OSTEOXAI: SYSTEM ARCHITECTURE & COMPONENT TOPOLOGY
## End-to-End Component Specification & Dataflow Graph
**Project:** OsteoXAI — Explainable AI for Bone Tumor Classification  
**Academic Context:** Capstone Architecture Documentation  

---

## 1. High-Level System Topology (Mermaid)

```mermaid
flowchart TD
    subgraph UI ["User Layer (Frontend Workstation)"]
        CLIENT["Web Browser Client (HTML5 / Vanilla JS / CSS3)"]
        PACS["PACS-Style Medical Image Viewer"]
        SKELETON["Interactive SVG Skeleton Landmark Selector"]
        DASH["Explainability & Probability Dashboard"]
    end

    subgraph API ["Application & Routing Layer (FastAPI)"]
        SERVER["FastAPI Application Server (server.py)"]
        ENDPOINT_ANALYZE["POST /api/analyze"]
        ENDPOINT_REPORT["POST /api/report"]
        ENDPOINT_HEALTH["GET /api/health"]
    end

    subgraph VAL ["Ingestion & Verification Stage"]
        INPUT_VAL["Input Validator (input_validator.py)"]
        VAL_CHECK{"Is Radiograph Valid?"}
        REJECT["Reject Upload (400 Error Telemetry)"]
        PREPROC["Preprocessing Engine (preprocessing.py)"]
    end

    subgraph COMP ["Dual-Stream Representation Layer"]
        DEEP_BB["Deep Backbone Engine (deep_backbone.py)"]
        EFFNET["PyTorch EfficientNet-B0 Backbone"]
        RAD_ENG["Radiomics Engine (radiomics_engine.py)"]
        FEAT_EMB["128D Deep Feature Embedding"]
        FEAT_PROB["5D CNN Subtype Probabilities"]
        FEAT_BIN["2D Binary Normal/Tumor Probs"]
        FEAT_RAD["26 Radiomic Features (12 Clinical Descriptors)"]
    end

    subgraph FUS ["Diagnostic Synthesis Layer"]
        FUSION["Hybrid Classifier (hybrid_classifier.py)"]
        VEC_CAT["145D Multimodal Vector Concatenation"]
        NORM_HEAD["Z-Score Normalization & Linear Logistic Head"]
        CONSENSUS["Log-Linear Geometric Consensus Ensemble"]
        NORMAL_GATE["Physiological Normal Gate Prior (+1.5)"]
        DIAG_OUT["Calibrated 5-Class Diagnostic Probabilities & MSTS Staging"]
    end

    subgraph XAI ["Explainability & Interpretability Layer"]
        XAI_ENG["XAI Engine (xai_engine.py)"]
        GRADCAM["PyTorch Grad-CAM & Grad-CAM++ (gradcam_pp.py)"]
        LIME_ENG["LIME Superpixel Perturbation Engine"]
        SHAP_ENG["SHAP Radiomics Attribution Engine"]
        SALIENCY["Input Gradient Pixel Saliency Map"]
    end

    subgraph REP ["Clinical Communication Layer"]
        REPORT_GEN["Report Generator (report_generator.py)"]
        HTML_REP["Comprehensive Clinical Consultation HTML Report"]
    end

    %% Flow Connections
    CLIENT -->|Upload Image Multipart/Base64| ENDPOINT_ANALYZE
    ENDPOINT_ANALYZE --> SERVER
    SERVER --> INPUT_VAL
    INPUT_VAL --> VAL_CHECK
    VAL_CHECK -- "No (Corrupt / Non-X-ray)" --> REJECT
    REJECT --> CLIENT
    VAL_CHECK -- "Yes (Valid Radiograph)" --> PREPROC
    
    PREPROC -->|Grayscale, 384x384, Tensor| DEEP_BB
    PREPROC -->|Grayscale 384x384 Array| RAD_ENG
    
    DEEP_BB --> EFFNET
    EFFNET --> FEAT_EMB
    EFFNET --> FEAT_PROB
    EFFNET --> FEAT_BIN
    
    RAD_ENG --> FEAT_RAD
    
    FEAT_EMB --> VEC_CAT
    FEAT_PROB --> VEC_CAT
    FEAT_RAD --> VEC_CAT
    
    VEC_CAT --> NORM_HEAD
    NORM_HEAD --> CONSENSUS
    FEAT_PROB --> CONSENSUS
    FEAT_BIN --> NORMAL_GATE
    NORMAL_GATE --> CONSENSUS
    CONSENSUS --> DIAG_OUT
    
    DIAG_OUT --> XAI_ENG
    PREPROC --> XAI_ENG
    DEEP_BB --> GRADCAM
    GRADCAM --> XAI_ENG
    RAD_ENG --> SHAP_ENG
    SHAP_ENG --> XAI_ENG
    XAI_ENG --> LIME_ENG
    XAI_ENG --> SALIENCY
    
    DIAG_OUT --> REPORT_GEN
    XAI_ENG --> REPORT_GEN
    FEAT_RAD --> REPORT_GEN
    REPORT_GEN --> HTML_REP
    
    DIAG_OUT --> DASH
    XAI_ENG --> DASH
    HTML_REP --> CLIENT
```

---

## 2. Core Python Components & Architectural Mapping

Every component in the architecture maps directly to verified project source code:

| System Layer | Implementation File | Primary Responsibilities |
| :--- | :--- | :--- |
| **API & Routing** | `backend/server.py` | FastAPI application, CORS middleware, REST endpoints, base64 image parsing, error handling. |
| **Quality Screening** | `backend/input_validator.py` | Aspect ratio verification, dynamic range audit, non-radiographic detection, negative polarity check. |
| **Image Standardization** | `backend/preprocessing.py` | Lanczos-4 spatial resizing to $384 \times 384$, letterboxing to $224 \times 224$, ImageNet channel normalization. |
| **Deep Feature Extractor** | `backend/deep_backbone.py` | EfficientNet-B0 backbone management, embedding projection (128D), hook registrations at `features[8]`. |
| **Texture & Morphology** | `backend/radiomics_engine.py` | Automated bone silhouette segmentation, Haralick GLCM matrix computation, 26 numerical descriptors. |
| **Diagnostic Synthesis** | `backend/hybrid_classifier.py` | 145D vector standardization, linear logistic head evaluation, log-linear geometric consensus ensemble. |
| **Spatial Model Attention** | `backend/gradcam_pp.py` | Pure PyTorch implementation of Grad-CAM and higher-order Grad-CAM++ convolutional attributions. |
| **Interpretability Suite** | `backend/xai_engine.py` | Multi-method XAI orchestrator computing LIME superpixel perturbations, SHAP Shapley values, and Saliency. |
| **Clinical Reporting** | `backend/report_generator.py` | Structured HTML report synthesis embedding patient metadata, radar charts, staging urgency, and XAI maps. |
| **Workstation Frontend** | `frontend/index.html`, `app.js` | Interactive UI featuring skeleton landmark mapping, PACS viewer (window/level), and XAI layer toggling. |
