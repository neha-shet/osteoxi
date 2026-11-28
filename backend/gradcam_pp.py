"""
================================================================================
STATUS: DEPRECATED / NOT AUTHORITATIVE (PHASE 33/34 REGRESSION AUDIT)
================================================================================
NOTICE: This legacy Grad-CAM++ implementation is DEPRECATED and NOT AUTHORITATIVE.
Forensic audits in Phase 33 established that this module fails the Adebayo et al.
model parameter randomization sanity check (r = 0.9518) and class-target disambiguation
(r = 0.9834) due to:
  1. Destructive positive-gradient truncation via relu(g) prior to channel weighting.
  2. Excessive spatial low-pass Gaussian smoothing (sigma = min(H, W) * 0.015).
For authoritative 5-class explainability, use:
  backend/investigational_5class/xai_gradcam.py
Preserved strictly for archival, historical comparison, and regression verification.
================================================================================
"""

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import io
import base64

class GradCAMPlusPlus:
    """
    Grad-CAM and Grad-CAM++ engine for deep convolutional neural networks.
    Computes exact pixel-wise alpha weights using 1st, 2nd, and 3rd order gradients
    of the target unnormalized logit score w.r.t. the target convolutional layers.
    Includes Multi-Scale High-Resolution Focal Localization.
    """
    def __init__(self, model: nn.Module, target_layer: nn.Module | None = None, mid_layer: nn.Module | None = None):
        self.model = model
        self.model.eval()
        
        # Primary deep semantic layer
        if target_layer is None:
            self.target_layer = self._find_last_conv_layer(model)
        else:
            self.target_layer = target_layer

        # High-resolution mid-level layer (only if explicitly enabled)
        self.mid_layer = mid_layer

        self.activations = None
        self.gradients = None
        self.mid_activations = None
        self.mid_gradients = None
        self.handles = []
        self._register_hooks()

    def _find_last_conv_layer(self, model: nn.Module) -> nn.Module:
        """Find the final convolutional layer (prefers nn.Conv2d)."""
        if hasattr(model, 'features') and isinstance(model.features, nn.Sequential):
            for module in reversed(list(model.features)):
                if isinstance(module, nn.Conv2d):
                    return module

        for module in reversed(list(model.modules())):
            if isinstance(module, nn.Conv2d):
                return module

        raise ValueError("Could not automatically locate a nn.Conv2d layer in the model.")

    def _register_hooks(self):
        self.remove_hooks()

        def forward_hook(module, inp, out):
            self.activations = out

        def backward_hook(module, grad_in, grad_out):
            self.gradients = grad_out[0]

        self.handles.append(self.target_layer.register_forward_hook(forward_hook))
        self.handles.append(self.target_layer.register_full_backward_hook(backward_hook))

        if self.mid_layer is not None:
            def forward_hook_mid(module, inp, out):
                self.mid_activations = out

            def backward_hook_mid(module, grad_in, grad_out):
                self.mid_gradients = grad_out[0]

            self.handles.append(self.mid_layer.register_forward_hook(forward_hook_mid))
            self.handles.append(self.mid_layer.register_full_backward_hook(backward_hook_mid))

    def remove_hooks(self):
        for handle in self.handles:
            handle.remove()
        self.handles = []

    def generate(self, input_tensor: torch.Tensor, target_class: int | None = None, orig_size: tuple | None = None, mask: np.ndarray | None = None) -> dict:
        """
        Generate high-precision multi-scale Grad-CAM and Grad-CAM++ heatmaps.
        """
        self.model.eval()
        self.model.zero_grad()
        
        with torch.set_grad_enabled(True):
            if not input_tensor.requires_grad:
                input_tensor = input_tensor.clone().detach().requires_grad_(True)

            if hasattr(self.model, 'forward_full') and callable(getattr(self.model, 'forward_full')):
                full_out = getattr(self.model, 'forward_full')(input_tensor)
                multi_logits = full_out["multi_logits"]
                logits = multi_logits
            else:
                logits = self.model(input_tensor)
            
            if logits.ndim == 1:
                logits = logits.unsqueeze(0)

            if target_class is None:
                target_class = int(torch.argmax(logits, dim=1).item())

            score = logits[0, target_class]
            score.backward(retain_graph=True)

            A = self.activations
            g = self.gradients

            if A is None or g is None:
                raise RuntimeError("Failed to capture activations or gradients from target layer.")

            # 1. Deep Layer Grad-CAM calculation
            weights_cam = torch.mean(g, dim=(2, 3), keepdim=True)
            cam_std = torch.sum(weights_cam * A, dim=1, keepdim=True)
            cam_std = F.relu(cam_std)

            # 2. Deep Layer Grad-CAM++ calculation
            g_2 = g.pow(2)
            g_3 = g.pow(3)
            sum_A = torch.sum(A, dim=(2, 3), keepdim=True)
            denom = 2.0 * g_2 + sum_A * g_3
            eps = 1e-7
            denom = torch.where(denom != 0.0, denom, torch.full_like(denom, eps))
            alpha = g_2 / denom

            relu_g = F.relu(g)
            weights_pp = torch.sum(alpha * relu_g, dim=(2, 3), keepdim=True)
            cam_pp = torch.sum(weights_pp * A, dim=1, keepdim=True)
            cam_pp = F.relu(cam_pp)

            # 3. High-Resolution Mid-Layer Grad-CAM++ calculation
            if self.mid_activations is not None and self.mid_gradients is not None:
                A_mid = self.mid_activations
                g_mid = self.mid_gradients
                g_mid_2 = g_mid.pow(2)
                g_mid_3 = g_mid.pow(3)
                sum_A_mid = torch.sum(A_mid, dim=(2, 3), keepdim=True)
                denom_mid = 2.0 * g_mid_2 + sum_A_mid * g_mid_3
                denom_mid = torch.where(denom_mid != 0.0, denom_mid, torch.full_like(denom_mid, eps))
                alpha_mid = g_mid_2 / denom_mid
                weights_mid = torch.sum(alpha_mid * F.relu(g_mid), dim=(2, 3), keepdim=True)
                cam_mid = torch.sum(weights_mid * A_mid, dim=1, keepdim=True)
                cam_mid = F.relu(cam_mid)

                # Multi-Scale Fusion: Combine high-resolution localization (features[5]) with semantic depth
                def norm_t(t):
                    t_min = t.amin(dim=(2, 3), keepdim=True)
                    t_max = t.amax(dim=(2, 3), keepdim=True)
                    diff = t_max - t_min
                    return torch.where(diff > 1e-7, (t - t_min) / (diff + 1e-7), torch.zeros_like(t))

                cam_mid_norm = norm_t(cam_mid)
                cam_pp_norm_deep = norm_t(cam_pp)
                cam_mid_up = F.interpolate(cam_mid_norm, size=cam_pp.shape[2:], mode='bilinear', align_corners=False)
                cam_pp = cam_mid_up * (0.35 + 0.65 * cam_pp_norm_deep)
                cam_std = cam_mid_up * (0.35 + 0.65 * norm_t(cam_std))

            # 4. Input Saliency Map
            if input_tensor.grad is not None:
                input_grad = input_tensor.grad.detach()
                saliency = torch.max(torch.abs(input_grad), dim=1, keepdim=True)[0]
            else:
                saliency = torch.zeros_like(cam_pp)

            # Spatial Min-Max Normalization
            def normalize_cam(cam_t):
                c_min = cam_t.amin(dim=(2, 3), keepdim=True)
                c_max = cam_t.amax(dim=(2, 3), keepdim=True)
                diff = c_max - c_min
                return torch.where(diff > 1e-7, (cam_t - c_min) / (diff + 1e-7), torch.zeros_like(cam_t))

            cam_std_norm = normalize_cam(cam_std)
            cam_pp_norm = normalize_cam(cam_pp)
            saliency_norm = normalize_cam(saliency)

            target_h, target_w = orig_size if orig_size is not None else (input_tensor.shape[2], input_tensor.shape[3])

            cam_std_resized = F.interpolate(cam_std_norm, size=(target_h, target_w), mode='bilinear', align_corners=False)
            cam_pp_resized = F.interpolate(cam_pp_norm, size=(target_h, target_w), mode='bilinear', align_corners=False)
            saliency_resized = F.interpolate(saliency_norm, size=(target_h, target_w), mode='bilinear', align_corners=False)

            cam_std_np = cam_std_resized[0, 0].detach().cpu().numpy()
            cam_pp_np = cam_pp_resized[0, 0].detach().cpu().numpy()
            saliency_np = saliency_resized[0, 0].detach().cpu().numpy()

            # Smooth gaussian filter for natural thermal gradient contours
            from scipy import ndimage
            cam_pp_np = ndimage.gaussian_filter(cam_pp_np, sigma=min(target_h, target_w) * 0.015)
            cam_std_np = ndimage.gaussian_filter(cam_std_np, sigma=min(target_h, target_w) * 0.015)
            saliency_np = ndimage.gaussian_filter(saliency_np, sigma=min(target_h, target_w) * 0.008)

            if np.max(cam_pp_np) > 1e-6:
                cam_pp_np = (cam_pp_np - np.min(cam_pp_np)) / (np.max(cam_pp_np) - np.min(cam_pp_np) + 1e-8)
            if np.max(cam_std_np) > 1e-6:
                cam_std_np = (cam_std_np - np.min(cam_std_np)) / (np.max(cam_std_np) - np.min(cam_std_np) + 1e-8)
            if np.max(saliency_np) > 1e-6:
                saliency_np = (saliency_np - np.min(saliency_np)) / (np.max(saliency_np) - np.min(saliency_np) + 1e-8)

            # Apply anatomical bone mask if provided
            if mask is not None:
                mask_f = mask.astype(np.float32)
                if mask_f.shape != (target_h, target_w):
                    mask_pil = Image.fromarray((mask_f * 255).astype(np.uint8)).resize((target_w, target_h), Image.Resampling.BILINEAR)
                    mask_f = np.array(mask_pil, dtype=np.float32) / 255.0
                cam_std_np *= (0.2 + 0.8 * mask_f)
                cam_pp_np *= (0.2 + 0.8 * mask_f)

                if np.max(cam_pp_np) > 1e-6:
                    cam_pp_np = (cam_pp_np - np.min(cam_pp_np)) / (np.max(cam_pp_np) - np.min(cam_pp_np) + 1e-8)
                if np.max(cam_std_np) > 1e-6:
                    cam_std_np = (cam_std_np - np.min(cam_std_np)) / (np.max(cam_std_np) - np.min(cam_std_np) + 1e-8)

            probs = F.softmax(logits, dim=1).detach().cpu().numpy()[0]
            raw_logits = logits.detach().cpu().numpy()[0]

            return {
                "grad_cam": np.clip(cam_std_np, 0.0, 1.0),
                "grad_cam_pp": np.clip(cam_pp_np, 0.0, 1.0),
                "saliency": np.clip(saliency_np, 0.0, 1.0),
                "target_class": target_class,
                "logits": raw_logits,
                "probabilities": probs
            }

    @staticmethod
    def colorize_heatmap(cam: np.ndarray, colormap: str = 'jet') -> np.ndarray:
        """
        Convert a 2D float [0..1] activation matrix to a vibrant RGB [H, W, 3] color heatmap.
        """
        try:
            import matplotlib
            cmap = matplotlib.colormaps[colormap]
        except Exception:
            cmap = plt.get_cmap(colormap)

        norm_cam = np.clip(cam, 0.0, 1.0)
        colored = cmap(norm_cam)[:, :, :3] # [H, W, 3]
        return (colored * 255).astype(np.uint8)

    @staticmethod
    def create_overlay(orig_image: np.ndarray, cam: np.ndarray, colormap: str = 'jet', alpha: float = 0.55) -> np.ndarray:
        """
        Create alpha-blended overlay of Grad-CAM / Grad-CAM++ heatmap onto the original X-ray image.
        """
        if orig_image.ndim == 2:
            base_rgb = np.stack([orig_image]*3, axis=-1)
        elif orig_image.ndim == 3 and orig_image.shape[2] == 1:
            base_rgb = np.repeat(orig_image, 3, axis=2)
        else:
            base_rgb = orig_image[:, :, :3].copy()

        if base_rgb.max() > 1.0:
            base_rgb = base_rgb / 255.0

        try:
            import matplotlib
            cmap = matplotlib.colormaps[colormap]
        except Exception:
            cmap = plt.get_cmap(colormap)

        colored_cam = cmap(np.clip(cam, 0.0, 1.0))[:, :, :3]

        norm_cam = np.clip(cam, 0.0, 1.0)
        eff_alpha = (alpha * np.clip(norm_cam / 0.18, 0.0, 1.0))[:, :, None]
        blended = (1.0 - eff_alpha) * base_rgb + eff_alpha * colored_cam
        blended = np.clip(blended, 0.0, 1.0)
        return (blended * 255).astype(np.uint8)

    @staticmethod
    def heatmap_to_base64(heatmap: np.ndarray, colormap: str = 'jet') -> str:
        """Convert 2D float [0..1] heatmap to colorized Base64 PNG"""
        try:
            import matplotlib
            cmap = matplotlib.colormaps[colormap]
        except Exception:
            cmap = plt.get_cmap(colormap)
        
        colored = cmap(np.clip(heatmap, 0.0, 1.0)) # [H, W, 4]
        colored_rgba = (colored * 255).astype(np.uint8)
        alpha_eff = (np.clip(heatmap / 0.18, 0.0, 1.0) * 255).astype(np.uint8)
        colored_rgba[:, :, 3] = alpha_eff
        
        pil_img = Image.fromarray(colored_rgba, mode="RGBA")
        buf = io.BytesIO()
        pil_img.save(buf, format="PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")
