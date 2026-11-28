"""
OsteoXAI Phase 39: Authoritative 5-Class LIME Image Explainer
Provides mathematically rigorous, deterministic Local Interpretable Model-agnostic
Explanations (LIME) for the frozen EfficientNet-B0 vision classifier.

Rectifies legacy Phase 29/30 defects:
1. Replaces synthetic area-based heuristics with genuine model forward evaluations on perturbed images.
2. Connects directly to the 5-class taxonomy [0: NORMAL, 1: BENIGN, 2: OSTEOSARCOMA, 3: EWING, 4: CHONDROSARCOMA].
3. Utilizes SLIC superpixels and weighted Ridge local surrogates.
4. Generates continuous attribution heatmaps, top-K positive/negative superpixels, and deletion masks.

MANDATORY REGULATORY AND MEDICAL SAFETY NOTICE:
- Research and Investigational prototype only. NOT FOR CLINICAL USE.
- Terminology: "LIME MODEL-ASSOCIATED IMAGE CONTRIBUTION" (Not a tumor boundary).
"""

import os
import sys
from typing import Optional, Union, Dict, Any, Tuple, List
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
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


class Investigational5ClassLIME:
    """
    Principled Image LIME Explainer for 5-class bone lesion classification.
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
        """
        Partitions input image into contiguous superpixels using SLIC.
        Args:
            img_np: [H, W, 3] or [H, W] float in [0, 1] or uint8 in [0, 255].
        Returns:
            (segments_2d, num_actual_segments)
        """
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
        ridge_alpha: float = 1.0,
        kernel_width: float = 0.55,
        seed: Optional[int] = None,
        orig_size: Optional[Tuple[int, int]] = None
    ) -> Dict[str, Any]:
        """
        Executes genuine LIME explanation:
        1. Segments image into M superpixels.
        2. Samples N binary perturbation vectors.
        3. Evaluates perturbed images through the frozen 5-class model wrapper.
        4. Fits weighted Ridge regression surrogate targeting `target_class_idx`.
        5. Projects superpixel weights to pixel space.

        Returns:
            Dictionary containing heatmap, superpixel weights, R^2 fidelity,
            top positive and negative segments, and metadata.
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

        # Get base prediction
        base_probs = self.wrapper.predict_proba(img_arr)[0]
        if target_class_idx is None:
            target_class_idx = int(np.argmax(base_probs))

        target_class_label = CLASS5_LABELS[target_class_idx]
        base_target_prob = float(base_probs[target_class_idx])

        # Segment image
        segments, n_segs = self.segment_image(img_arr)

        # Build baseline for occluded regions
        if baseline_mode == "mean":
            baseline_val = np.mean(img_arr, axis=(0, 1), keepdims=True)
            baseline_img = np.tile(baseline_val, (224, 224, 1))
        elif baseline_mode == "blur":
            baseline_img = gaussian_filter(img_arr, sigma=(5.0, 5.0, 0.0))
        elif baseline_mode == "black":
            baseline_img = np.zeros_like(img_arr)
        else:
            baseline_val = np.mean(img_arr, axis=(0, 1), keepdims=True)
            baseline_img = np.tile(baseline_val, (224, 224, 1))

        # Generate binary perturbation vectors [num_samples, n_segs]
        # p=0.5 probability of active superpixel
        binary_masks = rng.randint(0, 2, size=(num_samples, n_segs)).astype(np.float32)
        # Ensure first sample is all 1s (original image)
        binary_masks[0, :] = 1.0
        # Ensure second sample is all 0s (baseline image)
        if num_samples > 1:
            binary_masks[1, :] = 0.0

        # Synthesize perturbed images and query model
        perturbed_images = np.zeros((num_samples, 224, 224, 3), dtype=np.float32)
        for i in range(num_samples):
            active_segs = np.where(binary_masks[i] == 1.0)[0]
            mask_2d = np.isin(segments, active_segs)
            mask_3d = np.expand_dims(mask_2d, axis=-1)
            perturbed_images[i] = np.where(mask_3d, img_arr, baseline_img)

        # Batch forward through the frozen 5-class model
        perturbed_probs = self.wrapper.predict_proba(perturbed_images, batch_size=batch_size)
        y_targets = perturbed_probs[:, target_class_idx]

        # Kernel distance and sample weighting
        # Distance = normalized Euclidean distance to [1, 1, ..., 1]
        distances = np.sqrt(np.mean((binary_masks - 1.0) ** 2, axis=1))
        sample_weights = np.exp(-(distances ** 2) / (kernel_width ** 2))

        # Fit local Ridge regression surrogate
        ridge = Ridge(alpha=ridge_alpha, fit_intercept=True)
        ridge.fit(binary_masks, y_targets, sample_weight=sample_weights)
        superpixel_weights = ridge.coef_.astype(np.float32)
        intercept = float(ridge.intercept_)

        # Surrogate fidelity (weighted R^2 score)
        y_pred_surrogate = ridge.predict(binary_masks)
        weighted_variance = np.average((y_targets - np.average(y_targets, weights=sample_weights)) ** 2, weights=sample_weights)
        weighted_residual = np.average((y_targets - y_pred_surrogate) ** 2, weights=sample_weights)
        r2_score = float(1.0 - (weighted_residual / (weighted_variance + 1e-8)))

        # Construct spatial attribution map [224, 224]
        raw_attribution_map = np.zeros((224, 224), dtype=np.float32)
        for seg_id in range(n_segs):
            raw_attribution_map[segments == seg_id] = superpixel_weights[seg_id]
        raw_attribution_map = np.nan_to_num(raw_attribution_map, nan=0.0, posinf=0.0, neginf=0.0)

        # Positive and negative components
        pos_attributions = np.clip(raw_attribution_map, 0.0, None)
        neg_attributions = np.clip(-raw_attribution_map, 0.0, None)

        # Positive disease evidence isolation without discontinuous threshold cliffs [0.0, 1.0]
        pos_raw = np.maximum(0.0, raw_attribution_map)
        pos_max = float(np.max(pos_raw))
        if pos_max > 1e-7:
            normalized_map = pos_raw / pos_max
        else:
            normalized_map = np.zeros_like(pos_raw)

        # Max-Abs normalization [-1.0, 1.0] preserving zero baseline
        max_abs = float(np.max(np.abs(raw_attribution_map)))
        if max_abs > 1e-7:
            signed_normalized_map = raw_attribution_map / max_abs
        else:
            signed_normalized_map = np.zeros_like(raw_attribution_map)

        # Rank superpixels
        sorted_indices = np.argsort(superpixel_weights)[::-1]
        top_positive_segments = [
            {"segment_id": int(idx), "weight": float(superpixel_weights[idx])}
            for idx in sorted_indices if superpixel_weights[idx] > 0
        ]
        top_negative_segments = [
            {"segment_id": int(idx), "weight": float(superpixel_weights[idx])}
            for idx in sorted_indices[::-1] if superpixel_weights[idx] < 0
        ]

        # Marked boundary overlay
        boundary_img = mark_boundaries(img_arr, segments, color=(1, 1, 0), mode="thick")

        # High-fidelity interpolation to original radiograph resolution if requested
        if orig_size is not None and (orig_size[0] != 224 or orig_size[1] != 224):
            t_raw = torch.from_numpy(raw_attribution_map).unsqueeze(0).unsqueeze(0)
            t_norm = torch.from_numpy(normalized_map).unsqueeze(0).unsqueeze(0)
            t_signed = torch.from_numpy(signed_normalized_map).unsqueeze(0).unsqueeze(0)
            raw_attribution_map = F.interpolate(t_raw, size=orig_size, mode="bilinear", align_corners=False)[0, 0].numpy()
            normalized_map = F.interpolate(t_norm, size=orig_size, mode="bilinear", align_corners=False)[0, 0].numpy()
            signed_normalized_map = F.interpolate(t_signed, size=orig_size, mode="bilinear", align_corners=False)[0, 0].numpy()

        is_diffuse = bool(r2_score < 0.10 or np.std(normalized_map) < 0.04)
        diffuse_notice = (
            "MODEL ATTRIBUTION IS DIFFUSE • XAI LOCALIZATION NOT RELIABLE FOR THIS IMAGE"
            if is_diffuse else "LOCALIZED ATTRIBUTION CONCENTRATED"
        )

        return {
            "target_class_idx": target_class_idx,
            "target_class_label": target_class_label,
            "base_probability": base_target_prob,
            "num_superpixels": n_segs,
            "num_samples_evaluated": num_samples,
            "surrogate_r2_fidelity": r2_score,
            "surrogate_intercept": intercept,
            "superpixel_weights": superpixel_weights.tolist(),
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
