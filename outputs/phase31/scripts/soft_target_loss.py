import torch
import torch.nn as nn
import torch.nn.functional as F

class SoftTargetCrossEntropyWithWeights(nn.Module):
    """
    Flexible Cross Entropy loss module supporting:
    - Hard labels (1D integer tensor)
    - Soft labels (2D probability distribution tensor from MixUp/CutMix)
    - Label smoothing (epsilon in [0.0, 1.0))
    - Class-frequency balancing weights
    - Mean, sum, or none reduction
    """
    def __init__(self, class_weights=None, label_smoothing=0.0, reduction='mean'):
        super().__init__()
        if class_weights is not None:
            if not isinstance(class_weights, torch.Tensor):
                class_weights = torch.tensor(class_weights, dtype=torch.float32)
            self.register_buffer('class_weights', class_weights)
        else:
            self.class_weights = None
            
        self.label_smoothing = float(label_smoothing)
        self.reduction = reduction

    def forward(self, logits, targets):
        """
        logits: (B, C)
        targets: (B,) [integers] OR (B, C) [probabilities]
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
            # Targets are already 2D (B, C) soft targets (e.g. from MixUp / CutMix)
            if self.label_smoothing > 0.0:
                smooth_targets = targets * (1.0 - self.label_smoothing) + (self.label_smoothing / num_classes)
            else:
                smooth_targets = targets.float()

        # 2. Compute log probabilities
        log_probs = F.log_softmax(logits, dim=-1)

        # 3. Apply class weights if provided
        if self.class_weights is not None:
            weights = self.class_weights.to(logits.device).unsqueeze(0) # (1, C)
            # Weighted cross entropy per sample:
            # - sum_c [ smooth_targets(c) * log_probs(c) * weights(c) ]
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
