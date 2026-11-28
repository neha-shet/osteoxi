# OsteoXAI Investigational 5-Class Vision Inference Module

## 1. Overview & Research Scope

This module provides a strictly isolated, development/investigational interface for the **5-Seed $\times$ 5-Fold EfficientNet-B0 CNN Soft-Voting Ensemble (25 Checkpoints Total)** and the **Authoritative Standard Grad-CAM Explainability Engine** developed and audited in OsteoXAI Phases 31–36.

> [!CAUTION]
> **INVESTIGATIONAL / RESEARCH USE ONLY — NOT FOR CLINICAL DIAGNOSTIC USE**
> This module is strictly intended for scientific research, retrospective audit, and algorithmic explainability evaluation. It is **NOT** FDA-cleared, CE-marked, or certified as medical device software. Under no circumstances should this software be utilized for clinical patient management, triage, primary diagnosis, or treatment planning.
>
> Saliency maps represent **"MODEL ATTENTION / MODEL-ASSOCIATED IMAGE REGIONS"** and **DO NOT** represent validated anatomical tumor margins or clinical lesion segmentations.

---

## 2. Authoritative 5-Class Taxonomy

The model classifies input radiographs into exactly 5 mutually exclusive diagnostic categories:

| Index | Label | Diagnostic Category | Clinical Description |
| :---: | :--- | :--- | :--- |
| **0** | `NORMAL` | Non-Neoplastic | Normal bone radiograph without evidence of focal neoplastic lesion |
| **1** | `BENIGN` | Benign Neoplasm | Benign bone neoplasm (e.g., osteochondroma, enchondroma, giant cell tumor) |
| **2** | `OSTEOSARCOMA` | Malignant Subtype | Primary malignant intramedullary/surface osteogenic sarcoma |
| **3** | `EWING` | Malignant Subtype | Ewing sarcoma / primitive neuroectodermal tumor (PNET) |
| **4** | `CHONDROSARCOMA` | Malignant Subtype | Primary or secondary chondrosarcoma |

### Secondary Research Risk Aggregation
For exploratory oncology triage research, an aggregate malignant probability is computed:
$$\text{MALIGNANT\_RISK} = P(\text{OSTEOSARCOMA}) + P(\text{EWING}) + P(\text{CHONDROSARCOMA})$$
*Disclaimer: This value represents a secondary research aggregation, not a clinical risk score or diagnostic certainty.*

---

## 3. Architecture & Checkpoint Manifest

The ensemble comprises **25 frozen PyTorch checkpoints** spanning 5 distinct training seeds and 5 cross-validation folds:
- **Seeds:** `42, 1337, 2026, 2027, 2028`
- **Folds:** `0, 1, 2, 3, 4` (5 folds per seed)
- **Base Backbone:** `torchvision.models.efficientnet_b0` (ImageNet pretrained initial features, frozen target layer `features[8]`).
- **Feature Embedding:** 1280-dimensional global average pooled vector.
- **Classification Heads:** 25 independent linear projections (`BoneTumorHead5Class`, $1280 \to 5$).
- **Inference Aggregation:** Uniform soft-voting across all 25 heads:
  $$P(c) = \frac{1}{25} \sum_{s \in \text{seeds}} \sum_{f \in \text{folds}} \text{Softmax}(z_{s,f})_c$$

All 25 checkpoint weights are stored at `outputs/phase31/checkpoints/ensemble/` and verified via SHA-256 integrity digests.

---

## 4. Explainability Engine (Standard Grad-CAM)

Audited and validated in Phase 34/35, replacing legacy Grad-CAM++:
- **Implementation File:** `backend/investigational_5class/xai_gradcam.py` (SHA-256: `5b8652c573f5d8a11aef8f367c77096ffb607a5ff69d68835ec76e7451f217d1`)
- **Target Conv Layer:** `model.features[8]` (final $7 \times 7 \times 1280$ feature map)
- **Gradient Aggregation:** Standard global-average pooled gradients with full negative gradient retention during channel-weight computation ($\alpha_k = \frac{1}{Z} \sum_{i,j} \frac{\partial y^c}{\partial A_{i,j}^k}$).
- **Spatial Filtering:** Gaussian blur removed; pure bilinear upsampling to input resolution ($224 \times 224$).
- **Sanity Verification:** Passed model randomization sanity test ($r = 0.0571 \ll 0.5000$) and class-target disambiguation.
- **Modes Supported:**
  1. **Mode A (`seed42`):** Canonical single-seed Grad-CAM on Seed 42 Fold 0 ($< 15\text{ ms}$).
  2. **Mode B (`ensemble`):** 5-seed spatial mean and variance aggregation with inter-seed correlation and Top-20% IoU metrics ($\sim 65\text{ ms}$).

---

## 5. API Reference & Endpoints

The service runs independently on local port `8001` (or programmatically via `TestClient`).

### `GET /investigational/5class/health`
Returns service status, model configuration, taxonomy, and regulatory notices.

