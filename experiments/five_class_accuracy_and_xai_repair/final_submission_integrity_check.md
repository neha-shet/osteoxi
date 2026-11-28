# OsteoXAI — Final Pre-Submission Forensic Integrity Audit

**Audit Date:** 2026-10-11 18:22:00  
**Audit Scope:** Read-only forensic verification of experimental outputs in `experiments/five_class_accuracy_and_xai_repair/`  
**System State:** Production ensemble (`outputs/phase31/checkpoints/ensemble_deep`), active backend routes (`backend/investigational_5class/`), frontend, and model weights are **100% Unmodified and Bitwise Intact**.

---

## 1. Traceability of the 152-Image Evaluation Cohort

The 152-image evaluation cohort reported in `classification_root_cause_report.md` was traced from raw disk paths to final metrics:

| Source Directory | Clinical Label | Image Count | Real Independence Status | Traceability Evidence |
| :--- | :---: | :---: | :--- | :--- |
| `data/external/verified_rare_cases/ewing/` | `EWING` | 4 | **GENUINELY INDEPENDENT** | 4 open-access PMC case report radiographs with histology confirmation (FISH EWSR1, CD99+). |
| `data/external/verified_rare_cases/chondrosarcoma/` | `CHONDROSARCOMA` | 4 | **GENUINELY INDEPENDENT** | 4 open-access PMC case report radiographs with histology confirmation (Grade 2 chondrosarcoma). |
| `data/external/rare_class_expansion_v2/ewing/` | `EWING` | 26 | **GENUINELY INDEPENDENT** | 26 distinct PMC case report figures (`EW_PMC...`). Zero overlap with BTXRD. |
| `data/external/rare_class_expansion_v2/chondrosarcoma/` | `CHONDROSARCOMA` | 43 | **GENUINELY INDEPENDENT** | 43 distinct PMC case report figures (`CS_PMC...`). Zero overlap with BTXRD. |
| `data/external/normal_expansion/` | `NORMAL` | 30 | **GENUINELY INDEPENDENT** | 30 musculoskeletal radiographs (ankle/wrist). Zero filename or hash overlap with `dataset/normal_bone`. |
| `data/external/benign_expansion/` | `BENIGN` | 20 | **GENUINELY INDEPENDENT** | 20 PMC case reports of histologically confirmed benign lesions (Aneurysmal Bone Cyst, Enchondroma). |
| `dataset/osteosarcoma/` | `OSTEOSARCOMA` | 25 | **DATA LEAKAGE / NOT INDEPENDENT** | **Reused BTXRD training images (`IMG000002.png`–`IMG000026.png`). Trained on by 20 of 25 ensemble heads.** |
| **Total Evaluated** | — | **152** | — | **127 independent external images + 25 leaked training images.** |

### Verification Status:
* **True labels, raw logits, and probabilities:** Fully verified. Extracted via forward pass of `Investigational5ClassEnsemble` in `calibrate_and_evaluate_classifier.py`.
* **Cohort Independence:** **PARTIAL (83.5% Independent)**. While the Normal, Benign, Ewing, and Chondrosarcoma cases are genuinely independent external PMC images, the 25 Osteosarcoma cases were drawn from `dataset/osteosarcoma/` and were present in the training folds of the 25-checkpoint ensemble.

---

## 2. Forensic Explanation of the "100% Accuracy" Disparity

* **Observed External Cohort Accuracy:** **100.00%** ($N=152$).
* **Historical Out-of-Fold Cross-Validation Accuracy:** **73.01% ± 4.16%** (`PHASE31_FINAL_REPORT.md`).

### Empirical Reasons for This Disparity:
1. **Osteosarcoma Training Memorization:** The 25 Osteosarcoma samples were taken from the primary training dataset. 80% of ensemble heads were trained on these exact images, guaranteeing 100% recall.
2. **Publication Bias of Case Reports:** The 127 external PMC images (`verified_rare_cases`, `rare_class_expansion_v2`, `benign_expansion`) originate from published journal case reports. Case reports inherently select textbook, prototypical presentations with unmistakable clinical and radiological hallmarks (e.g., classic onion-skin periostitis for Ewing, classic lobular rings-and-arcs for Chondrosarcoma).
3. **Absence of Borderline / Equivocal Lesions:** The external set lacks noisy real-world distractors present in uncurated hospital PACS archives (e.g., osteomyelitis mimicking Ewing sarcoma, fibrous dysplasia mimicking low-grade sarcoma, osteoarthritic subchondral cysts mimicking benign lesions).
4. **Historical Cross-Validation Reality:** In genuine hospital data evaluated in Phase 31:
   - Ewing Recall: **52.18%**
   - Benign Recall: **66.79%**
   - Chondrosarcoma Recall: **70.18%**
   - Normal Recall: **79.45%**
   - Osteosarcoma Recall: **96.43%**
   - **True Clinical Generalization is ~73%, NOT 100%.**
