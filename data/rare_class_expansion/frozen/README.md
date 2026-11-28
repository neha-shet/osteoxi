# Frozen Rare-Class Expansion Cohort Directory
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: Structural Template and Gating Notice  
**Status**: **FROZEN STRUCTURAL TEMPLATES ONLY — 50/50 GATE UNMET**  

---

## Important Notice: Structural Templates Only
The subdirectories within this tree:
- `train/`
- `validation/`
- `held_out/`
- `quarantine/`
- `audit/`
- `manifest/`

are **STRUCTURAL DIRECTORY TEMPLATES ONLY**.

Because the current rare-class cohort stands at:
- **Ewing's Sarcoma**: 19 verified unique patients (Threshold: >= 50)
- **Chondrosarcoma**: 16 verified unique patients (Threshold: >= 50)

the minimum gating threshold of >= 50 unique patients per class remains **UNMET**.

### Absolute Protocol Prohibitions
1. These folders must **NOT** be populated with an artificial or prematurely partitioned training/validation/test split.
2. The production locked test split (`outputs/splits/test_split_LOCKED.csv`) must **NEVER** be copied into these directories.
3. Production feature caches (`outputs/cache/features_test_locked.npz`) must **NEVER** be copied into these directories.
4. No training script may target these directories until the institutional acquisition phase delivers >= 50 unique patients per class and formal Phase 7 sign-off is completed.
