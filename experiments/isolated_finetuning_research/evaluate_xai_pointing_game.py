import os
import sys
import json
import numpy as np
import torch
import torch.nn as nn
from PIL import Image
from skimage.draw import polygon2mask

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
EXP_DIR = os.path.join(PROJECT_ROOT, "experiments", "isolated_finetuning_research")
os.makedirs(EXP_DIR, exist_ok=True)
sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.xai_gradcam import CorrectedGradCAM, CorrectedGradCAMPlusPlus, CLASS5_LABELS
from backend.investigational_5class.xai_model_wrapper import Investigational5ClassModelWrapper
from backend.investigational_5class.inference_5class import CLASS5_TO_IDX

class FullCanonicalModel(nn.Module):
    """Integrates EfficientNet-B0 backbone with canonical classification head for backward autograd."""
    def __init__(self, backbone, head):
        super().__init__()
        self.features = backbone.features
        self.avgpool = backbone.avgpool
        self.head = head
        
    def forward(self, x):
        feat = self.features(x)
        pooled = torch.flatten(self.avgpool(feat), 1)
        return self.head(pooled)

def main():
    print("=" * 80, flush=True)
    print("XAI POINTING GAME & LOCALIZATION BENCHMARK: GRAD-CAM vs GRAD-CAM++", flush=True)
    print("=" * 80, flush=True)

    ann_path = os.path.join(PROJECT_ROOT, "dataset", "ground_truth_annotations.json")
    if not os.path.exists(ann_path):
        print("Annotations file not found!", flush=True)
        return

    with open(ann_path, "r") as f:
        annotations = json.load(f)

    # Initialize model wrapper and full canonical autograd model
    wrapper = Investigational5ClassModelWrapper(mode="canonical")
    full_model = FullCanonicalModel(wrapper.bone_backbone, wrapper.canonical_head)
    full_model.eval()
    
    target_layer = full_model.features[8]
    
    gradcam = CorrectedGradCAM(full_model, target_layer)
    gradcam_pp = CorrectedGradCAMPlusPlus(full_model, target_layer)

    # Select verified annotated tumor cases that exist on disk
    evaluated_cases = []
    for rel_path, meta in annotations.items():
        full_path = os.path.join(PROJECT_ROOT, "dataset", rel_path)
        if os.path.isfile(full_path) and "shapes" in meta and len(meta["shapes"]) > 0:
            folder = rel_path.split("/")[0].split("\\")[0].lower()
            class_name = None
            if "normal" in folder: class_name = "NORMAL"
            elif "benign" in folder: class_name = "BENIGN"
            elif "osteosarcoma" in folder: class_name = "OSTEOSARCOMA"
            elif "ewing" in folder: class_name = "EWING"
            elif "chondrosarcoma" in folder: class_name = "CHONDROSARCOMA"
            
            if class_name and class_name != "NORMAL":
                evaluated_cases.append((full_path, meta, class_name))
                if len(evaluated_cases) >= 50:
                    break

    print(f"Auditing N = {len(evaluated_cases)} verified tumor radiographs with radiologist annotations.", flush=True)

    gcam_hits = 0
    gcpp_hits = 0
    gcam_energies = []
    gcpp_energies = []
    gcam_ious = []
    gcpp_ious = []

    for idx, (img_path, meta, class_name) in enumerate(evaluated_cases):
        target_idx = CLASS5_TO_IDX[class_name]
        
        with Image.open(img_path) as pil_img:
            orig_w, orig_h = pil_img.size
            img_rgb = pil_img.convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
            img_arr = np.array(img_rgb, dtype=np.float32) / 255.0
            mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
            std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
            norm_arr = (img_arr - mean) / std
            input_tensor = torch.from_numpy(norm_arr.transpose(2, 0, 1)).unsqueeze(0).float()

            gt_mask_224 = np.zeros((224, 224), dtype=bool)
            for shape in meta["shapes"]:
                pts = np.array(shape["points"])
                scaled_pts = pts.copy()
                scaled_pts[:, 0] = pts[:, 0] * (224.0 / orig_w)
                scaled_pts[:, 1] = pts[:, 1] * (224.0 / orig_h)
                
                if shape.get("shape_type") == "rectangle":
                    x1, y1 = np.min(scaled_pts, axis=0)
                    x2, y2 = np.max(scaled_pts, axis=0)
                    x1, y1 = max(0, int(x1)), max(0, int(y1))
                    x2, y2 = min(223, int(x2)), min(223, int(y2))
                    gt_mask_224[y1:y2+1, x1:x2+1] = True
                else:
                    poly_rc = scaled_pts[:, [1, 0]]
                    poly_mask = polygon2mask((224, 224), poly_rc)
                    gt_mask_224 |= poly_mask

            res_cam = gradcam.generate(input_tensor, target_class=target_idx, orig_size=(224, 224))
            cam_map = res_cam["heatmap"]
            
            res_cpp = gradcam_pp.generate(input_tensor, target_class=target_idx, orig_size=(224, 224))
            cpp_map = res_cpp["heatmap"]

            # 1. Pointing Game Hit Check (Peak location)
            peak_cam = np.unravel_index(np.argmax(cam_map), cam_map.shape)
            peak_cpp = np.unravel_index(np.argmax(cpp_map), cpp_map.shape)
            
            if gt_mask_224[peak_cam[0], peak_cam[1]]:
                gcam_hits += 1
            if gt_mask_224[peak_cpp[0], peak_cpp[1]]:
                gcpp_hits += 1

            # 2. In-Tumor Energy Fraction
            total_cam = np.sum(cam_map) + 1e-8
            total_cpp = np.sum(cpp_map) + 1e-8
            in_cam = np.sum(cam_map[gt_mask_224]) / total_cam
            in_cpp = np.sum(cpp_map[gt_mask_224]) / total_cpp
            gcam_energies.append(in_cam)
            gcpp_energies.append(in_cpp)

            # 3. Saliency IoU at 35% threshold
            bin_cam = cam_map >= 0.35 * np.max(cam_map)
            bin_cpp = cpp_map >= 0.35 * np.max(cpp_map)
            
            inter_cam = np.logical_and(bin_cam, gt_mask_224).sum()
            union_cam = np.logical_or(bin_cam, gt_mask_224).sum()
            iou_cam = inter_cam / max(1, union_cam)
            
            inter_cpp = np.logical_and(bin_cpp, gt_mask_224).sum()
            union_cpp = np.logical_or(bin_cpp, gt_mask_224).sum()
            iou_cpp = inter_cpp / max(1, union_cpp)
            
            gcam_ious.append(iou_cam)
            gcpp_ious.append(iou_cpp)

    total = len(evaluated_cases)
    results = {
        "evaluated_cases": total,
        "gradcam": {
            "pointing_game_hits": gcam_hits,
            "pointing_game_hit_rate": round(gcam_hits / total * 100, 2),
            "mean_energy_in_lesion": round(float(np.mean(gcam_energies)) * 100, 2),
            "mean_iou_at_35pct": round(float(np.mean(gcam_ious)), 4)
        },
        "gradcam_plus_plus": {
            "pointing_game_hits": gcpp_hits,
            "pointing_game_hit_rate": round(gcpp_hits / total * 100, 2),
            "mean_energy_in_lesion": round(float(np.mean(gcpp_energies)) * 100, 2),
            "mean_iou_at_35pct": round(float(np.mean(gcpp_ious)), 4)
        }
    }

    print("-" * 60, flush=True)
    print("XAI LOCALIZATION BENCHMARK RESULTS:", flush=True)
    print(f"Grad-CAM (Standard 1st-Order Gradients):")
    print(f"  Pointing Game Hit Rate   : {results['gradcam']['pointing_game_hit_rate']}% ({gcam_hits}/{total})")
    print(f"  Mean In-Lesion Energy    : {results['gradcam']['mean_energy_in_lesion']}%")
    print(f"  Mean Saliency IoU        : {results['gradcam']['mean_iou_at_35pct']}")
    print(f"\nGrad-CAM++ (Second-Order Positive Gradient Weighting):")
    print(f"  Pointing Game Hit Rate   : {results['gradcam_plus_plus']['pointing_game_hit_rate']}% ({gcpp_hits}/{total})")
    print(f"  Mean In-Lesion Energy    : {results['gradcam_plus_plus']['mean_energy_in_lesion']}%")
    print(f"  Mean Saliency IoU        : {results['gradcam_plus_plus']['mean_iou_at_35pct']}")
    print("-" * 60, flush=True)

    out_file = os.path.join(EXP_DIR, "xai_pointing_game_results.json")
    with open(out_file, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Saved XAI benchmark to {out_file}", flush=True)
    print("=" * 80, flush=True)

if __name__ == "__main__":
    main()
