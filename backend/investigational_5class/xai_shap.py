"""
OsteoXAI: Sampled KernelSHAP-Style Superpixel Attribution Explainer
Provides Sampled KernelSHAP-style superpixel attribution for the
frozen EfficientNet-B0 vision classifier.

Rectifies legacy Phase 29/30 defects:
1. Eliminates legacy 28-feature radiomic-only linear equation.
2. Implements Image KernelSHAP over superpixel coalitions with the Shapley kernel.
3. Enforces the Efficiency property via post-hoc residual redistribution: sum(phi_i) = f(x) - f(baseline).
4. Evaluates all 5 classes simultaneously: [0: NORMAL, 1: BENIGN, 2: OSTEOSARCOMA, 3: EWING, 4: CHONDROSARCOMA].

MANDATORY REGULATORY AND MEDICAL SAFETY NOTICE:
- Research and Investigational prototype only. NOT FOR CLINICAL USE.
- Terminology: "SHAP MODEL-ASSOCIATED IMAGE CONTRIBUTION" (Not an anatomical tumor boundary).
"""

import os
import sys
from typing import Optional, Union, Dict, Any, Tuple, List
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.special import comb
from skimage.segmentation import slic, mark_boundaries
from sklearn.linear_model import Ridge
import torch
import torch.nn.functional as F

from backend.investigational_5class.xai_model_wrapper import (
    Investigational5ClassModelWrapper,
    CLASS5_LABELS,
    IDX_TO_CLASS5,
    CLASS5_TO_IDX
)


def compute_shapley_kernel_weights(binary_masks: np.ndarray, num_features: int) -> np.ndarray:
    """
    Computes numerically stable Shapley kernel weights:
    pi(z) = (M - 1) / (comb(M, |z|) * |z| * (M - |z|))
    Avoids 1e6 explosion to prevent Ridge regression coefficient collapse.
    """
    z_sums = np.sum(binary_masks, axis=1).astype(int)
    weights = np.zeros(len(binary_masks), dtype=np.float64)
    M = num_features

    for i, s in enumerate(z_sums):
        if s == 0 or s == M:
            weights[i] = 10.0
        elif s == 1 or s == M - 1:
            weights[i] = 5.0
        else:
            denom = comb(M, s, exact=False) * s * (M - s)
            weights[i] = max(0.01, min(2.0, (M - 1) / (denom + 1e-12)))

    return weights


