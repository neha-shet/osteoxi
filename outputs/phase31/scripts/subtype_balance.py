"""
OsteoXAI Phase 31: 5-Class Subtype Balancing & Loss Engine
Implements:
1. compute_class_weights(): Damped inverse class frequencies preventing gradient instability.
2. SubtypeWeightedCrossEntropy: 5-class weighted CE with label smoothing and soft-target support.
3. build_weighted_sampler(): WeightedRandomSampler for 5-class patient-group-aware balancing.
"""

import os
import sys
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import WeightedRandomSampler

scripts_dir = os.path.dirname(os.path.abspath(__file__))
if scripts_dir not in sys.path:
    sys.path.insert(0, scripts_dir)

from class_taxonomy import CLASS5_LABELS, NUM_CLASSES, CLASS5_TO_IDX, IDX_TO_CLASS5


def compute_class_weights(df_or_counts, num_classes: int = 5, class_col: str = 'class_5', damped: bool = True):
    """
    Computes class weights from class distributions using damped inverse frequency.
    Damped: w_c = sqrt( N / (C * N_c) )
    Standard: w_c = N / (C * N_c)
    Normalized so mean(w) = 1.0.
    """
    if isinstance(df_or_counts, (pd.DataFrame, pd.Series)):
        if isinstance(df_or_counts, pd.DataFrame):
            counts = df_or_counts[class_col].value_counts().to_dict()
        else:
            counts = df_or_counts.to_dict()
    elif isinstance(df_or_counts, dict):
        counts = df_or_counts
    elif isinstance(df_or_counts, (list, tuple, np.ndarray)):
        counts = {i: c for i, c in enumerate(df_or_counts)}
    else:
        raise TypeError("df_or_counts must be DataFrame, Series, dict, or sequence of counts.")

    total_samples = sum(counts.get(c, 0) for c in range(num_classes))
    weights = []

    for c in range(num_classes):
        count = counts.get(c, 1) # avoid div by zero
        if count == 0:
            count = 1
        if damped:
            w = np.sqrt(total_samples / (num_classes * count))
        else:
            w = total_samples / (num_classes * count)
        weights.append(w)

    weights = np.array(weights, dtype=np.float32)
    # Normalize mean to 1.0 for loss scale stability
    weights = weights / weights.mean()
    return torch.tensor(weights, dtype=torch.float32)


class SubtypeWeightedCrossEntropy(nn.Module):
    """
    5-Class Subtype/Class Weighted Cross Entropy.
    Supports:
    - 1D integer targets (B,)
    - 2D soft probability targets (B, C) from MixUp / CutMix
    - Configurable label smoothing (default: 0.0)
    - Inverse class weighting
    """
    def __init__(self, class_weights=None, label_smoothing: float = 0.0, reduction: str = 'mean'):
        super().__init__()
        if class_weights is not None:
            if not isinstance(class_weights, torch.Tensor):
                class_weights = torch.tensor(class_weights, dtype=torch.float32)
            self.register_buffer('class_weights', class_weights)
        else:
            self.class_weights = None

        self.label_smoothing = float(label_smoothing)
        self.reduction = reduction

    def forward(self, logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        """
        logits: (B, C)
        targets: (B,) [integer indices 0..C-1] OR (B, C) [soft target probabilities]
        """
        num_classes = logits.size(-1)
        batch_size = logits.size(0)

        # 1. Convert hard labels to one-hot if needed
        if targets.dim() == 1:
            targets_one_hot = F.one_hot(targets.long(), num_classes=num_classes).float()
            if self.label_smoothing > 0.0:
                smooth_targets = targets_one_hot * (1.0 - self.label_smoothing) + (self.label_smoothing / num_classes)
            else:
                smooth_targets = targets_one_hot
        else:
            # 2D soft targets
            if self.label_smoothing > 0.0:
                smooth_targets = targets.float() * (1.0 - self.label_smoothing) + (self.label_smoothing / num_classes)
            else:
                smooth_targets = targets.float()

        # 2. Compute log probabilities
        log_probs = F.log_softmax(logits, dim=-1)

        # 3. Apply class weights if provided
        if self.class_weights is not None:
            weights = self.class_weights.to(logits.device).unsqueeze(0)  # (1, C)
            weighted_losses = - (smooth_targets * log_probs * weights).sum(dim=-1)
        else:
            weighted_losses = - (smooth_targets * log_probs).sum(dim=-1)

        # 4. Reduction
        if self.reduction == 'mean':
            return weighted_losses.mean()
        elif self.reduction == 'sum':
            return weighted_losses.sum()
        else:
            return weighted_losses


def build_weighted_sampler(df: pd.DataFrame, class_col: str = 'class_5', patient_col: str = 'patient_group', damped: bool = True):
    """
    Builds a WeightedRandomSampler that balances 5 classes and discounts over-represented
    patient multi-view images so each patient contributes equally to class probabilities.
    """
    class_counts = df[class_col].value_counts().to_dict()
    total_samples = len(df)
    num_classes = len(class_counts)

    # Class-level base weights
    class_base_weights = {}
    for c, cnt in class_counts.items():
        if damped:
            class_base_weights[c] = np.sqrt(total_samples / (num_classes * cnt))
        else:
            class_base_weights[c] = total_samples / (num_classes * cnt)

    # Patient group representation count
    patient_counts = df[patient_col].value_counts().to_dict()

    sample_weights = []
    for _, row in df.iterrows():
        c = row[class_col]
        pt = row[patient_col]
        c_w = class_base_weights.get(c, 1.0)
        pt_w = 1.0 / np.sqrt(patient_counts.get(pt, 1.0)) # downweight high-count multi-view patients
        sample_weights.append(c_w * pt_w)

    sample_weights = torch.tensor(sample_weights, dtype=torch.double)
    sample_weights = sample_weights / sample_weights.mean()
    sampler = WeightedRandomSampler(weights=sample_weights, num_samples=len(sample_weights), replacement=True)
    return sampler, sample_weights
