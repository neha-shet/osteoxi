# OSTEOXAI: 5-MINUTE FORMAL PRESENTATION SCRIPT
## Slide-by-Slide Speaker Notes & Delivery Instructions
**Target Total Speaking Time:** 5 minutes (300 seconds | approx. 700 spoken words)  
**Guidelines:** Deliver naturally. Speak with conversational authority. Do not read the bullet points directly from the screen.

---

### SLIDE 1 — TITLE (10 seconds)
> **Speaker:**  
> "Respected panel, today we present OsteoXAI—an explainable AI decision-support prototype for bone tumor classification from plain radiographs. This capstone engineering project investigates how multimodal feature fusion and interpretability can provide transparent decision-support in musculoskeletal oncology."

---

### SLIDE 2 — PROBLEM STATEMENT (15 seconds)
> **Speaker:**  
> "Diagnosing primary bone tumors from conventional radiographs is notoriously difficult because malignant and benign neoplasms often share overlapping visual characteristics. In community healthcare settings, access to expert musculoskeletal radiologists is limited. Furthermore, rare bone tumors present extreme clinical data scarcity, making automated modeling exceptionally challenging."

---

### SLIDE 3 — MOTIVATION (15 seconds)
> **Speaker:**  
> "Standard deep learning models act as black boxes. In oncology, an unverified numerical output cannot be trusted without clinical reasoning. Our motivation was to build an end-to-end framework combining deep vision, engineered clinical radiomics, and spatial explainability to provide full diagnostic auditability."

---

### SLIDE 4 — OBJECTIVES (15 seconds)
> **Speaker:**  
> "We set out to classify radiographs across five categories: Osteosarcoma, Ewing's Sarcoma, Chondrosarcoma, Benign Lesions, and Normal Bone. In addition to classification, our core objectives were to enforce input data validation, extract quantitative radiomic descriptors, compute multi-faceted visual explanations, and rigorously audit rare-class generalization limits."

---

### SLIDE 5 — SYSTEM OVERVIEW (20 seconds)
> **Speaker:**  
> "Here is our complete pipeline. An incoming radiograph first passes through automated Input Validation to intercept corrupted or non-radiographic uploads. Preprocessed images then feed into two parallel streams: an EfficientNet-B0 CNN extracting deep embeddings, and a Radiomics Engine extracting 26 texture and oncology descriptors. These streams converge in a multimodal fusion head, which outputs calibrated predictions, model attention heatmaps, and structured reports."

---

### SLIDE 6 — DATASET & REPOSITORY (20 seconds)
> **Speaker:**  
> "Our clean physical repository contains 3,758 radiographs after quarantining 4 conflicting duplicates. Normal and Benign cases make up over 90% of the data, while Ewing's Sarcoma has 29 images and Chondrosarcoma has 18. This severe class imbalance represents the fundamental real-world data scarcity of rare bone sarcomas, where our 23 training Ewing images represent only about 13 to 15 unique patient encounters."

---

### SLIDE 7 — PREPROCESSING (15 seconds)
> **Speaker:**  
> "To preserve fine trabecular and cortical details, we convert images to grayscale, resize them to $384 \times 384$ using Lanczos-4 interpolation, rescale to $[0, 1]$, and apply letterbox padding to canonical $224 \times 224$ tensors. Our input validator screens uploads to filter out CT slices, illustrations, or severely clipped images before inference."

---

### SLIDE 8 — DEEP LEARNING MODEL (20 seconds)
> **Speaker:**  
> "For our visual backbone, we chose EfficientNet-B0 because its compound scaling provides rich representation capacity with only 5.3 million parameters, preventing the catastrophic overfitting a larger network like ResNet-50 would suffer on rare classes. From its final convolutional layer, we project out a compact 128-dimensional deep embedding capturing cortical continuity and bone destruction patterns."

---

### SLIDE 9 — RADIOMICS & HYBRID FUSION (25 seconds)
> **Speaker:**  
> "To complement deep latent features, our Radiomics Engine computes 26 engineered descriptors, including Haralick GLCM textures and 6 bone oncology markers like cortical disruption and transition zone width. We construct a 145-dimensional vector combining deep embeddings, scaled CNN probabilities, and 12 oncology features. This is evaluated by a calibrated linear head, and combined with the CNN stream using a log-linear geometric consensus ensemble."

