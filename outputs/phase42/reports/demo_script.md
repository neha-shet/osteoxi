# OsteoXAI: Master Demonstration Script & Flow (5–7 Minutes)

**Target Audience:** Academic Evaluators, Research Reviewers, Viva Examiners  
**Authoritative Operational Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Evaluation Date:** September 20, 2026  
**Demonstration Time:** Approximately 5–7 Minutes  

---

## 1. Safety & Script Rules
- **Prohibited Terminology:** Never say *"patient diagnosis"*, *"diagnosing cancer"*, *"tumor boundary"*, or *"clinical confirmation"*.
- **Mandatory Disclosures:** Reiterate at the beginning and end that OsteoXAI is strictly an investigational software prototype designed for machine learning research.

---

## 2. Step-by-Step Demonstration Flow

### Step 1: Open the OsteoXAI PACS Workstation (0:00 – 0:30)
- **Action:** Open web browser to `http://127.0.0.1:8001/` displaying the dark-themed PACS research interface.
- **Spoken Narrative:**
  > *"Welcome. Today I am presenting OsteoXAI, an investigational research workstation developed to evaluate multimodal deep learning and post-hoc explainable AI methods for bone neoplasm radiography. Before we begin, please note the prominent regulatory banner across the top: OsteoXAI is an investigational prototype only, not approved by any regulatory body, and strictly prohibited from clinical diagnostic use."*

### Step 2: Highlight System Architecture & 4-Quadrant PACS Grid (0:30 – 1:00)
- **Action:** Point out the 4-quadrant layout (Manifest/Loader top-left, Primary Viewport top-right, XAI Overlay bottom-left, Probabilities bottom-right).
- **Spoken Narrative:**
  > *"The interface is structured in a 4-quadrant diagnostic workstation layout familiar to medical imaging research. In the top-left, we have our case loader and sample repository. In the top-right, the primary radiograph viewer with DICOM window/level controls. In the bottom-left, the synchronized XAI attribution viewer with crosshair synchronization. In the bottom-right, the quantitative prediction distribution and secondary research risk aggregation."*

### Step 3: Load a Sample Radiograph (1:00 – 1:30)
- **Action:** Click on the preset selector dropdown and choose `CHONDROSARCOMA` sample case (or upload `chondrosarcoma_sample.jpg`). The original radiograph renders in the primary viewport.
- **Spoken Narrative:**
  > *"Let's select a verified investigational sample case from our development set — here, a cartilaginous matrix neoplasm in the proximal humerus. The radiograph is ingested as an in-memory buffer with zero disk caching, preserving research data privacy."*

### Step 4: Execute 25-Checkpoint Soft-Vote Ensemble Inference (1:30 – 2:00)
- **Action:** Click `[ Run Analysis ]`. The execution badge displays latency ($\approx 52$ ms).
- **Spoken Narrative:**
  > *"When we click Run Analysis, the radiograph is preprocessed to 224 by 224 pixels and forwarded through our 25-checkpoint soft-voting ensemble—comprising five independent training seeds across five stratified patient folds. In just 52 milliseconds, the ensemble produces pooled probability distributions across all five taxonomy classes."*

### Step 5: Examine 5-Class Probability Distribution (2:00 – 2:30)
- **Action:** Direct attention to Quadrant 4 probability bars.
- **Spoken Narrative:**
  > *"The quantitative output reveals the ensemble's decision. For this image, Chondrosarcoma receives the highest probability at 85.3%, followed by Osteosarcoma at 5.4%, Normal at 4.0%, Benign at 2.8%, and Ewing at 2.4%. All five classes are explicitly reported in accordance with our 5-class taxonomy."*

### Step 6: Review Secondary Research Risk Aggregation (2:30 – 3:00)
- **Action:** Highlight the Secondary Malignant Risk Gauge in Quadrant 4.
- **Spoken Narrative:**
  > *"Below the individual class probabilities, you see the 'Secondary Research Risk Aggregation' gauge, reading 93.1%. This is calculated strictly as the mathematical sum of the three malignant categories: Osteosarcoma, Ewing, and Chondrosarcoma. We explicitly disclose this as a secondary exploratory aggregation for screening research—it is not a clinical triage score or diagnostic risk probability."*

