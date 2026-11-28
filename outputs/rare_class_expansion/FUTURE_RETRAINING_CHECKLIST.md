# OsteoXAI — Future Retraining Operational Checklist
**Project**: OsteoXAI Explainable Bone Tumor Diagnostic System  
**Document**: 25-Point Operational Pre-Flight Verification Checklist  
**Date**: September 2026  
**Status**: APPROVED GATEKEEPER CHECKLIST  

---

## Stage 1: Institutional Acquisition & Verification
- [ ] **CP-01**: Institutional Review Board (IRB) and Data Transfer Agreement (DTA) fully executed.
- [ ] **CP-02**: All acquired files are genuine plain radiographs (`CR`/`DX`); zero CT/MRI or synthetic scans.
- [ ] **CP-03**: Verified unique patient count for Ewing's Sarcoma reaches $\ge 50$ patients.
- [ ] **CP-04**: Verified unique patient count for Chondrosarcoma reaches $\ge 50$ patients.
- [ ] **CP-05**: 100% of cases have pathology reports, biopsy records, or verified EHR diagnoses.

## Stage 2: Deduplication & Contamination Defense
- [ ] **CP-06**: Cryptographic SHA-256 cross-check against existing baseline dataset completed.
- [ ] **CP-07**: Perceptual difference hash (`dHash`) confirms minimum Hamming distance $\ge 18$ bits.
- [ ] **CP-08**: Explicit screening confirms zero overlap with `BTXRD.zip` archive.
- [ ] **CP-09**: Web robustness probes (9 Google Images) confirmed strictly quarantined from training.

## Stage 3: Patient-Level Splitting & Manifest Freezing
- [ ] **CP-10**: Unique `patient_id` assigned to all records; zero multi-view splitting across partitions.
- [ ] **CP-11**: Dataset partitioned into ~70% Train, ~15% Validation, ~15% Held-Out Test.
- [ ] **CP-12**: Partition manifest `future_splits_manifest.json` generated and SHA-256 hashed.
- [ ] **CP-13**: Future held-out test split locked with read-only filesystem permissions.

## Stage 4: Pre-Experiment Governance & Environment Locking
- [ ] **CP-14**: Production baseline hashes re-verified (`bone_tumor_efficientnet.pth`, `hybrid_classifier.py`).
- [ ] **CP-15**: Hardware and software versions recorded (Python, PyTorch, CUDA, GPU).
- [ ] **CP-16**: Random seeds deterministically set (`torch.manual_seed(42)`, `np.random.seed(42)`).
- [ ] **CP-17**: Predefined model selection rule (Gates G-01 to G-10) formally signed off before training.

## Stage 5: Controlled Execution & Checkpoint Management
- [ ] **CP-18**: Experiments executed strictly from approved matrix (`EXP-A` through `EXP-K`).
- [ ] **CP-19**: Radiographic augmentations conform strictly to domain constraints (no vertical/lateral flips).
- [ ] **CP-20**: Validation early-stopping monitored on Macro-F1; zero early stopping on test set.
- [ ] **CP-21**: Checkpoints, loss curves, and configuration logs saved under isolated experiment directory.

## Stage 6: Statistical Analysis & Safety Verification
- [ ] **CP-22**: Patient-level cluster bootstrap (1,000 resamples) executed for 95% BCa confidence intervals.
- [ ] **CP-23**: Paired McNemar's test computed against frozen production baseline.
- [ ] **CP-24**: Multimodal fusion transition analysis completed (tracking suppression to Benign/Normal).
- [ ] **CP-25**: Independent external evaluation performed; formal tradeoff report compiled.
