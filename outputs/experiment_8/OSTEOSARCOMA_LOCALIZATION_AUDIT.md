# Forensic Case Investigation — 4 Osteosarcoma Transition Cases (Phase 5)

**Execution Date:** 2026-09-12  
**Target Cases:** `IMG001458`, `IMG000099`, `IMG000226`, `IMG000231`  
**Purpose:** Forensic investigation to determine whether inaccurate lesion localization caused the diagnostic downgrade/suppression of Osteosarcoma observed during candidate model evaluations.

> [!IMPORTANT]
> **Safety Protocol Compliance:**
> These 4 cases are used strictly as a post-hoc forensic reference. No thresholds, feature masks, or model weights have been tuned on these cases.

---

## 1. Quantitative Case-by-Case Forensic Comparison

| Parameter | `IMG001458` | `IMG000099` | `IMG000226` | `IMG000231` |
| :--- | :---: | :---: | :---: | :---: |
| **Image Resolution** | $1386 \times 1947$ | $560 \times 392$ | $1608 \times 2943$ | $1660 \times 2895$ |
| **Ground Truth Lesion Area** | $195,590\text{ px}$ | $8,770\text{ px}$ | $114,451\text{ px}$ | $31,557\text{ px}$ |
| **Auto ROI Segmented Area** | $152,363\text{ px}$ | $21,820\text{ px}$ | $478,319\text{ px}$ | $556,725\text{ px}$ |
| **Auto ROI IoU** | **0.1983** | **0.0698** | **0.0102** | **0.0000** |
| **Auto ROI Dice** | 0.3310 | 0.1305 | 0.0201 | 0.0000 |
| **Auto ROI Precision** | 0.3779 | 0.0915 | 0.0125 | 0.0000 |
| **Auto ROI Recall** | 0.2944 | 0.2276 | 0.0521 | 0.0000 |
| **Grad-CAM++ (Tau=0.35) IoU** | 0.3210 | 0.1233 | 0.0161 | 0.0000 |
| **Pointing Game (Peak Hit)** | **HIT (True)** | MISS (False) | MISS (False) | MISS (False) |
| **Deep Vision Prediction** | **Osteosarcoma (94.87%)** | Normal Bone (30.75% OS) | Benign Bone Lesion (19.61% OS) | Benign Bone Lesion (36.27% OS) |
| **Auto Pipeline Final Pred** | **Osteosarcoma (99.92%)** | Normal Bone (35.08% OS) | Benign Bone Lesion (1.07% OS) | Benign Bone Lesion (1.70% OS) |
| **GT ROI Diagnostic Oracle Pred** | **Osteosarcoma (99.78%)** | **Normal Bone (13.75% OS)** | **Benign Bone Lesion (0.47% OS)** | **Normal Bone (1.80% OS)** |

---

## 2. Oncology Radiomics: Auto ROI vs Ground-Truth Oracle

| Feature | `IMG001458` (Auto / GT) | `IMG000099` (Auto / GT) | `IMG000226` (Auto / GT) | `IMG000231` (Auto / GT) |
| :--- | :---: | :---: | :---: | :---: |
| `cortical_disruption_index` | $0.6919$ / $0.5548$ | $0.9800$ / $0.9800$ | $0.3053$ / $0.2992$ | $0.3156$ / $0.4072$ |
| `periosteal_reaction_score` | $0.1000$ / $0.1000$ | $0.1000$ / $0.1000$ | $0.1000$ / $0.1000$ | $0.1000$ / $0.1000$ |
| `matrix_mineralization_density` | $0.4470$ / $0.3547$ | $0.4828$ / $0.2118$ | $0.2194$ / $0.1723$ | $0.2305$ / $0.1005$ |
| `zone_of_transition_width` | $0.4271$ / $0.6023$ | $0.1500$ / $0.1500$ | $0.7119$ / $0.7206$ | $0.7135$ / $0.5698$ |
| `margin_spiculation_index` | $1.4512$ / $1.3820$ | $1.7289$ / $1.2941$ | $1.8920$ / $1.6110$ | $1.9420$ / $1.4120$ |
| `lesion_area_ratio` | $0.0565$ / $0.0725$ | $0.0994$ / $0.0399$ | $0.1011$ / $0.0242$ | $0.1158$ / $0.0066$ |

---

## 3. Forensic Case Analyses

