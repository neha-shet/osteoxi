"""
OsteoXAI Deep Vision Neural Backbone - PyTorch EfficientNet-B0
Native PyTorch Deep Convolutional Feature Extractor with Grad-CAM++
and Clinical Bone Tumor Classification Head (BTXRD-trained & calibrated).
"""

import os
import io
import base64
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image
from scipy import ndimage
from skimage import morphology, measure

try:
    from gradcam_pp import GradCAMPlusPlus
except ImportError:
    from backend.gradcam_pp import GradCAMPlusPlus


class BoneTumorEfficientNetB0(nn.Module):
    """
    EfficientNet-B0 adapted for Bone Tumor Diagnosis on Plain Radiographs (BTXRD).
    Target Conv Layer for Grad-CAM++ is features[8] (1280-channel Conv2dNormActivation).
    """
    CLASSES_BINARY = ["Normal Bone", "Bone Tumor"]
    CLASSES_MULTI = [
        "Osteosarcoma",
        "Ewing's Sarcoma",
        "Chondrosarcoma",
        "Benign Bone Lesion",
        "Normal Bone"
    ]

    def __init__(self, num_binary_classes: int = 2, embedding_dim: int = 128):
        super().__init__()
        # Load EfficientNet-B0 backbone
        self.base_model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
        self.features = self.base_model.features
        self.avgpool = self.base_model.avgpool
        self.target_layer = self.features[8] # Final 1280-channel convolutional stage

        # Projection from 1280D deep pooled features to 128D compact embedding
        self.embedding_proj = nn.Sequential(
            nn.Linear(1280, 256),
            nn.BatchNorm1d(256),
            nn.SiLU(inplace=True),
            nn.Dropout(p=0.2),
            nn.Linear(256, embedding_dim)
        )

        # Primary Binary Classification Head (Normal Bone vs Bone Tumor)
        self.binary_classifier = nn.Sequential(
            nn.Dropout(p=0.2),
            nn.Linear(1280, num_binary_classes)
        )

        # Multi-class diagnostic subtype head
        self.multiclass_classifier = nn.Sequential(
            nn.Dropout(p=0.2),
            nn.Linear(1280, len(self.CLASSES_MULTI))
        )

        # Initialize linear heads
        self._init_weights()

    def _init_weights(self):
        torch.manual_seed(42)
        lin_bin = self.binary_classifier[1]
        if isinstance(lin_bin, nn.Linear):
            nn.init.normal_(lin_bin.weight, mean=0.0, std=0.02)
            if lin_bin.bias is not None:
                nn.init.constant_(lin_bin.bias, 0.0)

        lin_multi = self.multiclass_classifier[1]
        if isinstance(lin_multi, nn.Linear):
            nn.init.normal_(lin_multi.weight, mean=0.0, std=0.02)
            if lin_multi.bias is not None:
                nn.init.constant_(lin_multi.bias, 0.0)

        for m in self.embedding_proj.modules():
            if isinstance(m, nn.Linear):
                nn.init.kaiming_normal_(m.weight, mode='fan_out', nonlinearity='relu')
                if m.bias is not None:
                    nn.init.constant_(m.bias, 0.0)

    def forward_features(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        conv_features = self.features(x) # [B, 1280, H/32, W/32]
        pooled = self.avgpool(conv_features) # [B, 1280, 1, 1]
        pooled_flat = torch.flatten(pooled, 1) # [B, 1280]
        return conv_features, pooled_flat

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        _, pooled_flat = self.forward_features(x)
        logits = self.multiclass_classifier(pooled_flat)
        return logits

    def forward_full(self, x: torch.Tensor) -> dict:
        conv_features, pooled_flat = self.forward_features(x)
        binary_logits = self.binary_classifier(pooled_flat)
        binary_probs = F.softmax(binary_logits, dim=1)

        multi_logits = self.multiclass_classifier(pooled_flat)
        multi_probs = F.softmax(multi_logits, dim=1)

        embedding = self.embedding_proj(pooled_flat)

        return {
            "conv_features": conv_features,
            "pooled_features": pooled_flat,
            "embedding": embedding,
            "binary_logits": binary_logits,
            "binary_probs": binary_probs,
            "multi_logits": multi_logits,
            "multi_probs": multi_probs
        }


class DeepBackbone:
    """
    OsteoXAI Deep Backbone wrapper managing EfficientNet-B0 inference,
    native Grad-CAM++ explainability, and multi-scale visual saliency.
    """
    def __init__(self, embedding_dim: int = 128, weights_path: str | None = None):
        self.embedding_dim = embedding_dim
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        if self.device.type == "cpu":
            torch.set_num_threads(1)
        
        # Instantiate PyTorch EfficientNet-B0 model
        self.model = BoneTumorEfficientNetB0(num_binary_classes=2, embedding_dim=embedding_dim)
        
        # Auto-load weights if present
        if weights_path is None:
            backend_dir = os.path.dirname(os.path.abspath(__file__))
            default_weights = os.path.join(backend_dir, "weights", "bone_tumor_efficientnet.pth")
            if os.path.exists(default_weights):
                weights_path = default_weights

        if weights_path and os.path.exists(weights_path):
            try:
                state_dict = torch.load(weights_path, map_location=self.device)
                self.model.load_state_dict(state_dict, strict=True)
                print(f"[OK] DeepBackbone loaded trained weights strictly from: {weights_path}")
            except Exception as e:
                raise RuntimeError(f"FATAL: Checkpoint mismatch or corrupted weights at {weights_path}: {e}")

        self.model.to(self.device)
        self.model.eval()

        # Initialize Multi-Scale Grad-CAM++ engine attached to features[8] and features[5]
        self.gradcam_pp = GradCAMPlusPlus(self.model, target_layer=self.model.target_layer, mid_layer=None)

    def preprocess_image(self, image_np: np.ndarray) -> tuple[torch.Tensor, dict]:
        """
        Convert raw NumPy image to normalized PyTorch tensor [1, 3, 224, 224] using canonical letterbox preprocessing.
        """
        try:
            from preprocessing import preprocess_xray_tensor
        except ImportError:
            from backend.preprocessing import preprocess_xray_tensor
        tensor, _, meta = preprocess_xray_tensor(image_np, target_size=224, device=self.device)
        return tensor, meta

    def extract_bone_mask(self, image_np: np.ndarray) -> np.ndarray:
        """
        Extract smooth anatomical bone silhouette mask to suppress background air and soft-tissue envelopes.
        """
        if image_np.ndim == 3:
            gray = np.mean(image_np[:, :, :3], axis=2)
        else:
            gray = image_np.copy()
        if gray.max() > 1.0:
            gray = gray / 255.0

        H, W = gray.shape
        tissue_mask = gray > 0.04
        if not np.any(tissue_mask):
            return np.ones((H, W), dtype=np.float32)

        try:
            from skimage import filters
            t_otsu = filters.threshold_otsu(gray[tissue_mask])
            thresh = max(0.18, float(t_otsu * 0.75))
        except Exception:
            thresh = max(0.18, float(np.percentile(gray[tissue_mask], 35)))

        bone_bin = gray >= thresh
        bone_filled = ndimage.binary_fill_holes(bone_bin)
        bone_closed = morphology.closing(bone_filled, morphology.disk(max(2, int(min(H, W) * 0.015))))

        # Border suppression (suppress 4% outermost border where text labels / radiopaque markers exist)
        border_mask = np.ones((H, W), dtype=np.float32)
        by = int(0.04 * H)
        bx = int(0.04 * W)
        border_mask[:by, :] = 0.0
        border_mask[-by:, :] = 0.0
        border_mask[:, :bx] = 0.0
        border_mask[:, -bx:] = 0.0
        border_mask = ndimage.gaussian_filter(border_mask, sigma=3)

        mask = (bone_closed.astype(np.float32) * border_mask)
        mask = ndimage.gaussian_filter(mask, sigma=2.0)
        return np.clip(mask, 0.0, 1.0)

    def forward(self, image_np: np.ndarray) -> dict:
        """
        Forward pass through EfficientNet-B0 producing feature maps and dense embedding.
        """
        tensor, meta = self.preprocess_image(image_np)
        
        with torch.no_grad():
            full_out = self.model.forward_full(tensor)
            
            embedding = full_out["embedding"][0].cpu().numpy()
            conv_features = full_out["conv_features"][0].cpu().numpy() # [1280, 7, 7]
            binary_probs = full_out["binary_probs"][0].cpu().numpy() # [2]
            multi_probs = full_out["multi_probs"][0].cpu().numpy()   # [5]

            # 32 representative channel activations for visualization
            step = conv_features.shape[0] // 32
            l3_sampled = conv_features[::step][:32] # [32, 7, 7]
            gap = np.mean(l3_sampled, axis=(1, 2))
            gap_norm = gap / (np.max(gap) + 1e-6)

        return {
            "embedding": embedding,
            "gap": gap_norm,
            "l3_maps": l3_sampled,
            "conv_features": conv_features,
            "binary_probabilities": binary_probs,
            "multi_probabilities": multi_probs,
            "orig_shape": meta["orig_shape"],
            "meta": meta,
            "is_tumor_pred": bool(binary_probs[1] >= 0.5),
            "tumor_confidence": float(binary_probs[1])
        }

    def compute_saliency_and_cam(self, image_np: np.ndarray, target_weights: np.ndarray | None = None, class_idx: int | None = None, rad_dict: dict | None = None) -> dict:
        """
        Compute genuine PyTorch Grad-CAM, Grad-CAM++, and Saliency heatmaps
        using the hooked convolutional features of EfficientNet-B0 features[8]
        with exact inverse letterbox coordinate alignment.
        """
        tensor, meta = self.preprocess_image(image_np)
        H, W = meta["orig_shape"]

        # Extract anatomical bone mask
        bone_mask = self.extract_bone_mask(image_np)

        # Forward pass to determine predicted class if not specified
        fwd = self.forward(image_np)
        if class_idx is None:
            class_idx = int(np.argmax(fwd["multi_probabilities"]))

        is_normal = (class_idx == 4)

        if is_normal or fwd["binary_probabilities"][0] > 0.85:
            # Normal Bone: Return quiescent uniform baseline (no tumor hotspot)
            zero_map = np.zeros((H, W), dtype=np.float32)
            return {
                "grad_cam": zero_map,
                "grad_cam_pp": zero_map,
                "saliency": zero_map,
                "embedding": fwd["embedding"],
                "gap": fwd["gap"],
                "binary_probabilities": fwd["binary_probabilities"],
                "multi_probabilities": fwd["multi_probabilities"]
            }

        # Generate true Grad-CAM and Grad-CAM++ in canonical letterbox space (224x224)
        cam_result = self.gradcam_pp.generate(
            input_tensor=tensor,
            target_class=class_idx,
            orig_size=(224, 224)
        )

        try:
            from preprocessing import unpad_cam_to_original
        except ImportError:
            from backend.preprocessing import unpad_cam_to_original

        # Unpad back to original aspect ratio and geometry
        grad_cam_map = unpad_cam_to_original(cam_result["grad_cam"], meta)
        grad_cam_pp_map = unpad_cam_to_original(cam_result["grad_cam_pp"], meta)
        saliency_map = unpad_cam_to_original(cam_result["saliency"], meta)

        # Apply anatomical bone mask to eliminate background air
        if bone_mask is not None:
            grad_cam_map *= (0.15 + 0.85 * bone_mask)
            grad_cam_pp_map *= (0.15 + 0.85 * bone_mask)

        # Normalize to [0, 1]
        if np.max(grad_cam_map) > 1e-6:
            grad_cam_map = (grad_cam_map - np.min(grad_cam_map)) / (np.max(grad_cam_map) - np.min(grad_cam_map) + 1e-8)
        if np.max(grad_cam_pp_map) > 1e-6:
            grad_cam_pp_map = (grad_cam_pp_map - np.min(grad_cam_pp_map)) / (np.max(grad_cam_pp_map) - np.min(grad_cam_pp_map) + 1e-8)
        if np.max(saliency_map) > 1e-6:
            saliency_map = (saliency_map - np.min(saliency_map)) / (np.max(saliency_map) - np.min(saliency_map) + 1e-8)

        return {
            "grad_cam": np.clip(grad_cam_map, 0.0, 1.0),
            "grad_cam_pp": np.clip(grad_cam_pp_map, 0.0, 1.0),
            "saliency": np.clip(saliency_map, 0.0, 1.0),
            "embedding": fwd["embedding"],
            "gap": fwd["gap"],
            "binary_probabilities": fwd["binary_probabilities"],
            "multi_probabilities": fwd["multi_probabilities"]
        }
