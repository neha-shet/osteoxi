# OsteoXAI Frozen Model & Production Asset Integrity Manifest

**Audit Timestamp:** 2026-09-19T01:10:00Z  
**Phase:** External Validation v1 Post-Inference Safeguard Audit  
**Result:** **PRODUCTION INTEGRITY = PASS**  

---

## 1. Executive Summary

In accordance with strict project governance rules, an automated cryptographic integrity check was executed immediately before and after the external validation experiment. All 6 core production and locked test assets were evaluated using cryptographic SHA-256 checksums.

**Audit Status:**
* `PRODUCTION INTEGRITY`: **PASS** (100% bitwise invariance across all protected files)
* `LOCKED TEST SET`: **UNCHANGED**
* `ACTIVE DATASET`: **UNCHANGED**
* `TRAINING PERFORMED`: **NO**
* `FINE-TUNING PERFORMED`: **NO**
* `DATA AUGMENTATION`: **NO**

---

## 2. Protected Production Assets Manifest

| Protected File Path | Expected SHA-256 | Post-Validation SHA-256 | Integrity Status |
| :--- | :--- | :--- | :--- |
| `backend/weights/bone_tumor_efficientnet.pth` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | `aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90` | **MATCH (BITWISE INVARIANT)** |
| `backend/hybrid_classifier.py` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | `46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c` | **MATCH (BITWISE INVARIANT)** |
| `models/3class/checkpoints/final_frozen_3class_candidate.pth` | `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f` | `d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f` | **MATCH (BITWISE INVARIANT)** |
| `models/3class/checkpoints/EXP_3C_B2.pth` | `b87fa6586f79a1d131136eeba79abb41bbedf98e49a9cd5b9aa0282fc74c8ece` | `b87fa6586f79a1d131136eeba79abb41bbedf98e49a9cd5b9aa0282fc74c8ece` | **MATCH (BITWISE INVARIANT)** |
| `outputs/phase36/checkpoints/P36_C3_seed_42.pth` | `39eed0180325540cc63ae473f3633ac6b01dd5292391f1ae34139da2192e3df3` | `39eed0180325540cc63ae473f3633ac6b01dd5292391f1ae34139da2192e3df3` | **MATCH (BITWISE INVARIANT)** |
| `outputs/splits/test_split_LOCKED.csv` | `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b` | `b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b` | **MATCH (BITWISE INVARIANT)** |
| `outputs/cache/features_test_locked.npz` | `d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842` | `d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842` | **MATCH (BITWISE INVARIANT)** |

---

## 3. External Validation Holdout Radiographs Integrity

All 8 evaluated external images were verified against their original acquisition SHA-256 digests in `data/external/verified_rare_cases/IMAGE_PROVENANCE.csv`:

| Local Filename | Expected Checksum | Post-Validation Checksum | Status |
| :--- | :--- | :--- | :--- |
| `ewing/EW_PMC12648448_Fig1.jpg` | `8dd2c4ba167bdc4e41447154ed893b544e5a1653f9a1635048227bdef22d0255` | `8dd2c4ba167bdc4e41447154ed893b544e5a1653f9a1635048227bdef22d0255` | **BITWISE INVARIANT** |
| `ewing/EW_PMC13136729_Fig1.jpg` | `46070590e0c4a16d0837f545f08595786b6930339eaf4eb0dee3e435fa2f077f` | `46070590e0c4a16d0837f545f08595786b6930339eaf4eb0dee3e435fa2f077f` | **BITWISE INVARIANT** |
| `ewing/EW_PMC13381017_Fig1A_Lateral.jpg` | `2e6a5155ee902fa8f34cbcec88b5148865d1559eeaa9807464e661b582a3ab6d` | `2e6a5155ee902fa8f34cbcec88b5148865d1559eeaa9807464e661b582a3ab6d` | **BITWISE INVARIANT** |
| `ewing/EW_PMC13381017_Fig1B_AP.jpg` | `f36133f9309de738a9cd64e02a806fc20b419b4f866b9b47527d7e65f1ec4251` | `f36133f9309de738a9cd64e02a806fc20b419b4f866b9b47527d7e65f1ec4251` | **BITWISE INVARIANT** |
| `chondrosarcoma/CS_PMC12508602_Fig1A.jpg` | `25556a71efdcee1134efc603ee58ff3f8802c834c7d0584b3ea1df7b1d20f2ff` | `25556a71efdcee1134efc603ee58ff3f8802c834c7d0584b3ea1df7b1d20f2ff` | **BITWISE INVARIANT** |
| `chondrosarcoma/CS_PMC12508602_Fig2A.jpg` | `1821fbc96ce41428ee73b5d50d3a5ef3878dece21189ec9192fb77c7d6aa05a1` | `1821fbc96ce41428ee73b5d50d3a5ef3878dece21189ec9192fb77c7d6aa05a1` | **BITWISE INVARIANT** |
| `chondrosarcoma/CS_PMC12867468_Fig1B.jpg` | `d8de32b883e1970b19ccb6ee92c8c17bf6ad1320aeaae69935a2c4bd70e3776d` | `d8de32b883e1970b19ccb6ee92c8c17bf6ad1320aeaae69935a2c4bd70e3776d` | **BITWISE INVARIANT** |
| `chondrosarcoma/CS_PMC12996726_Fig1a.jpg` | `aaa3b8ac978617fd378acaa361fdf65628d38b116de62049786c9981f67d4601` | `aaa3b8ac978617fd378acaa361fdf65628d38b116de62049786c9981f67d4601` | **BITWISE INVARIANT** |

---

## 4. Verification Command & Reproduction

To reproduce and verify this audit independently at any time, run:

```bash
python outputs/rare_class_expansion/audit/verify_production_integrity.py
```
