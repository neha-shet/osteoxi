# OsteoXAI — Rare-Class Dataset Acquisition Plan
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Multi-Phase Acquisition Plan & Quality Protocol  
**Target Classes**: Ewing's Sarcoma & Chondrosarcoma  
**Date**: September 2026  
**Status**: Authoritative Expansion Specification  

---

## 1. Executive Summary & Objectives

Current OsteoXAI rare-class training availability is severely restricted:
- **Ewing's Sarcoma**: 23 training images (~14 unique patient encounters)
- **Chondrosarcoma**: 14 training images (~13 unique patient encounters)

Controlled experiments EXP_A through EXP_G confirmed that no combination of focal loss, class weighting, balanced oversampling, or backbone fine-tuning can generalize reliably to unseen external images with fewer than 15 unique patient encounters. 

The objective of this Dataset Acquisition Plan is to expand the rare-class cohort to a statistically valid and clinically diverse scale, targeting $\\ge 100$ verified unique patients per rare class, while maintaining absolute separation between patients across training, validation, and test splits.

---

## 2. Staged Expansion Targets

```
Existing Cohort          Phase 1 Target          Phase 2 Target (Retrain Gate)      Phase 3 Target
-----------------       -----------------       -----------------------------      -----------------
Ewing: 14 pts           Ewing: >=50 pts         Ewing: >=100 pts                   Ewing: >=200 pts
Chondro: 13 pts         Chondro: >=50 pts       Chondro: >=100 pts                 Chondro: >=200 pts
```

### Phase 1: Foundation Expansion ($\\ge 50$ Unique Patients per Rare Class)
- **Target**:
  - Ewing's Sarcoma: $\\ge 50$ verified unique patients ($~90–120$ projection radiographs).
  - Chondrosarcoma: $\\ge 50$ verified unique patients ($~80–110$ projection radiographs).
- **Primary Sources**: TCIA CPTAC-SAR, TCGA-SARC, and TCIA Pediatric Bone Sarcoma collection (Tier A).
- **Milestone Gate**: $100\\%$ of admitted cases have de-identified patient IDs and verified pathology reports.

### Phase 2: Retraining Readiness Gate ($\\ge 100$ Unique Patients per Rare Class)
- **Target**:
  - Ewing's Sarcoma: $\\ge 100$ verified unique patients ($~180–240$ projection radiographs).
  - Chondrosarcoma: $\\ge 100$ verified unique patients ($~160–220$ projection radiographs).
- **Primary Sources**: Expansion into Tier B peer-reviewed sarcoma registries and institutional archives.
- **Milestone Gate**: Minimum $80\\%$ Tier A institutional provenance, complete anatomical distribution diversity, and zero cross-split patient leakage.

### Phase 3: Long-Term Scaling ($\\ge 200$ Unique Patients per Rare Class)
- **Target**: $\\ge 200$ verified unique patients per rare class.
- **Primary Sources**: Multi-center hospital consortium collaboration under formal IRB data sharing agreements.

> [!IMPORTANT]
> Metrics must track **VERIFIED UNIQUE PATIENTS**, not raw image count. Multiple radiographic projections (AP, lateral, oblique) of the same patient study must never be counted as independent sample units.

---

## 3. Balanced Five-Class Cohort Projections

To prevent rare-class expansion from inducing secondary distortion or severe class imbalance against majority classes, the complete OsteoXAI cohort must be tracked across both patient and image units:

| Class | Current Dev Images | Current Est. Patients | Phase 2 Target Images | Phase 2 Target Patients | Final Cohort Balance Target |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Normal Bone** | 1,693 | ~1,200 | ~1,200 | ~1,000 | Balanced reference cohort |
| **Benign Bone Lesion** | 1,365 | ~950 | ~1,000 | ~800 | Diverse benign morphologies |
| **Osteosarcoma** | 268 | ~190 | ~350 | ~250 | Primary malignant comparator |
| **Ewing's Sarcoma** | 26 | 16 | ~200 | **\\ge 100** | Balanced rare malignant |
| **Chondrosarcoma** | 16 | 14 | ~180 | **\\ge 100** | Balanced rare malignant |
| **TOTAL** | **3,368** | **~2,370** | **~2,930** | **~2,250** | **Statistically Robust Cohort** |

---

## 4. Modality Validation & Image Quality Gates

### A. Modality Validation Protocol
Only plain transmission radiographs are eligible for primary training:
- **Accepted**: Digital Radiography (DX), Computed Radiography (CR), and digitized plain film radiographs.
- **Rejected / Quarantined**:
  - Cross-sectional CT scans (axial, coronal, sagittal slices)
  - MRI sequences (T1, T2, STIR, contrast-enhanced)
  - Ultrasound sonograms
  - Nuclear medicine / PET scans
  - Histopathology microscopy slides
  - Infographics, anatomical drawings, and textbook diagrams
  - Multi-panel composite figures (e.g. combined X-ray + CT figure)

### B. Quantitative Quality Thresholds
Every candidate image must satisfy:
1. **Dynamic Range**: $\\text{Max Intensity} - \\text{Min Intensity} \\ge 0.50$ (normalized 0–1).
2. **Standard Deviation**: $\\sigma \\ge 0.08$ (ensures non-blank image).
3. **Blank / Air Perimeter**: Perimeter border fraction $< 0.85$.
4. **Annotation Check**: Absence of large burnt-in diagnostic text, arrows, or calipers obscuring bone structure.
5. **Single-Frame Integrity**: Single transmission field; composites must be segmented or rejected.

---

## 5. Deduplication & Patient Grouping Engine Architecture

```
Incoming Radiograph
       |
       +---> Level 1: Cryptographic Hash (SHA-256)
       |        |---> Match found? -> Reject as EXACT DUPLICATE
       |
       +---> Level 2: Perceptual Hash (dHash 64-bit & aHash 64-bit)
       |        |---> Hamming Distance <= 4 -> Flag as PERCEPTUAL DUPLICATE
       |        |---> Hamming Distance <= 10 -> Flag for NEAR-DUPLICATE AUDIT
       |
       +---> Level 3: Sequential & Resolution Matching
       |        |---> Sequential ID + identical height/width -> Group into SAME-STUDY
       |
       +---> Level 4: Patient Cluster Registration
                |---> Deterministically assign to PATIENT GROUP
```

---

## 6. Patient-Level Splitting Rules

When Phase 2 data readiness is achieved, splitting must strictly follow:
1. **Patient-Level Atomicity**: All images, views, and studies from patient $P_i$ are assigned exclusively to ONE split (Train, Val, or Test).
2. **Zero Leakage Invariant**:
   $$\\text{Patients}(\\text{Train}) \\cap \\text{Patients}(\\text{Val}) = \\emptyset$$
   $$\\text{Patients}(\\text{Train}) \\cap \\text{Patients}(\\text{Test}) = \\emptyset$$
   $$\\text{Patients}(\\text{Val}) \\cap \\text{Patients}(\\text{Test}) = \\emptyset$$
3. **Stratified Anatomical Distribution**: Long bone, flat bone, and axial skeleton lesions must be proportionally distributed across splits.
4. **Deterministic Partitioning**: Hash-based assignment using `hash(patient_id) % 10` ensuring reproducible allocation (e.g. 70% Train, 15% Val, 15% Test).
