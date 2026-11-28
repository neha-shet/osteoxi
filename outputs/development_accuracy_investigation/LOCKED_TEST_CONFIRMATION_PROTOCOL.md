# Locked-Test Confirmation Protocol for Candidate D7

**Governing Principle:** The locked test set (`test_split_LOCKED.csv` and `features_test_locked.npz`) is an inviolable benchmark reserved exclusively for one-shot confirmation of fully frozen candidates.

---

## 1. Prerequisites Before Locked-Test Unlock

The locked test set may ONLY be evaluated when ALL of the following criteria are satisfied:

1. [x] **Candidate Checkpoint Cryptographically Frozen:** Checkpoint `d7_head_frozen_seed42.pth` has been hashed: `ab7e4e7e06ff6d10286be2eff987e9588f6df2581941e895a9f7d9da5e78ea69`.
2. [x] **Configuration Formally Locked:** `D7_CONFIGURATION.json` defines all architecture, weights, and hyperparameters.
3. [x] **All Iterative Tuning Terminated:** Zero post-hoc adjustments to learning rate, loss function, thresholding, or features are permitted.
4. [x] **Deterministic Seed Identity Established:** 100% prediction invariance confirmed on Seed 42.
5. [ ] **Explicit Human User Authorization:** The user must explicitly prompt for one-shot locked test confirmation.
6. [ ] **Pre-Registration of Evaluation Script:** Script must load features in a single pass, compute metrics, and write results without conditional branching.

---

## 2. One-Shot Locked-Test Evaluation Rules

When authorization is granted:
- **Single Pass Only:** Load `test_split_LOCKED.csv` and evaluate D7 exactly once.
- **No Post-Hoc Tuning:** If metrics degrade on any class (e.g. as occurred with Candidate C in Experiment 13), the candidate is rejected immediately. No secondary tuning or threshold shifting is allowed.
- **Comparison Baseline:** Compare against the frozen production baseline (`EXP_A` / `Experiment 10` baseline metrics).
- **Mandatory Safety Criteria:**
  - Overall Tumor Sensitivity $\ge 85.13\%$
  - Osteosarcoma Recall $\ge 90.00\%$
  - Tumor $	o$ Normal False Negatives $\le 29$
  - Zero Osteosarcoma $	o$ Normal misclassifications.
