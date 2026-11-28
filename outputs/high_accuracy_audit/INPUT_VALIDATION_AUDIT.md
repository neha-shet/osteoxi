# OsteoXAI — System & Repository Audit: INPUT_VALIDATION_AUDIT.md
**Audit Execution Date**: 2026-09-12  
**Target Project**: `c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system`

---

## 1. Current Input Validation Implementation

The existing input validation pipeline is implemented directly in `backend/server.py` (lines 125–211) within the `/api/analyze` route:

1. **Chromaticity & Color Saturation Check**:
   - Calculates RGB channel absolute differences: $\max(|R-G|, |R-B|, |G-B|)$.
   - Computes HSV-equivalent pixel saturation.
   - Rejects if mean saturation $> 0.12$ or 95th-percentile saturation $> 0.28$.
2. **Dynamic Range & Contrast Check**:
   - Computes standard deviation $\sigma$ and dynamic range $\max(I) - \min(I)$.
   - Rejects if $\sigma < 0.04$ or $\Delta I < 0.20$.
3. **Document / Diagram Paper-White Background Check**:
   - Measures fraction of pixels with $I > 0.85$.
   - Rejects if paper-white fraction $> 0.25$.
4. **Radiographic Dark Air Background Verification**:
   - Measures fraction of dark ambient pixels ($I < 0.22$).
   - Rejects if dark air fraction $< 0.18$.
5. **Natural Photo / Background Lighting Discriminator**:
   - Evaluates outer $8\%$ border margins and the four $12\%$ corner patches.
   - Rejects if second darkest corner $> 0.28$ or border mean $> 0.32$.
6. **Skeletal Bone Silhouette & Attenuation Check**:
   - Calculates Otsu's threshold on tissue pixels: $\text{thresh} = \max(0.18, 0.80 \times \text{Otsu})$.
   - Measures binarized bone coverage fraction.
   - Rejects if coverage $< 0.04$ or coverage $> 0.80$.

---

## 2. Empirical Test Matrix of Current Validator

A comprehensive stress test was executed using `scratch/audit_input_validation.py` across synthetic artifacts, non-bone images, cross-sectional modalities, and real radiographs:

| Test Input Category | Description / Simulation | Validator Decision | Diagnostic Log Detail | Critical Flaw Detected? |
| :--- | :--- | :---: | :--- | :---: |
| **Blank (All Black)** | Pixel intensity 0.0 across entire frame | **REJECTED** | Low standard deviation ($\sigma < 0.04$) | No (Correct) |
| **Blank (All White)** | Pixel intensity 1.0 across entire frame | **REJECTED** | Low standard deviation ($\sigma < 0.04$) | No (Correct) |
| **Document / Chart** | White paper background with text boxes | **REJECTED** | Paper-white fraction $> 0.25$ | No (Correct) |
| **Uniform Noise** | Gaussian / uniform white noise | **REJECTED** | Corner/border mean $> 0.32$ | No (Correct) |
| **Natural Photo** | Gradient illumination (landscape/indoor) | **REJECTED** | Corner/border illumination $> 0.28$ | No (Correct) |
| **Brain MRI (Axial)** | Elliptical brain parenchyma with dark air | **PASSED** | Accepted as valid bone X-ray (Coverage: 0.417) | **CRITICAL FAILURE** |
| **Real Osteosarcoma** | Distal femur plain radiograph (`IMG000004`) | **PASSED** | Accepted as valid bone X-ray (Coverage: 0.188) | No (Correct) |
| **Real Normal Bone** | Tibial diaphysis plain radiograph (`IMG000001`) | **PASSED** | Accepted as valid bone X-ray (Coverage: 0.215) | No (Correct) |

---

## 3. Detailed Root Cause of the Brain MRI Vulnerability

Why did the simulated Brain MRI pass through the current input validator?
1. **Low Color Saturation**: Medical MRI and CT scans are rendered in grayscale ($R=G=B$), completely bypassing the chromaticity/saturation gate.
2. **Dark Air Field**: Cross-sectional axial scans have black background air surrounding the head/body, easily satisfying the $> 18\%$ dark air check.
3. **Contrast & Dynamic Range**: Brain tissue, cerebrospinal fluid (CSF), and skull produce realistic medical contrast ($\sigma \approx 0.15, \Delta I > 0.60$), bypassing the contrast check.
4. **Dark Borders & Corners**: All four corners of an axial cranial scan are dark background air, bypassing the corner lighting discriminator.
5. **Osseous/Tissue Silhouette**: Otsu thresholding on the skull and intracranial brain parenchyma yields a coverage fraction of **$0.417$**, which falls squarely within the permissive $[0.04, 0.80]$ bone coverage interval.

### The Dangerous Consequence:
If an axial Brain MRI, chest CT, or abdominal scan is submitted to the current pipeline, it is accepted as a "valid plain bone radiograph". The downstream classifier then attempts to diagnose it as Osteosarcoma, Ewing's, Chondrosarcoma, Benign Lesion, or **Normal Bone**!

---

## 4. Remediation Architecture: Proper Input Validity Gate

To fulfill Part A and Part B of the remediation directives:
* **The system must NEVER classify a non-bone or non-radiographic image as "Normal Bone".**
* **"Normal Bone" must strictly mean**: A valid, supported plain bone radiograph with no evidence of modeled lesions.
* **Non-bone images must produce**: `"Unsupported / Invalid Input"`.

### Proposed Multi-Stage Gate Specification:
```
                      UPLOADED FILE
                            │
                            ▼
              ┌───────────────────────────┐
              │ Stage 1: File Integrity   │ -> Rejects corrupt / non-image / unsupported formats
              └─────────────┬─────────────┘
                            │
                            ▼
              ┌───────────────────────────┐
              │ Stage 2: Exposure Quality │ -> Rejects blank, severe blur (Laplacian variance < 15), extreme over/underexposure
              └─────────────┬─────────────┘
                            │
                            ▼
              ┌───────────────────────────┐
              │ Stage 3: Radiograph Gate  │ -> Rejects color photos, text documents, diagrams, sketches
              └─────────────┬─────────────┘
                            │
                            ▼
              ┌───────────────────────────┐
              │ Stage 4: Bone Anatomy     │ -> Rejects non-bone cross-sectional scans (Brain MRI, Head CT)
              │          Morphometry Gate │    using elongated bone-column aspect ratio, cortical attenuation profile,
              └─────────────┬─────────────┘    and directional trabecular gradient coherence.
                            │
                            ▼
              ┌───────────────────────────┐
              │ Stage 5: Supported Domain │ -> Validates supported musculoskeletal plain radiograph
              └─────────────┬─────────────┘
                            │
                            ▼
                 PASS TO DIAGNOSTIC ENGINE
```
