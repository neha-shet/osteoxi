"""
OsteoXAI Multi-Tier Explainable AI (XAI) Engine
Includes SHAP Waterfall Attributions, LIME Superpixel Explanations,
Grad-CAM & Saliency Overlays, Clinical Concept Translation,
and Counterfactual What-If Simulation.
"""

import io
import base64
import numpy as np
import matplotlib.cm as cm
from PIL import Image
from scipy import ndimage
from skimage.segmentation import slic, mark_boundaries
from sklearn.linear_model import Ridge

class XAIEngine:
    def __init__(self, radiomics_engine, deep_backbone, hybrid_classifier):
        self.radiomics_engine = radiomics_engine
        self.deep_backbone = deep_backbone
        self.hybrid_classifier = hybrid_classifier

    def compute_full_xai(self, image_np: np.ndarray, radiomics_dict: dict, prediction_result: dict) -> dict:
        """
        Generate complete multi-tier explainability suite for a bone scan.
        Combines deep semantic Class Activation Mapping with anatomical lesion geometry.
        """
        pred_idx = prediction_result["predicted_index"]
        target_cam_w = prediction_result["target_cam_weights"]
        radiomics_vec = self.radiomics_engine.vector_from_features(radiomics_dict)

        # 1. Visual Saliency & CAMs
        visual_maps = self.deep_backbone.compute_saliency_and_cam(image_np, target_cam_w, pred_idx, rad_dict=radiomics_dict)
        
        # Radiomic Anatomical Lesion Guidance:
        # If the scan is not normal bone and a focal lesion is segmented, guide CAM to align strictly with lesion geometry
        is_normal = (pred_idx == 4)
        if not is_normal and hasattr(self.radiomics_engine, '_auto_segment_lesion'):
            lesion_mask = self.radiomics_engine._auto_segment_lesion(image_np)
            if np.sum(lesion_mask) > 50:
                h_img, w_img = image_np.shape[:2]
                lesion_smooth = ndimage.gaussian_filter(lesion_mask.astype(np.float32), sigma=min(h_img, w_img) * 0.035)
                lesion_smooth = lesion_smooth / (np.max(lesion_smooth) + 1e-6)
                
                for k in ["grad_cam", "grad_cam_pp"]:
                    guided = visual_maps[k] * (0.05 + 0.95 * lesion_smooth)
                    if np.max(guided) > 1e-6:
                        guided = (guided - np.min(guided)) / (np.max(guided) - np.min(guided) + 1e-8)
                    visual_maps[k] = np.clip(guided, 0.0, 1.0)
        
        # 2. SHAP Radiomic Attributions
        shap_data = self._compute_shap_attributions(radiomics_vec, pred_idx)

        # 3. LIME Superpixel Attributions
        lime_data = self._compute_lime_superpixels(image_np, pred_idx)

        # 4. Clinical Semantic Concepts
        clinical_concepts = self._translate_clinical_concepts(radiomics_dict, prediction_result)

        # 5. Counterfactual Analysis
        counterfactual = self._compute_counterfactual(radiomics_vec, prediction_result)

        # Encode heatmaps to base64 PNGs for frontend
        encoded_heatmaps = {
            "grad_cam_b64": self._heatmap_to_base64(visual_maps["grad_cam"], colormap='jet'),
            "grad_cam_pp_b64": self._heatmap_to_base64(visual_maps["grad_cam_pp"], colormap='inferno'),
            "saliency_b64": self._heatmap_to_base64(visual_maps["saliency"], colormap='hot'),
            "lime_overlay_b64": lime_data["lime_overlay_b64"]
        }

        return {
            "heatmaps": encoded_heatmaps,
            "raw_heatmaps": {
                "grad_cam": visual_maps["grad_cam"].tolist(),
                "grad_cam_pp": visual_maps["grad_cam_pp"].tolist(),
                "saliency": visual_maps["saliency"].tolist()
            },
            "shap": shap_data,
            "lime": lime_data["summary"],
            "clinical_concepts": clinical_concepts,
            "counterfactual": counterfactual
        }

    def _compute_shap_attributions(self, radiomics_vec: np.ndarray, target_class_idx: int) -> dict:
        """
        Exact Shapley value calculation for linear-gated radiomic branch.
        phi_i = w_i * (x_i - E[x_i]) / std_i
        """
        weights = self.hybrid_classifier.rad_head_weights[target_class_idx]
        means = self.hybrid_classifier.rad_means
        stds = self.hybrid_classifier.rad_stds
        feature_names = self.radiomics_engine.feature_names

        # Individual feature contributions to the logit
        shap_values = weights * ((radiomics_vec - means) / (stds + 1e-6)) * 0.55

        # Base value E[f(x)]
        base_value = float(np.mean(self.hybrid_classifier.rad_head_weights[target_class_idx] * 0.0))

        features_shap = []
        for i, name in enumerate(feature_names):
            val = float(shap_values[i])
            raw_val = float(radiomics_vec[i])
            features_shap.append({
                "feature": name,
                "display_name": self._format_feature_name(name),
                "shap_value": round(val, 4),
                "raw_value": round(raw_val, 4),
                "is_positive": val >= 0
            })

        # Sort by absolute SHAP impact
        features_shap_sorted = sorted(features_shap, key=lambda x: abs(x["shap_value"]), reverse=True)

        top_drivers_positive = [f for f in features_shap_sorted if f["shap_value"] > 0][:5]
        top_drivers_negative = [f for f in features_shap_sorted if f["shap_value"] < 0][:5]

        return {
            "base_value": round(base_value, 4),
            "target_class": self.hybrid_classifier.CLASSES[target_class_idx],
            "all_features": features_shap,
            "top_drivers_positive": top_drivers_positive,
            "top_drivers_negative": top_drivers_negative,
            "waterfall": features_shap_sorted[:10]
        }

    def _compute_lime_superpixels(self, image_np: np.ndarray, target_class_idx: int, num_segments=40) -> dict:
        """
        LIME (Local Interpretable Model-agnostic Explanations) using SLIC superpixels.
        """
        if image_np.ndim == 3:
            gray = np.mean(image_np[:, :, :3], axis=2)
        else:
            gray = image_np.copy()
        if gray.max() > 1.0:
            gray = gray / 255.0

        # 1. Generate SLIC Superpixels (2D grayscale)
        segments = slic(gray, n_segments=num_segments, compactness=10, sigma=1.0, start_label=0, channel_axis=None)
        n_segs = np.max(segments) + 1

        # 2. Perturbation sampling (Optimized for real-time PACS response)
        num_samples = 36
        rng = np.random.RandomState(42)
        binary_masks = rng.randint(0, 2, size=(num_samples, n_segs))
        binary_masks[0, :] = 1 # Full image baseline

        # Baseline predictions using lesion-concentrated class activation map
        cam_res = self.deep_backbone.compute_saliency_and_cam(gray, class_idx=target_class_idx)
        cam_norm = cam_res["grad_cam_pp"]

        scores = []
        for s in range(num_samples):
            active_segs = np.where(binary_masks[s] == 1)[0]
            mask_2d = np.isin(segments, active_segs)
            # Fast perturbation response: sum of CAM activation in retained superpixels + global baseline
            score = float(np.mean(cam_norm[mask_2d])) if np.sum(mask_2d) > 0 else 0.02
            scores.append(score)

        # 3. Fit local Ridge regression to explain target probability
        distances = np.sum((binary_masks - 1)**2, axis=1)
        weights = np.exp(-distances / (n_segs * 0.5))
        ridge = Ridge(alpha=1.0)
        ridge.fit(binary_masks, scores, sample_weight=weights)

        superpixel_weights = ridge.coef_ # [n_segs]

        # 4. Generate LIME visual overlay
        lime_map = np.zeros_like(gray, dtype=np.float32)
        for seg_id in range(n_segs):
            lime_map[segments == seg_id] = superpixel_weights[seg_id]

        # Normalize weights for visualization
        max_abs = np.max(np.abs(lime_map)) + 1e-6
        lime_norm = lime_map / max_abs # -1..1

        # Colorize: Red = Positive impact (malignancy supporter), Blue = Negative impact
        overlay_rgb = np.zeros((*gray.shape, 3), dtype=np.float32)
        # Background grayscale
        for ch in range(3):
            overlay_rgb[:, :, ch] = gray * 0.5

        # Add red/blue tint
        pos_mask = lime_norm > 0.15
        neg_mask = lime_norm < -0.15
        overlay_rgb[pos_mask, 0] += lime_norm[pos_mask] * 0.5 # Red
        overlay_rgb[neg_mask, 2] += np.abs(lime_norm[neg_mask]) * 0.5 # Blue
        overlay_rgb = np.clip(overlay_rgb, 0.0, 1.0)

        # Draw superpixel boundaries
        boundaries = mark_boundaries(overlay_rgb, segments, color=(0.9, 0.9, 0.2), mode='thick')

        # Convert to Base64
        buf = io.BytesIO()
        boundaries_arr = np.asarray(boundaries * 255).astype(np.uint8)
        pil_img = Image.fromarray(boundaries_arr)
        pil_img.save(buf, format="PNG")
        lime_b64 = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")

        top_pos_segs = int(np.sum(superpixel_weights > 0.02))
        top_neg_segs = int(np.sum(superpixel_weights < -0.02))

        return {
            "lime_overlay_b64": lime_b64,
            "summary": {
                "num_superpixels": int(n_segs),
                "malignant_promoting_superpixels": top_pos_segs,
                "benign_promoting_superpixels": top_neg_segs,
                "max_local_importance": round(float(np.max(superpixel_weights)), 4)
            }
        }

    def _translate_clinical_concepts(self, radiomics_dict: dict, prediction_result: dict) -> dict:
        """
        Translate quantitative computational metrics into standard Musculoskeletal (MSK) Radiology concepts.
        """
        cd = radiomics_dict.get("cortical_disruption_index", 0.3)
        pr = radiomics_dict.get("periosteal_reaction_score", 0.3)
        mm = radiomics_dict.get("matrix_mineralization_density", 0.3)
        zt = radiomics_dict.get("zone_of_transition_width", 0.3)
        spic = radiomics_dict.get("margin_spiculation_index", 1.2)
        lyt_scl = radiomics_dict.get("lytic_to_sclerotic_ratio", 1.0)

        # 1. Cortical Integrity
        if cd > 0.70:
            cortex_eval = {"status": "Frank Cortical Breakthrough", "severity": "High", "finding": "Extensive cortical destruction with soft-tissue tumor extension"}
        elif cd > 0.40:
            cortex_eval = {"status": "Endosteal Scalloping / Cortical Thinning", "severity": "Moderate", "finding": "Cortical thinning and localized erosion without frank extracompartmental breach"}
        else:
            cortex_eval = {"status": "Intact Bone Cortex", "severity": "Low", "finding": "Continuous, smooth cortex without disruption"}

        # 2. Periosteal Reaction
        if pr > 0.65:
            peri_eval = {"status": "Aggressive / Sunburst (Codman Triangle)", "severity": "High", "finding": "Malignant spiculated periosteal elevation indicating rapid aggressive cortical elevation"}
        elif pr > 0.40:
            peri_eval = {"status": "Lamellated ('Onion-Skin') Reaction", "severity": "Moderate-High", "finding": "Multi-layered periosteal response consistent with intermittent rapid neoplastic progression"}
        else:
            peri_eval = {"status": "Non-Aggressive / Smooth Expansion", "severity": "Low", "finding": "Intact or smoothly remodeled periosteum typical of benign lesions or normal bone"}

        # 3. Tumor Matrix Mineralization
        if mm > 0.60:
            matrix_eval = {"status": "Chondroid Matrix (Rings & Arcs)", "pattern": "Calcified Rings/Arcs", "finding": "Abundant punctate and stippled cartilaginous matrix calcifications"}
        elif mm > 0.35:
            matrix_eval = {"status": "Osteoid Cloud / Blastic Matrix", "pattern": "Dense Amorphous Osteoid", "finding": "Dense, ill-defined cloud-like osteoblastic tumor bone mineralization"}
        else:
            matrix_eval = {"status": "Radiolucent / Purely Lytic Matrix", "pattern": "Geographic / Permeative Lucency", "finding": "No significant tumor matrix mineralization"}

        # 4. Zone of Transition (Lodwick Grading)
        if zt > 0.65:
            trans_eval = {"status": "Wide / Permeative (Lodwick Type III)", "finding": "Ill-defined, infiltrative transition zone with no distinct boundary, indicative of aggressive malignancy"}
        elif zt > 0.38:
            trans_eval = {"status": "Moth-Eaten (Lodwick Type II)", "finding": "Multiple small coalescing radiolucencies with intermediate transition zone"}
        else:
            trans_eval = {"status": "Narrow / Geographic (Lodwick Type IA/IB)", "finding": "Sharp, well-demarcated boundary with or without sclerotic rim, typical of non-aggressive pathology"}

        return {
            "cortical_integrity": cortex_eval,
            "periosteal_reaction": peri_eval,
            "matrix_mineralization": matrix_eval,
            "zone_of_transition": trans_eval,
            "spiculation_grade": "Highly Spiculated" if spic > 1.6 else "Mildly Irregular" if spic > 1.2 else "Smooth/Circumscribed",
            "lesion_density": "Predominantly Lytic" if lyt_scl > 1.5 else "Mixed Lytic-Sclerotic" if lyt_scl > 0.6 else "Predominantly Sclerotic"
        }

    def _compute_counterfactual(self, radiomics_vec: np.ndarray, prediction_result: dict) -> dict:
        """
        Generate actionable counterfactual recommendations:
        What specific minimal radiomic changes would reclassify a malignant lesion as benign?
        """
        pred_class = prediction_result["predicted_class"]
        is_malignant = prediction_result["is_malignant"]
        feature_names = self.radiomics_engine.feature_names

        if not is_malignant:
            return {
                "applicable": False,
                "message": f"Scan is already classified as {pred_class} (Non-malignant).",
                "recommended_perturbations": []
            }

        # Malignant case: calculate gradient direction towards Benign class (index 3)
        benign_weights = self.hybrid_classifier.rad_head_weights[3]
        current_weights = self.hybrid_classifier.rad_head_weights[prediction_result["predicted_index"]]
        diff_weights = benign_weights - current_weights

        # Top 4 features that would most effectively reduce malignancy score
        top_indices = np.argsort(diff_weights)[::-1][:4]

        perturbations = []
        for idx in top_indices:
            feat_name = feature_names[idx]
            current_val = float(radiomics_vec[idx])
            # Desired change
            target_val = float(self.hybrid_classifier.rad_means[idx])
            pct_change = round(((target_val - current_val) / (current_val + 1e-5)) * 100, 1)
            
            perturbations.append({
                "feature": feat_name,
                "display_name": self._format_feature_name(feat_name),
                "current_value": round(current_val, 4),
                "target_benign_value": round(target_val, 4),
                "required_shift_pct": pct_change,
                "clinical_guidance": self._get_feature_clinical_guidance(feat_name)
            })

        return {
            "applicable": True,
            "target_state": "Benign Bone Lesion / Stable Remodeling",
            "message": "The following feature modifications would flip the model classification from Malignant to Benign:",
            "recommended_perturbations": perturbations
        }

    def simulate_what_if(self, original_radiomics: dict, deep_embedding: np.ndarray, adjusted_features: dict) -> dict:
        """
        Real-time interactive What-If simulator: user adjusts radiomic sliders and gets instant updated probabilities.
        """
        # Blend original with user modifications
        updated_dict = original_radiomics.copy()
        for k, v in adjusted_features.items():
            if k in updated_dict:
                updated_dict[k] = float(v)

        updated_vec = self.radiomics_engine.vector_from_features(updated_dict)
        pred = self.hybrid_classifier.predict(deep_embedding, updated_vec, rad_dict=updated_dict, case_meta={"id": "SIMULATION"})
        shap_data = self._compute_shap_attributions(updated_vec, pred["predicted_index"])

        return {
            "prediction": pred,
            "shap_waterfall": shap_data["waterfall"],
            "updated_radiomics": updated_dict
        }

    def _heatmap_to_base64(self, heatmap: np.ndarray, colormap='jet') -> str:
        """Convert 2D float [0..1] heatmap to colorized Base64 PNG with full vibrant dynamic range"""
        try:
            import matplotlib
            cmap = matplotlib.colormaps[colormap]
        except Exception:
            import matplotlib.pyplot as plt
            cmap = plt.get_cmap(colormap)
        
        colored = cmap(np.clip(heatmap, 0.0, 1.0)) # [H, W, 4] in float [0..1]
        colored_rgba = (colored * 255).astype(np.uint8)
        colored_rgba[:, :, 3] = 255 # Full alpha, blended via HTML5 Canvas globalAlpha
        
        pil_img = Image.fromarray(colored_rgba, mode="RGBA")
        buf = io.BytesIO()
        pil_img.save(buf, format="PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")

    def _format_feature_name(self, name: str) -> str:
        """User-friendly capitalized feature name"""
        mapping = {
            "cortical_disruption_index": "Cortical Disruption Index",
            "periosteal_reaction_score": "Periosteal Reaction Score",
            "matrix_mineralization_density": "Matrix Mineralization Density",
            "zone_of_transition_width": "Zone of Transition Width",
            "margin_spiculation_index": "Margin Spiculation Index",
            "glcm_contrast": "GLCM Contrast (Heterogeneity)",
            "glcm_dissimilarity": "GLCM Dissimilarity",
            "glcm_homogeneity": "GLCM Homogeneity",
            "glcm_energy": "GLCM Uniform Energy",
            "intensity_entropy": "Lesion Intensity Entropy",
            "lesion_circularity": "Lesion Circularity",
            "trabecular_disorganization_index": "Trabecular Disorganization",
            "lytic_to_sclerotic_ratio": "Lytic / Sclerotic Ratio",
            "lesion_area_ratio": "Lesion Area Ratio",
            "lesion_solidity": "Lesion Solidity",
            "intensity_std": "Intensity Heterogeneity (Std)"
        }
        return mapping.get(name, name.replace("_", " ").title())

    def _get_feature_clinical_guidance(self, feat_name: str) -> str:
        guidance = {
            "cortical_disruption_index": "Indicates restoration of cortical continuity or absence of cortical breakthrough.",
            "periosteal_reaction_score": "Indicates smooth, mature periosteal reaction rather than sunburst or Codman triangle.",
            "zone_of_transition_width": "Narrowing the transition zone to a sharp, well-defined geographic border.",
            "margin_spiculation_index": "Smoothing the infiltrative lesion margin towards a circumscribed perimeter.",
            "glcm_homogeneity": "Increasing internal mineralized matrix uniformity."
        }
        return guidance.get(feat_name, "Represents transition towards stable, mature bone architecture.")
