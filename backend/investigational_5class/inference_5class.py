"""
OsteoXAI Phase 36: Investigational 5-Class Vision Inference Engine
Standalone, isolated inference engine executing the 25-checkpoint EfficientNet-B0 soft-voting ensemble:
- Seeds: [42, 1337, 2026, 2027, 2028]
- Folds: [0, 1, 2, 3, 4]
- Total Checkpoints: 25

MANDATORY REGULATORY AND MEDICAL SAFETY NOTICE:
- Research and Investigational prototype only. NOT FOR CLINICAL DIAGNOSTIC USE.
- Secondary Risk: "SECONDARY RESEARCH RISK AGGREGATION" = P(Osteosarcoma) + P(Ewing) + P(Chondrosarcoma).
- XAI Engine: Standard Grad-CAM via backend/investigational_5class/xai_gradcam.py.
- Saliency Terminology: "MODEL ATTENTION / MODEL-ASSOCIATED IMAGE REGION" (Not an anatomical tumor segmentation).
- Completely isolated from production 3-class backend/server.py and locked test set.
"""

import os
import sys
import io
import json
import base64
import hashlib
from typing import Optional, Dict, Any, Union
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

# Taxonomy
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


def compute_sha256(filepath: str) -> str:
    """Computes SHA-256 hex digest of file."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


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


class ModelWrapper(nn.Module):
    """Wraps shared backbone features and an individual head for Grad-CAM autograd tracking."""
    def __init__(self, features: nn.Module, avgpool: nn.Module, head: nn.Module):
        super().__init__()
        self.features = features
        self.avgpool = avgpool
        self.head = head

    def forward(self, x):
        feat = self.features(x)
        pooled = torch.flatten(self.avgpool(feat), 1)
        return self.head(pooled)


class Investigational5ClassEnsemble:
    """
    Production-isolated inference engine for the 5-seed x 5-fold EfficientNet-B0 ensemble.
    Loads all 25 checkpoints in memory once at startup, executes deterministic CPU inference,
    and exposes canonical and ensemble Grad-CAM explainability.
    """
    def __init__(self, weights_dir: Optional[str] = None, backbone_weights_path: Optional[str] = None):
        if weights_dir is None:
            deep_dir = os.path.join(PROJECT_ROOT, "outputs", "phase31", "checkpoints", "ensemble_deep")
            if os.path.exists(deep_dir) and len([f for f in os.listdir(deep_dir) if f.endswith(".pth")]) >= 25:
                weights_dir = deep_dir
            else:
                weights_dir = os.path.join(PROJECT_ROOT, "outputs", "phase31", "checkpoints", "ensemble")

        if backbone_weights_path is None:
            backbone_weights_path = os.path.join(PROJECT_ROOT, "backend", "weights", "bone_tumor_efficientnet.pth")

        self.weights_dir = weights_dir
        self.backbone_weights_path = backbone_weights_path
        self.device = torch.device("cpu")

        # 1. Load shared fine-tuned EfficientNet-B0 backbone feature extractor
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

        # 2. Load all 25 frozen checkpoints
        self.heads: Dict[tuple[int, int], nn.Module] = {}
        self.manifest: list[dict[str, Any]] = []

        for seed in SEEDS:
            for fold in FOLDS:
                ckpt_filename = f"cnn_seed{seed}_fold{fold}.pth"
                ckpt_path = os.path.join(weights_dir, ckpt_filename)

                if not os.path.exists(ckpt_path):
                    raise FileNotFoundError(f"Missing required ensemble checkpoint: {ckpt_path}")

                sha = compute_sha256(ckpt_path)
                ckpt = torch.load(ckpt_path, map_location=self.device, weights_only=False)

                if "classifier.weight" in ckpt.get("state_dict", {}):
                    head = DeepNonlinearHead5Class(in_features=1280, num_classes=5)
                    arch = "EfficientNet-B0 + DeepNonlinearHead5Class (1280 -> 512 -> 256 -> 5)"
                else:
                    head = BoneTumorHead5Class(in_features=1280, num_classes=5, dropout_p=0.0)
                    arch = "EfficientNet-B0 + BoneTumorHead5Class"

                head.load_state_dict(ckpt["state_dict"])
                head.to(self.device).eval()

                self.heads[(seed, fold)] = head
                self.manifest.append({
                    "seed": seed,
                    "fold": fold,
                    "checkpoint_filename": ckpt_filename,
                    "sha256": sha,
                    "architecture": arch,
                    "in_features": 1280,
                    "num_classes": 5
                })

        assert len(self.heads) == 25, f"Expected exactly 25 checkpoints, loaded {len(self.heads)}"

        # 3. Initialize Grad-CAM engines using the frozen authoritative implementation
        from backend.investigational_5class.xai_gradcam import CorrectedGradCAM, EnsembleGradCAM

        # Wrap seed fold-0 heads for XAI
        self.seed_wrappers = {
            s: ModelWrapper(self.features, self.avgpool, self.heads[(s, 0)]) for s in SEEDS
        }
        self.canonical_explainer = CorrectedGradCAM(self.seed_wrappers[42], self.target_layer)
        self.ensemble_explainer = EnsembleGradCAM(self.seed_wrappers)

        # 4. Standard validation/inference preprocessing
        self.transform = T.Compose([
            T.Resize((224, 224), interpolation=T.InterpolationMode.BILINEAR),
            T.ToTensor(),
            T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])

    def preprocess(self, pil_image: Image.Image, preserve_aspect: bool = False) -> torch.Tensor:
        """
        Applies canonical preprocessing matching the 25-checkpoint ensemble training distribution:
        Direct bilinear interpolation to (224, 224) followed by ImageNet normalization.
        Preserves natural anatomical geometry for standard medical radiographs (AR 0.40 - 2.50).
        Letterbox padding is only applied for extreme non-anatomical banners (AR > 2.8 or AR < 0.35)
        when preserve_aspect is explicitly enabled.
        """
        rgb_img = pil_image.convert("RGB")
        w, h = rgb_img.size
        ar = w / float(h)
        if preserve_aspect and (ar > 2.8 or ar < 0.35):
            scale = 224.0 / max(w, h)
            nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
            resized = rgb_img.resize((nw, nh), Image.Resampling.BILINEAR)
            padded = Image.new("RGB", (224, 224), (0, 0, 0))
            padded.paste(resized, ((224 - nw) // 2, (224 - nh) // 2))
            rgb_img = padded
        return self.transform(rgb_img).unsqueeze(0).to(self.device)

    def predict(self, pil_image: Image.Image) -> dict:
        """
        Executes ensemble inference across all 25 frozen checkpoints.

        Returns:
            Dictionary containing 5-class probabilities, predicted class,
            secondary malignant risk, and mandatory research disclaimers.
        """
        input_t = self.preprocess(pil_image)

        with torch.no_grad():
            feat = self.features(input_t)
            pooled = torch.flatten(self.avgpool(feat), 1)

            all_probs = []
            for (seed, fold), head in self.heads.items():
                logits = head(pooled)
                probs = F.softmax(logits, dim=-1).cpu().numpy()[0]
                all_probs.append(probs)

            # Soft-voting probability averaging across all 25 checkpoints
            ensemble_probs = np.mean(all_probs, axis=0)

        # Numerical validation
        assert len(ensemble_probs) == 5, "Ensemble must output exactly 5 class probabilities"
        assert np.all(ensemble_probs >= 0.0) and np.all(ensemble_probs <= 1.0), "Probabilities must be in [0, 1]"
        prob_sum = float(np.sum(ensemble_probs))
        assert abs(prob_sum - 1.0) < 1e-4, f"Probabilities must sum to 1.0 (got {prob_sum})"

        pred_idx = int(np.argmax(ensemble_probs))
        pred_class = CLASS5_LABELS[pred_idx]
        confidence = float(ensemble_probs[pred_idx])

        # Secondary research risk aggregation: Osteosarcoma(2) + Ewing(3) + Chondrosarcoma(4)
        malignant_risk = float(ensemble_probs[2] + ensemble_probs[3] + ensemble_probs[4])

        probabilities_dict = {
            "normal": float(ensemble_probs[0]),
            "benign": float(ensemble_probs[1]),
            "osteosarcoma": float(ensemble_probs[2]),
            "ewing": float(ensemble_probs[3]),
            "chondrosarcoma": float(ensemble_probs[4])
        }

        return {
            "research_only": True,
            "predicted_class": pred_class,
            "predicted_class_index": pred_idx,
            "confidence": confidence,
            "probabilities": probabilities_dict,
            "malignant_risk_research": malignant_risk,
            "secondary_risk_label": "SECONDARY RESEARCH RISK AGGREGATION",
            "ensemble_metadata": {
                "models_evaluated": 25,
                "seeds": SEEDS,
                "folds": FOLDS,
                "aggregation_method": "Arithmetic Softmax Probability Averaging Across 25 Checkpoints"
            },
            "disclaimer": "Research prototype only. This output is not a clinical diagnosis and must not be used as a substitute for professional medical evaluation."
        }

    def explain(
        self,
        pil_image: Image.Image,
        target_class: Optional[Union[str, int]] = None,
        mode: str = "seed42",
        colormap: str = "jet",
        alpha: float = 0.55,
        include_overlay: bool = True
    ) -> dict:
        """
        Generates authoritative Grad-CAM visual explanation using xai_gradcam.py.

        Args:
            pil_image: Input radiograph.
            target_class: Class label (str) or index (0..4). If None, targets predicted class.
            mode: 'seed42' (Mode A: canonical seed 42) or 'ensemble' (Mode B: 5-seed spatial mean and std).
            colormap: Matplotlib colormap name for heatmap colorization.
            alpha: Heatmap blend opacity [0.0, 1.0].
            include_overlay: Whether to return base64-encoded PNG overlay image.

        Returns:
            Dictionary containing heatmap metadata, statistics, zero-variance status,
            and optional base64 overlay image.
        """
        # 1. Resolve Target Class
        if target_class is None:
            pred_res = self.predict(pil_image)
            target_c_idx = pred_res["predicted_class_index"]
            target_c_name = pred_res["predicted_class"]
        elif isinstance(target_class, int):
            if target_class < 0 or target_class >= NUM_CLASSES:
                raise ValueError(f"Target class index {target_class} out of range (0..4)")
            target_c_idx = target_class
            target_c_name = CLASS5_LABELS[target_c_idx]
        elif isinstance(target_class, str):
            clean_name = target_class.strip().upper()
            if clean_name in CLASS5_TO_IDX:
                target_c_idx = CLASS5_TO_IDX[clean_name]
                target_c_name = clean_name
            elif clean_name.isdigit() and 0 <= int(clean_name) < NUM_CLASSES:
                target_c_idx = int(clean_name)
                target_c_name = CLASS5_LABELS[target_c_idx]
            else:
                raise ValueError(f"Invalid target_class '{target_class}'. Must be one of: {CLASS5_LABELS} or integer 0-4")
        else:
            raise ValueError(f"Unsupported target_class type: {type(target_class)}")

        # 2. Normalize Mode
        clean_mode = mode.strip().lower()
        if clean_mode in ["seed42", "mode_a", "canonical"]:
            actual_mode = "seed42"
        elif clean_mode in ["ensemble", "mode_b", "5seed"]:
            actual_mode = "ensemble"
        else:
            raise ValueError(f"Invalid mode '{mode}'. Must be 'seed42' (Mode A) or 'ensemble' (Mode B)")

        input_t = self.preprocess(pil_image)
        raw_w, raw_h = pil_image.size

        from backend.investigational_5class.xai_gradcam import CorrectedGradCAM

        # 3. Generate CAM registered to original radiograph dimensions
        if actual_mode == "seed42":
            res_cam = self.canonical_explainer.generate(input_t, target_class=target_c_idx, orig_size=(raw_h, raw_w))
            cam_array = res_cam["heatmap"]
            is_zero_var = bool(res_cam["is_zero_variance"])
            is_diffuse = bool(res_cam.get("is_diffuse", False))
            diffuse_notice = res_cam.get("diffuse_notice", "")
            seed_count = 1
            mode_details = {
                "canonical_seed": 42,
                "fold": 0
            }
        else:
            res_cam = self.ensemble_explainer.generate_ensemble(input_t, target_class=target_c_idx, orig_size=(raw_h, raw_w))
            cam_array = res_cam["cam_mean"]
            cam_std = res_cam["cam_std"]
            is_zero_var = bool(np.std(cam_array) < 1e-7 or (np.max(cam_array) - np.min(cam_array)) < 1e-7)
            is_diffuse = bool(res_cam.get("is_diffuse", False))
            diffuse_notice = res_cam.get("diffuse_notice", "")
            seed_count = len(SEEDS)
            mode_details = {
                "spatial_std_mean": float(np.mean(cam_std)),
                "spatial_std_max": float(np.max(cam_std)),
                "inter_seed_correlation": float(res_cam["inter_seed_correlation"]),
                "inter_seed_iou_top20": float(res_cam["inter_seed_iou_top20"])
            }

        cam_stats = {
            "min": float(np.min(cam_array)),
            "max": float(np.max(cam_array)),
            "mean": float(np.mean(cam_array)),
            "std": float(np.std(cam_array))
        }

        # 4. Optional Base64 Overlay on registered original image
        b64_overlay = None
        if include_overlay and not is_zero_var:
            raw_vis = np.array(pil_image.convert("RGB"))
            overlay_np = CorrectedGradCAM.create_overlay(raw_vis, cam_array, colormap=colormap, alpha=alpha)
            buf = io.BytesIO()
            Image.fromarray(overlay_np).save(buf, format="PNG")
            b64_overlay = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")

        return {
            "research_only": True,
            "disclaimer": "Model attention visualization; not tumor segmentation or anatomical ground truth.",
            "warning": "Research prototype only. This output is not a clinical diagnosis and must not be used as a substitute for professional medical evaluation.",
            "method": "Standard Grad-CAM (Selvaraju et al., ICCV 2017)",
            "target_layer": "model.features[8]",
            "mode": actual_mode,
            "target_class": target_c_name,
            "target_class_index": target_c_idx,
            "cam_width": raw_w,
            "cam_height": raw_h,
            "cam_statistics": cam_stats,
            "is_zero_variance": is_zero_var,
            "is_diffuse": is_diffuse,
            "diffuse_notice": diffuse_notice,
            "seed_count": seed_count,
            "mode_details": mode_details,
            "overlay_base64_png": b64_overlay,
            "terminology": "MODEL ATTENTION / MODEL-ASSOCIATED IMAGE REGION"
        }
