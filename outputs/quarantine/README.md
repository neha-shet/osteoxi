# OsteoXAI — Quarantined Data Audit

## Overview
This directory contains confirmed duplicate images identified across contradictory diagnostic classes during the high-accuracy audit.
Per **Scientific Constraint #5**, contaminated cross-class duplicates must not remain in the active training/evaluation splits because identical radiographs with conflicting labels (e.g. Benign vs Normal) induce contradictory gradient updates and artificially distort validation metrics.

## Verified Duplicate Pairs
1. `benign_bone_lesion/IMG000591.png` $\equiv$ `normal_bone/IMG003456.png`
   - Image resolution: Identical
   - SHA-256 Hash: Identical
   - Status: Quarantined from active dataset partitions.
2. `benign_bone_lesion/IMG000707.png` $\equiv$ `normal_bone/IMG003346.png`
   - Image resolution: Identical
   - SHA-256 Hash: Identical
   - Status: Quarantined from active dataset partitions.

Full hash verification record is available in `QUARANTINE_MANIFEST.csv`.
