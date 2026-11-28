# OsteoXAI — Model Loading & Pipeline Trace Audit (Phase 29)

**Project**: OsteoXAI Intelligence Suite (`c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system`)  
**Audit Purpose**: Trace the complete production request path, verify checkpoint provenance, and confirm that the authoritative model loaded by the application is strictly `final_frozen_3class_candidate.pth`.

---

## 1. Checkpoint Provenance & Cryptographic Verification

The production application initializes the 3-class diagnostic classifier exclusively from:

```
models/3class/checkpoints/final_frozen_3class_candidate.pth
```

### SHA-256 Bitwise Hash Verification
- **Expected Hash**: `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f`
- **Computed Hash**: `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f`
- **Verification Status**: **100% BITWISE INVARIANT (EXACT MATCH)**

No obsolete 5-class checkpoint, no D7 head, no Candidate B1/B2 checkpoint, no development scratch model, and no randomly initialized weights are ever loaded in the production execution path.

---

## 2. Model Architecture & Layer Specifications

| Component | Specification | Details |
| :--- | :--- | :--- |
| **Deep Backbone** | PyTorch EfficientNet-B0 | Frozen convolutional feature extractor (`features[0]` to `features[8]`), input channels: 3 (RGB-replicated), target conv layer: `features[8]` (1,280 channels) |
| **Backbone Weights** | `backend/weights/bone_tumor_efficientnet.pth` | SHA-256: `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` (BITWISE INVARIANT) |
| **Global Pooling** | Adaptive Average Pooling | Reduces `[B, 1280, 7, 7]` spatial activations to `[B, 1280]` feature embedding |
| **Classification Head** | `CosineMarginHead3Class` | Metric-learning cosine margin linear layer ($1,280 \to 3$ classes), scaling parameter $s=30.0$, margin $m=0.35$ |
| **Target Output Space** | 3 Classes | `0: NORMAL`, `1: BENIGN`, `2: MALIGNANT` |

---

## 3. Complete End-to-End Request Path Trace

```mermaid
flowchart TD
    A["Client Upload / Case Selection"] --> B["InputValidator Gate"]
    B -- "Invalid/Non-X-ray" --> B_ERR["HTTP 400 with Descriptive Guidance"]
    B -- "Valid Plain Radiograph" --> C["Preprocessing (letterbox_image 224x224, [0,1])"]
    C --> D["DeepBackbone Forward Pass (EfficientNet-B0 features[8])"]
    C --> E["RadiomicsEngine (26 Handcrafted MSK Biomarkers)"]
    D --> F["Global Average Pooling (1280D Embedding)"]
    F --> G["Model3Class (final_frozen_3class_candidate.pth)"]
    G --> H["Softmax Probabilities & Predicted Class (NORMAL/BENIGN/MALIGNANT)"]
    H --> I["XAIEngine (EndToEnd3ClassModel Grad-CAM++, SHAP, LIME, Counterfactual)"]
    H --> J["ReportGenerator (HTML Consultation Report)"]
    H --> K["FastAPI /api/analyze Response Payload"]
    K --> L["Frontend UI (3-Class Probability Bars, Badges, Disclaimers)"]
```

### Trace Details
1. **Upload & Validation (`backend/input_validator.py`)**:
   - Evaluates resolution, chromatic saturation, exposure dynamics, natural photo lighting, document/diagram markers, and anatomical skeletal structure.
   - Rejects non-bone or invalid payloads with standardized error codes and HTTP 400.
2. **Preprocessing (`backend/preprocessing.py`)**:
   - Converts to grayscale, applies aspect-ratio-preserving letterbox padding to $224 \times 224 \times 3$, and normalizes pixel intensities to $[0.0, 1.0]$.
3. **Model Initialization (`backend/server.py:L78-85`)**:
   - `model_3class = Model3Class(deep_backbone=deep_backbone)` loads `final_frozen_3class_candidate.pth`.
   - `xai_engine = XAIEngine(radiomics_engine, deep_backbone, model_3class=model_3class)` connects explainability directly to the 3-class model.
4. **Diagnostic Inference (`backend/server.py:L202-215`)**:
   - Executes `pred_3c = model_3class.predict(image_np)`.
   - Computes pure learned probabilities: `NORMAL`, `BENIGN`, `MALIGNANT`.
   - Zero hardcoded heuristics or threshold overrides (`HARD_CODED_CLINICAL_OVERRIDES = NONE`).
5. **Explainability (`backend/xai_engine.py`)**:
   - Direct backpropagation through `EndToEnd3ClassModel` to compute Grad-CAM and Grad-CAM++ on `features[8]` targeting the predicted 3-class index.
   - Computes 3-class SHAP radiomic waterfall and LIME superpixels.
6. **Diagnostic Reporting (`backend/report_generator.py`)**:
   - Generates formal clinical report with primary diagnosis in `NORMAL / BENIGN / MALIGNANT`.
   - Archived 5-class subtype reference explicitly segregated in an investigational audit box.
7. **Frontend Binding (`frontend/app.js`, `frontend/index.html`)**:
   - Renders 3-class distribution bars, urgency badges, and counterfactual simulation strictly in the 3-class label space.

---

## 4. Audit Conclusion

The application loading pipeline is verified to be 100% compliant with Phase 29 specifications. The active primary model is strictly `EXP_3C_H` (`final_frozen_3class_candidate.pth`). All downstream explainability, reporting, and user interfaces bind exclusively to the 3-class diagnostic space.
