# Future Data Governance & Integrity Standards
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Modality Compliance, Evidence Standards, Deduplication, and Augmentation  
**Date**: September 2026  
**Status**: APPROVED GOVERNANCE  

---

## 1. Modality Compliance Standards

The OsteoXAI system is specifically designed and validated for **plain radiographs (digital X-rays)**:

### Permitted Modalities
- Computed Radiography (`CR`)
- Digital Radiography (`DX`)
- Conventional Plain Radiographs (scanned analog films with verified clinical provenance)

### Strictly Disqualified Modalities
- Cross-sectional Computed Tomography (`CT`) and CT scout views
- Magnetic Resonance Imaging (`MRI`)
- Positron Emission Tomography (`PET`)
- Bone Scintigraphy (Gamma camera bone scans)
- Histopathology whole-slide images or photomicrographs
- Synthetic images (StyleGAN, Diffusion, or GAN-generated artificial radiographs)
- Synthetic 2D projections re-rendered from 3D CT/MRI volumes

---

## 2. Diagnosis Evidence Levels

Every newly ingested candidate must possess verified ground-truth documentation. Visual estimation by human observers or AI models is strictly prohibited:

| Evidence Level | Description | Permitted for Training? |
| :--- | :--- | :---: |
| **`PATHOLOGY_CONFIRMED`** | Biopsy, surgical resection pathology report, or molecular confirmation (e.g. EWSR1 rearrangement). | **YES (Highest Tier)** |
| **`CLINICAL_RECORD`** | Hospital electronic health record (EHR) discharge diagnosis or orthopedic oncology registry entry. | **YES** |
| **`EXPLICIT_ARTICLE_DIAGNOSIS`** | Peer-reviewed medical case report where diagnosis was confirmed by institutional authors. | **YES** |
| **`EXPLICIT_DATASET_LABEL`** | Curated research database with published labeling methodology and verified curation. | **YES** |
| **`UNKNOWN` / `VISUAL_INFERENCE`** | Diagnoses inferred from visual features, internet captions, or unverified claims. | **STRICTLY PROHIBITED** |

---

## 3. Mandatory Deduplication Protocol

Every candidate image must undergo automated cross-source deduplication prior to inclusion:
1. **Cryptographic SHA-256 Hash:** Identifies exact bit-for-bit duplicate files.
2. **Perceptual Difference Hashing (64-bit `dHash`):** Detects rescaled, cropped, or slightly compressed copies. Minimum required Hamming distance:
   $$\text{Hamming Distance} \ge 18 \text{ bits}$$
   Any candidate exhibiting a Hamming distance $< 18$ bits against any existing baseline image is flagged and quarantined.
3. **BTXRD Contamination Check:** Explicitly screen against the `BTXRD.zip` file list and image dimension profiles.

---

## 4. Radiographic Augmentation Policy

Data augmentation during training must simulate genuine radiographic acquisition variability rather than creating artificial anomalies:

```
PERMITTED AUGMENTATIONS:
- Random rotation: [-7 deg, +7 deg]
- Random horizontal translation: [-5%, +5%]
- Random vertical translation: [-5%, +5%]
- Random scaling: [0.95, 1.05]
- Contrast jitter: [-10%, +10%]
- Brightness jitter: [-10%, +10%]
- Additive Gaussian noise: sigma <= 0.01

PROHIBITED AUGMENTATIONS:
- Horizontal flips on lateral or oblique projections (inverts anatomical laterality)
- Vertical flips (anatomically nonsensical)
- Elastic deformations or grid distortions (alters trabecular and cortical architecture)
- Random Erasing / Cutout in tumor regions
- MixUp or CutMix (creates medically impossible multi-pathology overlays)
```

> [!IMPORTANT]
> Augmented images must **NEVER** be assigned new patient IDs. All augmented variants remain strictly mapped to their source `patient_id` within the training partition.
