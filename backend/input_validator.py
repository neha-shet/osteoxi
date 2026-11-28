"""
OsteoXAI Multi-Signal Radiograph Validity & Anatomical Input Gate
Provides robust, multi-evidence pre-diagnostic verification to distinguish:
1. Valid Plain Bone Radiograph (passes to diagnostic classifier)
2. Poor Quality / Blank / Corrupt File
3. Non-Radiographic Images (Natural photos, screenshots, documents, charts)
4. Unsupported Medical Modality / Non-Bone Cross-Sectional Images (Axial Brain MRI, Head CT, Ultrasound)

Complies strictly with Scientific Constraints #6, #7, #9:
- Uses multiple convergent signals rather than brittle single-heuristic thresholds.
- Rejects non-bone / invalid images as UNSUPPORTED / INVALID INPUT.
- NEVER routes non-bone images to "Normal Bone".
"""

import os
import numpy as np
from PIL import Image
from scipy import ndimage
from typing import Tuple, Dict, Any, Optional
import torch
import torchvision.models as models
import torchvision.transforms as T

try:
    from skimage import filters, morphology, measure
except ImportError:
    pass

class InputValidator:
    """
    Multi-Signal Evidence Accumulator for Plain Bone Radiograph Input Verification.
    """
    
    # Error Codes
    CODE_VALID = "VALID_BONE_RADIOGRAPH"
    CODE_CORRUPT_OR_EMPTY = "CORRUPT_OR_EMPTY_FILE"
    CODE_POOR_EXPOSURE = "POOR_EXPOSURE_QUALITY"
    CODE_EXTREME_BLUR = "EXTREME_BLUR"
    CODE_CHROMATIC_NON_MEDICAL = "NON_MEDICAL_COLOR_IMAGE"
    CODE_DOCUMENT_OR_CHART = "DOCUMENT_OR_DIAGRAM"
    CODE_NATURAL_SCENE = "NATURAL_PHOTO_LIGHTING"
    CODE_NO_BONE_ANATOMY = "NO_SKELETAL_ANATOMY_DETECTED"
    CODE_UNSUPPORTED_MODALITY = "UNSUPPORTED_MODALITY_CROSS_SECTIONAL"

    _gate_backbone = None
    _gate_coef = None
    _gate_intercept = None
    _gate_transform = None

    @classmethod
    def _init_gate(cls):
        if cls._gate_backbone is None:
            weights_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "weights")
            coef_path = os.path.join(weights_dir, "radiograph_gate_coef.npy")
            intercept_path = os.path.join(weights_dir, "radiograph_gate_intercept.npy")
            if os.path.exists(coef_path) and os.path.exists(intercept_path):
                cls._gate_coef = np.load(coef_path)
                cls._gate_intercept = np.load(intercept_path)
                resnet = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
                resnet.eval()
                cls._gate_backbone = torch.nn.Sequential(*list(resnet.children())[:-1])
                cls._gate_backbone.eval()
                cls._gate_transform = T.Compose([
                    T.Resize((224, 224)),
                    T.ToTensor(),
                    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
                ])

    def __init__(self):
        pass

    def evaluate(self, pil_image: Image.Image) -> Tuple[bool, str, str, Dict[str, Any]]:
        """
        Evaluate uploaded image across multiple validated signals.
        Returns:
            is_valid (bool): True if the image is an acceptable plain bone radiograph.
            error_code (str): Standardized categorical error code.
            clinical_message (str): Detailed, user-facing clinical explanation.
            telemetry (dict): Numerical signal metrics for logging and audit.
        """
        telemetry: Dict[str, Any] = {}
        
        # -------------------------------------------------------------
        # Stage 1: Basic File Integrity & Dimensions
        # -------------------------------------------------------------
        if pil_image is None:
            return False, self.CODE_CORRUPT_OR_EMPTY, "Scanning Failed: Empty or corrupt image file received.", {}
            
        w, h = pil_image.size
        telemetry["width"] = w
        telemetry["height"] = h
        if w < 64 or h < 64:
            return False, self.CODE_CORRUPT_OR_EMPTY, f"Scanning Failed: Image resolution ({w}x{h}) is too low for diagnostic medical evaluation.", telemetry

        # -------------------------------------------------------------
        # Stage 2: Chromaticity / Color Saturation Check
        # Plain radiographs are single-channel transmission projections.
        # Genuine X-rays may have slight sepia or blue PACS tint, but never high saturation.
        # -------------------------------------------------------------
        if pil_image.mode in ("RGB", "RGBA"):
            rgb = np.array(pil_image.convert("RGB"), dtype=np.float32)
            r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
            
            # Channel divergence
            rg_diff = np.abs(r - g)
            rb_diff = np.abs(r - b)
            gb_diff = np.abs(g - b)
            max_diff = np.maximum(np.maximum(rg_diff, rb_diff), gb_diff)
            color_pixel_ratio = float(np.mean(max_diff > 22.0))
            
            # Saturation
            max_c = np.maximum(np.maximum(r, g), b)
            min_c = np.minimum(np.minimum(r, g), b)
            sat = np.where(max_c > 15.0, (max_c - min_c) / (max_c + 1e-6), 0.0)
            mean_sat = float(np.mean(sat))
            p95_sat = float(np.percentile(sat, 95))
            
            telemetry["color_pixel_ratio"] = round(color_pixel_ratio, 4)
            telemetry["mean_saturation"] = round(mean_sat, 4)
            telemetry["p95_saturation"] = round(p95_sat, 4)
            
            # Reject if strong chromatic content (natural color photos, graphics, non-medical images)
            # Authentic plain radiographs are transmission studies with color_pixel_ratio near zero (< 0.03).
            is_chromatic = (color_pixel_ratio > 0.05 and (mean_sat > 0.16 or p95_sat > 0.35)) or \
                           (color_pixel_ratio > 0.25 and mean_sat > 0.08)
            if is_chromatic:
                # Check for monochromatic PACS monitor tint (e.g., cyan/blue or sepia tint)
                # In monochromatic PACS radiographs, virtually all colored pixels share a single constant hue.
                # In polychromatic photos, graphics, or histological slides, hue variation is broad.
                sat_mask = sat > 0.15
                is_pacs_monochrome = False
                if np.sum(sat_mask) > 50:
                    delta = max_c - min_c
                    h = np.zeros_like(max_c)
                    idx_r = (max_c == r) & (delta > 1e-6)
                    h[idx_r] = ((g[idx_r] - b[idx_r]) / delta[idx_r]) % 6
                    idx_g = (max_c == g) & (delta > 1e-6)
                    h[idx_g] = (b[idx_g] - r[idx_g]) / delta[idx_g] + 2
                    idx_b = (max_c == b) & (delta > 1e-6)
                    h[idx_b] = (r[idx_b] - g[idx_b]) / delta[idx_b] + 4
                    h = h / 6.0
                    
                    h_col = h[sat_mask] * 2.0 * np.pi
                    sin_mean = float(np.mean(np.sin(h_col)))
                    cos_mean = float(np.mean(np.cos(h_col)))
                    R = np.sqrt(sin_mean**2 + cos_mean**2)
                    circ_std = float(np.sqrt(max(0.0, -2.0 * np.log(max(1e-6, R)))))
                    telemetry["pacs_tint_circ_hue_std"] = round(circ_std, 4)
                    
                    # Blue/cyan PACS hue: ~0.48-0.68 or sepia: ~0.05-0.18
                    mean_hue = (np.arctan2(sin_mean, cos_mean) / (2.0 * np.pi)) % 1.0
                    telemetry["pacs_tint_mean_hue"] = round(float(mean_hue), 4)
                    
                    if circ_std < 0.18 and ((0.48 <= mean_hue <= 0.68) or (0.05 <= mean_hue <= 0.18)):
                        is_pacs_monochrome = True
                
                if not is_pacs_monochrome:
                    return (
                        False,
                        self.CODE_CHROMATIC_NON_MEDICAL,
                        "Scanning Failed: Non-medical color image or graphic detected. Plain bone radiographs are monochrome transmission studies.",
                        telemetry
                    )

        # Convert to canonical normalized float grayscale
        gray_pil = pil_image.convert("L").resize((384, 384), Image.Resampling.LANCZOS)
        gray_np = np.array(gray_pil, dtype=np.float32) / 255.0
        H, W = gray_np.shape

        # -------------------------------------------------------------
        # Stage 3: Exposure & Sharpness Quality Check
        # -------------------------------------------------------------
        std_dev = float(np.std(gray_np))
        dynamic_range = float(np.max(gray_np) - np.min(gray_np))
        telemetry["std_dev"] = round(std_dev, 4)
        telemetry["dynamic_range"] = round(dynamic_range, 4)

        if std_dev < 0.035 or dynamic_range < 0.18:
            return (
                False,
                self.CODE_POOR_EXPOSURE,
                "Scanning Failed: Blank, unexposed, or contrast-deficient file. Please upload an appropriately exposed plain bone radiograph.",
                telemetry
            )

        # Laplacian blur variance
        laplacian = ndimage.laplace(gray_np)
        blur_variance = float(np.var(laplacian) * 10000.0)
        telemetry["blur_variance"] = round(blur_variance, 2)
        if blur_variance < 0.80 and dynamic_range < 0.30:
            return (
                False,
                self.CODE_EXTREME_BLUR,
                "Scanning Failed: Severe blur or absence of high-frequency radiographic trabecular detail.",
                telemetry
            )

        # -------------------------------------------------------------
        # Stage 4: Photonegative Inversion & Document Check
        # Some legacy clinical PACS export inverted (black bone on white air) radiographs.
        # If the image is inverted, we detect it and evaluate both normal and inverted polarity.
        # -------------------------------------------------------------
        raw_gray_np = gray_np.copy()
        paper_white_fraction = float(np.mean(gray_np > 0.86))
        telemetry["paper_white_fraction"] = round(paper_white_fraction, 4)
        
        # --- ACTIVE AUTHORITY: Unmodified Baseline Production Detector ---
        is_inverted_radiograph = False
        if paper_white_fraction > 0.30 and float(np.mean(gray_np)) > 0.55:
            # Test if inverted polarity possesses bone-like structure
            inv_gray = 1.0 - gray_np
            inv_dark_air = float(np.mean(inv_gray < 0.22))
            if inv_dark_air >= 0.18:
                is_inverted_radiograph = True
                gray_np = inv_gray
                telemetry["is_inverted_radiograph"] = True

        # --- SHADOW VALIDATION MODE: Multi-Zone Candidate Detector (Observation Only) ---
        try:
            cand_mean = float(np.mean(raw_gray_np))
            b_top = float(np.mean(raw_gray_np[:int(H * 0.08), :]))
            b_bot = float(np.mean(raw_gray_np[-int(H * 0.08):, :]))
            b_left = float(np.mean(raw_gray_np[:, :int(W * 0.08)]))
            b_right = float(np.mean(raw_gray_np[:, -int(W * 0.08):]))
            cand_border_mean = (b_top + b_bot + b_left + b_right) / 4.0

            ch, cw = int(H * 0.12), int(W * 0.12)
            c1 = float(np.mean(raw_gray_np[:ch, :cw]))
            c2 = float(np.mean(raw_gray_np[:ch, -cw:]))
            c3 = float(np.mean(raw_gray_np[-ch:, :cw]))
            c4 = float(np.mean(raw_gray_np[-ch:, -cw:]))
            cand_corners = sorted([c1, c2, c3, c4])
            cand_corner_high_2 = (cand_corners[2] + cand_corners[3]) / 2.0

            cy1, cy2 = int(H * 0.30), int(H * 0.70)
            cx1, cx2 = int(W * 0.30), int(W * 0.70)
            cand_center_mean = float(np.mean(raw_gray_np[cy1:cy2, cx1:cx2]))
            cand_gradient = cand_border_mean - cand_center_mean

            shadow_is_inverted = False
            if paper_white_fraction > 0.22 and cand_mean > 0.50:
                cand_inv = 1.0 - raw_gray_np
                if float(np.mean(cand_inv < 0.22)) >= 0.14:
                    shadow_is_inverted = True
            elif cand_border_mean > 0.55 and cand_corner_high_2 > 0.62 and cand_gradient > 0.04:
                cand_inv = 1.0 - raw_gray_np
                if float(np.mean(cand_inv[:int(H * 0.08), :])) < 0.45:
                    shadow_is_inverted = True

            if cand_corners[3] < 0.30 and cand_border_mean < 0.30:
                shadow_is_inverted = False

            telemetry["shadow_polarity_validation"] = {
                "shadow_predicted_inverted": shadow_is_inverted,
                "disagreement_flag": bool(is_inverted_radiograph != shadow_is_inverted),
                "border_mean": round(cand_border_mean, 4),
                "corner_high_2": round(cand_corner_high_2, 4),
                "center_mean": round(cand_center_mean, 4),
                "spatial_gradient": round(cand_gradient, 4),
                "active_production_authority": "baseline_detector_phase31",
                "privacy_notice": "Ephemeral numerical telemetry only. Zero image bytes persisted."
            }
        except Exception as _shadow_err:
            telemetry["shadow_polarity_validation"] = {
                "error": str(_shadow_err),
                "disagreement_flag": False
            }

        if paper_white_fraction > 0.30 and not is_inverted_radiograph:
            return (
                False,
                self.CODE_DOCUMENT_OR_CHART,
                "Scanning Failed: Document, paper page, flowchart, or diagram detected. The background is predominantly paper-white rather than radiographic ambient air.",
                telemetry
            )

        # -------------------------------------------------------------
        # Stage 5: Ambient Dark Air Background Check
        # -------------------------------------------------------------
        dark_air_fraction = float(np.mean(gray_np < 0.22))
        telemetry["dark_air_fraction"] = round(dark_air_fraction, 4)
        
        # Marginal borders and corners
        border_top = float(np.mean(gray_np[:int(H*0.08), :]))
        border_bot = float(np.mean(gray_np[-int(H*0.08):, :]))
        border_left = float(np.mean(gray_np[:, :int(W*0.08)]))
        border_right = float(np.mean(gray_np[:, -int(W*0.08):]))
        border_mean = (border_top + border_bot + border_left + border_right) / 4.0
        telemetry["border_mean"] = round(border_mean, 4)

        corner_h, corner_w = int(H * 0.12), int(W * 0.12)
        c1 = float(np.mean(gray_np[:corner_h, :corner_w]))
        c2 = float(np.mean(gray_np[:corner_h, -corner_w:]))
        c3 = float(np.mean(gray_np[-corner_h:, :corner_w]))
        c4 = float(np.mean(gray_np[-corner_h:, -corner_w:]))
        corners = sorted([c1, c2, c3, c4])
        telemetry["corners_sorted"] = [round(c, 4) for c in corners]

        # Natural lighting or uniform noise rejection:
        # If all four corners and all borders are bright (> 0.42), typical of indoor/outdoor natural photos or uniform noise:
        if corners[0] > 0.42 and corners[1] > 0.48 and border_mean > 0.48:
            return (
                False,
                self.CODE_NATURAL_SCENE,
                "Scanning Failed: Non-radiographic lighting or noise detected. Plain radiographs require unattenuated peripheral air fields.",
                telemetry
            )

        # -------------------------------------------------------------
        # Stage 6: Skeletal Silhouette & Osseous Attenuation Profile
        # -------------------------------------------------------------
        try:
            from skimage import filters
            t_otsu = float(filters.threshold_otsu(gray_np[gray_np > 0.04]))
            bone_thresh = max(0.18, t_otsu * 0.75)
        except Exception:
            bone_thresh = 0.30

        bone_bin = gray_np >= bone_thresh
        bone_coverage = float(np.mean(bone_bin))
        telemetry["bone_coverage"] = round(bone_coverage, 4)

        if bone_coverage < 0.02 or bone_coverage > 0.98:
            return (
                False,
                self.CODE_NO_BONE_ANATOMY,
                f"Scanning Failed: Insufficient or abnormal skeletal bone anatomy detected (Coverage: {bone_coverage*100:.1f}%).",
                telemetry
            )

        # -------------------------------------------------------------
        # Stage 7: Multi-Signal Cross-Sectional (CT / MRI) Discrimination
        # Solves the Brain MRI / Axial CT vulnerability identified in the audit.
        # Combines multiple signals:
        #   1. Cranial / Torso circular concentric perimeter symmetry
        #   2. Absence of longitudinal bone column gradient coherence
        #   3. Uniform 4-quadrant peripheral air surrounding an isolated ellipse
        # -------------------------------------------------------------
        labeled, num_features = ndimage.label(bone_bin)
        if num_features > 0:
            sizes = ndimage.sum(bone_bin, labeled, range(1, num_features + 1))
            largest_idx = int(np.argmax(sizes)) + 1
            main_obj = (labeled == largest_idx)
            
            # Measure properties of largest structure
            obj_y, obj_x = np.where(main_obj)
            y_span = (np.max(obj_y) - np.min(obj_y)) / H
            x_span = (np.max(obj_x) - np.min(obj_x)) / W
            aspect = (x_span + 1e-4) / (y_span + 1e-4)
            telemetry["main_object_aspect"] = round(aspect, 3)

            # Circularity of largest component
            filled_obj = ndimage.binary_fill_holes(main_obj)
            area = float(np.sum(filled_obj))
            eroded = ndimage.binary_erosion(filled_obj)
            perimeter = max(1.0, float(np.sum(filled_obj ^ eroded)))
            circularity = float(4.0 * np.pi * area / (perimeter ** 2))
            telemetry["main_object_circularity"] = round(circularity, 3)

            # Check if all four borders are uniformly dark air (typical of centered axial head/torso CT/MRI)
            all_four_borders_isolated = (
                border_top < 0.08 and border_bot < 0.08 and border_left < 0.08 and border_right < 0.08
            )
            telemetry["all_borders_isolated_air"] = all_four_borders_isolated

            # Check for radial symmetry (cranial vault envelope)
            cy = float(np.mean(obj_y))
            cx = float(np.mean(obj_x))
            dist_to_center = np.sqrt((obj_x - cx)**2 + (obj_y - cy)**2)
            dist_std_ratio = float(np.std(dist_to_center) / (np.mean(dist_to_center) + 1e-4))
            telemetry["radial_distance_std_ratio"] = round(dist_std_ratio, 3)

            # Multi-signal convergence test:
            # If the structure is circular/elliptical (circularity > 0.65), perfectly centered with isolated air on ALL 4 borders,
            # AND has radial symmetry (dist_std_ratio < 0.42) with square aspect ratio (0.70 < aspect < 1.40):
            if all_four_borders_isolated and circularity > 0.65 and dist_std_ratio < 0.42 and 0.70 <= aspect <= 1.40:
                # Plain bone X-rays feature directional cortical shafts spanning at least one border edge
                touches_any_border = (
                    np.any(main_obj[:2, :]) or np.any(main_obj[-2:, :]) or 
                    np.any(main_obj[:, :2]) or np.any(main_obj[:, -2:])
                )
                if not touches_any_border:
                    return (
                        False,
                        self.CODE_UNSUPPORTED_MODALITY,
                        "Scanning Failed: Unsupported cross-sectional modality detected (Axial Head MRI / CT scan). OsteoXAI is trained and validated specifically for plain projection bone radiographs.",
                        telemetry
                    )

        # -------------------------------------------------------------
        # Stage 8: Deep Feature Radiograph Discriminator Gate
        # Distinguishes genuine plain radiographs from monochrome photos,
        # natural scenes, landscapes, and non-skeletal graphics.
        # -------------------------------------------------------------
        self._init_gate()
        if self._gate_backbone is not None and self._gate_coef is not None:
            rgb_conv = pil_image.convert("RGB")
            t_gate = self._gate_transform(rgb_conv).unsqueeze(0)
            with torch.no_grad():
                f_gate = self._gate_backbone(t_gate).squeeze().numpy()
            norm_g = float(np.linalg.norm(f_gate))
            if norm_g > 1e-8:
                f_gate = f_gate / norm_g
            logit_g = float(np.dot(f_gate, self._gate_coef) + self._gate_intercept)
            prob_radiograph = float(1.0 / (1.0 + np.exp(-logit_g)))
            telemetry["deep_radiograph_prob"] = round(prob_radiograph, 4)

            if prob_radiograph < 0.50:
                return (
                    False,
                    self.CODE_NATURAL_SCENE,
                    f"Scanning Failed: Non-radiographic image detected (Deep feature confidence: {(1.0 - prob_radiograph)*100:.1f}% non-medical). OsteoXAI is trained and validated specifically for plain projection skeletal radiographs.",
                    telemetry
                )

        # Image passed all convergent signals
        return True, self.CODE_VALID, "Valid plain bone radiograph confirmed.", telemetry