**Sample Response:**
```json
{
  "status": "healthy",
  "service": "OsteoXAI Investigational 5-Class Vision Inference API",
  "mode": "INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY",
  "clinical_clearance": false,
  "taxonomy": {
    "num_classes": 5,
    "classes": ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]
  },
  "ensemble": {
    "total_checkpoints_loaded": 25,
    "seeds": [42, 1337, 2026, 2027, 2028],
    "folds": [0, 1, 2, 3, 4],
    "aggregation": "Arithmetic Softmax Probability Averaging Across 25 Checkpoints"
  },
  "xai_engine": {
    "method": "Standard Grad-CAM (Selvaraju et al., ICCV 2017)",
    "target_layer": "model.features[8]",
    "status": "TECHNICALLY_VALIDATED_FOR_RESEARCH_USE",
    "modes_available": ["seed42", "ensemble"]
  },
  "firewall_status": "ISOLATED_FROM_PRODUCTION_3CLASS"
}
```

### `GET /investigational/5class/model-info`
Provides comprehensive checkpoint manifests with individual SHA-256 hashes, preprocessing details, and XAI specs.

### `POST /investigational/5class/predict`
Accepts a multipart radiograph image (`file`), returns probabilities and secondary malignant risk.

**Parameters:**
- `file`: Multipart file binary (PNG, JPEG, TIFF, BMP; max 25 MB).

**Sample Response:**
```json
{
  "research_only": true,
  "predicted_class": "OSTEOSARCOMA",
  "predicted_class_index": 2,
  "confidence": 0.8412,
  "probabilities": {
    "normal": 0.0120,
    "benign": 0.0450,
    "osteosarcoma": 0.8412,
    "ewing": 0.0718,
    "chondrosarcoma": 0.0300
  },
  "malignant_risk_research": 0.9430,
  "secondary_risk_label": "SECONDARY RESEARCH RISK AGGREGATION",
  "ensemble_metadata": {
    "models_evaluated": 25,
    "seeds": [42, 1337, 2026, 2027, 2028],
    "folds": [0, 1, 2, 3, 4]
  },
  "disclaimer": "Research prototype only. This output is not a clinical diagnosis..."
}
```

### `POST /investigational/5class/explain`
Generates Standard Grad-CAM heatmap visualization and base64 overlay.

**Form Parameters:**
- `file`: Multipart image binary (required).
- `target_class`: Class name string (`OSTEOSARCOMA`) or index (`0`..`4`). Defaults to predicted class.
- `mode`: `"seed42"` (canonical Mode A) or `"ensemble"` (5-seed Mode B). Default: `"seed42"`.
- `colormap`: Matplotlib colormap string (default: `"jet"`).
- `alpha`: Heatmap blending opacity in `[0.0, 1.0]` (default: `0.55`).
- `include_overlay`: Boolean (default: `true`).

**Sample Response:**
```json
{
  "research_only": true,
  "disclaimer": "Model attention visualization; not tumor segmentation or anatomical ground truth.",
  "method": "Standard Grad-CAM (Selvaraju et al., ICCV 2017)",
  "target_layer": "model.features[8]",
  "mode": "seed42",
  "target_class": "OSTEOSARCOMA",
  "target_class_index": 2,
  "cam_width": 224,
  "cam_height": 224,
  "cam_statistics": {
    "min": 0.0,
    "max": 1.0,
    "mean": 0.2841,
    "std": 0.2612
  },
  "is_zero_variance": false,
  "seed_count": 1,
  "mode_details": {
    "canonical_seed": 42,
    "fold": 0
  },
  "overlay_base64_png": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAA...",
  "terminology": "MODEL ATTENTION / MODEL-ASSOCIATED IMAGE REGION"
}
```

---

## 6. Execution & Usage Examples

### Starting the Investigational Server
```bash
uvicorn backend.investigational_5class.api:app --host 127.0.0.1 --port 8001
```

### Python Client Example
```python
import requests

url = "http://127.0.0.1:8001/investigational/5class/predict"
with open("sample_radiograph.png", "rb") as f:
    response = requests.post(url, files={"file": ("sample.png", f, "image/png")})

print(response.json())
```

### cURL Example
```bash
curl -X POST "http://127.0.0.1:8001/investigational/5class/predict" \
     -F "file=@sample_radiograph.png"
```

---

## 7. Production Isolation & Firewall Verification

To guarantee zero regression or contamination of clinical systems:
1. **Namespace Isolation:** All 5-class code resides exclusively in `backend/investigational_5class/`.
2. **Production Code Immutability:** `backend/server.py` and `backend/hybrid_classifier.py` are strictly read-only and unlinked.
3. **Model Weight Segregation:** 3-class production weights (`backend/weights/bone_tumor_efficientnet.pth`) and 5-class ensemble weights are physically separated.
4. **Data Isolation:** Complete absence of references to `outputs/splits/test_split_LOCKED.csv` or `outputs/cache/features_test_locked.npz`.
5. **Port Separation:** Production runs on port 8000; investigational suite operates on port 8001.
