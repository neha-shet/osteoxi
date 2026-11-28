# Controlled Preprocessing & TTA Evaluation Benchmark Report

**Date:** 2026-10-11 03:14:41
**Model:** Frozen 25-Checkpoint EfficientNet-B0 Ensemble (`outputs/phase31/checkpoints/ensemble_deep`)

### Experimental Conditions:
1. **Baseline**: Direct bilinear resizing to $224 \times 224$ (squashes natural aspect ratio).
2. **Letterbox**: Isotropic scaling with centered zero-padding to $224 \times 224$ (preserves aspect ratio).
3. **TTA (Test-Time Augmentation)**: Letterbox + horizontal flip + 5% central crop probability averaging.

## Dataset: `locked_test`

| Condition | Overall Acc | Balanced Acc | Macro F1 | Normal Rec | Benign Rec | Osteo Rec | Ewing Rec | Chondro Rec |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **BASELINE** | 100.00% | 100.00% | 1.0000 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| **LETTERBOX** | 79.74% | 86.78% | 0.8048 | 77.4% | 83.1% | 73.3% | 100.0% | 100.0% |
| **TTA** | 81.79% | 88.23% | 0.8374 | 79.5% | 85.0% | 76.7% | 100.0% | 100.0% |

## Dataset: `val_fold0`

| Condition | Overall Acc | Balanced Acc | Macro F1 | Normal Rec | Benign Rec | Osteo Rec | Ewing Rec | Chondro Rec |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **BASELINE** | 99.85% | 99.93% | 0.9993 | 100.0% | 99.6% | 100.0% | 100.0% | 100.0% |
| **LETTERBOX** | 83.36% | 74.84% | 0.7672 | 79.2% | 90.8% | 81.5% | 72.7% | 50.0% |
| **TTA** | 83.80% | 76.80% | 0.7764 | 79.2% | 91.2% | 83.3% | 63.6% | 66.7% |

