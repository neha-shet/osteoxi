# Experiment 11 — Radiomics Engine & Classification Taxonomy Audit
**Document ID:** `outputs/experiment_11/EXP11_RADIOmICS_AUDIT.md`  
**Evaluation Target:** `backend/radiomics_engine.py` & System-Wide Class Mappings  
**Date:** 2026-09-13  
**Status:** AUDITED & VERIFIED  

---

## 1. Classification Taxonomy Consistency Audit

The canonical 5-class bone tumor taxonomy was audited across all repository components to ensure zero index mismatch or ordering inversion:

| Class Index | Canonical Oncology Class Name | Biological Entity | Diagnostic Urgency |
| :---: | :--- | :--- | :--- |
| **0** | **Osteosarcoma** | High-Grade Malignant Bone Sarcoma | Critical (Immediate Oncological Referral) |
| **1** | **Ewing's Sarcoma** | High-Grade Small Round Cell Sarcoma | Critical (Immediate Biopsy & Chemotherapy) |
| **2** | **Chondrosarcoma** | Malignant Cartilaginous Matrix Neoplasm | Urgent (Surgical Resection Assessment) |
| **3** | **Benign Bone Lesion** | Non-Malignant Neoplasm (e.g., NOF, Enchondroma, GCT) | Routine / Specialist Orthopedic Review |
| **4** | **Normal Bone** | Intact Non-Neoplastic Skeletal Architecture | Normal (No Acute Oncological Findings) |

### System-Wide Class Order Verification Matrix:

| System Component | Source File | Referenced Mechanism | Verification Status |
| :--- | :--- | :--- | :---: |
| Backend HybridClassifier (`backend/hybrid_classifier.py`) | `CLASSES list` | 0: OS, 1: Ewing, 2: Chondro, 3: Benign, 4: Normal | **PASS** |
| Deep Backbone Head (`backend/deep_backbone.py`) | `5-class Linear Head` | 5 output logits mapped directly to HybridClassifier | **PASS** |
| Frontend PACS Workstation (`frontend/app.js`) | `Diagnostic probability bars & telemetry` | Dynamically renders Object.entries(probabilities) from API | **PASS** |
| Report Generator (`backend/report_generator.py`) | `Clinical consultation HTML generator` | Uses HybridClassifier.CLASSES / API metadata | **PASS** |
| XAI Engine (`backend/xai_engine.py`) | `CAM, SHAP, and LIME targets` | Dynamically references self.hybrid_classifier.CLASSES | **PASS** |
| FastAPI Benchmark Route (`backend/server.py`) | `Confusion matrix class labels` | Referenced via hybrid_classifier.CLASSES | **PASS** |

**Taxonomy Verdict: PASS.** Class indices $0..4$ are identical, consistent, and correctly synchronized across all backend, API, XAI, reporting, and frontend layers.

---

## 2. Radiomics Feature Structure Verification

The `RadiomicsEngine` implementation was traced to reconcile descriptor counts, return signatures, and slice indices:

| Structural Property | Implementation Definition | Expected Specification | Audit Status |
| :--- | :---: | :---: | :---: |
| **Numerical Feature Descriptors** | `RadiomicsEngine.feature_names` | Exactly **26** numerical features | **PASS (26 Features)** |
| **Metadata Quality Flags** | `localization_available`, `has_focal_lesion` | Exactly **2** boolean flags | **PASS (2 Flags)** |
| **`extract_features()` Return Size** | Dictionary keys returned | Exactly **28** total fields | **PASS (28 Fields)** |
| **`vector_from_features()` Output** | 1D NumPy array shape | Float32 array of length **26** | **PASS (26D Vector)** |
| **Production Fusion Slicing** | `radiomics_vec[14:26]` | Exactly **12** oncology features | **PASS (12 Features)** |

---

## 3. The 12 Oncology Features Entering Production Fusion

The production multimodal head slices exactly indices $14..25$ of the 26-feature vector:

| Sliced Index | Feature Name | Clinical / Oncology Domain Interpretation | Reliability Tier (Exp 9) |
| :---: | :--- | :--- | :---: |
| **14** | `lesion_area_ratio` | Relative tumor footprint compared to host bone area | **RELIABLE ($R=0.8965$)** |
| **15** | `lesion_circularity` | Boundary compactness vs irregular invasive contours | **RELIABLE ($R=0.9589$)** |
| **16** | `margin_spiculation_index` | Radial gradient spiculation at tumor boundary | **RELIABLE ($R=0.9849$)** |
| **17** | `lesion_solidity` | Ratio of lesion area to convex hull area | **RELIABLE ($R=0.9869$)** |
| **18** | `lesion_eccentricity` | Aspect ratio / elongation along diaphysis | **RELIABLE ($R=0.9822$)** |
| **19** | `lesion_convexity` | Mathematical duplicate of solidity in scikit-image | **UNSTABLE ($R=0.1000$)** |
| **20** | `cortical_disruption_index` | Cortical bone margin breach indicator | **MODERATE ($R=0.7887$)** |
| **21** | `periosteal_reaction_score` | Subperiosteal new bone formation (sunburst / Codman) | **DEGENERATE ($R=0.0000$)** |
| **22** | `matrix_mineralization_density` | Mineralized osteoid / chondroid matrix density | **MODERATE ($R=0.7328$)** |
| **23** | `zone_of_transition_width` | Lodwick geographic vs permeative transition boundary | **MODERATE ($R=0.8262$)** |
| **24** | `trabecular_disorganization_index` | Cancellous trabecular architectural entropy (LBP) | **RELIABLE ($R=0.9660$)** |
| **25** | `lytic_to_sclerotic_ratio` | Proportion of osteolysis vs osteosclerosis | **UNSTABLE ($R=0.2484$)** |

---

## 4. Documentation of Known Feature Pathologies (Frozen Baseline)

In accordance with protocol rules, no algorithmic alterations have been made to `backend/radiomics_engine.py`. The known pathologies identified during Experiments 8, 9, and 10 remain documented for future development:

1. **`periosteal_reaction_score` Pathology:**
   - **Mechanism:** Samples Gabor filter responses inside the central lesion mask rather than across the subperiosteal envelope outside the cortex.
   - **Impact:** Collapses to the 0.1000 floor on 99.9% of all radiographs, providing zero discriminative variance ($R=0.0000$).
2. **`cortical_disruption_index` Pathology:**
   - **Mechanism:** Uses standard deviation of edge gradients along the boundary. Normal intact bone with high-contrast sharp cortical margins produces high gradient variance (0.898 on normal vs 0.833 on osteosarcoma).
   - **Impact:** Falsely triggers benign tumor flags on healthy cortical bone, generating Normal → Benign false alarms.
3. **`lytic_to_sclerotic_ratio` Instability:**
   - **Mechanism:** Division by sclerotic pixel counts; small numbers of sclerotic pixels create extreme dynamic range swings and frequent saturation at the 100.0 cap ($CV = 1.378$).
4. **`lesion_convexity` Collinearity:**
   - **Mechanism:** Identical to `lesion_solidity` (`area / convex_area`), introducing collinearity into linear heads.

---

## 5. Production Audit Verdict
- **Class Taxonomy:** **100% VERIFIED & CONSISTENT (PASS)**
- **Radiomics Slicing & Dimensionality:** **100% VERIFIED & CONSISTENT (PASS)**
- **Production Baseline Integrity:** **CONFIRMED UNCHANGED**