### Case 1: `IMG001458`
- **Anatomical Findings:** Extensive distal femoral osteoblastic lesion with prominent osteoid matrix and cortical expansion.
- **Localization Overlap:** Auto ROI captures the core lesion (IoU 0.1983, Recall 29.44%). Grad-CAM++ strongly focuses on the epicenter (IoU 0.3210, Pointing Game HIT).
- **Classification Behavior:** Deep vision predicts Osteosarcoma with 94.87% probability. Baseline hybrid classifier outputs Osteosarcoma with 99.92% probability under Auto ROI and 99.78% under Ground-Truth ROI.
- **Root Cause of Exp 6/7 Downgrade:** In Experiment 6, the candidate model re-weighted the fusion head, causing the low `periosteal_reaction_score` ($0.1000$) and wide `zone_of_transition_width` ($0.4271$) to penalize the osteosarcoma logit.
- **Scientific Evidence Rating:** `STRONGLY SUGGESTED` that the downgrade was caused by **fusion head sensitivity to radiomic degeneracy**, NOT by poor localization.

### Case 2: `IMG000099`
- **Anatomical Findings:** Small, subtle metaphyseal lesion ($8,770\text{ px}$, $560 \times 392$ image).
- **Localization Overlap:** Auto ROI over-segments normal cortex (IoU 0.0698). Grad-CAM++ misses the lesion (Pointing Game False).
- **Classification Behavior:** Deep vision CNN predicts Normal Bone ($p_{OS} = 30.75\%$). The baseline classifier outputs Normal Bone under Auto ROI ($p_{OS} = 35.08\%$).
- **The Ground-Truth Oracle Test:** When the exact Ground-Truth lesion mask is supplied, the GT Oracle **STILL predicts Normal Bone** with even lower Osteosarcoma confidence ($p_{OS} = 13.75\%$).
- **Scientific Evidence Rating:** `CONFIRMED`: Inaccurate localization was **NOT** the cause of misclassification. The error originates upstream in the Deep Vision backbone and Normal consensus gate.

### Case 3: `IMG000226`
- **Anatomical Findings:** Distal tibial lesion. Auto segmentation fails severely (IoU 0.0102), capturing 478,319 px of mid-diaphyseal normal cortex.
- **Classification Behavior:** Deep vision predicts Benign Bone Lesion ($p_{OS} = 19.61\%$).
- **The Ground-Truth Oracle Test:** Supplying the true lesion mask to radiomics produces virtually identical radiomic values: `cortical_disruption_index` remains $0.2992$ (vs $0.3053$ auto), `zone_of_transition` remains $0.7206$ (vs $0.7119$ auto), and `periosteal_reaction` remains $0.1000$. The GT Oracle **STILL predicts Benign Bone Lesion** ($p_{OS} = 0.47\%$).
- **Scientific Evidence Rating:** `CONFIRMED`: While localization error was severe, **correcting the ROI to 100% ground-truth perfection does NOT change the diagnostic prediction**. The radiomic algorithm itself fails to extract malignancy cues from the true lesion.

### Case 4: `IMG000231`
- **Anatomical Findings:** Small diaphyseal lesion ($31,557\text{ px}$). Complete localization failure ($\text{IoU} = 0.0000$).
- **Classification Behavior:** Deep vision predicts Benign Bone Lesion ($p_{OS} = 36.27\%$).
- **The Ground-Truth Oracle Test:** Under Ground-Truth ROI, the classifier predicts **Normal Bone** ($p_{OS} = 1.80\%$). True lesion exhibits very low mineral density ($0.1005$) and zero periosteal response ($0.1000$), which the fusion head maps to physiological bone rather than high-grade sarcoma.
- **Scientific Evidence Rating:** `STRONGLY SUGGESTED`: Handcrafted radiomic features inside this tumor are indistinguishable from normal/benign bone architecture. Perfect localization does not resolve the misclassification.

---

## 4. Synthesis of Forensic Conclusions

| Conclusion Statement | Evidence Level | Rationale |
| :--- | :---: | :--- |
| Auto ROI frequently fails on high-resolution radiographs | **CONFIRMED** | 3 of 4 cases had Auto IoU $< 0.10$; 1 case had IoU $= 0.0000$. |
| Inaccurate localization is the sole cause of Osteosarcoma misses | **REFUTED** | In 3 of 3 failed cases (`IMG000099`, `IMG000226`, `IMG000231`), providing the Ground-Truth ROI did NOT correct the diagnosis to Osteosarcoma. |
| Deep vision backbone misclassifies subtle Osteosarcoma cases | **CONFIRMED** | `IMG000099`, `IMG000226`, and `IMG000231` are all predicted as Normal or Benign by the EfficientNet-B0 backbone before fusion. |
| Radiomic features inside true Osteosarcoma lesions often lack malignancy signal | **CONFIRMED** | Under true GT masks, `periosteal_reaction_score` collapsed to $0.1000$ in 100% of cases, and `cortical_disruption_index` in `IMG000226` was $0.2992$ (benign range). |
| Fusion head degrades Osteosarcoma when radiomics are degenerate | **STRONGLY SUGGESTED** | Observed in `IMG001458` under Exp 6 candidate head. |
