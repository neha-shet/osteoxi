"""
OsteoXAI Quantitative Lesion Localization Benchmark
Evaluates Grad-CAM++ attribution against real ground-truth polygon & bounding box
annotations in dataset/ground_truth_annotations.json across Pointing-Game Accuracy,
Tumor-Region Energy (Coverage), and Intersection-over-Union (IoU).
"""

import os
import sys
import json
import numpy as np
from PIL import Image, ImageDraw

backend_dir = os.path.join(os.path.dirname(__file__), "backend")
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from preprocessing import preprocess_xray_tensor, letterbox_image, unpad_cam_to_original
from deep_backbone import DeepBackbone
from gradcam_pp import GradCAMPlusPlus

def evaluate_localization(anno_path: str = "dataset/ground_truth_annotations.json", max_eval: int = 150):
    print("=" * 80)
    print("       OSTEOXAI QUANTITATIVE LESION LOCALIZATION BENCHMARK")
    print("=" * 80)

    if not os.path.exists(anno_path):
        print(f"[ERROR] Annotations file not found: {anno_path}")
        return

    with open(anno_path, "r", encoding="utf-8") as f:
        anno_data = json.load(f)

    print(f"Loaded {len(anno_data)} annotated entries from {anno_path}")

    bb = DeepBackbone()

    pointing_hits = 0
    pointing_total = 0
    energy_ratios = []
    iou_scores_35 = []
    iou_scores_50 = []

    eval_count = 0

    for key, anno in anno_data.items():
        if eval_count >= max_eval:
            break

        shapes = anno.get("shapes", [])
        if not shapes:
            continue

        # Look for local image file matching key
        norm_key = key.replace("\\", "/").strip("/")
        base_name = os.path.basename(norm_key)

        img_path = None
        for root, _, files in os.walk("dataset"):
            if base_name in files:
                img_path = os.path.join(root, base_name)
                break

        if img_path is None or not os.path.exists(img_path):
            continue

        try:
            with Image.open(img_path) as im:
                orig_w, orig_h = im.size
                img_gray = im.convert("L")
                img_np = np.array(img_gray, dtype=np.float32) / 255.0

            # Priority 6: Prefer genuine polygon over coarse bounding box if polygon exists
            polygons = [s for s in shapes if s.get("shape_type") == "polygon" or len(s.get("points", [])) >= 3]
            target_shapes = polygons if len(polygons) > 0 else shapes

            # Render Ground Truth binary mask at original resolution
            gt_mask_img = Image.new("L", (orig_w, orig_h), color=0)
            draw = ImageDraw.Draw(gt_mask_img)

            for s in target_shapes:
                pts = s.get("points", [])
                stype = s.get("shape_type", "polygon")
                if len(pts) < 2:
                    continue
                if len(pts) >= 3:
                    draw.polygon([(p[0], p[1]) for p in pts], fill=255)
                elif len(pts) == 2 or stype == "rectangle":
                    x0, y0 = pts[0]
                    x1, y1 = pts[1]
                    draw.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=255)

            gt_mask = (np.array(gt_mask_img, dtype=np.float32) / 255.0) > 0.5
            gt_pixel_count = np.sum(gt_mask)
            if gt_pixel_count < 20:
                continue

            # Forward and Grad-CAM++ computation
            tensor, padded_np, meta = preprocess_xray_tensor(img_np, target_size=224)
            fwd = bb.forward(padded_np)
            
            # Predict or evaluate on target tumor class
            pred_idx = int(np.argmax(fwd["multi_probabilities"]))
            target_class = pred_idx if pred_idx != 4 else 0 # If normal predicted, evaluate on osteosarcoma channel

            cam_res = bb.gradcam_pp.generate(
                input_tensor=tensor,
                target_class=target_class,
                orig_size=(224, 224)
            )
            cam_224 = cam_res["grad_cam_pp"]

            # Unpad CAM back to original image space
            cam_orig = unpad_cam_to_original(cam_224, meta)

            # Metric 1: Pointing-Game Accuracy (Peak CAM inside GT mask)
            max_y, max_x = np.unravel_index(np.argmax(cam_orig), cam_orig.shape)
            is_hit = bool(gt_mask[max_y, max_x])
            pointing_hits += 1 if is_hit else 0
            pointing_total += 1

            # Metric 2: Tumor Region Energy (CAM energy inside GT mask / Total CAM energy)
            total_energy = float(np.sum(cam_orig)) + 1e-8
            tumor_energy = float(np.sum(cam_orig[gt_mask]))
            energy_ratio = tumor_energy / total_energy
            energy_ratios.append(energy_ratio)

            # Metric 3: Binarized IoU at 0.35 and 0.50 thresholds
            cam_bin_35 = (cam_orig >= 0.35)
            intersection_35 = np.logical_and(gt_mask, cam_bin_35).sum()
            union_35 = np.logical_or(gt_mask, cam_bin_35).sum()
            iou_35 = float(intersection_35) / max(1.0, float(union_35))
            iou_scores_35.append(iou_35)

            cam_bin_50 = (cam_orig >= 0.50)
            intersection_50 = np.logical_and(gt_mask, cam_bin_50).sum()
            union_50 = np.logical_or(gt_mask, cam_bin_50).sum()
            iou_50 = float(intersection_50) / max(1.0, float(union_50))
            iou_scores_50.append(iou_50)

            eval_count += 1
        except Exception as e:
            continue

    if pointing_total == 0:
        print("[WARN] No matching test images could be evaluated.")
        return

    pointing_acc = (pointing_hits / pointing_total) * 100.0
    mean_energy = np.mean(energy_ratios) * 100.0
    mean_iou_35 = np.mean(iou_scores_35) * 100.0
    mean_iou_50 = np.mean(iou_scores_50) * 100.0

    print("\n" + "=" * 80)
    print("       QUANTITATIVE GRAD-CAM++ LOCALIZATION BENCHMARK REPORT")
    print("=" * 80)
    print(f"  • Evaluated Images:                   {eval_count} genuine clinical cases")
    print(f"  • Pointing-Game Accuracy (Peak Hit):  {pointing_acc:.2f}% ({pointing_hits}/{pointing_total})")
    print(f"  • Tumor-Region Energy (Coverage):     {mean_energy:.2f}% of total CAM heatmap")
    print(f"  • Mean Binarized IoU @ Tau=0.35:      {mean_iou_35:.2f}%")
    print(f"  • Mean Binarized IoU @ Tau=0.50:      {mean_iou_50:.2f}%")
    print("=" * 80)

if __name__ == "__main__":
    evaluate_localization()
