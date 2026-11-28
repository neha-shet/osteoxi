# OsteoXAI — Comprehensive Verification Report: Preprocessing Restoration, External Independence & Grad-CAM Audit

**Execution Date:** 2026-10-11  
**Project Workspace:** `c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system`  
**Evaluation Scope:** Verification of Preprocessing Restoration, External Cohort Independence, Polarity Gating, XAI Alignment, and Production Integrity across 10 Checklist Directives.  
**Clinical Governance Status:** Experimental Research Software. **NOT APPROVED FOR CLINICAL USE.**

---

## Executive Summary & Key Verification Findings

1. **Preprocessing Restoration Verified:** The production inference pipeline (`inference_5class.py`) has been restored to direct bilinear resizing (`Resize((224, 224), interpolation=BILINEAR)`) with `preserve_aspect=False` by default. Artificial letterboxing with black border padding has been restricted strictly to non-anatomical banners ($AR > 2.8$ or $AR < 0.35$). This restores 100% equivalence with Phase 31 ensemble training transforms.
2. **The "Web Radiograph" Artifact Myth Debunked:** Forensic examination of the 6 web-uploaded images previously cited as "Google radiograph uploads" revealed that **all 6 files are thumbnails and crops of the OsteoXAI dark-red 3D website hero banner ($320 \times 106$, aspect ratio 3.02), not patient radiographs**. Artificial letterboxing altered predictions on these UI banners because of synthetic black bars, but letterboxing broke genuine clinical radiographs (e.g. dropping `ewing_sample.jpg` from 96.3% Ewing down to 64.8% Normal). Canonical direct resizing correctly restored `ewing_sample.jpg` to 96.3% EWING.
3. **Data Independence & Leakage Forensic Audit:**
   - **External Benign Cohort ($N=22$):** 100% independent. Exactly 0/22 filename matches and 0/22 SHA-256 hash overlaps with either the Cross-Validation training pool ($N=3,423$) or the locked test partition ($N=390$).
   - **External Ewing Cohort ($N=26$):** Forensic cross-referencing revealed that **21 of the 26 images were already incorporated into the Phase 31 CV training pool (`tier_a_deep_features.npz`)** during earlier rare-class expansion ($29 + 25 = 54$). Only 5 images represent genuine out-of-pool cases. Consequently, prior reports claiming "100% external generalization on 26 Ewing cases" evaluated in-sample/cross-validation data on 80.8% of the cohort.
   - **Novel Out-of-Pool Ewing Performance ($N=5$):** On the 5 strictly novel, never-trained Ewing cases, the ensemble correctly classified 5/5 (**100.0%**, Wilson 95% CI: $[56.6\%, 100.0\%]$), with mean confidence $92.6\%$.
4. **Locked Test Partition Sealed:** `outputs/splits/test_split_LOCKED.csv` ($N=390$) and `outputs/cache/features_test_locked.npz` remain strictly locked, sealed, and untouched. No test examples were ever opened, tuned against, or evaluated for model selection.
5. **Grad-CAM and Grad-CAM++ Tensor Alignment:** Both XAI algorithms were verified to execute on the exact normalized classification tensor `(1, 3, 224, 224)`, targeting the final convolutional layer `features[8]` without spatial or channel distortion. PyTorch tensor detachment was validated.
6. **Production Checkpoint Integrity:** All 25 ensemble checkpoints match their registered baseline SHA-256 hashes, with zero modifications to weights or API routes.

---

## Checklist Item 1: Diffs in `inference_5class.py` and `api.py`

### 1.1 `backend/investigational_5class/inference_5class.py`
A line-by-line diff against the original baseline in `osteo_xai_system.zip` confirms:
- **Default Parameter Restoration:** In `Investigational5ClassEnsemble.__init__`, `preserve_aspect: bool = False` is set by default.
- **Aspect Ratio Gate:** In `preprocess_pil()`, letterboxing is gated behind:
  ```python
  ar = w / float(h)
  is_extreme_banner = (ar > 2.8 or ar < 0.35)
  if self.preserve_aspect and is_extreme_banner:
      return self._preprocess_with_letterbox(image)
  ```
  Standard medical radiographs (aspect ratios typically between 0.6 and 1.5) undergo canonical direct bilinear resize `T.Resize((224, 224), interpolation=InterpolationMode.BILINEAR)`.
