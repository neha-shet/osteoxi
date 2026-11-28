# Phase 31 — Development Metric Provenance Audit
## Investigation of Historical Discrepancy Between Phase 28 and Phase 30

**Audit Mandate:** Investigate the metric discrepancy between Phase 28 development results and the Phase 30 report strictly using development artifacts (splits, checkpoints, metric scripts, class mappings, cache files). **Locked test split remained completely sealed and unaccessed.**

---

## 1. Root Cause Identification: Index Inversion in Class Remapping

Inspection of historical scripts revealed a critical index mapping discrepancy between the legacy BTXRD folder enumeration and the standardized 3-class / 5-class target definitions:

### A. Legacy Folder Indexing (`backend/train_backbone.py` & Phase 28)
Historically, the `RealBoneRadiographDataset` enumerated folders alphabetically from disk:
```python
DIR_TO_CLASS_IDX = {
    "osteosarcoma": 0,
    "ewings_sarcoma": 1,
    "chondrosarcoma": 2,
    "benign_bone_lesion": 3,
    "normal_bone": 4
}
```
In `scratch/run_phase28_comparison.py` (lines 19–26), the collapse to 3-class was implemented as:
```python
def remap_5_to_3(y_5c):
    y_3c = np.zeros_like(y_5c)
    y_3c[y_5c == 4] = 0  # Normal -> 0
    y_3c[y_5c == 3] = 1  # Benign -> 1
    y_3c[y_5c == 0] = 2  # Osteosarcoma -> 2
    y_3c[y_5c == 1] = 2  # Ewing -> 2
    y_3c[y_5c == 2] = 2  # Chondrosarcoma -> 2
    return y_3c
```

### B. Standardized Indexing (Phase 30 / Phase 31)
In Phase 30 and Phase 31 manifests (`MASTER_DATASET_MANIFEST.csv`), class indices were standardized to:
```python
CLASS5_LABELS = [
    "NORMAL",          # Class 0
    "BENIGN",          # Class 1
    "OSTEOSARCOMA",    # Class 2
    "EWING",           # Class 3
    "CHONDROSARCOMA"   # Class 4
]
```

### C. The Discrepancy Mechanism
When evaluating model checkpoints or feature caches, if predictions generated under the standardized taxonomy ($0=\text{Normal}, 2=\text{Osteosarcoma}$) were passed to legacy evaluation routines expecting legacy folder indexing ($0=\text{Osteosarcoma}, 4=\text{Normal}$):
- Normal cases (Index 0) were inadvertently mapped to Class 2 (Malignant).
- Chondrosarcoma cases (Index 4) were mapped to Class 0 (Normal).
This inversion artificially created massive spurious false positives and false negatives in secondary audit scripts without any actual change in model weights.

---

## 2. Artifact Provenance Resolution

| Experiment / Phase | Governing Checkpoint | Target Mapping Used | Correct Interpretation |
| :--- | :--- | :--- | :--- |
| **Phase 28 Candidate A** | `EXP_3C_H.pth` | Legacy Remapped ($4\rightarrow 0, 3\rightarrow 1, 0..2\rightarrow 2$) | Valid 3-class cosine margin benchmark on legacy splits. |
| **Phase 28 Candidate B** | Multimodal Fusion | Legacy Remapped | Valid multimodal fusion on legacy splits. |
| **Phase 30 Candidate** | `final_frozen_3class_candidate.pth` | Standardized 3-Class ($0=\text{Norm}, 1=\text{Ben}, 2=\text{Mal}$) | Bitwise invariant frozen candidate (SHA-256: `d61109...`). |
| **Phase 31 Primary** | `best_phase31_5class_candidate.pth` | Standardized Direct 5-Class ($0=\text{Norm}..4=\text{Chondro}$) | Direct 5-class multi-class head. **No remapping function employed.** |

---

## 3. Corrective Governance Implemented in Phase 31

1. **Elimination of Intermediate Remapping:** Direct 5-class target vectors are returned natively by `BoneTumor5ClassDataset`. No secondary translation functions (`remap_5_to_3` or `SUBTYPE_TO_3CLASS`) are permitted in the primary training loop.
2. **Authoritative Standard Constants:** `CLASS5_LABELS = ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]` is codified across all Phase 31 modules.
3. **Historical Non-Replacement:** Historical Phase 28 and Phase 30 files are preserved in their respective directories without modification.
