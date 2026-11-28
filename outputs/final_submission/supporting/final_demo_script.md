# OsteoXAI: Final Research Demonstration Script (5–7 Minutes)

> **Freeze Notice:**  
> All results reported here are derived from the frozen OsteoXAI investigational system and authoritative Phase 42 evidence package. No model retraining or sealed-test evaluation was performed during document preparation.

**Authoritative Operational Status:** `INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY`  
**Evaluation Date:** September 20, 2026  
**Target Duration:** 5 to 7 Minutes  

---

### Phase 1: System Introduction & Regulatory Status (0:00 – 0:30)
- **Visual Action:** Open web browser to `http://127.0.0.1:8001/`. The dark-themed PACS research workstation renders on screen. Direct examiner attention to the top banner.
- **Presenter Dialogue:**
  > *"Good morning. Today I am demonstrating OsteoXAI, an investigational research workstation developed to evaluate multi-class deep learning and post-hoc explainable AI methods for plain radiographic bone tumor analysis.  
  Before we begin, please observe the prominent amber regulatory banner at the top of the interface: OsteoXAI is strictly an academic research prototype. It has not been approved by the FDA, CE, or any regulatory body, and it is strictly prohibited from clinical diagnostic use. Today's demonstration is an evaluation of its technical and algorithmic capabilities under controlled laboratory conditions."*

---

### Phase 2: Loading Radiograph & Forward Inference (0:30 – 1:15)
- **Visual Action:** 
  1. Point out the 4-quadrant PACS workstation layout.
  2. In Quadrant 1 (top-left), select `CHONDROSARCOMA` from the preset case selector.
  3. The uncompressed radiograph immediately renders in Quadrant 2 (top-right).
  4. Click `[ Run Analysis ]`. The execution badge displays latency ($\approx 52$ ms).
- **Presenter Dialogue:**
  > *"The workstation is structured in a standard 4-quadrant layout familiar to diagnostic radiology researchers. From Quadrant 1, we select an investigational sample case from our development cohort—a radiograph showing a cartilaginous matrix lesion in the proximal humerus.  
  Notice that our ingestion is entirely ephemeral: the image is decoded in volatile memory without caching to disk, maintaining research data privacy.  
  When we click 'Run Analysis', the image is standardized to 224 by 224 pixels and forwarded through our 25-checkpoint soft-voting ensemble—five independent training seeds across five stratified patient folds. In approximately 52 milliseconds, the ensemble produces pooled probability distributions across all five taxonomy classes."*

---

### Phase 3: Five-Class Probability Distribution & Secondary Risk (1:15 – 2:00)
- **Visual Action:** Direct attention to Quadrant 4 (bottom-right). Review the horizontal probability bars and the Secondary Malignant Risk Gauge.
- **Presenter Dialogue:**
  > *"Looking at Quadrant 4, the model outputs its 5-class distribution:  
  Chondrosarcoma receives the highest probability at 85.3%, followed by Osteosarcoma at 5.4%, Normal at 4.0%, Benign at 2.8%, and Ewing Sarcoma at 2.4%.  
  Directly below, the 'Secondary Research Risk Aggregation' gauge displays 93.1%. This value is computed as the arithmetic sum of the three malignant probabilities: Osteosarcoma, Ewing, and Chondrosarcoma. We explicitly disclose this as a secondary exploratory screening metric—it is not a clinical triage score or a calibrated diagnostic probability."*

---

### Phase 4: Standard Grad-CAM Demonstration (2:00 – 2:45)
- **Visual Action:** 
  1. Click the `[ Standard Grad-CAM ]` tab in Quadrant 3 (bottom-left).
  2. Adjust the opacity slider from 0.0 to 0.6.
  3. Move the cursor over the lesion to demonstrate crosshair synchronization with Quadrant 2.
- **Presenter Dialogue:**
  > *"In Quadrant 3, we activate Standard Grad-CAM. Our engine targets the final convolutional stage at features[8]. Following our Phase 34 audit, our corrected implementation preserves negative gradients before spatial pooling and utilizes pure bilinear upsampling without artificial Gaussian blur.  
  Notice how the gradient-weighted feature activations align smoothly over the expansile, radiolucent lesion with internal chondroid calcifications in the metadiaphysis, executing in under 300 milliseconds."*

