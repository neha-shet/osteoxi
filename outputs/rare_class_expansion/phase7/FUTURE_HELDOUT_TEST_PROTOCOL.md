# Future Blinded Held-Out Test Protocol
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Protocol for Future Held-Out Test Isolation, Cryptographic Blinding, and One-Time Evaluation  
**Date**: September 2026  
**Status**: APPROVED PROTOCOL (NOT ACTIVATED WHILE 50/50 GATE IS UNMET)  

---

## 1. Architecture of the Future Held-Out Test Split

When institutional data expansion reaches the >= 50 unique patient gate, a dedicated **Held-Out Test Split (~15%)** will be constructed strictly from newly acquired verified cases:

```
[Institutional Data Acquisition (N >= 50 Unique Patients / Class)]
   │
   ├── Train Partition (~70% of Patients)       ──► Model Optimization & Backpropagation
   ├── Validation Partition (~15% of Patients)  ──► Hyperparameter Selection & Early Stopping
   └── Held-Out Test Partition (~15% of Patients) ──► CRYPTOGRAPHICALLY BLINDED & LOCKED
```

---

## 2. Blinding & Access Restrictions

To ensure zero evaluation bias and eliminate data snooping:
1. **Held-Out Label Sequestration:** The diagnostic ground-truth labels for the held-out test split must be stored in a separate, encrypted file (`future_test_labels_LOCKED.enc`). Model developers and training scripts have access ONLY to de-identified image matrices.
2. **One-Time Evaluation Mandate:** The held-out test split must be evaluated **EXACTLY ONCE** per research candidate model after all training, hyperparameter selection, and checkpoint freezing are finalized.
3. **Strict Prohibitions:**
   - Zero threshold tuning on held-out test data.
   - Zero hyperparameter tuning on held-out test data.
   - Zero temperature scaling or calibration fitting on held-out test data.
   - Zero model selection or checkpoint iteration using held-out test metrics.
   - Zero repeated test evaluations.

---

## 3. Cryptographic Manifest Locking

Prior to launching any training run:
1. The held-out test image manifest (`future_heldout_manifest.csv`) must be generated.
2. Its SHA-256 hash must be computed and published in `MANIFEST_HASHES.txt`.
3. The filesystem permissions on the held-out directory must be set to read-only.