### Step 7: Explain Prediction vs. Explanation Target Decoupling (3:00 – 3:30)
- **Action:** Point out the `Predicted: CHONDROSARCOMA` badge and the `Target Class: CHONDROSARCOMA` dropdown.
- **Spoken Narrative:**
  > *"An essential architectural feature of OsteoXAI is the decoupling of the classification decision from the attribution query. While the model predicted Chondrosarcoma, an investigator can select any of the five classes—for instance, to see what image features detract from or support a counterfactual Normal diagnosis. For now, we examine the predicted class."*

### Step 8: Demonstrate Standard Grad-CAM (3:30 – 4:00)
- **Action:** Click the `[ Standard Grad-CAM ]` tab in Quadrant 3. Adjust the opacity slider.
- **Spoken Narrative:**
  > *"In Quadrant 3, we observe Standard Grad-CAM, computed from convolutional feature activations at layer features[8]. Notice that our corrected implementation preserves negative gradients before pooling and applies bilinear interpolation without artificial Gaussian smoothing. It highlights model-associated feature activations centered over the lesion in the proximal humeral metaphysis, executing in under 300 milliseconds."*

### Step 9: Demonstrate Image LIME (4:00 – 4:30)
- **Action:** Click the `[ Image LIME ]` tab. Point out the updated metric badge (`SURROGATE R²`).
- **Spoken Narrative:**
  > *"Next, we switch to Image LIME. Unlike Grad-CAM, LIME partitions the radiograph into 32 SLIC superpixels and evaluates 120 perturbed instances using a local Gaussian-blurred baseline. It fits a local Ridge regression surrogate. The interface dynamically displays the surrogate fidelity: R-squared is 0.3137, confirming that the local linear surrogate explains over 31% of the complex network's local decision boundary."*

### Step 10: Demonstrate Sampled KernelSHAP (4:30 – 5:00)
- **Action:** Click the `[ Sampled KernelSHAP ]` tab. Point out the `EFFICIENCY RESIDUAL` badge.
- **Spoken Narrative:**
  > *"Now we select Sampled KernelSHAP. Here, coalitions of superpixels are evaluated against exact Shapley kernel weights. Because a complete combinatorial evaluation of 30 superpixels would require over one billion passes, we evaluate 120 representative coalitions with deterministic boundary sampling. The interface explicitly tags this as 'Sampled' rather than exact, and displays the post-hoc efficiency residual: less than 10 to the minus 16."*

### Step 11: Open Synchronized Multi-XAI Comparison Modal (5:00 – 5:30)
- **Action:** Click the `[ Compare XAI ]` button in the header. The 3-panel modal appears.
- **Spoken Narrative:**
  > *"To enable side-by-side scientific comparison, we click 'Compare XAI'. This launches our multi-XAI comparator, executing all three methods consecutively on the same image. In this 3-column view, investigators can immediately compare: Grad-CAM's continuous gradient saliency, LIME's superpixel surrogate boundaries, and KernelSHAP's coalition-weighted attributions, alongside their respective runtimes."*

### Step 12: Review Model-Scope Invariant & Disclosures (5:30 – 6:00)
- **Action:** Close the modal. Scroll to the Engine Specifications strip at the bottom.
- **Spoken Narrative:**
  > *"In the footer engine strip, notice our model scope disclosure: 'Explanation: Seed 42 Fold 0 (Single Checkpoint) | Prediction: 25-Checkpoint Soft-Vote Ensemble'. We maintain absolute scientific transparency: gradient backpropagation and coalition perturbations are defined over single computational graphs, while forward inference leverages the 25-checkpoint ensemble."*

### Step 13: Summary of Rigorous Limitations & Conclusion (6:00 – 6:30)
- **Action:** Return to the primary overview screen.
- **Spoken Narrative:**
  > *"To conclude, OsteoXAI represents a rigorously audited investigational platform that has passed 67 out of 67 automated software, cryptographic, and regression validation checks. However, we emphasize its core limitations: sample scarcity in rare sarcomas, lower recall on Ewing Sarcoma, and the fact that XAI heatmaps represent neural feature associations rather than anatomical tumor margins.  
  This is an investigational research prototype and does not establish a clinical diagnosis. Thank you, and I welcome your questions."*
