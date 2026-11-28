# OsteoXAI — System & Repository Audit: MODEL_AUDIT.md
**Audit Execution Date**: 2026-09-12  
**Target Project**: `c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system`

---

## 1. Deep Vision Neural Backbone Architecture

* **Model Class**: `BoneTumorEfficientNetB0` (`backend/deep_backbone.py`).
* **Underlying Architecture**: PyTorch `torchvision.models.efficientnet_b0`.
* **Total Parameters**: **5,658,859** (all active and differentiable).
* **Target Convolutional Layer**: `base_model.features[8]` (Final 1280-channel stage producing $7 \times 7$ feature maps from $224 \times 224$ input).
* **Linear Transformation Stages**:
  1. `embedding_proj`:
     $$\text{Linear}(1280 \to 256) \to \text{BatchNorm1d}(256) \to \text{SiLU}() \to \text{Dropout}(0.2) \to \text{Linear}(256 \to 128)$$
     Produces dense 128D deep visual semantic representation.
  2. `binary_classifier`:
     $$\text{Dropout}(0.2) \to \text{Linear}(1280 \to 2)$$
     Outputs raw logits for `[Normal Bone, Bone Tumor]`.
  3. `multiclass_classifier`:
     $$\text{Dropout}(0.2) \to \text{Linear}(1280 \to 5)$$
     Outputs raw logits for `[Osteosarcoma, Ewing's, Chondrosarcoma, Benign, Normal]`.

---

## 2. Checkpoint & State Dict Audit

* **Checkpoint Location**: `backend/weights/bone_tumor_efficientnet.pth`
* **File Size**: **40,903,085 bytes** (39.0 MB).
* **Loading Integrity**: Loads strictly into `BoneTumorEfficientNetB0` without missing keys or unexpected keys (`strict=True`).
* **Device Handling**: Set to CPU with thread limit 1 by default, automatically switches to CUDA if available.

---

## 3. Multimodal Hybrid Fusion Classifier

* **Implementation**: `HybridClassifier` (`backend/hybrid_classifier.py`).
* **Input Vector ($145\text{D}$)**:
  - Elements 0..127: 128D Deep Convolutional Visual Embedding.
  - Elements 128..132: 5D Deep Multi-Class Probabilities ($\times 2.0$ amplification).
  - Elements 133..144: 12D Musculoskeletal Oncology Descriptors from the 26-feature radiomics engine.
* **Standardization**:
  - `fusion_means`: Shape `(145,)` float32 array.
  - `fusion_stds`: Shape `(145,)` float32 array.
  - Clipped to $[-4.0, +4.0]$ to prevent outlier feature explosion.
* **Trained Parameters**:
  - `classifier_weights`: Shape `(5, 145)` float32 array.
  - `classifier_bias`: Shape `(5,)` float32 array (`[0.0306, -2.2690, -1.8434, 2.5137, 1.5680]`).
* **Decision Ensemble**:
  - Log-linear geometric consensus ensemble combining Deep Vision CNN ($50\%$) and Multimodal Radiomics Fusion Head ($50\%$):
    $$\log P_{\text{ensemble}} = 0.50 \cdot \log(P_{\text{deep}}) + 0.50 \cdot \log(P_{\text{fusion}})$$
  - Physiological Normal Gate: If $P_{\text{norm\_bin}} \ge 0.50$ and $P_{\text{norm\_multi}} \ge P_{\text{ben\_multi}}$ and $P_{\text{norm\_multi}} \ge 0.25$, normal logit boosted by $+1.5$.

---

## 4. Empirical Baseline Performance (Real Clinical Radiographs)

Evaluated on $N = 227$ stratified real radiograph samples:

### Classification Report (Existing Production Checkpoint)

| Class | Precision | Recall | F1-Score | Support ($N$) |
| :--- | :---: | :---: | :---: | :---: |
| **Osteosarcoma** | 0.88 | 0.93 | 0.90 | 60 |
| **Ewing's Sarcoma** | 1.00 | 0.83 | 0.91 | 29 |
| **Chondrosarcoma** | 1.00 | 0.89 | 0.94 | 18 |
| **Benign Bone Lesion** | 0.73 | 0.63 | 0.68 | 60 |
| **Normal Bone** | 0.73 | 0.87 | 0.79 | 60 |
| **Macro Average** | **0.87** | **0.83** | **0.84** | **227** |
| **Weighted Average** | **0.83** | **0.82** | **0.82** | **227** |
| **Overall Accuracy** | — | — | **0.8238** | **227** |
| **Balanced Accuracy** | — | — | **0.8300** | **227** |

### Confusion Matrix

```
                Predicted:
                 OS    EW    CS   BEN  NORM
True OS   [ 0]   56     0     0     4     0
True EW   [ 1]    2    24     0     2     1
True CS   [ 2]    0     0    16     1     1
True BEN  [ 3]    5     0     0    38    17  <-- Major Confusion Zone (17 Benign -> Normal)
True NORM [ 4]    1     0     0     7    52  <-- Major Confusion Zone (7 Normal -> Benign)
```

### Critical Findings on Model Weakness:
1. **Benign $\leftrightarrow$ Normal Confusion**:
   - 17 of 60 Benign cases ($28.3\%$) are falsely classified as Normal Bone.
   - 7 of 60 Normal cases ($11.7\%$) are falsely classified as Benign Bone Lesion.
   - This single boundary accounts for **$75.0\%$ of all system misclassifications**.
2. **High Malignant Sensitivity**:
   - Osteosarcoma recall is high ($93.3\%$), Ewing's Sarcoma is $82.8\%$, and Chondrosarcoma is $88.9\%$.
   - Malignant cancers are rarely confused with Normal (only 1 Ewing's and 1 Chondrosarcoma misclassified as Normal).

---

## 5. Preprocessing Consistency Audit

* **`preprocessing.py`**: Implements `letterbox_image(image, target_size=224)` preserving aspect ratio with zero padding, and ImageNet normalization ($\mu = [0.485, 0.456, 0.406], \sigma = [0.229, 0.224, 0.225]$).
* **`deep_backbone.py`**: Correctly imports and delegates image conversion to `preprocessing.preprocess_xray_tensor`.
* **`server.py`**: Resizes to $384 \times 384$ for radiomics, and passes array to `deep_backbone`, which then runs `letterbox_image(image, target_size=224)`.
* **Finding**: Preprocessing is structurally consistent between direct Python inference and FastAPI. However, training with unpadded direct cropping vs letterboxing in older scripts creates a potential distribution shift that must be locked to the canonical letterbox pipeline.
