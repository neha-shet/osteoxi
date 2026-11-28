# OSTEOXAI • PHASE 20 LIVE DEMONSTRATION WALKTHROUGH
## 3–5 Minute Executive & Scientific Presentation Script
**Workstation Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Model & XAI Engine:** `STRICTLY FROZEN` (25-Checkpoint Deep Ensemble)  
**Endpoint:** `http://127.0.0.1:8001/`

---

## EXECUTIVE SUMMARY & NARRATIVE ARCHITECTURE

OsteoXAI is an investigational medical-AI research workstation designed to demonstrate **transparent, explainable musculoskeletal oncology evaluation** from standard plain radiographs. Rather than presenting a black-box probability, OsteoXAI couples a **25-checkpoint deep ensemble** (5 seeds × 5 cross-validation folds) with a **multi-algorithmic explainability engine** (Standard Grad-CAM, Grad-CAM++, Image LIME, and KernelSHAP-style superpixel attribution).

This script provides an exact, reproducible sequence optimized for a **3 to 5 minute live presentation, conference demo, or investor walkthrough**.

```
[00:00 - 00:45] FIRST IMPRESSIONS & PROBLEM FRAMING
         ↓
[00:45 - 01:30] RADIOGRAPH INTAKE & 4-STAGE ANALYSIS PIPELINE
         ↓
[01:30 - 02:30] 25-CHECKPOINT ENSEMBLE CONSENSUS & TARGET SEPARATION
         ↓
[02:30 - 03:45] MULTI-MODAL ATTRIBUTED EVIDENCE & CACHED EXPLORATION
         ↓
[03:45 - 04:30] CINEMATIC PRESENTATION MODE & PACS MANIPULATION
         ↓
[04:30 - 05:00] SAFETY FIREWALL, OOD INTERCEPTION & EXPORTABLE REPORT
```

---

## STEP-BY-STEP LIVE PRESENTATION SCRIPT

### ACT I: FIRST 10 SECONDS & HERO POSITIONING (0:00 – 0:45)
- **Presenter Action:** Open browser to `http://127.0.0.1:8001/`. The workstation resolves immediately (< 1.0s) into the cinematic hero interface.
- **Visual Focus:**
  - Distinct branding: **OSTEOXAI • EXPLAINABLE AI FOR BONE TUMOR IMAGING • INVESTIGATIONAL RESEARCH WORKSTATION**.
  - Interactive 3D anatomical reference skeleton lit by surgical-grade clinical lighting.
  - Prominent regulatory badge: `INVESTIGATIONAL RESEARCH SYSTEM` and `AI SYSTEM READY • PORT 8001`.
- **Spoken Narrative:**
  > *"Welcome to OsteoXAI. Musculoskeletal oncology diagnostics present a dual challenge: high visual ambiguity on plain radiographs and the black-box opacity of deep learning models. OsteoXAI is an investigational research workstation built to address both. In the next four minutes, we will demonstrate how a 25-checkpoint deep ensemble provides transparent, multi-algorithmic evidence attribution without clinical overclaim."*
- **Transition:** Click the primary CTA **[ANALYZE RADIOGRAPH →]**. The viewport smoothly scrolls to the primary radiograph workstation.

---

### ACT II: INTAKE & THE 4-STAGE SEQUENCE (0:45 – 1:30)
- **Presenter Action:** Point out the clear file intake guidance: `SUPPORTED: PNG / JPG / JPEG • High-resolution monochrome transmission`. Select one of the bundled benchmark cases (e.g., **Ewing Sarcoma** or **Osteosarcoma**), or click **[ANALYZE RADIOGRAPH]**.
- **Visual Focus:**
  - Notice the **4-Stage Analysis Progress Stepper**:
    1. `1. VALIDATING RADIOGRAPH` → Monochrome & distribution safety validation.
    2. `2. 25-CKPT ENSEMBLE` → Parallel soft-voting inference across 5 seeds × 5 folds.
    3. `3. GENERATING EVIDENCE` → Backpropagating saliency gradients for active class.
    4. `4. READY` → Attributed heatmaps and telemetry synchronized.
- **Spoken Narrative:**
  > *"When an X-ray enters the workstation, it does not immediately enter inference. It first clears an Out-of-Distribution validation gate to confirm monochrome transmission characteristics. Once validated, all 25 checkpoints across five distinct random seeds and five cross-validation folds evaluate the image concurrently, computing arithmetic softmax probabilities."*

---

### ACT III: ENSEMBLE CONSENSUS & CLASS-TARGET SEPARATION (1:30 – 2:30)
- **Presenter Action:** Scroll to Section 04 (`04 PREDICTION / CLASSIFICATION REVEAL`).
- **Visual Focus:**
  - **Model Prediction:** e.g., `EWING — 54.2%` with subtitle `25 FROZEN CHECKPOINTS (5 FOLDS × 5 SEEDS)`.
  - **Research Malignancy Aggregation:** `75.2%` with explicit formula display:
    $$\mathcal{P}_{\text{malignancy}} = \mathcal{P}(\text{Osteosarcoma}) + \mathcal{P}(\text{Ewing}) + \mathcal{P}(\text{Chondrosarcoma})$$
  - Mandatory disclaimer: *"Secondary research aggregation derived from the 5-class model output; not clinically validated."*
  - **Interactive Target Separation Demonstration:** Click the `BENIGN` or `CHONDROSARCOMA` row in the distribution stack.
  - Notice the **XAI Target Distinction Strip**:
    `MODEL PREDICTION ≠ ACTIVE XAI TARGET`  
    `TARGET CLASS: BENIGN (INDEX 1)`  
    *Clarification: "The explanation is being calculated for the selected BENIGN class while the model prediction remains EWING."*
