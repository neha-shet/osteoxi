# OsteoXAI — 3-Minute Live Presentation Script

**Target Time:** 3:00 minutes  
**Format:** Live Demonstration & Pitch Walkthrough  
**Tone:** Clinically rigorous, academically honest, technologically confident  

---

### [0:00 – 0:20] The Clinical Problem
*(Visual: Hero Landing Screen with 3D anatomical skeletal background)*

> "Judges and colleagues: Primary bone cancers—like Osteosarcoma, Chondrosarcoma, and Ewing's Sarcoma—are among the deadliest pediatric and adolescent malignancies.
> In early plain radiographs, an aggressive osteolytic tumor often looks deceptively similar to a benign bone cyst or simple stress fracture.
> Missed diagnoses or delayed referrals lead to amputations and metastatic mortality. Yet, radiologists are rightfully skeptical of black-box AI tools that output a diagnosis without explanation."

---

### [0:20 – 0:45] Enter OsteoXAI
*(Action: Click "ENTER DIAGNOSTIC WORKSTATION")*

> "This is **OsteoXAI**—an explainable, multimodal decision-support workstation engineered specifically for orthopedic oncology.
> Rather than relying solely on opaque neural networks, OsteoXAI combines deep convolutional vision with quantitative Haralick texture radiomics.
> Notice our clinical interface: we have interactive anatomical landmarking, instantaneous case retrieval, and strict regulatory notices establishing this as decision-support under human clinician oversight."

---

### [0:45 – 1:15] Radiograph Loading & Multimodal Classification
*(Action: Click on `CASE-OS-01` in the left sidebar)*

> "Let's load **CASE-OS-01**, a 17-year-old patient presenting with distal femoral pain and swelling.
> Instantly, the workstation performs dual-stream inference.
> The deep backbone and radiomic fusion classify this lesion as **Osteosarcoma** with over 90% calibrated model confidence, triggering a **HIGH CLINICAL URGENCY** triage flag.
> But in clinical medicine, a percentage is not enough. A clinician needs to know: *Why did the model see this as malignant?*"

---

### [1:15 – 1:50] Model Attention & Multi-Method Explainability
*(Action: Cycle through Grad-CAM++, Saliency, and LIME layers; enable Comparison Wipe)*

> "Here is our Explainability Suite:
> When I toggle **Grad-CAM++**, you see intense activation concentrated directly over the distal metaphysis, focusing specifically on the cortical breach and periosteal Codman's triangle.
> Switching to **Guided Saliency**, the model highlights fine-grained bone spiculation—the classic 'sunburst' pattern.
> With **LIME superpixels**, the green segments delineate osteolytic bone destruction that supports malignancy.
> Using our interactive **Comparison Wipe**, the radiologist can sweep across the radiograph, confirming that the network is focusing on true bone pathology—not collimator borders, hardware, or soft-tissue artifacts."

---

### [1:50 – 2:15] Quantitative Radiomics & Analysis Region
*(Action: Expand the ANALYSIS REGION card in the right sidebar)*

> "Next, look at the **Analysis Region** panel.
> We extract second-order Gray-Level Co-occurrence Matrices (GLCM) directly from the lesion.
> Notice the elevated Haralick contrast of 14.8 and high dissimilarity alongside low homogeneity.
> This quantitatively mirrors the chaotic, disorganized mineral matrix pathognomonic of osteoid-forming sarcomas, providing mathematical transparency."

---

### [2:15 – 2:35] Counterfactual Reasoning
*(Action: Navigate to COUNTERFACTUAL SIMULATION; slide Texture Homogeneity to the right)*

> "Perhaps our most powerful feature for clinician trust is **Counterfactual Simulation**.
> A doctor can ask: *'What would make this lesion benign?'*
> By adjusting the texture homogeneity slider upward—simulating a uniform, non-infiltrative matrix—the model dynamically recalculates probabilities: Osteosarcoma confidence drops, and Benign probability rises.
> This demonstrates the model's decision boundary in actionable clinical terms."

---

### [2:35 – 2:50] AI-Assisted Clinical Consultation Report
*(Action: Click "GENERATE REPORT"; wait for research overlay; show modal preview)*

> "When the case is reviewed, the clinician clicks **GENERATE REPORT**.
> The workstation compiles an audit report complete with patient demographics, calibrated probabilities, multi-layer XAI heatmaps, radiomic metrics, and a dedicated **Clinician Review & Sign-Off** block.
> The report is fully exportable for tumor board consultations or hospital PACS integration."

---

### [2:50 – 3:00] Safety Governance & Academic Honesty
*(Action: Highlight the topbar and footer disclaimers, then click + New Scan)*

> "Finally, we maintain strict scientific integrity: OsteoXAI clearly discloses rare-class limitations for Ewing's Sarcoma, avoids deceptive claims of autonomous readiness, and upholds mandatory human-in-the-loop governance.
> Thank you, and I welcome your questions!"