---

### Phase 5: Image LIME Demonstration (2:45 – 3:30)
- **Visual Action:** 
  1. Click the `[ Image LIME ]` tab in Quadrant 3.
  2. Point out the updated metric badge (`SURROGATE R² = 0.3137`).
- **Presenter Dialogue:**
  > *"Next, we select Image LIME. Unlike Grad-CAM's continuous gradient backpropagation, LIME partitions the radiograph into 32 SLIC superpixels and evaluates 120 binary perturbation states using a localized Gaussian blurred baseline.  
  It fits a local Ridge regression surrogate model against the frozen CNN. In the telemetry strip, you see the surrogate fidelity: R-squared is 0.3137, confirming that the local linear surrogate explains over 31% of the deep network's local decision variance around this image."*

---

### Phase 6: Sampled KernelSHAP Demonstration (3:30 – 4:15)
- **Visual Action:** 
  1. Click the `[ Sampled KernelSHAP ]` tab in Quadrant 3.
  2. Point out the `EFFICIENCY RESIDUAL (< 1e-16)` and `EXACT ENUMERATION: FALSE` badges.
- **Presenter Dialogue:**
  > *"Now we switch to Sampled KernelSHAP. Here, coalitions of superpixels are evaluated against exact cooperative game-theoretic Shapley kernel weights. Because full combinatorial enumeration of 30 superpixels would require over one billion passes, we evaluate 120 representative coalitions with deterministic boundary sampling.  
  The interface explicitly labels this as a 'Sampled' approximation, and verifies that post-hoc additive residual redistribution enforces the efficiency property with a residual error below 10 to the minus 16."*

---

### Phase 7: Multi-XAI Side-by-Side Comparison (4:15 – 5:00)
- **Visual Action:** Click the `[ Compare XAI ]` button in the header. The 3-panel synchronized comparison modal opens, displaying Grad-CAM, LIME, and KernelSHAP side-by-side with execution runtimes.
- **Presenter Dialogue:**
  > *"To enable direct scientific comparison, we open the 'Compare XAI' modal. Here, all three methods are presented side-by-side on the exact same radiograph and target class.  
  Notice the distinct explanatory characteristics: Grad-CAM provides sub-second continuous gradient saliency; LIME highlights interpretable superpixel boundaries; and KernelSHAP provides coalitional attributions. We maintain strict scientific neutrality: no method is declared 'best' or 'the winner'. Each offers complementary insights into model behavior."*

---

### Phase 8: Model Scope Invariant & Limitations (5:00 – 6:00)
- **Visual Action:** Close the comparison modal. Scroll down to the Engine Specifications strip in the footer.
- **Presenter Dialogue:**
  > *"Before concluding, I direct your attention to the engine specification strip at the bottom. It explicitly documents our model scope separation:  
  'Explanation: Seed 42 Fold 0 (Single Checkpoint) | Prediction: 25-Checkpoint Soft-Vote Ensemble'.  
  We maintain full transparency: coalition perturbations and gradient backpropagation operate on a single concrete computational graph, while forward predictions pool 25 models.  
  Furthermore, we emphasize the system's core limitations: rare-class sample scarcity, 50% sensitivity for Ewing Sarcoma, and the fact that visual saliency maps represent model feature associations, NOT anatomical tumor margins or biopsy targets."*

---

### Phase 9: Conclusion & Sign-Off (6:00 – 7:00)
- **Visual Action:** Return to the primary overview screen.
- **Presenter Dialogue:**
  > *"In summary, OsteoXAI demonstrates the technical feasibility of an audited, 5-class bone tumor classification system integrated with a multi-paradigm explainable AI workstation that has passed 67 out of 67 automated software and regression tests.  
  This concludes the demonstration. As a final reminder, this is an investigational research prototype and does not establish a clinical diagnosis. Thank you, and I welcome your questions."*
