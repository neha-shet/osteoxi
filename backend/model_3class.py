# OsteoXAI — 3-Class Deep Neural Backbone (Phase 27)
# Target Classes: 0: NORMAL, 1: BENIGN, 2: MALIGNANT
# Isolated from production 5-class assets.

import os
import sys
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from preprocessing import letterbox_image

class CosineMarginHead3Class(nn.Module):
    """
    Metric-learning Cosine Margin Head for 3-class malignancy classification.
    Forces high angular separation between Normal, Benign, and Malignant lesions.
    """
    def __init__(self, in_features: int = 1280, num_classes: int = 3, s: float = 30.0, m: float = 0.35):
        super().__init__()
        self.weight = nn.Parameter(torch.FloatTensor(num_classes, in_features))
        nn.init.xavier_uniform_(self.weight)
        self.s = s
        self.m = m

    def forward(self, x: torch.Tensor, labels: torch.Tensor | None = None) -> torch.Tensor:
        cosine = F.linear(F.normalize(x), F.normalize(self.weight))
        if labels is not None:
            one_hot = torch.zeros_like(cosine)
            one_hot.scatter_(1, labels.view(-1, 1), 1.0)
            return self.s * (cosine - one_hot * self.m)
        return self.s * cosine

class Model3Class:
    """
    Production-ready wrapper for OsteoXAI 3-Class Model (Phase 27).
    Primary outputs: NORMAL, BENIGN, MALIGNANT.
    """
    CLASSES = ["NORMAL", "BENIGN", "MALIGNANT"]
    CLASS_DESCRIPTIONS = {
        "NORMAL": "Normal physiological bone architecture. Continuous cortical boundaries, homogeneous trabecular texture, and absence of osteolytic or osteoblastic lesions.",
        "BENIGN": "Benign-pattern bone neoplasm. Narrow geographic transition zone, sclerotic margins, and preserved cortical integrity.",
        "MALIGNANT": "Malignant-pattern primary bone lesion. Permeative bone destruction, aggressive periosteal reaction, cortical breakthrough, or soft tissue extension."
    }
    
    CLINICAL_ACTIONS = {
        "NORMAL": "ROUTINE - Normal radiological appearance. No oncological intervention indicated.",
        "BENIGN": "MODERATE - Benign radiological features. Clinical correlation and routine radiological follow-up recommended.",
        "MALIGNANT": "CRITICAL - Urgent Orthopedic Oncology Multidisciplinary Review and Staging MRI/CT recommended."
    }

    def __init__(self, weights_path: str | None = None, backbone_weights_path: str | None = None, deep_backbone=None):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # 1. Instantiate 3-class Cosine Margin Head
        self.head = CosineMarginHead3Class(in_features=1280, num_classes=3, s=30.0, m=0.35).to(self.device)
        
        # Load weights
        if weights_path is None:
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            weights_path = os.path.join(project_root, "models", "3class", "checkpoints", "final_frozen_3class_candidate.pth")
            
        if os.path.exists(weights_path):
            state = torch.load(weights_path, map_location=self.device)
            self.head.load_state_dict(state, strict=False)
            print(f"[OK] Model3Class loaded head weights from: {weights_path}")
        else:
            print(f"[WARN] Head weights not found at: {weights_path}")
            
        self.head.eval()
        
        # 2. Backbone feature extractor (loads frozen EfficientNet-B0 or reuses shared instance)
        if deep_backbone is not None:
            self.deep_backbone = deep_backbone
        else:
            from deep_backbone import DeepBackbone
            self.deep_backbone = DeepBackbone(weights_path=backbone_weights_path)

    def predict(self, image_np: np.ndarray) -> dict:
        """
        Run 3-class inference on plain radiograph input.
        """
        # Ensure image is preprocessed (letterbox / grayscale float)
        if isinstance(image_np, Image.Image):
            arr, meta = letterbox_image(image_np, target_size=224)
        elif isinstance(image_np, np.ndarray):
            if image_np.shape[0] != 224 or image_np.shape[1] != 224:
                arr, meta = letterbox_image(image_np, target_size=224)
            else:
                arr = image_np.astype(np.float32)
                if arr.max() > 1.0: arr = arr / 255.0
                meta = {"orig_shape": image_np.shape[:2]}
        else:
            raise TypeError("Unsupported image format")

        # Deep backbone forward
        fwd = self.deep_backbone.forward(arr)
        pooled_flat = fwd["conv_features"] # shape [1280, 7, 7]
        # 1280D pooled feature
        feat_1280 = np.mean(pooled_flat, axis=(1, 2)) # [1280]
        
        # Run 3-class head
        with torch.no_grad():
            feat_t = torch.tensor(feat_1280, dtype=torch.float32).unsqueeze(0).to(self.device)
            logits_t = self.head(feat_t)
            probs_t = F.softmax(logits_t, dim=1).squeeze(0).cpu().numpy()
            pred_idx = int(np.argmax(probs_t))
            confidence = float(probs_t[pred_idx])

        pred_class = self.CLASSES[pred_idx]
        
        probabilities = {
            self.CLASSES[i]: round(float(probs_t[i]), 4)
            for i in range(3)
        }
        
        is_malignant = (pred_class == "MALIGNANT")
        is_tumor = (pred_class != "NORMAL")

        # Epistemic Uncertainty (Shannon Entropy)
        entropy = -np.sum(probs_t * np.log2(probs_t + 1e-9))
        uncertainty = float(np.clip(entropy / np.log2(3), 0.0, 1.0))

        return {
            "model_version": "3-class-development-v1",
            "predicted_class": pred_class,
            "predicted_index": pred_idx,
            "confidence": round(confidence, 4),
            "probabilities": probabilities,
            "is_malignant": is_malignant,
            "is_tumor": is_tumor,
            "uncertainty": round(uncertainty, 4),
            "clinical_summary": self.CLASS_DESCRIPTIONS[pred_class],
            "clinical_action": self.CLINICAL_ACTIONS[pred_class],
            "attention_disclaimer": "Model Attention highlights image regions contributing to classification. Not a confirmed tumor boundary.",
            "regulatory_disclaimer": "Clinical validity, regulatory clearance, and suitability for autonomous clinical diagnosis are NOT ESTABLISHED.",
            "embedding": fwd["embedding"],
            "conv_features": fwd["conv_features"],
            "meta": meta
        }

    def compute_gradcam(self, image_np: np.ndarray, target_class_idx: int | None = None) -> dict:
        """
        Compute multi-scale Grad-CAM++ for 3-class target.
        """
        pred_res = self.predict(image_np)
        if target_class_idx is None:
            target_class_idx = pred_res["predicted_index"]
            
        # Target weight mapping: 0: Normal, 1: Benign, 2: Malignant
        # Target index 2 maps to deep backbone tumor logit
        cam_res = self.deep_backbone.compute_saliency_and_cam(image_np, class_idx=target_class_idx)
        return {
            "prediction": pred_res,
            "target_class": self.CLASSES[target_class_idx],
            "grad_cam_pp": cam_res["grad_cam_pp"],
            "saliency": cam_res["saliency"],
            "attention_label": f"Regions contributing to {self.CLASSES[target_class_idx]} classification (Model Attention)"
        }
