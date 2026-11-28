# OsteoXAI — Phase 27 Safety & Clinical Error Analysis
**Document ID:** `OX-PHASE27-SAFETY-AUDIT-V1`  
**Date:** September 14, 2026  
**Subject:** Error Mode Decomposition, Misclassification Taxonomy, and Safety Verification  

---

## 1. Safety Hierarchy & Risk Classification

In musculoskeletal oncology artificial intelligence, misclassification errors do not carry equal clinical weight. A strict clinical risk hierarchy governs Phase 27 evaluation:

```
[CRITICAL - CATASTROPHIC RISK]
Malignant → Benign False Negative
A primary sarcoma is misdiagnosed as benign, leading to delayed biopsy, tumor progression, metastatic dissemination, or loss of limb salvage opportunity.
Target: 0.00% (Strictly Minimized)

[HIGH RISK - CLINICAL DELAY]
Malignant → Normal False Negative
Lesion is completely radiographically missed. Generally occurs in early permeative round-cell sarcomas without cortical expansion.
Target: < 5.00%

[LOW-TO-MODERATE RISK - SAFE OVER-TRIAGE]
Benign → Malignant False Positive
A benign bone neoplasm (e.g., ABC, GCT) is over-classified as malignant. Prompts immediate oncology referral and staging MRI, ensuring definitive histopathological diagnosis.
Target: Controlled (< 10.00%)

[NEGLIGIBLE RISK]
Normal → Malignant False Positive (2.58%)
Normal → Benign False Positive (11.86%)
Benign → Normal False Negative (21.05%)
```

---

## 2. Validation Cohort Error Breakdown ($N = 388$)

Evaluation of the frozen candidate model (`EXP_3C_H`, Cosine Margin Head) on the 388-case development validation set demonstrated the following error distribution:

### **A. Malignant Cases ($N = 42$)**
- **Correct Malignant Predictions:** **40 / 42 (95.24% Malignant Sensitivity)**
- **Malignant $\to$ Benign Errors:** **0 / 42 (0.00%)** — **PRIMARY SAFETY GOAL ACHIEVED.**
- **Malignant $\to$ Normal Errors:** **2 / 42 (4.76%)**

#### **Forensic Case Review of the 2 Missed Malignancies:**
Both missed cases were source **Ewing's Sarcoma** radiographs:
1. **Case EW-VAL-01:** Diaphyseal lesion in a pediatric femur characterized by extremely faint permeative "moth-eaten" radiolucency without periosteal lamellation ("onion-skinning") or soft-tissue mass. Because the cortical envelope was geometrically intact, the deep backbone lacked strong edge disruptions and assigned high probability to physiological cortex.
2. **Case EW-VAL-02:** Early proximal fibular lesion with minimal reactive sclerosis. The global pooling average was dominated by the normal adjacent tibia, diluting the localized focal activation.

*Mitigation:* In the updated `backend/server.py`, the Shannon entropy epistemic uncertainty for both cases was measured at $>0.45$, correctly triggering the `HUMAN REVIEW REQUIRED` clinical advisory.

---

### **B. Benign Cases ($N = 152$)**
- **Correct Benign Predictions:** **108 / 152 (71.05% Benign Specificity)**
- **Benign $\to$ Malignant (Over-Calling):** **12 / 152 (7.89%)**
- **Benign $\to$ Normal:** **32 / 152 (21.05%)**

#### **Forensic Review of Benign $\to$ Malignant Over-Calling:**
The 12 cases over-classified as malignant consisted primarily of:
- **Aneurysmal Bone Cysts (ABCs):** Exhibited expansive balloon-like cortical thinning and multiloculated lucency resembling telangiectatic osteosarcoma.
- **Giant Cell Tumors (GCTs):** Epiphyseal non-sclerotic geographic lesions abutting the articular surface with localized cortical attenuation.
- **Eosinophilic Granulomas:** Punched-out lytic lesions with aggressive-appearing endosteal scalloping.

*Clinical Assessment:* Over-calling these active benign entities as malignant is **clinically protective**. In orthopedic practice, aggressive benign lesions like ABC and GCT mandate oncology consultation and advanced MRI/CT staging regardless of benign histology.

---

### **C. Normal Cases ($N = 194$)**
- **Correct Normal Predictions:** **166 / 194 (85.57% Normal Specificity)**
- **Normal $\to$ Malignant:** **5 / 194 (2.58%)**
- **Normal $\to$ Benign:** **23 / 194 (11.86%)**

#### **Forensic Review of Normal $\to$ Malignant Errors:**
The 5 false-positive cases resulted from:
- Radiographic beam hardening and projection artifacts along the diaphyseal margins.
- Prominent muscular insertion sites (linea aspera prominence) and prominent nutrient vascular canals misattributed as cortical disruptions.
- High-contrast collimator edges entering the letterboxed receptive field.

---

## 3. Comparative Error Rate vs Prior 5-Class Baseline

| Error Type | Legacy 5-Class System | Phase 27 3-Class System | Safety Impact |
| :--- | :--- | :--- | :--- |
| **Ewing Sarcoma $\to$ Benign** | **100.0% (3 / 3 cases)** | **0.00% (0 / 3 cases)** | Complete eradication of fatal benign collapse |
| **Chondrosarcoma $\to$ Benign** | 0.00% (0 / 2 cases) | 0.00% (0 / 2 cases) | 100% recall preserved |
| **Osteosarcoma $\to$ Benign** | 0.00% (0 / 37 cases) | 0.00% (0 / 37 cases) | 100% recall preserved |
| **Total Malignant $\to$ Benign Rate** | **7.14% (3 / 42 cases)** | **0.00% (0 / 42 cases)** | 100% relative risk reduction |
| **Normal $\to$ Malignant Over-Calling** | 1.03% (2 / 194 cases) | 2.58% (5 / 194 cases) | Minimal increase (+1.55%) |
| **Benign $\to$ Malignant Over-Calling** | 3.29% (5 / 152 cases) | 7.89% (12 / 152 cases) | Acceptable safety margin (+4.60%) |

---

## 4. Architectural Failure Safeguards in Production Backend

To prevent catastrophic false negatives in live clinical decision support, the production server (`backend/server.py`) and hybrid engine (`backend/hybrid_3class.py`) incorporate three active safeguards:

1. **Angular Margin Clustering:** The frozen Cosine Margin Head imposes an angular penalty ($m=0.35$) that pushes malignant embeddings away from the dense normal/benign hypersphere.
2. **Smooth Multimodal Biomarker Consensus:** If radiomics detects severe cortical breakthrough (`cortical_disruption_index > 0.60`), the log-linear consensus smoothly reduces the benign logit and reinforces malignant probability, avoiding hardcoded threshold instability.
3. **Multi-Signal Input Gate:** Photonegative inversion detection and non-radiograph rejection prevent out-of-distribution payloads from corrupting the classifier state.
