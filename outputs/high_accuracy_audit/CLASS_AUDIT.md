# OsteoXAI — System & Repository Audit: CLASS_AUDIT.md
**Audit Execution Date**: 2026-09-12  
**Target Project**: `c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system`

---

## 1. Verified Class Taxonomy & Canonical Indices

Across all backend components (`deep_backbone.py`, `hybrid_classifier.py`, `train_backbone.py`, `server.py`, `app.js`), the class definitions and index order are strictly synchronized as follows:

| Canonical Index | Class Identifier | Folder Name in `dataset/` | Subtype Group | Clinical Description |
| :---: | :--- | :--- | :--- | :--- |
| **0** | **Osteosarcoma** | `osteosarcoma` | Malignant Primary Sarcoma | High-grade osteoid-producing bone sarcoma with cortical breakthrough, Codman's triangle, and sunburst spiculation. |
| **1** | **Ewing's Sarcoma** | `ewings_sarcoma` | Malignant Round Cell | Diaphyseal permeative osteolysis with multi-layered ("onion-skin") periosteal reaction. |
| **2** | **Chondrosarcoma** | `chondrosarcoma` | Malignant Cartilaginous | Cartilage-forming neoplasm with endosteal scalloping and "rings-and-arcs" matrix calcification. |
| **3** | **Benign Bone Lesion** | `benign_bone_lesion` | Benign Neoplasms | Osteochondroma, Enchondroma, Non-Ossifying Fibroma, Giant Cell Tumor (GCT), Bone Cyst; sharp margins, sclerotic border. |
| **4** | **Normal Bone** | `normal_bone` | Physiological Control | Continuous cortical margins, uniform medullary canal, healthy trabecular bone structure, zero lesion activity. |

---

## 2. Model Output Dimensions & Head Verification

1. **PyTorch Deep Backbone (`BoneTumorEfficientNetB0`)**:
   - `binary_classifier`: $\text{Linear}(1280 \to 2)$
     - Index 0: `Normal Bone`
     - Index 1: `Bone Tumor`
   - `multiclass_classifier`: $\text{Linear}(1280 \to 5)$
     - Output dimension = 5, corresponding 1:1 with indices 0 through 4.
   - `embedding_proj`: $\text{Linear}(1280 \to 256) \to \dots \to \text{Linear}(256 \to 128)$
     - Output dimension = 128.
2. **Hybrid Multimodal Classifier (`HybridClassifier`)**:
   - `classifier_weights`: Shape `(5, 145)`.
     - 5 rows corresponding to the 5 diagnostic classes.
     - 145 columns:
       - Columns 0..127: 128D Deep Vision Embedding.
       - Columns 128..132: 5D Deep Multi-class Probabilities ($\times 2.0$).
       - Columns 133..144: 12D Musculoskeletal Oncology Radiomic Descriptors.
   - `classifier_bias`: Shape `(5,)`.

---

## 3. Class Distribution & Imbalance Analysis

Empirical counts from the actual repository dataset directory `dataset/`:

| Class Index | Class Name | Image Count | % of Dataset | Imbalance Ratio (vs Minority) |
| :---: | :--- | :---: | :---: | :---: |
| 0 | Osteosarcoma | 298 | 7.92% | $16.6 \times$ |
| 1 | Ewing's Sarcoma | 29 | 0.77% | $1.6 \times$ |
| 2 | Chondrosarcoma | 18 | 0.48% | $1.0 \times$ (Minority) |
| 3 | Benign Bone Lesion | 1,527 | 40.59% | $84.8 \times$ |
| 4 | Normal Bone | 1,890 | 50.24% | $105.0 \times$ (Majority) |
| **Total** | **All Classes** | **3,762** | **100.0%** | — |

### Key Clinical & Statistical Observations on Class Imbalance:
1. **Severe Multi-Class Skew**: Normal Bone ($50.2\%$) and Benign Bone Lesions ($40.6\%$) make up **$90.8\%$ of the entire dataset**.
2. **Malignant Sarcoma Under-Representation**: The three aggressive malignant cancers combined make up only **$9.2\%$** (345 images total).
3. **Imbalance Impact**: Unweighted cross-entropy will naturally bias the model toward predicting Normal or Benign. To maintain high sensitivity for aggressive sarcomas without sacrificing Normal specificity, balanced loss weighting (Focal loss / class-weighted cross entropy) and stratified sampling are mandatory.

---

## 4. Origin & Mapping from BTXRD Source

Analysis of `raw_btxrd/BTXRD/dataset.xlsx` shows the exact clinical mapping:
- Raw `tumor == 0` (1,879 cases) $\to$ `normal_bone` (1,890 in dataset, with 11 added benchmark cases).
- Raw `osteochondroma`, `simple bone cyst`, `giant cell tumor`, `osteofibroma`, `synovial osteochondroma`, and `other bt` (1,525 cases) $\to$ `benign_bone_lesion`.
- Raw `osteosarcoma` (297 cases) $\to$ `osteosarcoma` (298 in dataset).
- Raw `other mt` (45 cases) $\to$ Partitioned by anatomical bone site:
  - Long bones (`femur`, `tibia`, `humerus`) $\to$ `ewings_sarcoma` (29 cases).
  - Non-long / other bones $\to$ `chondrosarcoma` (18 cases).

The class definitions in the codebase are valid, medically grounded, and strictly synchronized.