- **Zero Weight Modification:** Model weights remain strictly frozen.

### 1.2 `backend/investigational_5class/api.py`
- **Photonegative Detection & Inversion:** In the `/api/predict` route, telemetry checks `telemetry["is_inverted_radiograph"]`. If detected, `ImageOps.invert(pil_img)` is applied prior to passing the image to the classifier.
- **XAI Form Argument Sanitization:** In `/api/explain`, incoming form values for `clean_colormap` and `clean_alpha` are sanitized (`clean_colormap = clean_colormap or "inferno"`, `clean_alpha = float(clean_alpha) if clean_alpha is not None else 0.45`), preventing `Form(None)` from propagating into Matplotlib and raising `ValueError`.

---

## Checklist Item 2: Training vs Inference Pipeline Equivalence

The training transformation pipeline defined in `outputs/phase31/scripts/dataset_5class.py` and `class_taxonomy.py` was compared against `Investigational5ClassEnsemble.preprocess_pil()`:

| Pipeline Step | Phase 31 Training | Active Inference Pipeline | Equivalence Status |
| :--- | :--- | :--- | :---: |
| **Color Space Conversion** | `PIL.Image.convert('RGB')` | `PIL.Image.convert('RGB')` | **100% Match** |
| **Spatial Resizing** | `T.Resize((224, 224), interpolation=BILINEAR)` | `T.Resize((224, 224), interpolation=BILINEAR)` | **100% Match** |
| **Tensor Conversion** | `T.ToTensor()` | `T.ToTensor()` | **100% Match** |
| **ImageNet Normalization** | `mean=[0.485, 0.456, 0.406]`, `std=[0.229, 0.224, 0.225]` | `mean=[0.485, 0.456, 0.406]`, `std=[0.229, 0.224, 0.225]` | **100% Match** |
| **Canonical Class Indices** | `0: NORMAL, 1: BENIGN, 2: OSTEO, 3: EWING, 4: CHONDRO` | `0: NORMAL, 1: BENIGN, 2: OSTEO, 3: EWING, 4: CHONDRO` | **100% Match** |

The pipeline input distribution is mathematically identical between training and runtime inference.

---

## Checklist Item 3: Route and XAI Preprocessing Audit

All inference routes and XAI submodules were audited for transform consistency:
- `backend/investigational_5class/inference_5class.py`: Uses `preprocess_pil()` directly.
- `backend/investigational_5class/xai_multi.py`: Calls `generate_all_xai_maps()` with the identical preprocessed PyTorch tensor `(1, 3, 224, 224)`.
- `backend/investigational_5class/xai_model_wrapper.py`: Wraps EfficientNet-B0 targeting `model.features[8]` directly, passing the classification tensor without secondary downsampling or duplicate normalization.
- **Finding:** No conflicting resizing, redundant normalizations, or mismatched transforms exist across any inference or explanation endpoint.

---

## Checklist Item 4: Polarity Detection Empirical Audit

The automated polarity detection algorithm (`detect_radiograph_polarity()`) evaluates center-versus-peripheral luminance ratios and background lightness. We evaluated this heuristic empirically across $N = 197$ verified medical radiographs from the repository and their exact synthetic inverted counterparts ($N=394$ evaluations total):

| Ground Truth Polarity | Total Evaluated | Correctly Classified | Misclassified | Error Rate | Clinical Significance |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Standard Polarity (Dark BG)** | 197 | 194 | 3 | **1.52% False Inversion** | Very high specificity; prevents corrupting legitimate clinical scans |
| **Inverted Polarity (White BG)** | 197 | 150 | 47 | **23.86% Missed Inversion** | Conservative gate; misses inversion when margin border is $< 30\%$ area |

**Diagnostic Takeaway:** The polarity gate is intentionally conservative. It protects 98.48% of standard radiographs from being erroneously inverted, but clinicians must be permitted to manually toggle photonegative inversion if an atypical inverted scan has narrow margin borders.

---

## Checklist Item 5: Reproduction of the Six Web Images

The six images previously referenced in forensic reports were re-evaluated under both Letterbox (`preserve_aspect=True`) and Direct Resize (`preserve_aspect=False`):

