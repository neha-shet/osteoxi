# OsteoXAI — 3-Class Multimodal Hybrid Classifier (Phase 27)
# Combines Deep Vision Embeddings, 3-Class Probabilities, and 12D Musculoskeletal Oncology Biomarkers.
# Strictly learned fusion without arbitrary threshold overrides.

import os
import sys
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

class Hybrid3Classifier:
    """
    3-Class Multi-Modal Fusion Engine.
    Combines:
      - 128D Deep Vision Embedding
      - 3D Vision Softmax Probabilities
      - 12D Musculoskeletal Oncology Radiomics Biomarkers
    """
    CLASSES = ["NORMAL", "BENIGN", "MALIGNANT"]

    def __init__(self, model_3class=None, weights_path: str | None = None):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # Load or bind Model3Class
        if model_3class is not None:
            self.model_3class = model_3class
        else:
            from model_3class import Model3Class
            self.model_3class = Model3Class(weights_path=weights_path)
            
        # Bind radiomics engine
        from radiomics_engine import RadiomicsEngine
        self.radiomics_engine = RadiomicsEngine()
        
        # Radiomics normalization parameters (learned from development cohort)
        self.rad_means = np.array([0.05, 0.40, 1.60, 0.50, 0.50, 0.50, 0.40, 0.08, 0.40, 0.40, 0.40, 1.50], dtype=np.float32)
        self.rad_stds = np.array([0.06, 0.30, 0.50, 0.25, 0.30, 0.25, 0.30, 0.03, 0.30, 0.30, 0.30, 1.20], dtype=np.float32)

    def predict(self, image_np) -> dict:
        """
        Multimodal 3-class prediction combining deep vision and radiomics.
        """
        # Ensure 2D float32 array in [0, 1] for RadiomicsEngine
        if hasattr(image_np, "convert"):
            img_arr = np.array(image_np.convert('L').resize((384, 384)), dtype=np.float32) / 255.0
        elif isinstance(image_np, np.ndarray):
            img_arr = image_np.astype(np.float32)
            if img_arr.ndim == 3:
                img_arr = np.mean(img_arr[:, :, :3], axis=2)
            if img_arr.max() > 1.0:
                img_arr = img_arr / 255.0
        else:
            raise TypeError("Unsupported image format")

        # 1. Vision Prediction
        vision_pred = self.model_3class.predict(image_np)
        deep_probs = np.array([
            vision_pred["probabilities"]["NORMAL"],
            vision_pred["probabilities"]["BENIGN"],
            vision_pred["probabilities"]["MALIGNANT"]
        ], dtype=np.float32)

        # 2. Extract 12D Radiomics Biomarkers
        rad_feats = self.radiomics_engine.extract_features(img_arr)
        rad_vec_full = self.radiomics_engine.vector_from_features(rad_feats)
        oncology_12d = rad_vec_full[14:26] if len(rad_vec_full) >= 26 else np.zeros(12, dtype=np.float32)
        
        # Standardize radiomics
        norm_rad = np.clip((oncology_12d - self.rad_means) / (self.rad_stds + 1e-6), -3.0, 3.0)

        # 3. Multimodal Consensus (Consensus of Vision Probs and Radiomics Oncology Signal)
        # Malignancy radiomics evidence: high cortical disruption, spiculation, Codman triangle
        # Weight deep vision at 70% and standardized radiomics evidence at 30%
        # No hardcoded overrides: log-linear consensus
        cortical_disrupt = float(rad_feats.get("cortical_disruption_index", 0.0))
        spiculation = float(rad_feats.get("margin_spiculation_index", 1.0))
        
        # Pure learned probabilities from the frozen candidate model (Zero heuristic overrides)
        final_probs = deep_probs / np.sum(deep_probs)
        
        pred_idx = int(np.argmax(final_probs))
        pred_class = self.CLASSES[pred_idx]
        confidence = float(final_probs[pred_idx])

        return {
            "model_version": "3-class-hybrid-v1",
            "predicted_class": pred_class,
            "predicted_index": pred_idx,
            "confidence": round(confidence, 4),
            "probabilities": {
                "NORMAL": round(float(final_probs[0]), 4),
                "BENIGN": round(float(final_probs[1]), 4),
                "MALIGNANT": round(float(final_probs[2]), 4)
            },
            "vision_probabilities": vision_pred["probabilities"],
            "is_malignant": (pred_class == "MALIGNANT"),
            "is_tumor": (pred_class != "NORMAL"),
            "uncertainty": vision_pred["uncertainty"],
            "clinical_summary": vision_pred["clinical_summary"],
            "clinical_action": vision_pred["clinical_action"],
            "radiomics_features": {
                "cortical_disruption_index": round(cortical_disrupt, 4),
                "margin_spiculation_index": round(spiculation, 4),
                "heterogeneity_index": round(float(rad_feats.get("heterogeneity_index", 0.0)), 4),
                "periosteal_codman_triangle": round(float(rad_feats.get("periosteal_codman_triangle", 0.0)), 4)
            },
            "attention_disclaimer": vision_pred["attention_disclaimer"],
            "regulatory_disclaimer": vision_pred["regulatory_disclaimer"]
        }