---

### SLIDE 10 — TUMOR LOCALIZATION & MODEL ATTENTION (20 seconds)
> **Speaker:**  
> "For localization, we delineate the anatomical bone silhouette and generate model attention heatmaps. It is essential to emphasize that our heatmaps represent mathematical gradient influence—what we term the 'Analysis Region.' They show where the network attended; they do not claim to delineate histological tumor resection boundaries."

---

### SLIDE 11 — EXPLAINABLE AI FRAMEWORK (20 seconds)
> **Speaker:**  
> "We provide five complementary interpretability views: Grad-CAM for coarse regional focus, Grad-CAM++ for multi-focal detail, LIME for interpretable superpixel attributions, SHAP to quantify which radiomic features drove the decision, and Saliency for edge sensitivity. This allows a reviewing clinician to verify that the model is looking at true pathology rather than hospital markers."

---

### SLIDE 12 — APPLICATION INTERFACE (15 seconds)
> **Speaker:**  
> "We packaged this into an interactive, PACS-style web workstation. Clinicians can adjust window-level brightness and contrast, select skeletal anatomical sites, review the multi-class probability spectrum, toggle XAI heatmaps, and export single-click clinical consultation reports."

---

### SLIDE 13 — LOCKED-TEST PERFORMANCE (25 seconds)
> **Speaker:**  
> "On our frozen, un-tuned locked test set of 390 images, OsteoXAI achieved an 85.13% Tumor Sensitivity, a 90.00% Osteosarcoma Recall, a 71.79% Normal Specificity, and an 86.23% Balanced Accuracy, with an ECE calibration error of 0.15. While locked-test recall for Ewing and Chondrosarcoma was 100%, we explicitly highlight that this is based on only 3 and 2 test cases respectively, and cannot be claimed as general real-world performance."

---

### SLIDE 14 — RARE-CLASS GENERALIZATION AUDIT (25 seconds)
> **Speaker:**  
> "To test real-world robustness, we audited 9 unseen clinical web radiographs. The model classified 3 of 5 Chondrosarcomas correctly, but 0 of 4 Ewing cases. Crucially, our forensic ablation audit proved that 5 of the 6 failures occurred upstream in the CNN representation, while only one Ewing case suffered fusion suppression. This proved that rare-class failure is primarily driven by CNN feature representation limits under domain shift."

---

### SLIDE 15 — KEY RESEARCH FINDING (20 seconds)
> **Speaker:**  
> "Our primary research takeaway is that 'Rare-Class Generalization Is a Data Problem Before It Is a Fusion Problem.' With only 23 training images for Ewing's Sarcoma, the visual backbone cannot learn invariant representations for diverse presentations like thoracic Askin tumors. We therefore made the disciplined engineering choice not to deploy ad-hoc heuristic hacks that would compromise majority-class safety."

---

### SLIDE 16 — LIMITATIONS (15 seconds)
> **Speaker:**  
> "We maintain transparent academic boundaries: our dataset suffers from severe class imbalance, small rare-class holdout counts, lack of histological grading metadata, and vulnerability to external scanner contrast shifts. OsteoXAI is not clinically validated, and human specialist oversight is mandatory."

---

### SLIDE 17 — FUTURE WORK (15 seconds)
> **Speaker:**  
> "Future work requires genuine dataset expansion—securing at least 100 biopsy-confirmed unique patients per rare class with strict patient-level grouping. We have already authored complete experimental protocols for focal loss, balanced sampling, and temperature calibration to be executed once that data is acquired."

---

### SLIDE 18 — CONCLUSION (15 seconds)
> **Speaker:**  
> "In conclusion, OsteoXAI demonstrates an end-to-end, explainable multimodal decision-support workflow for bone radiographs. We prioritized scientific rigor and safety over chasing inflated metrics, establishing an auditable foundation for future research. Thank you, and we welcome your questions."
