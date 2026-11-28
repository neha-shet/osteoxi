# Experiment 10 — Locked Test Benign ↔ Normal Forensic Audit
**Document ID:** `outputs/experiment_10/LOCKED_TEST_BENIGN_NORMAL_FORENSIC.md`  
**Evaluation Cohort:** Locked Test Benign ($N=160$) and Normal ($N=195$) Cases  
**Date:** 2026-09-13  
**Integrity:** Verified from Frozen Predictions  

---

## Executive Summary

Benign ↔ Normal cross-talk was identified in Experiments 7 and 8 as the primary source of overall accuracy degradation. Un-gated normal cortical disruption scores falsely triggered benign tumor flags, while the production ad-hoc rule (`log_probs[4] += 1.5`) artificially forced borderline benign lesions into the normal category.

### Quantitative Comparison:

| Diagnostic Error Direction | Production Baseline | Experiment 9 E-MS | Net Difference ($\\Delta$) |
| :--- | :---: | :---: | :---: |
| **Benign → Normal (False Negatives)** | **29** / 160 (18.12%) | **29** / 160 (18.12%) | **0 (EXACT TIE)** |
| **Normal → Benign (False Alarms)** | **42** / 195 (21.54%) | **50** / 195 (25.64%) | **+8 (Worse in E-MS)** |
| **Total Benign ↔ Normal Confusions** | **71** | **79** | **+8 (Worse in E-MS)** |

---

## 1. Benign → Normal Audit ($N=36$ cases involved)

Both systems produced exactly **29** Benign → Normal misses.

| Case ID | Baseline Pred (Conf) | E-MS Pred (Conf) | Status |
| :--- | :--- | :--- | :--- |
| `IMG001618.png` | Benign Bone Lesion (97.7%) | Normal Bone (43.1%) | `New E-MS Miss` |
| `IMG000272.png` | Normal Bone (99.0%) | Normal Bone (78.4%) | `Both Missed` |
| `IMG000626.png` | Normal Bone (99.6%) | Normal Bone (75.7%) | `Both Missed` |
| `IMG000696.png` | Normal Bone (97.0%) | Normal Bone (55.8%) | `Both Missed` |
| `IMG000697.png` | Benign Bone Lesion (74.5%) | Normal Bone (65.9%) | `New E-MS Miss` |
| `IMG000986.png` | Normal Bone (50.0%) | Benign Bone Lesion (80.3%) | `Recovered by E-MS` |
| `IMG000439.png` | Normal Bone (99.1%) | Normal Bone (69.7%) | `Both Missed` |
| `IMG000510.png` | Normal Bone (80.8%) | Normal Bone (52.6%) | `Both Missed` |
| `IMG001586.png` | Benign Bone Lesion (77.9%) | Normal Bone (57.0%) | `New E-MS Miss` |
| `IMG000222.png` | Normal Bone (91.3%) | Normal Bone (76.3%) | `Both Missed` |
| `IMG000246.png` | Normal Bone (89.1%) | Normal Bone (80.9%) | `Both Missed` |
| `IMG000511.png` | Normal Bone (99.7%) | Normal Bone (74.8%) | `Both Missed` |
| `IMG000512.png` | Normal Bone (98.1%) | Normal Bone (63.7%) | `Both Missed` |
| `IMG000523.png` | Normal Bone (99.5%) | Normal Bone (79.2%) | `Both Missed` |
| `IMG000337.png` | Normal Bone (99.7%) | Normal Bone (78.0%) | `Both Missed` |
| `IMG000441.png` | Normal Bone (84.8%) | Normal Bone (54.8%) | `Both Missed` |
| `IMG000513.png` | Chondrosarcoma (75.7%) | Normal Bone (49.3%) | `New E-MS Miss` |
| `IMG000312.png` | Normal Bone (76.2%) | Benign Bone Lesion (60.6%) | `Recovered by E-MS` |
| `IMG000313.png` | Normal Bone (85.0%) | Normal Bone (48.3%) | `Both Missed` |
| `IMG000776.png` | Normal Bone (43.8%) | Benign Bone Lesion (72.7%) | `Recovered by E-MS` |
| `IMG000809.png` | Normal Bone (91.1%) | Normal Bone (59.3%) | `Both Missed` |
| `IMG001783.png` | Normal Bone (72.7%) | Normal Bone (61.7%) | `Both Missed` |
| `IMG000433.png` | Normal Bone (80.2%) | Normal Bone (59.2%) | `Both Missed` |
| `IMG000434.png` | Benign Bone Lesion (75.0%) | Normal Bone (47.9%) | `New E-MS Miss` |
| `IMG000600.png` | Normal Bone (99.2%) | Normal Bone (85.8%) | `Both Missed` |
| ... (11 more cases omitted for brevity) | | | |

---

## 2. Normal → Benign Audit ($N=56$ cases involved)

