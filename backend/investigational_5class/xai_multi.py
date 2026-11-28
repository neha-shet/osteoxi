"""
OsteoXAI Phase 40: Unified Multi-XAI Service Layer
Coordinates and normalizes explanations from three independent research explainers:
1. Standard Grad-CAM (Selvaraju et al., ICCV 2017) at model.features[8]
2. Image LIME (Local Interpretable Model-agnostic Explanations via SLIC superpixels)
3. Sampled KernelSHAP-style superpixel attribution (Lundberg & Lee, NeurIPS 2017)

MANDATORY REGULATORY AND MEDICAL SAFETY NOTICE:
- Research and Investigational prototype only. NOT FOR CLINICAL USE.
- Terminology: "MODEL ATTENTION / MODEL-ASSOCIATED IMAGE CONTRIBUTION".
- Never claims anatomical tumor segmentation, lesion boundaries, or histological margin delineation.
"""

import io
import os
import sys
import time
import base64
import threading
from typing import Optional, Union, Dict, Any, List, Tuple
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import torch

from backend.investigational_5class.xai_model_wrapper import (
    Investigational5ClassModelWrapper,
    CLASS5_LABELS,
    IDX_TO_CLASS5,
    CLASS5_TO_IDX,
    NUM_CLASSES
)
from backend.investigational_5class.xai_gradcam import (
    CorrectedGradCAM,
    CorrectedGradCAMPlusPlus,
    EnsembleGradCAM
)
from backend.investigational_5class.xai_lime import Investigational5ClassLIME
from backend.investigational_5class.xai_shap import Investigational5ClassSHAP
from backend.investigational_5class.inference_5class import ModelWrapper as GradModelWrapper, SEEDS

DISCLAIMERS = {
    "gradcam": (
        "Grad-CAM indicates model-attributed visual evidence and does not establish "
        "tumor localization, lesion boundaries, segmentation, or clinical diagnosis."
    ),
    "gradcam++": (
        "Grad-CAM++ indicates model-attributed visual evidence using higher-order gradients and "
        "does not establish tumor localization, lesion boundaries, segmentation, or clinical diagnosis."
    ),
    "lime": (
        "Image LIME is an investigational local perturbation-based model explanation. "
        "Results may vary with perturbation sampling."
    ),
    "shap": (
        "Sampled KernelSHAP attribution is an investigational model explanation. "
        "Results depend on the selected superpixel segmentation and baseline."
    ),
    "global": (
        "RESEARCH PROTOTYPE ONLY — NOT FOR CLINICAL DIAGNOSTIC USE. "
        "Attributions indicate image regions contributing to the selected model output. "
        "It is not a tumor segmentation or clinical localization."
    )
}


def array_to_base64_png(img_uint8: np.ndarray) -> str:
    """Converts RGB uint8 array [H, W, 3] to base64-encoded PNG data URI."""
    pil = Image.fromarray(img_uint8)
    buf = io.BytesIO()
    pil.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{b64}"


def render_overlay(img_rgb: np.ndarray, heatmap: np.ndarray, colormap: str = "jet", alpha: float = 0.55) -> np.ndarray:
    """
    Renders high-contrast heatmap overlay onto radiograph RGB [0, 255].
    Uses dynamic attribution alpha: zero-evidence regions are 100% transparent.
    CRITICAL: Does NOT suppress dark/radiolucent lytic bone tumor cavities.
    Safeguards against zero, constant, and non-finite inputs.
    """
    img_float = img_rgb.astype(np.float32)
    clean_heatmap = np.nan_to_num(heatmap, nan=0.0, posinf=1.0, neginf=0.0)
    norm_cam = np.clip(clean_heatmap, 0.0, 1.0)
    cmap = plt.get_cmap(colormap)
    colored = (cmap(norm_cam)[:, :, :3] * 255).astype(np.float32)

    # Dynamic transparency:
    # 1. Soft noise floor: diffuse background levels (<0.10) remain transparent
    # 2. Air mask: pure dark radiograph border/air (< 18.0) is kept 100% transparent to prevent background bleeding
    saliency_gain = np.clip((norm_cam - 0.10) / 0.50, 0.0, 1.0)
    saliency_gain = np.power(saliency_gain, 1.15)

    gray_intensity = np.mean(img_float, axis=2)
    air_mask = np.clip((gray_intensity - 14.0) / 16.0, 0.0, 1.0)

    eff_alpha = (alpha * saliency_gain * air_mask)[:, :, np.newaxis]
    overlay = (1.0 - eff_alpha) * img_float + eff_alpha * colored
    return np.clip(overlay, 0, 255).astype(np.uint8)