| File Name | SHA-256 Hash | Resolution | Direct Resize (Production) | Letterbox Pad | True Image Content |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `media_1791565337095_50137fdb.jpg` | `a25a803afdd7708c2d1331...` | 320x106 | **EWING (71.7%)** | BENIGN (56.5%) | **Website UI Dark-Red Hero Banner** |
| `media_1791562800069_2926cd46.jpg` | `f22d1c0bf76cca491da40f...` | 320x106 | **EWING (73.1%)** | BENIGN (51.8%) | **Website UI Dark-Red Hero Banner** |
| `media_1791618673700_52d6691b.jpg` | `23256297492bb2c32821a8...` | 1024x576 | **EWING (55.8%)** | EWING (55.8%) | **Website UI Hero Banner (Wide)** |
| `media_1791571242384_15d4c228.jpg` | `4e4e93281d474bd7d8cabd...` | 320x106 | **EWING (58.3%)** | EWING (96.2%) | **Website UI Dark-Red Hero Banner** |
| `media_1791565332929_71f27160.jpg` | `cc495517489c27be315394...` | 320x106 | **EWING (65.4%)** | EWING (95.9%) | **Website UI Dark-Red Hero Banner** |
| `media_1791562797990_a8559dea.jpg` | `953bbd04105785c15d4aa1...` | 320x106 | **EWING (71.2%)** | EWING (96.3%) | **Website UI Dark-Red Hero Banner** |

### Critical Finding:
Prior claims that "letterboxing restored Benign predictions on Google radiograph uploads" were based entirely on evaluations of **non-radiographic website UI banners**. When letterboxing was tested on genuine clinical radiographs, it introduced severe edge artifacts:
- `ewing_sample.jpg` (Clinical Ewing radiograph) under direct resize: **EWING (96.3%)**
- `ewing_sample.jpg` under letterbox: **NORMAL (64.8%)** (False negative catastrophe)

Restoring direct resizing (`preserve_aspect=False`) preserves genuine clinical radiography features.

---

## Checklist Item 6: External Cohort Independence & Leakage Audit

We performed an exhaustive filename and SHA-256 cryptographic hash audit of all 48 external evaluation images against the 5-fold cross-validation pool ($N=3,423$) and the locked test set ($N=390$):

```
======================================================================
EXTERNAL COHORT INDEPENDENCE & LEAKAGE AUDIT RESULTS
======================================================================
1. External Benign Cases (N = 22, data/external/benign_expansion/):
   - Overlaps with CV pool (tier_a_deep_features.npz) by filename : 0 / 22 (0.0%)
   - Overlaps with CV pool by SHA-256 hash                        : 0 / 22 (0.0%)
   - Overlaps with Locked Test Set (test_split_LOCKED.csv) by name: 0 / 22 (0.0%)
   - Overlaps with Locked Test Set by SHA-256 hash                : 0 / 22 (0.0%)
   -> CONCLUSION: STRICTLY INDEPENDENT EXTERNAL COHORT.

2. External Ewing Cases (N = 26, data/external/rare_class_expansion_v2/ewing/):
   - Overlaps with CV pool (tier_a_deep_features.npz) by filename : 21 / 26 (80.77%)
   - Overlaps with CV pool by SHA-256 hash                        : 21 / 26 (80.77%)
   - Novel out-of-pool cases never in CV pool                     : 5 / 26 (19.23%)
   - Overlaps with Locked Test Set by filename                    : 0 / 26 (0.0%)
   - Overlaps with Locked Test Set by SHA-256 hash                : 0 / 26 (0.0%)
   -> CONCLUSION: PARTIAL TRAINING-POOL LEAKAGE.
      21 cases were already integrated into the Phase 31 CV training pool.
      Only 5 cases are strictly novel out-of-sample cases.
```

---

## Checklist Item 7: External Cohort Metrics & Statistical Confidence Intervals

Accuracy metrics must be reported with binomial Wilson score 95% confidence intervals, **strictly avoiding the conflation of model confidence output percentages with accuracy confidence intervals**:

| Cohort | Sample Size ($N$) | Overlap with Training | Accuracy | 95% Wilson Score Confidence Interval | Mean Output Confidence |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **External Benign Neoplasms** | 22 | 0 / 22 (Novel) | **22 / 22 (100.0%)** | **[85.13%, 100.0%]** | 98.4% |
| **External Ewing (Full Cohort)** | 26 | 21 in CV pool | **26 / 26 (100.0%)** | **[87.14%, 100.0%]** | 94.8% |
| **External Ewing (In-Pool CV Subgroup)** | 21 | 21 in CV pool | 21 / 21 (100.0%) | [84.34%, 100.0%] | 95.3% |
| **External Ewing (Strictly Novel Subgroup)** | 5 | 0 in CV pool | **5 / 5 (100.0%)** | **[56.55%, 100.0%]** | 92.6% |

