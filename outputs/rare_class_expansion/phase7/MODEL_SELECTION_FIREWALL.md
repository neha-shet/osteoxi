# Model Selection Firewall & Anti-Cherry-Picking Rules
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Ethical Safeguards and Protocol Enforcements for Future Evaluation  
**Date**: September 2026  
**Status**: APPROVED FIREWALL  

---

## 1. Absolute Prohibitions

To protect scientific integrity and avoid p-hacking or metric cherry-picking:
1. **No Seed Cherry-Picking:** Future experiments must execute across the pre-defined seed set (`42, 43, 44`). Selecting a single favorable seed while discarding unfavorable seeds is strictly prohibited.
2. **No Post-Hoc Metric Re-Weighting:** The 10 mandatory acceptance gates (G-01 to G-10) established in Phase 5 are immutable. Research teams may not alter thresholds after inspecting candidate performance.
3. **No Held-Out Threshold Tuning:** Classification thresholds must be fixed on the validation split or default argmax. Tuning decision thresholds on test data constitutes fraud.
4. **No Deleting Unfavorable Experiments:** Every executed run must retain its complete training log, loss curves, confusion matrices, and checkpoint hashes.
5. **No Repeated Test Evaluations:** If a candidate model fails any primary safety gate on the held-out test split, it cannot be "tweaked" and re-tested on the same test set.
