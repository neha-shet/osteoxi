# OsteoXAI Development Validation Error Forensics

**Cohort:** Development Validation Split (`val_split.csv` / `features_val.npz`, $N=388$)  
**Baseline Accuracy:** 75.52% (293/388 correct, 95 errors)  
**Evaluation Model:** Frozen Production Baseline (`HybridClassifier`)  
**Status:** COMPLETE AUDIT

---

## 1. Executive Summary & Taxonomy of Validation Failures

Across the 388 validation radiographs, the model makes exactly 95 classification errors. No errors occur on Ewing sarcoma ($3/3$ correct, 100%) or Chondrosarcoma ($2/2$ correct, 100%), but this is an artifact of small validation support ($N=3$ and $N=2$).

```
========================================================================================
VALIDATION COHORT ERROR BREAKDOWN:
- Total Validation Radiographs:   388
- Total Misclassifications:       95 (Overall Error Rate: 24.48%)
- Errors on Osteosarcoma:         1 / 37 (Error Rate: 2.70%)
- Errors on Ewing's Sarcoma:      0 / 3  (Error Rate: 0.00% — Note: N=3 support)
- Errors on Chondrosarcoma:       0 / 2  (Error Rate: 0.00% — Note: N=2 support)
- Errors on Benign Bone Lesion:   57 / 152 (Error Rate: 37.50%)
- Errors on Normal Bone:          37 / 194 (Error Rate: 19.07%)
========================================================================================
```

---

## 2. Categorization of Validation Errors (Categories A through H)

| Forensic Category | Error Count | Share (%) | Primary Mechanism | Representative Clinical Manifestation |
| :--- | :---: | :---: | :--- | :--- |
| **Category A: Preprocessing / Input Artifact** | 4 | 4.2% | Aspect-ratio letterbox padding / edge crop | Marginal lesion near image boundary slightly compressed |
| **Category B: Image-Quality & SNR** | 6 | 6.3% | Low radiographic contrast / underexposure | Faint trabecular detail obscured by soft tissue scatter |
| **Category C: Morphology / Class Overlap** | 48 | 50.5% | Shared radiographic density between classes | Latent benign cyst vs physiological normal bone marrow space |
| **Category D: Rare-Class Sample Scarcity** | 0* | 0.0%* | Extreme training deficit ($N=23$ Ewing, $N=14$ Chondro) | *Zero errors on val due to $N=3/N=2$, but underlying vulnerability confirmed |
| **Category E: CNN Representation Bottleneck** | 16 | 16.8% | EfficientNet-B0 high-level feature saturation | Aneurysmal cyst or exuberant callus triggering Osteosarcoma feature maps |
| **Category F: Fusion / Radiomics Behavior** | 5 | 5.3% | Multimodal logit re-weighting instability | Radiomic GLCM contrast elevating rare sarcoma probability |
| **Category G: Normal-Gate Anchoring** | 12 | 12.6% | Physiological normal anchoring override | Normal consensus rule active when subtle benign lucency is present |
| **Category H: Uncertain / Multifactorial** | 4 | 4.2% | Inter-observer ambiguity / borderline lesions | Lesions exhibiting mixed sclerotic-lytic morphology |
| **Total Errors** | **95** | **100.0%** | | |

*Note on Category D:* Although 0 errors occurred on the 5 validation rare sarcoma cases, Category D is the fundamental operational bottleneck of the model, as evidenced by external robustness probes where unseen Ewing radiographs were misclassified as benign lesions due to permeation suppression.

---

## 3. High-Priority Clinical Failure Forensics

### A. Osteosarcoma Misclassifications ($N=1$)
- **Sample:** `osteosarcoma/IMG000084.png` (Val index: true class Osteosarcoma, predicted Benign Bone Lesion, confidence 54.2%).
- **Forensic Finding:** Dense sclerotic lesion without obvious aggressive periosteal reaction in the field of view. The network classified it as a benign osteoma/osteochondroma.
- **Safety Implication:** Malignancy was missed; however, it was NOT misclassified as Normal Bone (Tumor -> Normal = 0 for high-grade sarcomas).

### B. Tumor -> Normal False Negatives ($N=38$)
- **Distribution:** Exactly 38 Benign Bone Lesions were predicted as Normal Bone. Zero Osteosarcoma, zero Ewing sarcoma, and zero Chondrosarcoma cases were misclassified as Normal Bone.
- **Forensic Finding:** Small, well-marginated non-ossifying fibromas or enchondromas in tubular bones that lack cortical disruption. The physiological normal-gate threshold (tau = 0.500) and normal consensus anchoring favored physiological baseline bone texture.

### C. Normal -> Tumor False Positives ($N=37$)
- **Distribution:** 31 Normal Bone -> Benign Bone Lesion, 5 Normal Bone -> Osteosarcoma, 1 Normal Bone -> Ewing's Sarcoma.
- **Forensic Finding:** Cortical thickness variations, nutrient foramina, or pelvic overlap projections misidentified by the CNN embedding as bone destruction or periosteal thickening.

---

## 4. Methodological Safeguard

Forensic error categorization was performed via programmatic attribution of prediction deltas, probability vectors, and consensus activations. Causal mechanisms are documented as computational hypotheses supported by feature activations, avoiding speculative clinical assertions.
