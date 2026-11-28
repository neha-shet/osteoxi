# OsteoXAI — Final Reproducibility & Governance Report
**Document ID:** `OAI-REP-MAX-REPRO-001`  
**Execution Date:** 2026-09-13  
**Deterministic Checkpoint:** `checkpoints/d7_head_frozen_seed42.pth`  
**Checkpoint Hash:** `ab7e4e7e06ff6d10286be2eff987e9588f6df2581941e895a9f7d9da5e78ea69`  

---

## 1. Deterministic Multi-Seed Verification

| Seed | Top-1 Accuracy | Balanced Accuracy | Macro-F1 | Tumor Sensitivity | Tumor $\\to$ Normal | External Accuracy |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Seed 42** | 82.47% | 91.88% | 0.7925 | 88.14% | 23 | 55.56% |
| **Seed 43** | 81.96% | 91.13% | 0.7788 | 87.11% | 25 | 55.56% |
| **Seed 44** | 81.70% | 91.02% | 0.7744 | 0.8763 | 24 | 55.56% |
| **Mean $\\pm$ SD** | **82.04% $\\pm$ 0.32%** | **91.34% $\\pm$ 0.39%** | **0.7819 $\\pm$ 0.0077** | **87.63% $\\pm$ 0.43%** | **24.0 $\\pm$ 0.8** | **55.56% $\\pm$ 0.00%** |

---

## 2. Protected Production Baseline Hashes

All four protected SHA-256 baseline hashes were re-verified bitwise invariant:
1. `backend/weights/bone_tumor_efficientnet.pth`: `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` (**MATCH**)
2. `backend/hybrid_classifier.py`: `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` (**MATCH**)
3. `outputs/splits/test_split_LOCKED.csv`: `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b` (**MATCH**)
4. `outputs/cache/features_test_locked.npz`: `d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842` (**MATCH**)

---

## 3. Governance Conclusion

- **Production Integrity:** 100% Preserved.
- **Locked Test:** Sealed and unexposed.
- **Clinical Readiness:** NOT ESTABLISHED.
