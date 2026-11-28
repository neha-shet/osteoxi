"""
OsteoXAI Phase 39: Authoritative Model Wrapper for 5-Class Explainability (LIME & SHAP)
Isolated investigational wrapper bridging the frozen EfficientNet-B0 vision ensemble
with model-agnostic and perturbation-based XAI algorithms.

Taxonomy:
0: NORMAL
1: BENIGN
2: OSTEOSARCOMA
3: EWING
4: CHONDROSARCOMA

MANDATORY REGULATORY AND MEDICAL SAFETY NOTICE:
- Investigational / Research prototype only. NOT FOR CLINICAL USE.
- Saliency Terminology: "MODEL-ASSOCIATED IMAGE REGION" / "EXPLANATION ATTRIBUTION".
- Never claims anatomical tumor segmentation or histological margin delineation.
"""

import os
import sys
import copy
from typing import Optional, Union, List, Dict, Any, Tuple
import numpy as np
from PIL import Image
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models
import torchvision.transforms as T

# Isolated paths
MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(MODULE_DIR, "..", ".."))

# Authoritative 5-Class Taxonomy
CLASS5_LABELS = [
    "NORMAL",
    "BENIGN",
    "OSTEOSARCOMA",
    "EWING",
    "CHONDROSARCOMA"
]
NUM_CLASSES = len(CLASS5_LABELS)
IDX_TO_CLASS5 = {i: name for i, name in enumerate(CLASS5_LABELS)}
CLASS5_TO_IDX = {name: i for i, name in enumerate(CLASS5_LABELS)}

SEEDS = [42, 1337, 2026, 2027, 2028]
FOLDS = [0, 1, 2, 3, 4]


class BoneTumorHead5Class(nn.Module):
    """Linear classification head on top of 1280-dim deep feature embeddings."""
    def __init__(self, in_features: int = 1280, num_classes: int = 5, dropout_p: float = 0.0):
        super().__init__()
        self.dropout = nn.Dropout(p=dropout_p) if dropout_p > 0.0 else nn.Identity()
        self.fc = nn.Linear(in_features, num_classes)

    def forward(self, x):
        return self.fc(self.dropout(x))


