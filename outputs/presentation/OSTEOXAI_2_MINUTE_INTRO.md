# OSTEOXAI: 2-MINUTE ELEVATOR PITCH & PROJECT INTRODUCTION
## Memorizable, High-Impact Opening for College Capstone Defense
**Target Duration:** Exactly 120 seconds (approx. 280–310 spoken words)  
**Tone:** Confident, articulate, scientifically grounded, and professionally humble  

---

### Spoken Script (Memorize & Rehearse):

"Good morning, respected examiners and faculty members.

**[THE PROBLEM - 20 seconds]**  
Interpreting primary bone tumors on plain radiographs is one of the most challenging tasks in musculoskeletal radiology. Tumors like Osteosarcoma, Ewing's Sarcoma, and Chondrosarcoma often present with overlapping patterns of bone destruction and periosteal reaction. Furthermore, rare bone cancers are clinically scarce, meaning training datasets contain very few examples.

**[OUR PROPOSED SOLUTION - 20 seconds]**  
To address this, we developed **OsteoXAI**—an end-to-end, explainable AI decision-support prototype. Rather than relying on a black-box neural network, OsteoXAI combines deep convolutional feature representations with engineered clinical radiomics and multi-faceted model explainability.

**[THE ARCHITECTURE - 25 seconds]**  
Our pipeline begins with an automated Input Validator to intercept corrupted or non-radiographic uploads. Clean radiographs are preprocessed to $384 \times 384$ via Lanczos filtering. We then extract a 128-dimensional visual embedding using an EfficientNet-B0 backbone, alongside 26 quantitative radiomic descriptors capturing Haralick texture, cortical disruption, and transition zone width. These streams are integrated through a 145-dimensional geometric consensus fusion head that balances deep vision and clinical radiomics.

**[EXPLAINABLE AI - 20 seconds]**  
To ensure transparency, our system does not simply output a prediction. It provides spatial attention maps through Grad-CAM and Grad-CAM++, local superpixel attributions via LIME, and game-theoretic feature importance using SHAP—allowing clinicians to visually inspect which anatomical regions and texture metrics drove the classification.

**[THE RESULTS - 20 seconds]**  
On our cryptographically isolated locked test set of 390 radiographs, OsteoXAI achieved an **85.1% Tumor Sensitivity**, a **90.0% Osteosarcoma Recall**, and an **86.2% Balanced Accuracy**, with an Expected Calibration Error of $0.15$.

**[THE SCIENTIFIC LIMITATION & CONCLUSION - 15 seconds]**  
Crucially, our forensic audits proved that rare-class generalization is primarily constrained by upstream training data scarcity rather than fusion failure. We present OsteoXAI not as an autonomous diagnostic tool, but as a transparent, academically rigorous foundation for AI-assisted musculoskeletal oncology.

Thank you. We are ready for your questions."

---

### Quick Recall Anchor Card (If Mind Goes Blank):
1. **Problem:** Visual overlap in bone tumors + extreme rarity of Ewing's and Chondrosarcoma.
2. **Solution:** OsteoXAI — an explainable, multimodal decision-support prototype.
3. **Pipeline:** Validator $\to$ EfficientNet-B0 (128D) + Radiomics (26 features) $\to$ 145D Geometric Consensus.
4. **Explainability:** Grad-CAM, Grad-CAM++, LIME, SHAP, and Saliency for visual auditability.
5. **Locked Benchmark:** 85.1% Tumor Sensitivity, 90.0% Osteosarcoma Recall, 86.2% Balanced Accuracy.
6. **Core Scientific Finding:** Rare-class generalization is an upstream data scarcity problem, not a fusion failure.