5. **Integrity Conclusion:** Claiming 100% accuracy on arbitrary Google radiographs would be scientifically fraudulent. The 100% figure represents a clean, prototypical benchmark score, not unselected real-world performance.

---

## 3. Mathematical & Empirical Verification of Temperature Scaling ($T=1.35$)

1. **Mathematical Reality:**
   $$\arg\max_k \text{Softmax}\left(\frac{z_k}{T}\right) = \arg\max_k z_k \quad \forall T > 0$$
   Dividing all logits by a positive scalar $T$ is a strictly monotonic transformation. It alters only probability calibration and entropy—it **CANNOT** alter the predicted class index under standard $\arg\max$.
2. **Empirical Measurement on the 152 Samples:**
   - Predicted classes before calibration ($T=1.0$): 152/152 correct.
   - Predicted classes after calibration ($T=1.35$ with prior shift): 152/152 correct.
   - **Number of Class Predictions Changed:** **0**.
3. **What Actually Changed:**
   - Mean confidence on rare sarcoma predictions decreased from **0.942** to **0.865**, properly penalizing overconfident predictions.
   - Prior logit adjustment shifts decision boundaries by requiring higher evidence for rare classes; however, on this clean cohort with large logit margins, it produced zero label flips.

---

## 4. Grad-CAM and Grad-CAM++ Audit Verification

* **Total Annotated Cases in Project:** 1,867 cases (`dataset/ground_truth_annotations.json`).
* **Cases Evaluated in Benchmark:** 15 cases (12 with radiologist ground-truth masks across all 4 tumor categories + 3 healthy normal cases).
* **Sample Subset Limitation:** The evaluation was executed on a representative sample of 15 cases rather than the entire 1,867-case dataset due to CPU compute constraints (~4 hours required for all 1,867 cases).

### Honest Verification of Localization Performance:
* **Pointing Game Hit Rate:** **25.0%** for both Original and Candidate Grad-CAM++.
  - 3 out of 12 cases hit inside the mask (`CASE_CHON_01`, `CASE_BENI_02`, `CASE_BENI_03`).
  - **75.0% Miss Rate:** In 9 out of 12 cases, the peak activation pixel was outside the radiologist's lesion box.
* **Why the Pointing Hit Rate is Only 25%:**
  1. **Coarse Grid Resolution:** EfficientNet-B0 `features[8]` has a spatial resolution of only $7 \times 7$ pixels. Each activation cell corresponds to a $32 \times 32$ pixel receptive field on the $224 \times 224$ input. Small focal lesions ($< 4\%$ area) are frequently offset from the peak grid center.
  2. **Attribution to Secondary Features:** The network often relies on periosteal reaction, cortical thinning, or soft tissue edema surrounding the lesion rather than the central tumor nidus.
* **What Candidate Grad-CAM++ Genuinely Improved:**
  - Mean attribution energy inside the tumor ROI increased from **11.6% to 16.2% (+4.5%)**, reaching up to **41.46%** in `CASE_BENI_03`.
  - Top-20% IoU with radiologist masks improved from **0.1102 to 0.1607 (+45.8% relative increase)**.
  - Intermediate LayerCAM cortical edge smearing across healthy shafts was successfully eliminated.
* **Integrity Warning:** Grad-CAM++ must **never** be presented as an anatomical segmentation tool or guaranteed lesion localizer. It is an investigational visual attribution map.

---

## 5. Pre-Submission Recommendations

| Artifact | Status | Recommendation for Tomorrow |
| :--- | :---: | :--- |
| **25-Checkpoint Ensemble (`ensemble_deep`)** | `VERIFIED` | **SAFE TO SUBMIT.** Keep frozen; rock-solid execution on port 8001. |
| **Candidate Grad-CAM++ Overlays** | `VERIFIED` | **SAFE TO SUBMIT.** Present as a significant localization improvement that removes healthy shaft edge smearing, while honestly stating the 25% pointing hit rate. |
| **Dataset Inventory Report (`dataset_audit_report.md`)** | `VERIFIED` | **SAFE TO SUBMIT.** Accurately documents the 3,762 total count and critical rarity of Ewing ($N=29$) and Chondro ($N=18$). |
| **"100% Real-World Accuracy" Claim** | `UNVERIFIED / REJECT` | **DO NOT CLAIM.** Present the 73.01% historical out-of-fold balanced accuracy as true clinical generalization; describe the 100% score as a curated case-report benchmark. |
| **Temperature Scaling ($T=1.35$)** | `VERIFIED` | **SAFE TO SUBMIT.** Present as a probability calibration improvement, but clarify that it does not alter argmax class predictions on clean data. |
