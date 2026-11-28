import os
import sys
import torch
import torch.nn.functional as F
import numpy as np
import json
from PIL import Image

sys.path.insert(0, os.getcwd())
from backend.investigational_5class.xai_model_wrapper import Investigational5ClassModelWrapper

wrapper = Investigational5ClassModelWrapper(mode="canonical")

# Let's find images in raw_btxrd that have ground truth bounding boxes in Annotations/
ann_dir = r"raw_btxrd\BTXRD\Annotations"
img_dir = r"raw_btxrd\BTXRD\images"

valid_cases = []
for fname in os.listdir(ann_dir)[:150]:
    if not fname.endswith(".json"): continue
    base = os.path.splitext(fname)[0]
    # Check if corresponding image exists
    img_candidates = [
        os.path.join(img_dir, f"{base}.jpeg"),
        os.path.join(img_dir, f"{base}.png"),
        os.path.join(r"dataset\osteosarcoma", f"{base}.png"),
        os.path.join(r"dataset\ewings_sarcoma", f"{base}.png"),
        os.path.join(r"dataset\benign_bone_lesion", f"{base}.png"),
    ]
    found_img = None
    for c in img_candidates:
        if os.path.exists(c):
            found_img = c
            break
    if not found_img: continue
    
    with open(os.path.join(ann_dir, fname), "r") as f:
        data = json.load(f)
    
    # Extract bounding box from rectangles or polygons
    shapes = data.get("shapes", [])
    if not shapes: continue
    
    pts = []
    for s in shapes:
        for p in s.get("points", []):
            pts.append(p)
    if not pts: continue
    
    pts = np.array(pts)
    min_x, min_y = np.min(pts[:, 0]), np.min(pts[:, 1])
    max_x, max_y = np.max(pts[:, 0]), np.max(pts[:, 1])
    
    iw = data.get("imageWidth") or Image.open(found_img).size[0]
    ih = data.get("imageHeight") or Image.open(found_img).size[1]
    
    rel_box = (min_x / iw, max_x / iw, min_y / ih, max_y / ih)
    valid_cases.append((base, found_img, rel_box))
    if len(valid_cases) >= 10: break

print(f"Loaded {len(valid_cases)} test cases with ground-truth lesion annotations:")
for b, p, r in valid_cases:
    print(f"  {b}: x=[{r[0]:.2f}..{r[1]:.2f}], y=[{r[2]:.2f}..{r[3]:.2f}]")