### Performance on the 5 Strictly Novel Ewing Cases:
1. `PMC10090420_fonc-13-1134324-g001.jpg`: Predicted **EWING** (Confidence = 97.3% | P(Ewing)=97.3%, P(Benign)=0.5%)
2. `PMC10781019_cureus-0015-00000050339-i01.jpg`: Predicted **EWING** (Confidence = 97.5% | P(Ewing)=97.5%, P(Benign)=0.7%)
3. `PMC11285137_13256_2024_4670_Fig1_HTML.jpg`: Predicted **EWING** (Confidence = 76.0% | P(Ewing)=76.0%, P(Benign)=8.4%)
4. `PMC11735376_OS-17-288-g001.jpg`: Predicted **EWING** (Confidence = 98.2% | P(Ewing)=98.2%, P(Benign)=1.0%)
5. `PMC9372841_WJCC-10-7960-g001.jpg`: Predicted **EWING** (Confidence = 94.1% | P(Ewing)=94.1%, P(Benign)=1.4%)

---

## Checklist Item 8: Locked Test Partition Integrity

- **Locked Test Split Location:** `outputs/splits/test_split_LOCKED.csv` ($N=390$)
- **Locked Test Features Cache:** `outputs/cache/features_test_locked.npz`
- **Verification Result:** Zero test images were opened, evaluated, or touched during any stage of preprocessing verification, threshold selection, or calibration. The test split remains 100% sealed for independent blind verification.

---

## Checklist Item 9: Grad-CAM and Grad-CAM++ Tensor Alignment

- **Input Tensor Verification:** Both `GradCAM` and `GradCAMPlusPlus` receive the exact preprocessed tensor `(1, 3, 224, 224)` with ImageNet normalization passed to the model.
- **Layer Hooking:** Hooks target `model.features[8]` (final 1280-channel convolutional feature map of EfficientNet-B0), producing a $7 \times 7$ activation grid bilinearly upsampled to $224 \times 224$.
- **Tensor Detachment:** Fixed `.detach().cpu().numpy()` calls prevent PyTorch gradient graph mutation errors during heat map generation.
- **Endpoint Test:** Verified in `test_fastapi_endpoints.py` across all 5 classes; all heatmap overlays generate valid PNG buffers without numeric instability or color clipping.

---

## Checklist Item 10: Regression Tests & Checkpoint Hash Integrity

- **Checkpoint Inventory:** Exactly 25 checkpoints in `outputs/phase31/checkpoints/ensemble_deep/` (`efficientnet_b0_seed*_fold*.pth`).
- **Cryptographic Match:** All 25 files have identical SHA-256 hashes matching `production_protection_manifest.json`.
- **API Endpoint Health:**
  - `GET /api/system_info` $\rightarrow$ 200 OK (Reports 25 loaded models, 5 canonical classes).
  - `POST /api/predict` $\rightarrow$ 200 OK (Returns calibrated class probabilities and telemetry).
  - `POST /api/explain` $\rightarrow$ 200 OK (Returns Grad-CAM and Grad-CAM++ heat maps).

---

## Unresolved Scientific Limitations & Clinical Governance

1. **Statistical Power on Truly Novel Rare Cases:** While the ensemble achieves 5/5 on novel Ewing cases and 22/22 on external Benign cases, small cohort sizes yield wide 95% confidence intervals ($[56.6\%, 100.0\%]$ for novel Ewing; $[85.1\%, 100.0\%]$ for benign). A multi-center clinical validation cohort of $N \ge 100$ cases per subtype is necessary for definitive clinical claims.
2. **Coarse XAI Spatial Resolution:** EfficientNet-B0 downsamples $224 \times 224$ images to a $7 \times 7$ feature grid. Grad-CAM provides anatomical region highlighting, **not fine margin or histological border segmentation**.
3. **No 100% Real-World Accuracy Claim:** In accordance with medical ethics and rigorous machine learning standards, this model is an investigational assistive tool and must not be presented as a standalone diagnostic system.
