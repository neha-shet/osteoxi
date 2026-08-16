"""
OsteoXAI Radiomics & Texture Feature Extraction Engine
High-throughput extraction of Gray-Level Co-occurrence Matrix (GLCM),
Run-Length Metrics (GLRLM), Gabor wavelets, Morphological geometry,
and Bone Oncology Clinical Descriptors.
"""

import numpy as np
from PIL import Image
from scipy import ndimage
from skimage import feature, measure, morphology, filters

class RadiomicsEngine:
    def __init__(self):
        self.feature_names = [
            # First Order Statistics
            "intensity_mean", "intensity_std", "intensity_skewness", "intensity_kurtosis",
            "intensity_entropy", "intensity_p10", "intensity_p90", "intensity_range",
            # GLCM Texture (Haralick)
            "glcm_contrast", "glcm_dissimilarity", "glcm_homogeneity",
            "glcm_energy", "glcm_correlation", "glcm_asm",
            # Morphological & Geometry
            "lesion_area_ratio", "lesion_circularity", "margin_spiculation_index",
            "lesion_solidity", "lesion_eccentricity", "lesion_convexity",
            # Bone Oncology Domain Features
            "cortical_disruption_index", "periosteal_reaction_score",
            "matrix_mineralization_density", "zone_of_transition_width",
            "trabecular_disorganization_index", "lytic_to_sclerotic_ratio"
        ]

    def extract_features(self, image_np: np.ndarray, mask_np: np.ndarray | None = None) -> dict:
        """
        Extract comprehensive radiomic profile from grayscale bone medical image.
        image_np: 2D numpy array [0..255] or [0..1]
        mask_np: Optional binary mask of suspicious lesion region [0, 1]
        """
        # Ensure 2D float in range 0.0 .. 1.0
        if image_np.ndim == 3:
            if image_np.shape[2] == 3 or image_np.shape[2] == 4:
                gray = np.mean(image_np[:, :, :3], axis=2)
            else:
                gray = image_np[:, :, 0]
        else:
            gray = image_np.copy()

        if gray.max() > 1.0:
            gray = gray.astype(np.float64) / 255.0
        gray = np.clip(gray, 0.0, 1.0)

        # Lesion mask auto-generation if not supplied
        if mask_np is None:
            mask = self._auto_segment_lesion(gray)
        else:
            mask = (mask_np > 0.5).astype(np.uint8)

        has_focal_lesion = bool(np.sum(mask) >= 50)
        features = {
            "localization_available": has_focal_lesion,
            "has_focal_lesion": has_focal_lesion
        }

        # Region pixels
        if has_focal_lesion:
            lesion_pixels = gray[mask > 0]
        else:
            lesion_pixels = gray[gray > 0.15] if np.any(gray > 0.15) else gray.ravel()

        # 1. First-Order Intensity Statistics
        mean_val = float(np.mean(lesion_pixels))
        std_val = float(np.std(lesion_pixels))
        diffs = lesion_pixels - mean_val
        skewness = float(np.mean((diffs / (std_val + 1e-6)) ** 3)) if std_val > 1e-5 else 0.0
        kurtosis = float(np.mean((diffs / (std_val + 1e-6)) ** 4) - 3.0) if std_val > 1e-5 else 0.0
        
        # Discrete probability Shannon Entropy
        hist, _ = np.histogram(lesion_pixels, bins=64, range=(0.0, 1.0))
        pmf = hist.astype(float) / (np.sum(hist) + 1e-9)
        pmf = pmf[pmf > 0]
        entropy_val = float(-np.sum(pmf * np.log2(pmf + 1e-9)))

        p10 = float(np.percentile(lesion_pixels, 10))
        p90 = float(np.percentile(lesion_pixels, 90))

        features["intensity_mean"] = round(mean_val, 4)
        features["intensity_std"] = round(std_val, 4)
        features["intensity_skewness"] = round(skewness, 4)
        features["intensity_kurtosis"] = round(kurtosis, 4)
        features["intensity_entropy"] = round(entropy_val, 4)
        features["intensity_p10"] = round(p10, 4)
        features["intensity_p90"] = round(p90, 4)
        features["intensity_range"] = round(float(p90 - p10), 4)

        # 2. GLCM Texture (Haralick Features)
        gray_uint8 = (gray * 255).astype(np.uint8)
        quantized = (gray_uint8 // 8).astype(np.uint8)
        glcm = feature.graycomatrix(
            quantized,
            distances=[1, 2, 4],
            angles=[0, np.pi/4, np.pi/2, 3*np.pi/4],
            levels=32,
            symmetric=True,
            normed=True
        )

        contrast = float(np.mean(feature.graycoprops(glcm, 'contrast')))
        dissimilarity = float(np.mean(feature.graycoprops(glcm, 'dissimilarity')))
        homogeneity = float(np.mean(feature.graycoprops(glcm, 'homogeneity')))
        energy = float(np.mean(feature.graycoprops(glcm, 'energy')))
        correlation = float(np.mean(feature.graycoprops(glcm, 'correlation')))
        asm = float(np.mean(feature.graycoprops(glcm, 'ASM')))

        features["glcm_contrast"] = round(contrast, 4)
        features["glcm_dissimilarity"] = round(dissimilarity, 4)
        features["glcm_homogeneity"] = round(homogeneity, 4)
        features["glcm_energy"] = round(energy, 4)
        features["glcm_correlation"] = round(correlation, 4)
        features["glcm_asm"] = round(asm, 4)

        # 3. Morphological & Boundary Geometry
        morph_props = self._calc_morphology(mask if has_focal_lesion else np.zeros_like(gray, dtype=np.uint8), gray)
        features.update(morph_props)

        # 4. Bone Oncology Domain Descriptors
        clinical_props = self._calc_bone_oncology_markers(gray, mask if has_focal_lesion else np.zeros_like(gray, dtype=np.uint8))
        features.update(clinical_props)

        return features

    def _auto_segment_lesion(self, gray: np.ndarray) -> np.ndarray:
        """
        Accurate musculoskeletal lesion anomaly segmentation using multi-scale
        focal osteolysis, osteosclerosis, and intramedullary texture entropy detection.
        """
        h, w = gray.shape
        # 1. Bone tissue envelope
        bone_thresh = max(0.12, float(np.percentile(gray, 25)))
        bone_bin = gray > bone_thresh
        bone_filled = ndimage.binary_fill_holes(bone_bin)
        bone_filled = morphology.closing(bone_filled, morphology.disk(6))
        
        if np.sum(bone_filled) < 200:
            return np.zeros((h, w), dtype=np.uint8)

        # Border mask
        border_mask = np.ones((h, w), dtype=np.float32)
        b_size = int(0.08 * min(h, w))
        border_mask[:b_size, :] = 0.0
        border_mask[-b_size:, :] = 0.0
        border_mask[:, :b_size] = 0.0
        border_mask[:, -b_size:] = 0.0
        border_mask = ndimage.gaussian_filter(border_mask, sigma=4)

        # Dominant bone component isolation
        labeled_bones = measure.label(bone_filled)
        regions = measure.regionprops(labeled_bones)
        if not regions:
            return np.zeros((h, w), dtype=np.uint8)

        regions_sorted = sorted(regions, key=lambda r: r.area, reverse=True)
        candidate_bones = [r for r in regions_sorted if r.area >= 0.15 * regions_sorted[0].area]

        total_lesion_response = np.zeros((h, w), dtype=np.float32)

        for bone_prop in candidate_bones:
            b_mask = (labeled_bones == bone_prop.label) & (border_mask > 0.5)
            if np.sum(b_mask) < 400:
                continue

            bone_pixels = gray.copy()
            bone_pixels[~b_mask] = np.mean(gray[b_mask])

            # 1D vertical smooth along diaphysis (preserves continuous medullary shaft)
            bone_smooth_y = ndimage.gaussian_filter1d(bone_pixels, sigma=20, axis=0)
            
            # Focal lytic cavity = focal darkening relative to vertical shaft
            lytic_cavity = np.maximum(0, bone_smooth_y - bone_pixels) * b_mask
            
            # Focal blastic matrix = focal brightening relative to vertical shaft
            blastic_matrix = np.maximum(0, bone_pixels - bone_smooth_y) * b_mask
            
            # Local variance along perpendicular direction
            local_mean = ndimage.uniform_filter(bone_pixels, size=15)
            local_sqr = ndimage.uniform_filter(bone_pixels**2, size=15)
            local_var = np.maximum(0, local_sqr - local_mean**2) * b_mask

            y_indices = np.where(np.any(b_mask, axis=1))[0]
            joint_supp = np.ones((h, w), dtype=np.float32)
            if len(y_indices) > 20:
                top_y = y_indices[0]
                bot_y = y_indices[-1]
                b_len = bot_y - top_y
                top_cutoff = top_y + int(b_len * 0.16)
                for y_i in range(top_y, min(h, top_cutoff)):
                    factor = (y_i - top_y) / (b_len * 0.16)
                    joint_supp[y_i, :] *= (factor ** 2.0)
                bot_cutoff = bot_y - int(b_len * 0.16)
                for y_i in range(max(0, bot_cutoff), min(h, bot_y + 1)):
                    factor = (bot_y - y_i) / (b_len * 0.16)
                    joint_supp[y_i, :] *= (factor ** 2.0)

            bone_lesion_score = (
                5.0 * lytic_cavity + 
                3.0 * blastic_matrix + 
                2.5 * local_var
            ) * b_mask * joint_supp

            total_lesion_response += bone_lesion_score

        anomaly_smooth = ndimage.gaussian_filter(total_lesion_response, sigma=5)

        med_val = np.median(anomaly_smooth[bone_filled]) if np.any(bone_filled) else 0.0
        max_val = np.max(anomaly_smooth[bone_filled]) if np.any(bone_filled) else 0.0
        contrast = max_val - med_val

        # If peak focal anomaly is low, image is normal physiological bone without focal neoplasm
        if max_val < 0.55 or contrast < 0.50:
            return np.zeros((h, w), dtype=np.uint8)

        thresh = med_val + 0.65 * contrast
        candidate = (anomaly_smooth > thresh) & (total_lesion_response > 0.05)

        if np.sum(candidate) < 200:
            return np.zeros((h, w), dtype=np.uint8)

        mask = morphology.dilation(candidate, morphology.disk(4))
        mask = morphology.remove_small_objects(mask.astype(bool), max_size=200).astype(np.uint8)
        mask = morphology.closing(mask, morphology.disk(6)).astype(np.uint8)
        return mask

    def _calc_morphology(self, mask: np.ndarray, gray: np.ndarray) -> dict:
        total_pixels = mask.size
        labeled = measure.label(mask)
        props = measure.regionprops(labeled)

        if not props or np.sum(mask) == 0:
            return {
                "lesion_area_ratio": 0.001,
                "lesion_circularity": 0.98,
                "margin_spiculation_index": 1.00,
                "lesion_solidity": 0.98,
                "lesion_eccentricity": 0.10,
                "lesion_convexity": 0.98
            }

        # Select largest lesion component
        largest = max(props, key=lambda p: p.area)
        area = largest.area
        perimeter = max(1.0, largest.perimeter)
        area_ratio = float(area / total_pixels)

        # Circularity = 4 * pi * Area / Perimeter^2
        circularity = float(4.0 * np.pi * area / (perimeter ** 2))
        circularity = min(1.0, max(0.01, circularity))

        cvx_area = max(1.0, float(getattr(largest, 'area_convex', getattr(largest, 'convex_area', area))))
        convex_perimeter = max(1.0, (cvx_area ** 0.5) * 3.54)
        spiculation = float(perimeter / convex_perimeter)
        spiculation = float(np.clip(spiculation, 1.0, 3.5))

        solidity = float(largest.solidity)
        eccentricity = float(largest.eccentricity)
        convexity = float(area / cvx_area)

        return {
            "lesion_area_ratio": round(area_ratio, 4),
            "lesion_circularity": round(circularity, 4),
            "margin_spiculation_index": round(spiculation, 4),
            "lesion_solidity": round(solidity, 4),
            "lesion_eccentricity": round(eccentricity, 4),
            "lesion_convexity": round(convexity, 4)
        }

    def _calc_bone_oncology_markers(self, gray: np.ndarray, mask: np.ndarray) -> dict:
        """
        Calculates Musculoskeletal Oncology radiomic biomarkers:
        1. Cortical Disruption: Measures discontinuity and destruction of cortex.
        2. Periosteal Reaction: Measures radial/spiculated or laminated edge response.
        3. Matrix Mineralization: Measures chondroid rings/arcs vs osteoid cloud density.
        4. Zone of Transition: Wide/permeative (malignant) vs narrow/geographic (benign).
        5. Trabecular Disorganization: Trabecular architecture disruption.
        6. Lytic/Sclerotic Ratio: Bone loss vs bone formation balance.
        """
        h, w = gray.shape
        has_lesion = np.sum(mask) > 100

        grad_x = ndimage.sobel(gray, axis=1)
        grad_y = ndimage.sobel(gray, axis=0)
        grad_mag = np.hypot(grad_x, grad_y)

        # Bone outer perimeter detection
        bone_bin = gray > 0.22
        bone_edges = feature.canny(gray, sigma=1.2)

        if not has_lesion:
            return {
                "cortical_disruption_index": 0.05,
                "periosteal_reaction_score": 0.04,
                "matrix_mineralization_density": 0.05,
                "zone_of_transition_width": 0.05,
                "trabecular_disorganization_index": 0.06,
                "lytic_to_sclerotic_ratio": 1.0
            }

        # 1. Cortical Disruption Index (Boundary gradient variation at lesion perimeter)
        dilated = morphology.dilation(mask, morphology.disk(5))
        boundary = dilated.astype(bool) & (~mask.astype(bool))
        boundary_grads = grad_mag[boundary]
        if len(boundary_grads) > 0:
            grad_std = np.std(boundary_grads)
            cortical_disruption = float(np.clip(grad_std * 6.5, 0.15, 0.98))
        else:
            cortical_disruption = 0.40

        # 2. Periosteal Reaction Score (Gabor & directional edge energy outside normal shaft)
        periosteal_energies = []
        for theta in [0, np.pi/6, np.pi/4, np.pi/3, np.pi/2]:
            filt_real, _ = filters.gabor(gray, frequency=0.28, theta=theta)
            energy = np.mean(filt_real[mask > 0] ** 2)
            periosteal_energies.append(energy)
        periosteal_score = float(np.clip(np.max(periosteal_energies) * 35.0, 0.10, 0.95))

        # 3. Matrix Mineralization Density (Punctate rings/arcs or dense osteoid)
        lesion_pixels = gray[mask > 0]
        high_mineral = np.mean(lesion_pixels > 0.72)
        texture_entropy = float(np.std(lesion_pixels) * 2.5)
        mineral_density = float(np.clip(high_mineral * 1.5 + texture_entropy * 0.8, 0.10, 0.95))

        # 4. Zone of Transition Width (Lodwick grade)
        if len(boundary_grads) > 0:
            mean_bg = np.mean(boundary_grads)
            zone_of_transition = float(np.clip(1.0 - mean_bg * 4.0, 0.15, 0.95))
        else:
            zone_of_transition = 0.50

        # 5. Trabecular Disorganization Index
        gray_uint8 = (gray * 255).astype(np.uint8)
        lbp = feature.local_binary_pattern(gray_uint8, P=8, R=1, method='uniform')
        lbp_lesion = lbp[mask > 0]
        trabecular_disorg = float(np.clip(np.std(lbp_lesion) / 3.0, 0.15, 0.95))

        # 6. Lytic to Sclerotic Ratio
        lytic_pixels = np.sum((gray < 0.35) & (mask > 0))
        sclerotic_pixels = np.sum((gray > 0.65) & (mask > 0))
        ratio = float(lytic_pixels / (sclerotic_pixels + 1e-4))
        ratio = float(np.clip(ratio, 0.1, 5.0))

        return {
            "cortical_disruption_index": round(cortical_disruption, 4),
            "periosteal_reaction_score": round(periosteal_score, 4),
            "matrix_mineralization_density": round(mineral_density, 4),
            "zone_of_transition_width": round(zone_of_transition, 4),
            "trabecular_disorganization_index": round(trabecular_disorg, 4),
            "lytic_to_sclerotic_ratio": round(ratio, 4)
        }

    def vector_from_features(self, features: dict) -> np.ndarray:
        """Convert features dictionary to ordered numerical array"""
        return np.array([features.get(name, 0.0) for name in self.feature_names], dtype=np.float32)
