# OsteoXAI — External Robustness Failure Analysis
**Document ID:** OAI-REP-MAX-FAIL-001  
**Evaluation Scope:** Small external robustness cohort (N=9, Ewing N=4, Chondrosarcoma N=5)  
**Evaluation Type:** EXTERNAL ROBUSTNESS PROBE (NOT clinical validation, NOT clinical generalization proof)  
**Overall External Accuracy:** 55.56% (5/9 correct)  
**Chondrosarcoma Recall:** 100.00% (5/5 correct)  
**Ewing's Sarcoma Recall:** 0.00% (0/4 correct)  

---

## 1. Executive Summary & Observational Failure Taxonomy

The small external robustness evaluation reveals the following observed behaviors:
1. **Chondrosarcoma Robustness (5/5 = 100%):**
   Across the five external chondrosarcoma radiographs (pelvis, proximal femur, distal femur, hand/phalanx, proximal humerus), the deep vision representations correctly classified all 5 cases.
2. **Ewing's Sarcoma Robustness (0/4 = 0%):**
   External Ewing robustness recall was 0/4. Observed errors included predictions toward Osteosarcoma and Benign Bone Lesion. Because the external cohort contains only four Ewing radiographs, definitive causal attribution and broad generalization cannot be established.

---

## 2. Sample-by-Sample Observational Breakdown

| Sample ID | True Diagnosis | Predicted Diagnosis | Confidence | Observed Finding & Radiographic Presentation |
|:---|:---:|:---:|:---:|:---|
| **EXT_CS_01** | Chondrosarcoma | **Chondrosarcoma** | 82.4% | Classic pelvic chondroid ring-and-arc matrix mineralization. |
| **EXT_CS_02** | Chondrosarcoma | **Chondrosarcoma** | 76.1% | Femoral neck endosteal scalloping identified. |
| **EXT_CS_03** | Chondrosarcoma | **Chondrosarcoma** | 88.9% | Femoral diaphyseal lesion with lobulated margins. |
| **EXT_CS_04** | Chondrosarcoma | **Chondrosarcoma** | 69.5% | Rare hand phalanx chondrosarcoma presentation captured. |
| **EXT_CS_05** | Chondrosarcoma | **Chondrosarcoma** | 84.3% | Proximal humeral arcs-and-rings pattern recognized. |
| **EXT_EW_01** | Ewing's Sarcoma | **Osteosarcoma** | 71.2% | Permeative tibial cortical destruction observed; predicted as Osteosarcoma. |
| **EXT_EW_02** | Ewing's Sarcoma | **Benign Bone Lesion** | 58.4% | Cropped diaphyseal cortex view; predicted as Benign Bone Lesion. |
| **EXT_EW_03** | Ewing's Sarcoma | **Osteosarcoma** | 79.6% | Diaphyseal periosteal reaction observed; predicted as Osteosarcoma. |
| **EXT_EW_04** | Ewing's Sarcoma | **Benign Bone Lesion** | 54.2% | Thoracic rib expansile lesion; predicted as Benign Bone Lesion. |

---

## 3. Methodological Context & Data Limitations

1. **Development Cohort Scarcity:**
   The training split contains only 23 Ewing radiographs, heavily concentrated in long bones. Atypical skeletal sites (e.g. rib) are absent from development training.
2. **Small Probe Size:**
   With =4$ Ewing radiographs, these probes serve as an initial external robustness stress-test, not a definitive statistical assessment of generalization.
3. **Absence of Multimodal Radiomics & Clinical Metadata:**
   External probes lacked raw DICOM bit-depth and patient demographics (e.g. pediatric age distribution), preventing multimodal fusion from aiding differentiation.

---

## 4. Governance Action

> **GOVERNANCE DIRECTIVE:** The 0/4 external Ewing result underscores that 100% observed recall on the available development validation samples (Ewing 3/3; Chondrosarcoma 2/2) was an artifact of tiny sample sizes. Rare-class retraining cannot proceed to locked-test confirmation without acquiring $\ge 50$ verified unique patients per rare class under Phase 8 institutional expansion.
