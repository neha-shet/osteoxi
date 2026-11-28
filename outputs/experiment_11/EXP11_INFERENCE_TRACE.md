# Experiment 11 — Complete 24-Stage End-to-End Inference Trace
**Document ID:** `outputs/experiment_11/EXP11_INFERENCE_TRACE.md`  
**Evaluation Target:** Single Live Diagnostic Inference Request  
**Date:** 2026-09-13  
**Status:** AUDITED & VERIFIED  

---

## Executive Summary

To confirm that the OsteoXAI system executes an unbroken computational chain from raw pixel input to UI display, one complete analysis request (`POST /api/analyze` with an uploaded bone X-ray) was audited across all **24 sequential stages**.

Every stage below identifies:
- **Source File & Function**
- **Input Data & Format**
- **Output Data & Format**
- **Failure Behavior & Error Handling**

---

## Complete 24-Stage Inference Trace Table

| Stage # | Stage Name | Source File | Function / Class | Input Data | Output Data | Failure Behavior |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **Input File Reception** | `backend/server.py` | `analyze_scan()` | `UploadFile (multipart/form-data)` or `case_id (str)` | Raw byte buffer `contents` | Returns HTTP 400 if no file or case ID is provided. |
| **2** | **Image Decoding** | `backend/server.py` | `Image.open(io.BytesIO)` | Raw file bytes | PIL Image object | Raises PIL `UnidentifiedImageError`; caught and returned as HTTP 500. |
| **3** | **Input Validation Gate** | `backend/input_validator.py` | `InputValidator.evaluate()` | Decoded PIL Image | `(is_valid: bool, code: str, msg: str, telemetry: dict)` | Raises HTTP 400 with user-friendly clinical error message and telemetry. |
| **4** | **Grayscale Handling** | `backend/server.py` | `pil_raw.convert("L")` | PIL Image (any mode) | 8-bit single-channel Grayscale PIL Image | Default fallback to standard luminance formula $0.299R + 0.587G + 0.114B$. |
| **5** | **Photonegative Detection** | `backend/input_validator.py` & `server.py` | `is_inverted_radiograph` flag | Grayscale intensity histogram & edge mean | Boolean flag; inverts pixels if `True` ($1.0 - x$) | Falls back to non-inverted scan if heuristic does not trigger. |
| **6** | **Spatial Resizing** | `backend/server.py` & `preprocessing.py` | `resize((384, 384), Image.Resampling.LANCZOS)` | Single-channel PIL image | $384 \times 384$ Grayscale PIL image | Handled by PIL; raises ValueError on invalid dimensions. |
| **7** | **Letterboxing & Padding** | `backend/preprocessing.py` | `preprocess_image_tensor()` | Arbitrary aspect ratio image | Aspect-preserved image padded with black margins | Falls back to direct bilinear stretch if aspect check fails. |
| **8** | **Intensity Normalization** | `backend/server.py` & `preprocessing.py` | `image_np = np.array(...) / 255.0` | 8-bit integer array $[0, 255]$ | Float32 NumPy array in $[0.0, 1.0]$ | Guaranteed finite; clipped $[0, 1]$. |
| **9** | **PyTorch Tensor Creation** | `backend/deep_backbone.py` | `DeepBackbone.forward()` | Float32 array $(384, 384)$ | Float32 Tensor $(1, 3, 384, 384)$ standardized with ImageNet stats | Handled via PyTorch; raises RuntimeError if CUDA OOM occurs (falls back to CPU). |
| **10** | **Deep Backbone Forward Pass** | `backend/deep_backbone.py` | `self.model.features(x)` | ImageNet standardized 4D Tensor | Conv feature maps $(1, 1280, 12, 12)$ & pooled $(1, 128)$ | Propagates exception; caught by server try-except block. |
| **11** | **Deep Probabilities Extraction** | `backend/deep_backbone.py` | `self.classifier(embedding)` | 128D latent embedding | 5D visual logits and softmax probabilities | Softmax guarantees $\sum p_i = 1.0$. |
| **12** | **Radiomics Feature Extraction** | `backend/radiomics_engine.py` | `RadiomicsEngine.extract_features()` | Float32 array $(384, 384)$ in $[0.0, 1.0]$ | Dictionary with 28 keys (26 floats + 2 bools) | Per-feature try-except blocks; returns safe feature-specific defaults on failure. |
| **13** | **Oncology Radiomics Slicing** | `backend/radiomics_engine.py` | `vector_from_features()` | 28-key feature dictionary | 26D float vector; indices $14..25$ sliced (12 oncology features) | Replaces NaNs with training median. |
| **14** | **Hybrid Classifier Fusion** | `backend/hybrid_classifier.py` | `HybridClassifier.predict()` | 128D embedding, 12D radiomics, 5D deep probs | Multimodal dictionary: predicted class, confidence, probabilities, stage | Enforces equal log-linear consensus and normal bone anchoring rule. |
| **15** | **Lesion Localization (CAM ROI)** | `backend/radiomics_engine.py` & `xai_engine.py` | `detect_lesion_roi()` | Image array and gradient maps | Bounding box $(x, y, w, h)$ and binary mask | Falls back to dominant bone boundary or center crop if no focal hotspot found. |
| **16** | **Grad-CAM Computation** | `backend/gradcam_pp.py` | `GradCAMPlusPlus.generate_cam()` | Feature maps and class-specific gradients | Normalized $2D$ heatmap $(384, 384) \in [0.0, 1.0]$ | Returns uniform zero heatmap on gradient collapse. |
| **17** | **Grad-CAM++ Computation** | `backend/gradcam_pp.py` | Higher-order weighted CAM | Second- and third-order positive partial derivatives | High-resolution focused heatmap $(384, 384)$ | Gracefully degrades to standard Grad-CAM if denominator equals zero. |
| **18** | **KernelSHAP Feature Attribution** | `backend/xai_engine.py` | `compute_shap_explanation()` | 12D radiomics and linear classifier head | Positive and negative driving feature contributions | Falls back to linear weight approximations if sampling budget expires. |
| **19** | **LIME Superpixel Explanation** | `backend/xai_engine.py` | `compute_lime_explanation()` | Input image, SLIC superpixels | Segmented overlay with top positive/negative superpixels | Degrades to grid superpixels if SLIC convergence fails. |
| **20** | **Clinical Concepts Mapping** | `backend/xai_engine.py` | `extract_clinical_concepts()` | Radiomic descriptors and visual predictions | Lodwick grade, margin sharpness, matrix mineralization, cortical state | Uses clinical lookup rules; defaults to 'Indeterminate'. |
| **21** | **Counterfactual Simulation** | `backend/xai_engine.py` | `simulate_what_if()` | Current radiomics, embedding, adjusted sliders | Predicted class shift and delta malignancy score | Constrains sliders to $[0.0, 1.0]$; clamps invalid values. |
| **22** | **Clinical Report Synthesis** | `backend/report_generator.py` | `generate_html_report()` | Complete diagnostic and explainability metadata | Formatted, self-contained clinical HTML report | Inlines CSS and base64 images; fails to simple plain-text summary if error occurs. |
| **23** | **API JSON Response Serialization** | `backend/server.py` | `return {"status": "success", ...}` | Consolidated Python dictionaries | JSON response with base64 PNGs and numeric values | FastAPI validates with Pydantic; catches unhandled exceptions as HTTP 500. |
| **24** | **Frontend PACS UI Rendering** | `frontend/app.js` | `renderDashboard()`, `renderCanvas()` | API JSON payload | Dynamic DOM updates, canvas layer blending, Chart.js radar/bar charts | Displays toast notifications on network or parsing errors. |

---

## 4. Verification of UI Data Origin (No Hardcoded Model Outputs)

A source-code audit of `frontend/app.js` confirms that all diagnostic telemetry is dynamically bound to the `/api/analyze` response:
- `elements.diagnosisName.textContent = data.diagnosis.predicted_class`
- `elements.confidenceNumber.textContent = Math.round(data.diagnosis.confidence * 100) + '%'`
- `elements.mstsStageVal.textContent = data.diagnosis.msts_stage`
- `elements.uncertaintyVal.textContent = Math.round(data.diagnosis.uncertainty * 100) + '%'`
- `data.diagnosis.probabilities` dynamically creates the 5 probability bars.
- `data.xai.heatmaps.grad_cam` and `grad_cam_pp` dynamically load base64 data URLs into canvas layers.
- `data.xai.shap` dynamically populates the SHAP feature attribution bar chart.

**Verdict: PASS.** No model prediction values are hardcoded in the diagnostic workflow.