In Normal → Benign false alarms, the Production Baseline had **42** false positives, whereas E-MS had **50** false positives (**+8 additional false alarms**).

| Case ID | Baseline Pred (Conf) | E-MS Pred (Conf) | Status |
| :--- | :--- | :--- | :--- |
| `IMG001937.png` | Normal Bone (89.3%) | Benign Bone Lesion (35.6%) | `New E-MS False Alarm` |
| `IMG003455.png` | Benign Bone Lesion (84.5%) | Benign Bone Lesion (58.2%) | `Both False Alarm` |
| `IMG003458.png` | Benign Bone Lesion (50.2%) | Normal Bone (61.4%) | `Cleared by E-MS` |
| `IMG003688.png` | Benign Bone Lesion (68.9%) | Benign Bone Lesion (58.1%) | `Both False Alarm` |
| `IMG003680.png` | Benign Bone Lesion (92.6%) | Benign Bone Lesion (56.0%) | `Both False Alarm` |
| `IMG003682.png` | Benign Bone Lesion (82.5%) | Benign Bone Lesion (70.1%) | `Both False Alarm` |
| `IMG003683.png` | Normal Bone (83.7%) | Benign Bone Lesion (50.4%) | `New E-MS False Alarm` |
| `IMG003655.png` | Benign Bone Lesion (90.0%) | Benign Bone Lesion (83.6%) | `Both False Alarm` |
| `IMG003656.png` | Benign Bone Lesion (99.6%) | Benign Bone Lesion (91.7%) | `Both False Alarm` |
| `IMG003657.png` | Benign Bone Lesion (99.1%) | Normal Bone (73.8%) | `Cleared by E-MS` |
| `IMG003660.png` | Benign Bone Lesion (65.2%) | Benign Bone Lesion (60.2%) | `Both False Alarm` |
| `IMG003513.png` | Normal Bone (57.2%) | Benign Bone Lesion (65.2%) | `New E-MS False Alarm` |
| `IMG003514.png` | Normal Bone (77.7%) | Benign Bone Lesion (49.9%) | `New E-MS False Alarm` |
| `IMG003515.png` | Benign Bone Lesion (99.2%) | Benign Bone Lesion (69.1%) | `Both False Alarm` |
| `IMG003516.png` | Normal Bone (81.5%) | Benign Bone Lesion (49.3%) | `New E-MS False Alarm` |
| `IMG003685.png` | Benign Bone Lesion (64.9%) | Benign Bone Lesion (49.9%) | `Both False Alarm` |
| `IMG003687.png` | Benign Bone Lesion (98.5%) | Benign Bone Lesion (80.9%) | `Both False Alarm` |
| `IMG003692.png` | Benign Bone Lesion (79.7%) | Osteosarcoma (72.3%) | `Cleared by E-MS` |
| `IMG003694.png` | Benign Bone Lesion (63.2%) | Osteosarcoma (44.6%) | `Cleared by E-MS` |
| `IMG003696.png` | Benign Bone Lesion (94.7%) | Benign Bone Lesion (62.5%) | `Both False Alarm` |
| `IMG003697.png` | Benign Bone Lesion (73.9%) | Normal Bone (47.5%) | `Cleared by E-MS` |
| `IMG003698.png` | Benign Bone Lesion (79.9%) | Benign Bone Lesion (57.0%) | `Both False Alarm` |
| `IMG003699.png` | Normal Bone (86.3%) | Benign Bone Lesion (74.4%) | `New E-MS False Alarm` |
| `IMG003700.png` | Normal Bone (99.0%) | Benign Bone Lesion (60.4%) | `New E-MS False Alarm` |
| `IMG003525.png` | Benign Bone Lesion (88.4%) | Benign Bone Lesion (73.8%) | `Both False Alarm` |
| ... (31 more cases omitted for brevity) | | | |

---

## 3. Forensic Causal Analysis

### Why Did E-MS Generate More Normal → Benign False Alarms?
1. **Absence of the Ad-Hoc Normal Anchoring Rule:** The Production Baseline contains the active rule `if p_norm >= 0.50 and p_norm >= p_ben: log_probs[4] += 1.5`, which aggressively suppresses benign tumor predictions on healthy bone scans.
2. **Reliability Head Calibration:** While E-MS eliminated degenerate features like `periosteal_reaction_score`, moderately reliable features like `cortical_disruption_index` ($R=0.7887$) and `trabecular_disorganization_index` ($R=0.9660$) still retain positive weights. On normal radiographs with natural trabecular variation or sharp cortical margins, these features generate moderate positive evidence for Benign Bone Lesion. Without the ad-hoc logit boost for normal bone, E-MS yields {e_norm_to_ben} false alarms vs {b_norm_to_ben} in the baseline.
3. **Conclusion:** E-MS **did not improve** the Benign ↔ Normal trade-off on unseen locked-test data; it traded higher benign recall (70.62% vs 69.38%) for lower normal specificity (68.72% vs 71.79%).
