# OsteoXAI — Locked Partitioning & Leakage Prevention Manifest

## Protocol Compliance:
- **Scientific Constraint #2**: `test_split_LOCKED.csv` is completely locked and will NOT be touched during training, hyperparameter tuning, or threshold selection.
- **Scientific Constraint #4**: Group-aware partitioning preserves multi-view study clusters in the same split.
- **Scientific Constraint #5**: Contaminated cross-class duplicate images have been purged.

## Dataset Partitions:
- `train_split.csv`: 2980 images
- `val_split.csv`: 388 images (used for model evaluation, hard-negative mining, and threshold tuning)
- `test_split_LOCKED.csv`: 390 images (evaluated ONLY ONCE for the final benchmark report)
