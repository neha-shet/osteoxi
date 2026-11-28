"""
OsteoXAI Phase 33: Canonical Reference XAI Implementations
Provides:
1. StandardGradCAM: Mathematical baseline (Selvaraju et al., ICCV 2017)
2. CorrectedGradCAMPlusPlus: Higher-order gradient formulation (Chattopadhay et al., WACV 2018)
   without destructive spatial over-smoothing.
3. Multi-layer hook support: features[5], features[6], features[7], features[8].
4. Strict medical language: "MODEL ATTENTION / MODEL-ASSOCIATED IMAGE REGION".
"""

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image
import matplotlib.pyplot as plt


class BaseCAM:
    """Base class managing hooks, activation extraction, and gradient extraction."""
    def __init__(self, model: nn.Module, target_layer: nn.Module):
        self.model = model
        self.target_layer = target_layer
        self.activations = None
        self.gradients = None
        self.handles = []
        self._register_hooks()

    def _register_hooks(self):
        self.remove_hooks()

        def forward_hook(module, inp, out):
            self.activations = out

        def backward_hook(module, grad_in, grad_out):
            self.gradients = grad_out[0]

        self.handles.append(self.target_layer.register_forward_hook(forward_hook))
        self.handles.append(self.target_layer.register_full_backward_hook(backward_hook))

    def remove_hooks(self):
        for h in self.handles:
            h.remove()
        self.handles = []

    def _normalize(self, cam: torch.Tensor) -> torch.Tensor:
        c_min = cam.amin(dim=(2, 3), keepdim=True)
        c_max = cam.amax(dim=(2, 3), keepdim=True)
        diff = c_max - c_min
        return torch.where(diff > 1e-7, (cam - c_min) / (diff + 1e-7), torch.zeros_like(cam))

    @staticmethod
    def colorize_heatmap(cam: np.ndarray, colormap: str = 'jet') -> np.ndarray:
        try:
            import matplotlib
            cmap = matplotlib.colormaps[colormap]
        except Exception:
            cmap = plt.get_cmap(colormap)

        norm_cam = np.clip(cam, 0.0, 1.0)
        colored = cmap(norm_cam)[:, :, :3]
        return (colored * 255).astype(np.uint8)

    @staticmethod
    def create_overlay(orig_image: np.ndarray, cam: np.ndarray, colormap: str = 'jet', alpha: float = 0.55) -> np.ndarray:
        if orig_image.ndim == 2:
            base_rgb = np.stack([orig_image] * 3, axis=-1)
        elif orig_image.ndim == 3 and orig_image.shape[2] == 1:
            base_rgb = np.repeat(orig_image, 3, axis=2)
        else:
            base_rgb = orig_image[:, :, :3].copy()

        if base_rgb.max() > 1.0:
            base_rgb = base_rgb / 255.0

        colored = BaseCAM.colorize_heatmap(cam, colormap=colormap).astype(np.float32) / 255.0
        overlay = (1.0 - alpha) * base_rgb + alpha * colored
        return (np.clip(overlay, 0.0, 1.0) * 255).astype(np.uint8)


