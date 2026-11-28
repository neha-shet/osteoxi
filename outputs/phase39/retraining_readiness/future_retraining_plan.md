# OSTEOXAI — FUTURE RETRAINING PLAN
## Multi-Center Rare-Class Expanded Architecture

**Document ID:** OsteoXAI-FRP-P39  
**Phase:** 39  
**Effective Condition:** Post-Acquisition Gate Clearance (`RETRAINING_ELIGIBLE = TRUE`)  

---

### 1. Prerequisite Governance Gating
Retraining will remain strictly embargone until `scripts/check_rare_class_gate.py` returns `RETRAINING_ELIGIBLE = True` ($\ge 50$ unique Ewing patients and $\ge 50$ unique Chondrosarcoma patients with verified provenance and no cross-split duplicate leakage).

---

### 2. Model Candidates for Future Evaluation
When the acquisition gate is unlocked, experimental retraining will execute head-to-head benchmarking across four models:
1. **Frozen Production Baseline (Phase 30):** Checkpoint `final_frozen_3class_candidate.pth` (`d61109db...`) — benchmark reference.
2. **Phase 36 C3 Research Candidate:** Checkpoint `P36_C3_seed_42.pth` (`39eed018...`) — clean inverse-frequency weighted head.
3. **Fresh Clean Baseline:** Standard retrained EfficientNet-B0 backbone with unweighted linear head on clean splits.
4. **Rare-Class Expanded Architecture:** Class-conditioned Focal Loss ($\gamma=2.0$, cost-sensitive $lpha$ parameters) trained on the expanded multi-center development pool.

---

### 3. Pre-Registered Evaluation Protocol
- **Primary Metrics:**
  - Balanced Accuracy (macro-average over 3 diagnostic classes)
  - Malignant Sensitivity (detection recall on all sarcoma subtypes)
  - Malignant $ightarrow$ Benign Under-Triage Error Count (critical clinical safety endpoint)
  - Macro-F1 Score
- **Secondary Probabilistic & Calibration Metrics:**
  - Normal Class Recall
  - Benign Class Recall
  - Expected Calibration Error (ECE, 10-bin equal-width)
  - Brier Multiclass Score