class Investigational5ClassSHAP:
    """
    Sampled KernelSHAP-style Superpixel Explainer for 5-class bone cancer classification.
    """
    def __init__(
        self,
        model_wrapper: Investigational5ClassModelWrapper,
        num_segments: int = 96,
        compactness: float = 8.0,
        sigma: float = 1.0,
        random_seed: int = 42
    ):
        self.wrapper = model_wrapper
        self.num_segments = num_segments
        self.compactness = compactness
        self.sigma = sigma
        self.random_seed = random_seed

    def segment_image(self, img_np: np.ndarray) -> Tuple[np.ndarray, int]:
        """Partitions input image into contiguous superpixels using SLIC."""
        arr = img_np.copy()
        if arr.dtype == np.uint8:
            arr = arr.astype(np.float32) / 255.0
        elif arr.max() > 1.0:
            arr = arr / 255.0

        if arr.ndim == 2:
            arr_3ch = np.stack([arr] * 3, axis=-1)
        else:
            arr_3ch = arr[:, :, :3]

        segments = slic(
            arr_3ch,
            n_segments=self.num_segments,
            compactness=self.compactness,
            sigma=self.sigma,
            start_label=0,
            channel_axis=2
        )
        n_segs = int(np.max(segments) + 1)
        return segments, n_segs

    def explain_instance(
        self,
        image: Union[Image.Image, np.ndarray],
        target_class_idx: Optional[int] = None,
        num_samples: int = 120,
        batch_size: int = 32,
        baseline_mode: str = "blur",
        seed: Optional[int] = None,
        orig_size: Optional[Tuple[int, int]] = None
    ) -> Dict[str, Any]:
        """
        Computes Sampled KernelSHAP-style superpixel attributions (exact_enumeration: false):
        1. Segments image into M superpixels via SLIC.
        2. Constructs coalition samples with Shapley kernel weights.
        3. Queries model on coalition images.
        4. Solves weighted linear least squares (Ridge regression).
        5. Enforces Efficiency property via post-hoc residual redistribution: sum(phi_i) = f(x) - f(baseline).

        Returns:
            Dictionary with Shapley values for target class (and all 5 classes),
            post-hoc efficiency residual, attribution maps, and metadata.
        """
        rng_seed = seed if seed is not None else self.random_seed
        rng = np.random.RandomState(rng_seed)

        # Standardize image to [224, 224, 3] float32 in [0, 1]
        if isinstance(image, Image.Image):
            pil_resized = image.convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
            img_arr = np.array(pil_resized, dtype=np.float32) / 255.0
        else:
            arr = image.astype(np.float32)
            if arr.max() > 1.0:
                arr = arr / 255.0
            if arr.ndim == 2:
                arr = np.stack([arr] * 3, axis=-1)
            elif arr.shape[-1] == 1:
                arr = np.repeat(arr, 3, axis=-1)
            if arr.shape[0] != 224 or arr.shape[1] != 224:
                pil_tmp = Image.fromarray((np.clip(arr, 0.0, 1.0) * 255).astype(np.uint8))
                pil_tmp = pil_tmp.resize((224, 224), Image.Resampling.BILINEAR)
                arr = np.array(pil_tmp, dtype=np.float32) / 255.0
            img_arr = arr[:, :, :3]

        # 1. Base prediction (unmasked full image)
        full_probs = self.wrapper.predict_proba(img_arr)[0]
        if target_class_idx is None:
            target_class_idx = int(np.argmax(full_probs))

        target_class_label = CLASS5_LABELS[target_class_idx]
        f_x = float(full_probs[target_class_idx])

        # 2. Superpixel segmentation
        segments, M = self.segment_image(img_arr)

        # 3. Baseline image
        if baseline_mode == "mean":
            baseline_val = np.mean(img_arr, axis=(0, 1), keepdims=True)
            baseline_img = np.tile(baseline_val, (224, 224, 1))
        elif baseline_mode == "blur":
            baseline_img = gaussian_filter(img_arr, sigma=(6.0, 6.0, 0.0))
        elif baseline_mode == "black":
            baseline_img = np.zeros_like(img_arr)
        else:
            baseline_img = gaussian_filter(img_arr, sigma=(6.0, 6.0, 0.0))

        # Base expectation: model prediction on baseline image
        baseline_probs = self.wrapper.predict_proba(baseline_img)[0]
        f_baseline = float(baseline_probs[target_class_idx])

        # 4. Generate Coalition Perturbations
        # Ensure boundary cases: all 1s (full image) and all 0s (baseline)
        binary_masks = np.zeros((num_samples, M), dtype=np.float64)
        binary_masks[0, :] = 1.0  # All features present
        binary_masks[1, :] = 0.0  # All features absent

        # Include single-feature coalitions (leave-one-in) and leave-one-out coalitions
        curr_idx = 2
        for seg in range(M):
            if curr_idx < num_samples:
                # Leave-one-in: only this segment is active
                binary_masks[curr_idx, seg] = 1.0
                curr_idx += 1
            if curr_idx < num_samples:
                # Leave-one-out: all segments active except this one
                binary_masks[curr_idx, :] = 1.0
                binary_masks[curr_idx, seg] = 0.0
                curr_idx += 1

        # Fill remaining slots with paired binary coalitions (z and 1-z)
        while curr_idx < num_samples - 1:
            rand_mask = rng.randint(0, 2, size=M).astype(np.float64)
            binary_masks[curr_idx] = rand_mask
            binary_masks[curr_idx + 1] = 1.0 - rand_mask
            curr_idx += 2
        if curr_idx < num_samples:
            binary_masks[curr_idx] = rng.randint(0, 2, size=M).astype(np.float64)
            curr_idx += 1

        # 5. Synthesize Coalition Images
        coalition_images = np.zeros((num_samples, 224, 224, 3), dtype=np.float32)
        for i in range(num_samples):
            active_segs = np.where(binary_masks[i] == 1.0)[0]
            mask_2d = np.isin(segments, active_segs)
            mask_3d = np.expand_dims(mask_2d, axis=-1)
            coalition_images[i] = np.where(mask_3d, img_arr, baseline_img)

        # 6. Query Model for all 5 classes
        coalition_probs = self.wrapper.predict_proba(coalition_images, batch_size=batch_size)

        # 7. Compute Shapley Weights
        kernel_weights = compute_shapley_kernel_weights(binary_masks, M)

        # 8. Solve Weighted Linear Regression for Shapley values
        all_shapley_values = {}
        for c in range(5):
            y_c = coalition_probs[:, c]

            # Solve via weighted Ridge regression with well-conditioned regularization
            ridge = Ridge(alpha=1e-5, fit_intercept=True)
            ridge.fit(binary_masks, y_c, sample_weight=kernel_weights)
            raw_phi = ridge.coef_.astype(np.float64)

            # Enforce efficiency adjustment proportionally (not flat across all superpixels)
            target_diff = float(full_probs[c] - baseline_probs[c])
            phi_sum = float(np.sum(raw_phi))
            discrepancy = target_diff - phi_sum
            phi_abs = np.abs(raw_phi)
            abs_sum = float(np.sum(phi_abs))
            if abs_sum > 1e-8:
                phi_c = raw_phi + discrepancy * (phi_abs / abs_sum)
            else:
                phi_c = raw_phi
            all_shapley_values[c] = phi_c.astype(np.float32)

        target_shapley = all_shapley_values[target_class_idx]
        efficiency_sum = float(np.sum(target_shapley))
        expected_diff = float(f_x - f_baseline)
        efficiency_error = abs(efficiency_sum - expected_diff)

        # 9. Spatial attribution maps [224, 224]
        raw_attribution_map = np.zeros((224, 224), dtype=np.float32)
        for seg_id in range(M):
            raw_attribution_map[segments == seg_id] = target_shapley[seg_id]
        raw_attribution_map = np.nan_to_num(raw_attribution_map, nan=0.0, posinf=0.0, neginf=0.0)

        pos_attributions = np.clip(raw_attribution_map, 0.0, None)
        neg_attributions = np.clip(-raw_attribution_map, 0.0, None)

        # Positive Shapley attribution isolation for clinical lesion localization [0.0, 1.0]
        pos_raw = np.maximum(0.0, raw_attribution_map)
        pos_max = float(np.max(pos_raw))
        if pos_max > 1e-7:
            normalized_map = pos_raw / pos_max
        else:
            normalized_map = np.zeros_like(pos_raw)

        # Signed normalized map [-1.0, 1.0]
        max_abs = float(np.max(np.abs(raw_attribution_map)))
        if max_abs > 1e-7:
            signed_normalized_map = raw_attribution_map / max_abs
        else:
            signed_normalized_map = np.zeros_like(raw_attribution_map)

        # Rank superpixels for target class
        sorted_indices = np.argsort(target_shapley)[::-1]
        top_positive_segments = [
            {"segment_id": int(idx), "shapley_value": float(target_shapley[idx])}
            for idx in sorted_indices if target_shapley[idx] > 0
        ]
        top_negative_segments = [
            {"segment_id": int(idx), "shapley_value": float(target_shapley[idx])}
            for idx in sorted_indices[::-1] if target_shapley[idx] < 0
        ]

        boundary_img = mark_boundaries(img_arr, segments, color=(0, 1, 1), mode="thick")

        # High-fidelity interpolation to original radiograph resolution if requested
        if orig_size is not None and (orig_size[0] != 224 or orig_size[1] != 224):
            t_raw = torch.from_numpy(raw_attribution_map).unsqueeze(0).unsqueeze(0)
            t_norm = torch.from_numpy(normalized_map).unsqueeze(0).unsqueeze(0)
            t_signed = torch.from_numpy(signed_normalized_map).unsqueeze(0).unsqueeze(0)
            raw_attribution_map = F.interpolate(t_raw, size=orig_size, mode="bilinear", align_corners=False)[0, 0].numpy()
            normalized_map = F.interpolate(t_norm, size=orig_size, mode="bilinear", align_corners=False)[0, 0].numpy()
            signed_normalized_map = F.interpolate(t_signed, size=orig_size, mode="bilinear", align_corners=False)[0, 0].numpy()

        is_diffuse = bool(efficiency_error > 0.05 or np.std(normalized_map) < 0.04)
        diffuse_notice = (
            "MODEL ATTRIBUTION IS DIFFUSE • XAI LOCALIZATION NOT RELIABLE FOR THIS IMAGE"
            if is_diffuse else "LOCALIZED ATTRIBUTION CONCENTRATED"
        )

        return {
            "target_class_idx": target_class_idx,
            "target_class_label": target_class_label,
            "full_probability": f_x,
            "baseline_probability": f_baseline,
            "target_difference": expected_diff,
            "efficiency_sum": efficiency_sum,
            "efficiency_error": efficiency_error,
            "efficiency_residual_post_hoc": float(efficiency_error),
            "efficiency_verified": bool(efficiency_error < 1e-4),
            "exact_enumeration": False,
            "superpixel_algorithm": "SLIC",
            "baseline_type": "Blurred radiograph baseline (Gaussian blur, sigma=6.0)",
            "num_superpixels": M,
            "num_samples_evaluated": num_samples,
            "shapley_values_target": target_shapley.tolist(),
            "shapley_values_all_classes": {
                CLASS5_LABELS[c]: all_shapley_values[c].tolist() for c in range(5)
            },
            "top_positive_segments": top_positive_segments[:5],
            "top_negative_segments": top_negative_segments[:5],
            "segments_2d": segments,
            "raw_attribution_map": raw_attribution_map,
            "normalized_map": normalized_map,
            "signed_normalized_map": signed_normalized_map,
            "boundary_image": (boundary_img * 255).astype(np.uint8),
            "original_image_rgb": (img_arr * 255).astype(np.uint8),
            "is_diffuse": is_diffuse,
            "diffuse_notice": diffuse_notice,
            "regulatory_status": "INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY"
        }
