"""
OsteoXAI Phase 31: 5-Class Dataset Expansion & Batch Regularization Engine
Implements:
1. Conservative Radiographic Augmentations: Preserving trabecular, periosteal, and cortical features.
2. MixUp Engine (Phase 15): Convex combination with strict rare-class exclusion (Ewing and Chondrosarcoma excluded).
3. CutMix Engine (Phase 16): Patch-swapping with exact bounding-box area calculation and rare-class exclusion.
"""

import math
import random
import numpy as np
import torch
import torch.nn.functional as F
import torchvision.transforms as T


def get_conservative_augmentations(img_size: int = 224):
    """
    Conservative radiographic image transformations matching Phase 12.
    - Rotation: +/- 10 degrees (preserving gravitational alignment)
    - Translation: <= 5% (preserving anatomical perspective)
    - Affine scale: 0.95 to 1.05 (preserving lesion size proportions)
    - Contrast/Brightness jitter: +/- 10% (simulating kVp / mAs exposure differences)
    """
    mean = [0.485, 0.456, 0.406]
    std = [0.229, 0.224, 0.225]

    return T.Compose([
        T.Resize((img_size, img_size)),
        T.RandomRotation(degrees=10),
        T.RandomAffine(degrees=0, translate=(0.05, 0.05), scale=(0.95, 1.05)),
        T.ColorJitter(brightness=0.1, contrast=0.1),
        T.ToTensor(),
        T.Normalize(mean=mean, std=std)
    ])


class BatchMixUpCutMix:
    """
    Batch-level MixUp and CutMix manager with strict rare-class exclusion.
    Classes:
      0 = NORMAL (Eligible)
      1 = BENIGN (Eligible)
      2 = OSTEOSARCOMA (Eligible)
      3 = EWING (STRICTLY EXCLUDED by default)
      4 = CHONDROSARCOMA (STRICTLY EXCLUDED by default)
    """
    def __init__(self,
                 mixup_alpha: float = 0.2,
                 cutmix_alpha: float = 1.0,
                 mixup_prob: float = 0.5,
                 cutmix_prob: float = 0.5,
                 num_classes: int = 5,
                 excluded_classes: tuple = (3, 4)):
        self.mixup_alpha = mixup_alpha
        self.cutmix_alpha = cutmix_alpha
        self.mixup_prob = mixup_prob
        self.cutmix_prob = cutmix_prob
        self.num_classes = num_classes
        self.excluded_classes = set(excluded_classes)

        # Logging metrics
        self.total_batches_processed = 0
        self.mixup_batches_applied = 0
        self.cutmix_batches_applied = 0
        self.unmodified_batches = 0
        self.samples_mixed = 0
        self.samples_protected = 0

    def _rand_bbox(self, size, lam):
        W = size[2]
        H = size[3]
        cut_rat = math.sqrt(1.0 - lam)
        cut_w = int(W * cut_rat)
        cut_h = int(H * cut_rat)

        # Uniform center
        cx = random.randint(0, W)
        cy = random.randint(0, H)

        bbx1 = np.clip(cx - cut_w // 2, 0, W)
        bby1 = np.clip(cy - cut_h // 2, 0, H)
        bbx2 = np.clip(cx + cut_w // 2, 0, W)
        bby2 = np.clip(cy + cut_h // 2, 0, H)

        return bbx1, bby1, bbx2, bby2

    def __call__(self, images: torch.Tensor, targets: torch.Tensor):
        """
        images: (B, 3, H, W)
        targets: (B,) integer labels or (B, num_classes) soft probabilities
        Returns:
          mixed_images, soft_targets
        """
        self.total_batches_processed += 1
        batch_size = images.size(0)

        # Convert targets to one-hot if integer
        if targets.dim() == 1:
            targets_one_hot = F.one_hot(targets.long(), num_classes=self.num_classes).float()
            raw_labels = targets.tolist()
        else:
            targets_one_hot = targets.float()
            raw_labels = targets.argmax(dim=-1).tolist()

        # Decide whether to apply MixUp, CutMix, or neither
        p = random.random()
        apply_cutmix = p < self.cutmix_prob and self.cutmix_alpha > 0.0
        apply_mixup = (not apply_cutmix) and (p < (self.cutmix_prob + self.mixup_prob)) and self.mixup_alpha > 0.0

        if not (apply_mixup or apply_cutmix):
            self.unmodified_batches += 1
            self.samples_protected += batch_size
            return images, targets_one_hot

        # Determine eligible indices (non-excluded classes)
        eligible_indices = [i for i, label in enumerate(raw_labels) if label not in self.excluded_classes]
        ineligible_indices = [i for i, label in enumerate(raw_labels) if label in self.excluded_classes]

        self.samples_protected += len(ineligible_indices)

        if len(eligible_indices) < 2:
            # Not enough eligible samples in this batch to safely mix
            self.unmodified_batches += 1
            return images, targets_one_hot

        mixed_images = images.clone()
        mixed_targets = targets_one_hot.clone()

        # Permute eligible indices strictly among eligible samples
        shuffled_eligible = eligible_indices.copy()
        random.shuffle(shuffled_eligible)

        if apply_mixup:
            self.mixup_batches_applied += 1
            self.samples_mixed += len(eligible_indices)
            lam = np.random.beta(self.mixup_alpha, self.mixup_alpha)

            for src_idx, perm_idx in zip(eligible_indices, shuffled_eligible):
                mixed_images[src_idx] = lam * images[src_idx] + (1.0 - lam) * images[perm_idx]
                mixed_targets[src_idx] = lam * targets_one_hot[src_idx] + (1.0 - lam) * targets_one_hot[perm_idx]

        elif apply_cutmix:
            self.cutmix_batches_applied += 1
            self.samples_mixed += len(eligible_indices)
            lam = np.random.beta(self.cutmix_alpha, self.cutmix_alpha)

            for src_idx, perm_idx in zip(eligible_indices, shuffled_eligible):
                bbx1, bby1, bbx2, bby2 = self._rand_bbox(images.size(), lam)
                # Apply patch
                mixed_images[src_idx, :, bby1:bby2, bbx1:bbx2] = images[perm_idx, :, bby1:bby2, bbx1:bbx2]
                # Adjust lambda to exact patch area ratio
                actual_lam = 1.0 - ((bbx2 - bbx1) * (bby2 - bby1) / (images.size(-1) * images.size(-2)))
                mixed_targets[src_idx] = actual_lam * targets_one_hot[src_idx] + (1.0 - actual_lam) * targets_one_hot[perm_idx]

        return mixed_images, mixed_targets

    def get_audit_summary(self):
        return {
            'total_batches': self.total_batches_processed,
            'mixup_batches': self.mixup_batches_applied,
            'cutmix_batches': self.cutmix_batches_applied,
            'unmodified_batches': self.unmodified_batches,
            'samples_mixed': self.samples_mixed,
            'samples_protected': self.samples_protected,
            'excluded_classes': list(self.excluded_classes)
        }
