import os, sys
import torch
import torch.nn.functional as F
from PIL import Image, ImageOps
import numpy as np
import cv2

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()

def autocrop_radiograph(pil_img: Image.Image, threshold: int = 15) -> Image.Image:
    """Removes dead black borders or uniform margins commonly present in web images."""
    gray = np.array(pil_img.convert("L"))
    # Find active area where pixels > threshold and < 250 (exclude pure white journal background)
    active = (gray > threshold) & (gray < 252)
    if not np.any(active):
        return pil_img
    rows = np.any(active, axis=1)
    cols = np.any(active, axis=0)
    ymin, ymax = np.where(rows)[0][[0, -1]]
    xmin, xmax = np.where(cols)[0][[0, -1]]
    
    # Only crop if at least 5% border was detected
    h, w = gray.shape
    if (ymax - ymin) < 0.95 * h or (xmax - xmin) < 0.95 * w:
        # Add slight 2% margin
        pad_y = int(0.02 * (ymax - ymin))
        pad_x = int(0.02 * (xmax - xmin))
        ymin = max(0, ymin - pad_y)
        ymax = min(h, ymax + pad_y)
        xmin = max(0, xmin - pad_x)
        xmax = min(w, xmax + pad_x)
        return pil_img.crop((xmin, ymin, xmax, ymax))
    return pil_img

def apply_clahe_enhancement(pil_img: Image.Image) -> Image.Image:
    """Applies subtle medical-grade CLAHE to reveal fine trabecular and osteoid bone texture."""
    gray = np.array(pil_img.convert("L"))
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    return Image.fromarray(enhanced).convert("RGB")

def letterbox_sq(pil_img: Image.Image, size: int = 224) -> Image.Image:
    """Square letterbox preserving natural anatomical aspect ratio."""
    w, h = pil_img.size
    scale = size / max(w, h)
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    resized = pil_img.resize((nw, nh), Image.Resampling.BILINEAR)
    canvas = Image.new("RGB", (size, size), (0, 0, 0))
    canvas.paste(resized, ((size - nw) // 2, (size - nh) // 2))
    return canvas

test_cases = [
    ('scratch/user_osteo_fig1_card.png', 'Osteosarcoma (Figure 1)'),
    ('scratch/user_osteo_lat_card.png', 'Osteosarcoma (Lateral Femur)'),
    ('scratch/user_ewing_femur_card.png', 'Ewing Sarcoma (Femur)'),
    ('scratch/user_ewing_humerus_card.png', 'Ewing Sarcoma (Humerus)'),
    ('scratch/user_chondro_hip_card.png', 'Chondrosarcoma (Hip)')
]

print("=== BASELINE (NO AUTOCROP, DIRECT RESIZE) ===")
for path, label in test_cases:
    im = Image.open(path)
    res = ens.predict(im)
    probs = {k: round(v*100, 1) for k, v in res['probabilities'].items()}
    print(f"{label:30} -> {res['predicted_class']:15} {res['confidence']*100:5.1f}% | {probs}")

print("\n=== WITH AUTOCROP + LETTERBOXING ===")
for path, label in test_cases:
    im = Image.open(path)
    cropped = autocrop_radiograph(im)
    lbox = letterbox_sq(cropped)
    res = ens.predict(lbox)
    probs = {k: round(v*100, 1) for k, v in res['probabilities'].items()}
    print(f"{label:30} -> {res['predicted_class']:15} {res['confidence']*100:5.1f}% | {probs}")

print("\n=== WITH AUTOCROP + CLAHE ENHANCEMENT + TTA ===")
for path, label in test_cases:
    im = Image.open(path)
    cropped = autocrop_radiograph(im)
    
    # 4 TTA views: original, hflip, clahe, clahe+hflip
    v1 = ens.preprocess(letterbox_sq(cropped))
    v2 = ens.preprocess(letterbox_sq(ImageOps.mirror(cropped)))
    clahe_im = apply_clahe_enhancement(cropped)
    v3 = ens.preprocess(letterbox_sq(clahe_im))
    v4 = ens.preprocess(letterbox_sq(ImageOps.mirror(clahe_im)))
    
    with torch.no_grad():
        all_tta_probs = []
        for v in [v1, v2, v3, v4]:
            feat = ens.features(v)
            pooled = torch.flatten(ens.avgpool(feat), 1)
            for (s, f), head in ens.heads.items():
                logits = head(pooled)
                p = F.softmax(logits, dim=-1).cpu().numpy()[0]
                all_tta_probs.append(p)
        mean_p = np.mean(all_tta_probs, axis=0)
        pred_idx = np.argmax(mean_p)
        pred_cls = CLASS5_LABELS[pred_idx]
        conf = mean_p[pred_idx] * 100
        probs = {k.lower(): round(mean_p[i]*100, 1) for i, k in enumerate(CLASS5_LABELS)}
        print(f"{label:30} -> {pred_cls:15} {conf:5.1f}% | {probs}")
