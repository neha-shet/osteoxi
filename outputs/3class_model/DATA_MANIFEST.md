# OsteoXAI — 3-Class Data Manifest & Partition Integrity Audit
**Document ID:** `OX-PHASE27-DATA-MANIFEST-V1`  
**Date:** September 14, 2026  
**Status:** Certified Bitwise Invariant & Clean  

---

## 1. Class Remapping Specification

The Phase 27 conversion consolidates 5 radiological subtypes into 3 clinical categories while maintaining source subtype metadata for forensic tracking:

```
Source Subtype                Target Class    Target Index    Malignant Flag
----------------------------------------------------------------------------
normal_bone               --> NORMAL               0          False
benign_bone_lesion        --> BENIGN               1          False
osteosarcoma              --> MALIGNANT            2          True
ewings_sarcoma            --> MALIGNANT            2          True
chondrosarcoma            --> MALIGNANT            2          True
```

The mapping configuration is persistently stored in `models/3class/metadata/CLASS_MAPPING.json` and mirrored in `outputs/3class_model/CLASS_MAPPING.json`.

---

## 2. Partition Cohort Summary

### **A. Training Partition (`models/3class/metadata/train_3class_manifest.csv`)**
- **Total Images:** **2,980**
- **NORMAL:** 1,499 (50.30%)
- **BENIGN:** 1,213 (40.70%)
- **MALIGNANT:** 268 (8.99%)
  - *Osteosarcoma:* 231 (7.75%)
  - *Ewing's Sarcoma:* 23 (0.77%)
  - *Chondrosarcoma:* 14 (0.47%)

### **B. Validation Partition (`models/3class/metadata/val_3class_manifest.csv`)**
- **Total Images:** **388**
- **NORMAL:** 194 (50.00%)
- **BENIGN:** 152 (39.18%)
- **MALIGNANT:** 42 (10.82%)
  - *Osteosarcoma:* 37 (9.54%)
  - *Ewing's Sarcoma:* 3 (0.77%)
  - *Chondrosarcoma:* 2 (0.52%)

### **C. Total Development Dataset ($N = 3,368$)**
- **NORMAL:** 1,693 (50.27%)
- **BENIGN:** 1,365 (40.53%)
- **MALIGNANT:** 310 (9.20%)
  - *Osteosarcoma:* 268 (7.96%)
  - *Ewing's Sarcoma:* 26 (0.77%)
  - *Chondrosarcoma:* 16 (0.47%)

---

## 3. Cryptographic Partition Integrity Verification

A full cross-partition audit was executed to ensure zero data leakage:

1. **Path Overlap Check:**
   - $\text{Train Paths} \cap \text{Val Paths} = \emptyset$ (**0 overlapping paths**).
2. **Duplicate Collision Check:**
   - 0 malignant image collisions between train and validation partitions.
3. **Locked Test Firewall:**
   - The locked test split (`outputs/splits/test_split_LOCKED.csv`) and its feature cache (`outputs/cache/features_test_locked.npz`) were completely sealed from all Phase 27 training, tuning, and validation scripts.
   - SHA-256 hashes recomputed and verified 100% bitwise invariant.