class MultiXAIEngine:
    """
    Unified manager for Grad-CAM, LIME, and SHAP explainability.
    Provides standard response contracts, caching, and cross-method comparisons.
    """
    def __init__(self, model_wrapper: Optional[Investigational5ClassModelWrapper] = None):
        if model_wrapper is None:
            model_wrapper = Investigational5ClassModelWrapper(mode="canonical")
        self.wrapper = model_wrapper

        # Initialize explainers with fine-grained anatomical superpixels
        self.lime_engine = Investigational5ClassLIME(self.wrapper, num_segments=96, compactness=8.0, random_seed=42)
        self.shap_engine = Investigational5ClassSHAP(self.wrapper, num_segments=96, compactness=8.0, random_seed=42)

        # Grad-CAM models
        self.grad_model_canon = GradModelWrapper(
            self.wrapper.features, self.wrapper.avgpool, self.wrapper.canonical_head
        )
        self.gradcam_canonical = CorrectedGradCAM(self.grad_model_canon, target_layer=self.wrapper.target_layer)
        self.gradcam_plusplus = CorrectedGradCAMPlusPlus(self.grad_model_canon, target_layer=self.wrapper.target_layer)

        # Seed wrappers for Ensemble Grad-CAM
        self.seed_wrappers = {
            s: GradModelWrapper(self.wrapper.features, self.wrapper.avgpool, self.wrapper.heads[(s, 0)])
            for s in SEEDS
        }
        self.gradcam_ensemble = EnsembleGradCAM(self.seed_wrappers)
        self._lock = threading.Lock()

    def resolve_target(self, target_input: Optional[Union[int, str]], base_probs: np.ndarray) -> Tuple[int, str]:
        """Resolves target class index and label from user input or top prediction."""
        pred_idx = int(np.argmax(base_probs))
        if target_input is None or (isinstance(target_input, str) and target_input.strip() == ""):
            return pred_idx, CLASS5_LABELS[pred_idx]

        if isinstance(target_input, str):
            clean = target_input.strip().upper()
            aliases = {
                "EWING SARCOMA": "EWING",
                "EWINGS SARCOMA": "EWING",
                "EWINGS": "EWING",
                "NORMAL BONE": "NORMAL",
                "BENIGN LESION": "BENIGN",
                "BENIGN BONE LESION": "BENIGN",
                "OSTEOSARCOMA": "OSTEOSARCOMA",
                "CHONDROSARCOMA": "CHONDROSARCOMA"
            }
            if clean in aliases:
                clean = aliases[clean]
            if clean in CLASS5_TO_IDX:
                idx = CLASS5_TO_IDX[clean]
                return idx, CLASS5_LABELS[idx]
            elif clean.isdigit():
                idx = int(clean)
                if 0 <= idx < NUM_CLASSES:
                    return idx, CLASS5_LABELS[idx]
                raise ValueError(f"Target class index '{idx}' out of range (0-4).")
            else:
                raise ValueError(f"Unknown target class '{target_input}'. Must be one of {CLASS5_LABELS} or 0-4.")
        elif isinstance(target_input, (int, np.integer)):
            idx = int(target_input)
            if 0 <= idx < NUM_CLASSES:
                return idx, CLASS5_LABELS[idx]
            raise ValueError(f"Target class index '{target_input}' out of range (0-4).")
        else:
            raise TypeError(f"Invalid target_input type: {type(target_input)}")

    def explain(
        self,
        pil_image: Image.Image,
        method: str = "gradcam",
        target_class: Optional[Union[int, str]] = None,
        mode: str = "default",
        colormap: str = "jet",
        alpha: float = 0.55
    ) -> Dict[str, Any]:
        """
        Executes explanation under the specified method and formats unified contract.
        """
        clean_method = method.strip().lower()
        if clean_method not in ["gradcam", "gradcam++", "gcpp", "lime", "shap"]:
            raise ValueError(f"Unsupported XAI method '{method}'. Must be 'gradcam', 'gradcam++', 'lime', or 'shap'.")

        # Preserve exact original radiograph dimensions for 100% registered coordinate alignment
        orig_w, orig_h = pil_image.size
        orig_pil_rgb = pil_image.convert("RGB")
        orig_img_rgb = np.array(orig_pil_rgb, dtype=np.uint8)

        # Standardize image to 224x224 RGB for model forward evaluations
        pil_224 = orig_pil_rgb.resize((224, 224), Image.Resampling.BILINEAR)
        img_224_rgb = np.array(pil_224, dtype=np.uint8)
        img_float = img_224_rgb.astype(np.float32) / 255.0

        # Base model predictions
        base_probs = self.wrapper.predict_proba(img_float)[0]
        pred_idx = int(np.argmax(base_probs))
        pred_label = CLASS5_LABELS[pred_idx]

        # Resolve explanation target class
        target_idx, target_label = self.resolve_target(target_class, base_probs)
        target_prob = float(base_probs[target_idx])

        t0 = time.time()
        is_diffuse = False
        diffuse_notice = ""

        if clean_method == "gradcam":
            cam_mode = mode.lower()
            if cam_mode in ["ensemble", "mode_b", "5seed"]:
                mode_name_str = "ensemble"
                tensor_in = self.wrapper.preprocess_input(img_float)
                res = self.gradcam_ensemble.generate_ensemble(tensor_in, target_class=target_idx, orig_size=(orig_h, orig_w))
                raw_map = res["cam_mean"]
                is_zero_var = bool(np.std(raw_map) < 1e-6)
                is_diffuse = bool(res.get("is_diffuse", False))
                diffuse_notice = res.get("diffuse_notice", "")
                inter_r = float(res.get("inter_seed_correlation", 1.0))
                inter_iou = float(res.get("inter_seed_iou_top20", 1.0))
                cam_std_mean = float(np.mean(res["cam_std"]))
                cam_std_max = float(np.max(res["cam_std"]))
                mode_details_dict = {
                    "mode": "ensemble",
                    "seeds": SEEDS,
                    "inter_seed_correlation": inter_r,
                    "inter_seed_iou_top20": inter_iou,
                    "spatial_std_mean": cam_std_mean,
                    "spatial_std_max": cam_std_max
                }
                method_meta = {
                    "method_type": "standard_gradcam_ensemble",
                    "target_layer": "model.features[8]",
                    "mode": "5-Seed Fold 0 Mean",
                    "model_scope": "5-Seed Fold 0 Mean (Seeds: 42, 1337, 2026, 2027, 2028)",
                    "prediction_model_scope": "25-Checkpoint Soft-Vote Ensemble (5 Seeds x 5 Folds)",
                    "seeds": SEEDS,
                    "cam_std_mean": cam_std_mean,
                    "inter_seed_correlation": inter_r,
                    "inter_seed_iou_top20": inter_iou,
                    "zero_variance": is_zero_var,
                    "is_diffuse": is_diffuse
                }
            else:
                mode_name_str = "seed42"
                tensor_in = self.wrapper.preprocess_input(img_float)
                res = self.gradcam_canonical.generate(tensor_in, target_class=target_idx, orig_size=(orig_h, orig_w))
                raw_map = res["heatmap"]
                is_zero_var = res["is_zero_variance"]
                is_diffuse = bool(res.get("is_diffuse", False))
                diffuse_notice = res.get("diffuse_notice", "")
                mode_details_dict = {
                    "mode": "seed42",
                    "seed": 42,
                    "inter_seed_correlation": 1.0
                }
                method_meta = {
                    "method_type": "standard_gradcam_canonical",
                    "target_layer": "model.features[8]",
                    "mode": "Seed 42 Fold 0",
                    "model_scope": "Seed 42 Fold 0 (Single Checkpoint)",
                    "prediction_model_scope": "25-Checkpoint Soft-Vote Ensemble (5 Seeds x 5 Folds)",
                    "gradient_norm": res["gradient_norm"],
                    "activation_norm": res["activation_norm"],
                    "zero_variance": is_zero_var,
                    "is_diffuse": is_diffuse
                }

            cm_use = colormap if colormap else "jet"

        elif clean_method in ["gradcam++", "gcpp"]:
            mode_name_str = "gradcam_plusplus"
            tensor_in = self.wrapper.preprocess_input(img_float)
            res = self.gradcam_plusplus.generate(tensor_in, target_class=target_idx, orig_size=(orig_h, orig_w))
            raw_map = res["heatmap"]
            is_zero_var = res["is_zero_variance"]
            is_diffuse = bool(res.get("is_diffuse", False))
            diffuse_notice = res.get("diffuse_notice", "")
            mode_details_dict = {
                "mode": "gradcam_plusplus",
                "seed": 42,
                "gradient_orders": [1, 2, 3],
                "alpha_formula": "Chattopadhyay et al. (2018) Eq. (13)"
            }
            method_meta = {
                "method_type": "gradcam_plusplus_canonical",
                "target_layer": "model.features[8]",
                "mode": "Seed 42 Fold 0 (Grad-CAM++)",
                "model_scope": "Seed 42 Fold 0 (Single Checkpoint)",
                "prediction_model_scope": "25-Checkpoint Soft-Vote Ensemble (5 Seeds x 5 Folds)",
                "gradient_norm": res["gradient_norm"],
                "activation_norm": res["activation_norm"],
                "zero_variance": is_zero_var,
                "is_diffuse": is_diffuse,
                "gradient_orders": "1st, 2nd, and 3rd order gradients (Chattopadhyay et al., 2018)",
                "alpha_formula": "Chattopadhyay et al. Eq. (13)"
            }
            cm_use = colormap if colormap else "jet"

        elif clean_method == "lime":
            mode_name_str = "default"
            mode_details_dict = {}
            # Image LIME
            samples = 28 if mode == "fast" else 140
            res = self.lime_engine.explain_instance(
                img_float,
                target_class_idx=target_idx,
                num_samples=samples,
                batch_size=32,
                kernel_width=0.55,
                seed=42,
                orig_size=(orig_h, orig_w)
            )
            raw_map = res["normalized_map"]
            is_zero_var = bool(np.std(raw_map) < 1e-6)
            is_diffuse = bool(res.get("is_diffuse", False))
            diffuse_notice = res.get("diffuse_notice", "")
            method_meta = {
                "method_type": "local_perturbation_surrogate",
                "method_name": "Image LIME",
                "superpixel_algorithm": "SLIC",
                "superpixel_count": res["num_superpixels"],
                "perturbation_samples": res["num_samples_evaluated"],
                "surrogate_r2": round(res["surrogate_r2_fidelity"], 4),
                "surrogate_intercept": round(res["surrogate_intercept"], 4),
                "positive_segments": res["top_positive_segments"],
                "negative_segments": res["top_negative_segments"],
                "random_seed": 42,
                "model_scope": "Seed 42 Fold 0 (Single Canonical Checkpoint)",
                "prediction_model_scope": "25-Checkpoint Soft-Vote Ensemble (5 Seeds x 5 Folds)",
                "disclosure": "Image LIME is an investigational local perturbation-based model explanation. Results may vary with perturbation sampling.",
                "is_diffuse": is_diffuse
            }
            cm_use = colormap if colormap else "inferno"

        elif clean_method == "shap":
            mode_name_str = "default"
            mode_details_dict = {}
            # Sampled KernelSHAP-style superpixel attribution
            samples = 28 if mode == "fast" else 140
            res = self.shap_engine.explain_instance(
                img_float,
                target_class_idx=target_idx,
                num_samples=samples,
                batch_size=32,
                baseline_mode="blur",
                seed=42,
                orig_size=(orig_h, orig_w)
            )
            raw_map = res["normalized_map"]
            is_zero_var = bool(np.std(raw_map) < 1e-6)
            is_diffuse = bool(res.get("is_diffuse", False))
            diffuse_notice = res.get("diffuse_notice", "")
            method_meta = {
                "method_type": "sampled_kernelshap_style",
                "method_name": "Sampled KernelSHAP-style superpixel attribution",
                "exact_enumeration": False,
                "superpixel_algorithm": "SLIC",
                "superpixel_count": res["num_superpixels"],
                "coalition_samples": res["num_samples_evaluated"],
                "baseline_type": "Blurred radiograph baseline (Gaussian blur, sigma=6.0)",
                "efficiency_error": float(res["efficiency_error"]),
                "efficiency_residual_post_hoc": float(res["efficiency_error"]),
                "efficiency_enforcement": "Numerically enforced via post-hoc residual redistribution",
                "efficiency_adjustment_applied": True,
                "target_difference": float(res["target_difference"]),
                "positive_segments": res["top_positive_segments"],
                "negative_segments": res["top_negative_segments"],
                "random_seed": 42,
                "model_scope": "Seed 42 Fold 0 (Single Canonical Checkpoint)",
                "prediction_model_scope": "25-Checkpoint Soft-Vote Ensemble (5 Seeds x 5 Folds)",
                "notice": "Attribution depends on superpixel segmentation and baseline configuration.",
                "is_diffuse": is_diffuse
            }
            cm_use = colormap if colormap else "magma"

        runtime_ms = round((time.time() - t0) * 1000.0, 1)

        # Normalization and sanity
        map_min = float(np.min(raw_map))
        map_max = float(np.max(raw_map))

        # Render visualizations on the registered original image RGB
        overlay_arr = render_overlay(orig_img_rgb, raw_map, colormap=cm_use, alpha=alpha)
        overlay_b64 = array_to_base64_png(overlay_arr)

        # Standalone colored heatmap
        cmap_func = plt.get_cmap(cm_use)
        colored_heat = (cmap_func(np.clip(raw_map, 0.0, 1.0))[:, :, :3] * 255).astype(np.uint8)
        heatmap_b64 = array_to_base64_png(colored_heat)
        original_b64 = array_to_base64_png(orig_img_rgb)

        return {
            "method": clean_method,
            "method_display_name": {
                "gradcam": "Standard Grad-CAM",
                "gradcam++": "Grad-CAM++",
                "gcpp": "Grad-CAM++",
                "lime": "Image LIME",
                "shap": "Sampled KernelSHAP"
            }[clean_method],
            "target_class_index": target_idx,
            "target_class_label": target_label,
            "predicted_class_index": pred_idx,
            "predicted_class_label": pred_label,
            "model_probability": target_prob,
            "predicted_probability": float(base_probs[pred_idx]),
            "probabilities": {
                "normal": float(base_probs[0]),
                "benign": float(base_probs[1]),
                "osteosarcoma": float(base_probs[2]),
                "ewing": float(base_probs[3]),
                "chondrosarcoma": float(base_probs[4])
            },
            "runtime_ms": runtime_ms,
            "map": raw_map.tolist(),
            "map_shape": list(raw_map.shape),
            "map_min": map_min,
            "map_max": map_max,
            "is_zero_variance": is_zero_var,
            "normalization": "min_max_0_1",
            "colormap": cm_use,
            "alpha": alpha,
            "overlay_b64": overlay_b64,
            "heatmap_b64": heatmap_b64,
            "original_b64": original_b64,
            "metadata": method_meta,
            "disclaimer": DISCLAIMERS[clean_method],
            "global_disclaimer": DISCLAIMERS["global"],
            "prediction_model_scope": "25-Checkpoint Soft-Vote Ensemble (5 Seeds x 5 Folds)",
            "explanation_model_scope": method_meta["model_scope"],
            "regulatory_status": "INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY",
            # Backward compatibility aliases:
            "target_class": target_label,
            "heatmap": raw_map.tolist(),
            "heatmap_shape": list(raw_map.shape),
            "min_value": map_min,
            "max_value": map_max,
            "overlay_image": overlay_b64,
            "overlay_base64_png": overlay_b64,
            "mode": mode_name_str,
            "seed_count": 5 if (clean_method == "gradcam" and mode_name_str == "ensemble") else 1,
            "target_layer": "model.features[8]" if clean_method == "gradcam" else "superpixels",
            "cam_width": int(raw_map.shape[1]),
            "cam_height": int(raw_map.shape[0]),
            "cam_statistics": {
                "min": map_min,
                "max": map_max,
                "mean": float(np.mean(raw_map)),
                "std": float(np.std(raw_map))
            },
            "is_diffuse": is_diffuse,
            "diffuse_notice": diffuse_notice,
            "image_dimensions": [orig_w, orig_h],
            "coordinate_system": "REGISTERED_TO_ORIGINAL_UPLOAD",
            "mode_details": mode_details_dict,
            "terminology": "MODEL ATTENTION / MODEL-ASSOCIATED IMAGE REGION"
        }

    def occlusion_sanity_check(
        self,
        pil_image: Image.Image,
        target_class: Optional[Union[int, str]] = None,
        heatmap: Optional[np.ndarray] = None,
        seed: int = 42
    ) -> Dict[str, Any]:
        """
        Phase 17E: Perturbation sanity check for attribution maps.
        Compares top-10% and top-20% CAM deletion against equal-area random deletion.
        Sanity criterion: CAM deletion produces a larger probability drop than equal-area random deletion.
        """
        orig_pil_rgb = pil_image.convert("RGB")
        pil_224 = orig_pil_rgb.resize((224, 224), Image.Resampling.BILINEAR)
        img_float = np.array(pil_224, dtype=np.float32) / 255.0

        base_probs = self.wrapper.predict_proba(img_float)[0]
        target_idx, target_label = self.resolve_target(target_class, base_probs)
        base_p = float(base_probs[target_idx])

        if heatmap is None:
            tensor_in = self.wrapper.preprocess_input(img_float)
            cam_res = self.gradcam_canonical.generate(tensor_in, target_class=target_idx, orig_size=(224, 224))
            cam_map = cam_res["heatmap"]
        else:
            if heatmap.shape != (224, 224):
                cam_pil = Image.fromarray((np.clip(heatmap, 0.0, 1.0) * 255).astype(np.uint8)).resize((224, 224), Image.Resampling.BILINEAR)
                cam_map = np.array(cam_pil).astype(np.float32) / 255.0
            else:
                cam_map = heatmap.copy()

        from scipy.ndimage import gaussian_filter
        blur_baseline = gaussian_filter(img_float, sigma=(6.0, 6.0, 0))

        flat_cam = cam_map.flatten()
        total_px = 224 * 224
        rng = np.random.RandomState(seed)

        # Top 10% CAM vs Random 10%
        k10 = int(0.10 * total_px)
        idx_top10 = np.argpartition(flat_cam, -k10)[-k10:]
        occ_cam10 = img_float.copy()
        occ_cam10.reshape(-1, 3)[idx_top10] = blur_baseline.reshape(-1, 3)[idx_top10]
        p_cam10 = float(self.wrapper.predict_proba(occ_cam10)[0, target_idx])
        drop_cam10 = float(base_p - p_cam10)

        idx_rand10 = rng.choice(total_px, size=k10, replace=False)
        occ_rand10 = img_float.copy()
        occ_rand10.reshape(-1, 3)[idx_rand10] = blur_baseline.reshape(-1, 3)[idx_rand10]
        p_rand10 = float(self.wrapper.predict_proba(occ_rand10)[0, target_idx])
        drop_rand10 = float(base_p - p_rand10)

        # Top 20% CAM vs Random 20%
        k20 = int(0.20 * total_px)
        idx_top20 = np.argpartition(flat_cam, -k20)[-k20:]
        occ_cam20 = img_float.copy()
        occ_cam20.reshape(-1, 3)[idx_top20] = blur_baseline.reshape(-1, 3)[idx_top20]
        p_cam20 = float(self.wrapper.predict_proba(occ_cam20)[0, target_idx])
        drop_cam20 = float(base_p - p_cam20)

        idx_rand20 = rng.choice(total_px, size=k20, replace=False)
        occ_rand20 = img_float.copy()
        occ_rand20.reshape(-1, 3)[idx_rand20] = blur_baseline.reshape(-1, 3)[idx_rand20]
        p_rand20 = float(self.wrapper.predict_proba(occ_rand20)[0, target_idx])
        drop_rand20 = float(base_p - p_rand20)

        passed = bool((drop_cam10 >= drop_rand10) or (drop_cam20 >= drop_rand20))

        return {
            "test_name": "MODEL ATTRIBUTION SANITY CHECK",
            "target_class": target_label,
            "target_class_index": target_idx,
            "base_probability": round(base_p, 4),
            "cam_drop_10": round(drop_cam10, 4),
            "rand_drop_10": round(drop_rand10, 4),
            "cam_drop_20": round(drop_cam20, 4),
            "rand_drop_20": round(drop_rand20, 4),
            "sanity_check_passed": passed,
            "criterion": "CAM deletion produces larger drop than equal-area random deletion (at 10% or 20%)",
            "notice": "Perturbation check verifying model sensitivity to attributed regions. Not proof of anatomical tumor boundaries."
        }

    def compare_all(
        self,
        pil_image: Image.Image,
        target_class: Optional[Union[int, str]] = None,
        alpha: float = 0.55
    ) -> Dict[str, Any]:
        """
        Executes all explainers (Standard Grad-CAM, Grad-CAM++, LIME, SHAP) on the exact same
        image and target class for side-by-side comparative inspection.
        """
        t0 = time.time()

        # Run all methods
        res_gradcam = self.explain(pil_image, method="gradcam", target_class=target_class, colormap="jet", alpha=alpha)
        res_gradcam_pp = self.explain(pil_image, method="gradcam++", target_class=target_class, colormap="jet", alpha=alpha)
        res_lime = self.explain(pil_image, method="lime", target_class=target_class, mode="fast", colormap="inferno", alpha=alpha)
        res_shap = self.explain(pil_image, method="shap", target_class=target_class, mode="fast", colormap="magma", alpha=alpha)

        total_ms = round((time.time() - t0) * 1000.0, 1)

        return {
            "comparison_notice": "Method comparison for research investigation. No ranking or best-method determination is implied.",
            "prediction_model_scope": "25-Checkpoint Soft-Vote Ensemble (5 Seeds x 5 Folds)",
            "target_class_index": res_gradcam["target_class_index"],
            "target_class_label": res_gradcam["target_class_label"],
            "predicted_class_index": res_gradcam["predicted_class_index"],
            "predicted_class_label": res_gradcam["predicted_class_label"],
            "target_probability": res_gradcam["model_probability"],
            "original_b64": res_gradcam["original_b64"],
            "total_runtime_ms": total_ms,
            "methods": {
                "gradcam": res_gradcam,
                "gradcam++": res_gradcam_pp,
                "lime": res_lime,
                "shap": res_shap
            },
            "regulatory_status": "INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY"
        }