class DeepNonlinearHead5Class(nn.Module):
    """High-capacity deep non-linear classification head with LayerNorm, GELU, and dropout."""
    def __init__(self, in_features: int = 1280, num_classes: int = 5, hidden_dim: int = 512, dropout: float = 0.25):
        super().__init__()
        self.block1 = nn.Sequential(
            nn.Linear(in_features, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.GELU(),
            nn.Dropout(dropout)
        )
        self.block2 = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.LayerNorm(hidden_dim // 2),
            nn.GELU(),
            nn.Dropout(dropout * 0.5)
        )
        self.classifier = nn.Linear(hidden_dim // 2, num_classes)

    def forward(self, x):
        h = self.block1(x)
        h = self.block2(h)
        return self.classifier(h)


class Investigational5ClassModelWrapper:
    """
    Unified model wrapper providing consistent `predict_proba` and `predict_logits`
    interfaces required by LIME, SHAP, and adversarial/perturbation benchmark suites.
    """
    def __init__(self, mode: str = "ensemble", weights_dir: Optional[str] = None):
        """
        Args:
            mode: 'ensemble' (averages all 25 frozen checkpoints) or 'canonical' (Seed 42, Fold 0).
            weights_dir: Path to directory containing ensemble weights.
        """
        assert mode in ("ensemble", "canonical"), f"Mode must be 'ensemble' or 'canonical', got {mode}"
        self.mode = mode

        if weights_dir is None:
            deep_dir = os.path.join(PROJECT_ROOT, "outputs", "phase31", "checkpoints", "ensemble_deep")
            if os.path.exists(deep_dir) and len([f for f in os.listdir(deep_dir) if f.endswith(".pth")]) >= 25:
                weights_dir = deep_dir
            else:
                weights_dir = os.path.join(PROJECT_ROOT, "outputs", "phase31", "checkpoints", "ensemble")
        self.weights_dir = weights_dir
        self.device = torch.device("cpu")

        # 1. Shared feature extractor (using fine-tuned bone tumor backbone)
        backbone_weights_path = os.path.join(PROJECT_ROOT, "backend", "weights", "bone_tumor_efficientnet.pth")
        if not os.path.exists(backbone_weights_path):
            raise FileNotFoundError(f"Missing required bone tumor backbone weights: {backbone_weights_path}")

        try:
            from backend.deep_backbone import BoneTumorEfficientNetB0
        except ImportError:
            if PROJECT_ROOT not in sys.path:
                sys.path.insert(0, PROJECT_ROOT)
            from backend.deep_backbone import BoneTumorEfficientNetB0

        bone_backbone = BoneTumorEfficientNetB0()
        bt_state = torch.load(backbone_weights_path, map_location=self.device, weights_only=False)
        bone_backbone.load_state_dict(bt_state, strict=True)
        self.bone_backbone = bone_backbone.to(self.device).eval()
        self.features = bone_backbone.features.to(self.device).eval()
        self.avgpool = bone_backbone.avgpool.to(self.device).eval()
        self.target_layer = self.features[8]

        # Freeze feature extractor
        for param in self.features.parameters():
            param.requires_grad = False
        for param in self.avgpool.parameters():
            param.requires_grad = False

        # 2. Load frozen heads
        self.heads: Dict[Tuple[int, int], nn.Module] = {}
        for seed in SEEDS:
            for fold in FOLDS:
                ckpt_path = os.path.join(weights_dir, f"cnn_seed{seed}_fold{fold}.pth")
                if not os.path.exists(ckpt_path):
                    raise FileNotFoundError(f"Checkpoint not found: {ckpt_path}")
                ckpt = torch.load(ckpt_path, map_location=self.device, weights_only=False)
                if "classifier.weight" in ckpt.get("state_dict", {}):
                    head = DeepNonlinearHead5Class(in_features=1280, num_classes=5)
                else:
                    head = BoneTumorHead5Class(in_features=1280, num_classes=5, dropout_p=0.0)
                head.load_state_dict(ckpt["state_dict"])
                head.to(self.device).eval()
                for param in head.parameters():
                    param.requires_grad = False
                self.heads[(seed, fold)] = head

        # Canonical reference head: Seed 42, Fold 0
        self.canonical_head = self.heads[(42, 0)]

        # Preprocessing transforms (ImageNet standard)
        self.img_size = 224
        self.mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
        self.std = np.array([0.229, 0.224, 0.225], dtype=np.float32)

    def preprocess_input(self, images: Union[Image.Image, np.ndarray, List[Union[Image.Image, np.ndarray]], torch.Tensor]) -> torch.Tensor:
        """
        Converts diverse input representations (PIL Image, uint8/float32 array, list of images)
        into normalized PyTorch tensor of shape [B, 3, 224, 224].
        """
        if isinstance(images, torch.Tensor):
            if images.ndim == 3:
                images = images.unsqueeze(0)
            if images.shape[1] != 3:
                raise ValueError(f"Expected channel dimension 3, got tensor shape {images.shape}")
            if images.shape[2] != self.img_size or images.shape[3] != self.img_size:
                images = F.interpolate(images, size=(self.img_size, self.img_size), mode="bilinear", align_corners=False)
            return images.to(self.device, dtype=torch.float32)

        # Handle list or array
        img_list: List[np.ndarray] = []
        if isinstance(images, (Image.Image, np.ndarray)):
            raw_list = [images]
        elif isinstance(images, list):
            raw_list = images
        else:
            raise TypeError(f"Unsupported input type: {type(images)}")

        for item in raw_list:
            if isinstance(item, Image.Image):
                arr = np.array(item.convert("RGB"), dtype=np.float32) / 255.0
            elif isinstance(item, np.ndarray):
                arr = item.astype(np.float32)
                if arr.ndim == 2:
                    arr = np.stack([arr] * 3, axis=-1)
                elif arr.ndim == 3 and arr.shape[2] == 1:
                    arr = np.repeat(arr, 3, axis=2)
                elif arr.ndim == 3 and arr.shape[0] == 3 and arr.shape[2] != 3:
                    # In case of [3, H, W]
                    arr = np.transpose(arr, (1, 2, 0))

                if arr.max() > 1.0:
                    arr = arr / 255.0
            else:
                raise TypeError(f"List items must be PIL Image or np.ndarray, got {type(item)}")

            # Resize to 224x224 if needed
            if arr.shape[0] != self.img_size or arr.shape[1] != self.img_size:
                pil_tmp = Image.fromarray((np.clip(arr, 0.0, 1.0) * 255).astype(np.uint8))
                pil_tmp = pil_tmp.resize((self.img_size, self.img_size), Image.Resampling.BILINEAR)
                arr = np.array(pil_tmp, dtype=np.float32) / 255.0

            # Normalize with ImageNet mean and std
            norm_arr = (arr - self.mean) / self.std
            # Transpose to [3, H, W]
            tensor_arr = np.transpose(norm_arr, (2, 0, 1))
            img_list.append(tensor_arr)

        stacked = np.stack(img_list, axis=0)
        return torch.from_numpy(stacked).to(self.device, dtype=torch.float32)

    def predict_proba(self, images: Union[Image.Image, np.ndarray, List[Any], torch.Tensor], batch_size: int = 64) -> np.ndarray:
        """
        Computes 5-class probability distributions for input batch.
        Guaranteed to output shape [N, 5], range [0.0, 1.0], and row sum 1.0.
        Compatible with LIME `classifier_fn` and SHAP `predict_fn`.
        """
        # If passed 4D numpy array [N, H, W, 3] or [N, 3, H, W]
        if isinstance(images, np.ndarray) and images.ndim == 4:
            if images.shape[-1] == 3:
                # [N, H, W, 3]
                images = [images[i] for i in range(images.shape[0])]

        tensor_inputs = self.preprocess_input(images)
        total_samples = tensor_inputs.shape[0]
        all_probs_batches = []

        with torch.no_grad():
            for start_idx in range(0, total_samples, batch_size):
                batch = tensor_inputs[start_idx:start_idx + batch_size]
                feat = self.features(batch)
                pooled = torch.flatten(self.avgpool(feat), 1)

                if self.mode == "canonical":
                    logits = self.canonical_head(pooled)
                    probs = F.softmax(logits, dim=-1).cpu().numpy()
                else:
                    # Average softmax probabilities across all 25 checkpoints
                    head_probs = []
                    for head in self.heads.values():
                        h_logits = head(pooled)
                        h_p = F.softmax(h_logits, dim=-1).cpu().numpy()
                        head_probs.append(h_p)
                    probs = np.mean(head_probs, axis=0)

                all_probs_batches.append(probs)

        concatenated = np.concatenate(all_probs_batches, axis=0)
        # Numerical safeguarding
        concatenated = np.clip(concatenated, 0.0, 1.0)
        row_sums = concatenated.sum(axis=-1, keepdims=True)
        concatenated = concatenated / np.where(row_sums > 0, row_sums, 1.0)
        return concatenated.astype(np.float32)

    def predict_logits(self, images: Union[Image.Image, np.ndarray, List[Any], torch.Tensor], batch_size: int = 64) -> np.ndarray:
        """Computes raw model logits [N, 5]."""
        tensor_inputs = self.preprocess_input(images)
        total_samples = tensor_inputs.shape[0]
        all_logits_batches = []

        with torch.no_grad():
            for start_idx in range(0, total_samples, batch_size):
                batch = tensor_inputs[start_idx:start_idx + batch_size]
                feat = self.features(batch)
                pooled = torch.flatten(self.avgpool(feat), 1)

                if self.mode == "canonical":
                    logits = self.canonical_head(pooled).cpu().numpy()
                else:
                    head_logits = [head(pooled).cpu().numpy() for head in self.heads.values()]
                    logits = np.mean(head_logits, axis=0)

                all_logits_batches.append(logits)

        return np.concatenate(all_logits_batches, axis=0).astype(np.float32)

    def predict_single(self, image: Union[Image.Image, np.ndarray]) -> Dict[str, Any]:
        """Convenience method returning rich dictionary for a single image."""
        probs = self.predict_proba(image)[0]
        pred_idx = int(np.argmax(probs))
        pred_class = CLASS5_LABELS[pred_idx]
        confidence = float(probs[pred_idx])
        malignant_risk = float(probs[2] + probs[3] + probs[4])

        return {
            "predicted_class": pred_class,
            "predicted_idx": pred_idx,
            "confidence": confidence,
            "probabilities": {
                "normal": float(probs[0]),
                "benign": float(probs[1]),
                "osteosarcoma": float(probs[2]),
                "ewing": float(probs[3]),
                "chondrosarcoma": float(probs[4])
            },
            "secondary_malignant_risk": malignant_risk,
            "regulatory_status": "INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY"
        }

    def create_randomized_copy(self, seed: int = 42) -> "Investigational5ClassModelWrapper":
        """
        Creates a copy of this wrapper with randomized classification head weights
        for the Adebayo et al. model-randomization sanity test.
        """
        torch.manual_seed(seed)
        wrapper_copy = copy.deepcopy(self)

        # Randomize canonical head
        nn.init.xavier_uniform_(wrapper_copy.canonical_head.fc.weight)
        nn.init.zeros_(wrapper_copy.canonical_head.fc.bias)

        # Randomize all heads
        for head in wrapper_copy.heads.values():
            nn.init.xavier_uniform_(head.fc.weight)
            nn.init.zeros_(head.fc.bias)

        return wrapper_copy