class StandardGradCAM(BaseCAM):
    """
    Reference Standard Grad-CAM:
    w_k^c = (1/Z) * sum_{i,j} (d Y^c / d A_{k,i,j})
    L^c = ReLU( sum_k w_k^c * A_k )
    """
    def generate(self, input_tensor: torch.Tensor, target_class: int | None = None, orig_size: tuple | None = None) -> dict:
        self.model.eval()
        self.model.zero_grad()

        if not input_tensor.requires_grad:
            input_tensor = input_tensor.clone().detach().requires_grad_(True)

        logits = self.model(input_tensor)
        if logits.ndim == 1:
            logits = logits.unsqueeze(0)

        if target_class is None:
            target_class = int(torch.argmax(logits, dim=1).item())

        score = logits[0, target_class]
        score.backward(retain_graph=False)

        A = self.activations  # [1, C, H, W]
        g = self.gradients    # [1, C, H, W]

        if A is None or g is None:
            raise RuntimeError("Failed to capture activations or gradients.")

        # Standard Grad-CAM weights: global spatial average of gradients
        w = torch.mean(g, dim=(2, 3), keepdim=True)  # [1, C, 1, 1]
        cam = torch.sum(w * A, dim=1, keepdim=True)   # [1, 1, H, W]
        cam = F.relu(cam)
        cam_norm = self._normalize(cam)

        # Upsample to original image resolution
        target_h, target_w = orig_size if orig_size is not None else (input_tensor.shape[2], input_tensor.shape[3])
        cam_resized = F.interpolate(cam_norm, size=(target_h, target_w), mode='bilinear', align_corners=False)
        cam_np = cam_resized[0, 0].detach().cpu().numpy()

        probs = F.softmax(logits, dim=1).detach().cpu().numpy()[0]
        raw_logits = logits.detach().cpu().numpy()[0]

        return {
            "heatmap": np.clip(cam_np, 0.0, 1.0),
            "target_class": target_class,
            "logits": raw_logits,
            "probabilities": probs,
            "weights": w.detach().cpu().numpy()[0, :, 0, 0],
            "gradient_norm": float(torch.norm(g).item()),
            "activation_norm": float(torch.norm(A).item())
        }


class CorrectedGradCAMPlusPlus(BaseCAM):
    """
    Corrected Grad-CAM++:
    Computes exact pixel-wise alpha weights using 2nd and 3rd order gradients.
    Unlike legacy implementation, does NOT apply aggressive low-pass blur
    that smears out high-frequency spatial specificity.
    """
    def generate(self, input_tensor: torch.Tensor, target_class: int | None = None, orig_size: tuple | None = None) -> dict:
        self.model.eval()
        self.model.zero_grad()

        if not input_tensor.requires_grad:
            input_tensor = input_tensor.clone().detach().requires_grad_(True)

        logits = self.model(input_tensor)
        if logits.ndim == 1:
            logits = logits.unsqueeze(0)

        if target_class is None:
            target_class = int(torch.argmax(logits, dim=1).item())

        score = logits[0, target_class]
        score.backward(retain_graph=False)

        A = self.activations  # [1, C, H, W]
        g = self.gradients    # [1, C, H, W]

        if A is None or g is None:
            raise RuntimeError("Failed to capture activations or gradients.")

        # Higher-order derivatives formulation
        g_2 = g.pow(2)
        g_3 = g.pow(3)
        sum_A = torch.sum(A, dim=(2, 3), keepdim=True)
        denom = 2.0 * g_2 + sum_A * g_3
        eps = 1e-7
        denom = torch.where(denom != 0.0, denom, torch.full_like(denom, eps))
        alpha = g_2 / denom

        # Grad-CAM++ weights: alpha * positive gradients
        relu_g = F.relu(g)
        w_pp = torch.sum(alpha * relu_g, dim=(2, 3), keepdim=True)
        cam = torch.sum(w_pp * A, dim=1, keepdim=True)
        cam = F.relu(cam)
        cam_norm = self._normalize(cam)

        # Upsample to target size with bilinear interpolation
        target_h, target_w = orig_size if orig_size is not None else (input_tensor.shape[2], input_tensor.shape[3])
        cam_resized = F.interpolate(cam_norm, size=(target_h, target_w), mode='bilinear', align_corners=False)
        cam_np = cam_resized[0, 0].detach().cpu().numpy()

        probs = F.softmax(logits, dim=1).detach().cpu().numpy()[0]
        raw_logits = logits.detach().cpu().numpy()[0]

        return {
            "heatmap": np.clip(cam_np, 0.0, 1.0),
            "target_class": target_class,
            "logits": raw_logits,
            "probabilities": probs,
            "weights": w_pp.detach().cpu().numpy()[0, :, 0, 0],
            "gradient_norm": float(torch.norm(g).item()),
            "activation_norm": float(torch.norm(A).item())
        }