- **Spoken Narrative:**
  > *"Notice critical scientific rigor here: OsteoXAI explicitly distinguishes between the model's unalterable prediction and the active explanation target. By selecting an alternative hypothesis like Benign or Chondrosarcoma, researchers can interrogate counterfactual evidence—asking what features in the radiograph would support an alternative diagnosis—without the system deceptively changing its primary classification."*

---

### ACT IV: MULTI-MODAL EVIDENCE & SALIENCY CACHING (2:30 – 3:45)
- **Presenter Action:** Switch across the explanation method pills in Section 06:
  - **Standard Grad-CAM:** Selvaraju et al., target layer `model.features[8]`.
  - **Grad-CAM++:** Chattopadhyay et al., 1st, 2nd, and 3rd order gradients for co-occurring lesions.
  - **Image LIME:** Superpixel perturbation surrogate showing localized supporting superpixels.
  - **KernelSHAP:** Sampled game-theoretic attribution with Gaussian blur baseline.
  - **Original Radiograph:** Unadorned native transmission view.
- **Visual Focus:**
  - Notice the **sub-second rapid switching**: On the first request, the backend computes attribution; on subsequent clicks, the **in-memory saliency cache** instantaneously updates the viewer without network delay.
  - Use the **interactive split slider** to wipe across the lesion, comparing raw cortical architecture against model-attributed activation.
- **Spoken Narrative:**
  > *"No single explainability method is infallible. Standard Grad-CAM highlights coarse activation centers; Grad-CAM++ weights higher-order spatial derivatives; LIME tests localized robustness via superpixel perturbation; and KernelSHAP provides game-theoretic attribution. By toggling between all four methods in real-time, the clinician or researcher evaluates consensus. If all four methods converge on the metadiaphyseal permeative destruction, attribution confidence is high."*

---

### ACT V: PRESENTATION MODE & PACS SHORTCUTS (3:45 – 4:30)
- **Presenter Action:** Click the **[Presentation]** button in the header (or trigger presentation mode). Then press keyboard shortcuts:
  - Press `I` to invert grayscale transmission (white-on-black vs black-on-white).
  - Press `F` to fit radiograph to stage.
  - Press `R` to reset zoom and pan coordinates.
- **Visual Focus:**
  - The UI strips away secondary chrome, expanding the radiograph viewer into an ultra-clean, auditorium-ready PACS display.
  - Prominent regulatory watermark remains intact: `INVESTIGATIONAL RESEARCH SYSTEM`.
  - Keyboard badges (`⊡ F`, `◑ I`, `↺ R`) confirm tactile workstation control.
- **Spoken Narrative:**
  > *"For tumor boards and conference presentations, a single click activates Presentation Mode. The interface declutters, providing a theater-grade viewport. Standard PACS hotkeys—'I' for tone inversion, 'F' for zoom fitting, and 'R' for coordinate reset—allow seamless navigation during live clinical discussions."*

---

### ACT VI: SAFETY FIREWALL & REPORT CULMINATION (4:30 – 5:00)
- **Presenter Action:**
  1. Click **[Analysis Report]** in the header.
  2. Demonstrate the generated modal with UTC timestamp, unique Report ID, 5-class distribution, and multi-method evidence panels.
  3. Highlight the red regulatory banner: *"Attribution indicates image regions contributing to the selected model output. It is not a tumor segmentation or clinical localization."*
  4. Optionally drop a non-medical color test image to demonstrate the real-time **Out-of-Distribution safety rejection** (`NON_MEDICAL_COLOR_IMAGE`).
- **Spoken Narrative:**
  > *"To finalize the research session, OsteoXAI generates a comprehensive Investigational Analysis Report exportable as structured JSON or print-ready PDF. Every document reinforces regulatory boundaries: this is an investigational research prototype, not cleared for clinical diagnostic use. With bitwise-isolated firewalls, 25-checkpoint ensemble mathematics, and multi-modal explainability, OsteoXAI sets a benchmark for transparent medical AI."*

---

## DEMO CHEAT SHEET & KEY SHORTCUTS

| Shortcut / Button | Target Action | Expected Result |
| :--- | :--- | :--- |
| **`F` Key** | Fit Radiograph | Centers and scales radiograph perfectly to PACS viewport |
| **`I` Key** | Invert Grayscale | Inverts transmission spectrum for high-contrast bone edge review |
| **`R` Key** | Reset View | Resets zoom to 100% and centers image coordinates |
| **`Presentation`** | Header Toggle | Toggles clean cinematic auditorium mode |
| **Benchmark Chips** | Preset Selector | Instantly loads Normal, Benign, Osteosarcoma, Ewing, or Chondrosarcoma |
| **Prob Row Click** | Distribution Row | Changes active XAI target while keeping prediction invariant |
| **`Analysis Report`** | Header / Workstation | Opens exportable investigational report modal |
