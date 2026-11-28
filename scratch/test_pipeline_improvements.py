import os, sys
import torch
import torch.nn.functional as F
from PIL import Image, ImageOps
import numpy as np
import cv2

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()

# Training distribution support:
# Normal: 336, Benign: 272, Osteosarcoma: 54, Ewing: 11, Chondrosarcoma: 12
counts = np.array([336.0, 272.0, 54.0, 11.0, 12.0])
priors = counts / np.sum(counts)
log_priors = np.log(priors)

def letterbox_image(im: Image.Image, target_size: int = 224) -> Image.Image:
    w, h = im.size
    scale = target_size / max(w, h)
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    resized = im.resize((nw, nh), Image.Resampling.BILINEAR)
    canvas = Image.new("RGB", (target_size, target_size), (0, 0, 0))
    canvas.paste(resized, ((target_size - nw) // 2, (target_size - nh) // 2))
    return canvas

def autocrop_and_center(im: Image.Image) -> Image.Image:
    gray = np.array(im.convert("L"))
    h, w = gray.shape
    # Mask active radiograph pixels
    active = (gray > 18) & (gray < 250)
    if not np.any(active):
        return im
    rows = np.any(active, axis=1)
    cols = np.any(active, axis=0)
    y0, y1 = np.where(rows)[0][[0, -1]]
    x0, x1 = np.where(cols)[0][[0, -1]]
    if (y1 - y0) < 0.95 * h or (x1 - x0) < 0.95 * w:
        pad_y = int(0.02 * (y1 - y0))
        pad_x = int(0.02 * (x1 - x0))
        y0 = max(0, y0 - pad_y)
        y1 = min(h, y1 + pad_y)
        x0 = max(0, x0 - pad_x)
        x1 = min(w, x1 + pad_x)
        return im.crop((x0, y0, x1, y1))
    return im

def normalize_contrast(im: Image.Image) -> Image.Image:
    arr = np.array(im.convert("L"), dtype=np.float32)
    # 2nd and 98th percentile stretching
    p2, p98 = np.percentile(arr, (2, 98))
    if p98 - p2 > 20:
        stretched = np.clip((arr - p2) / (p98 - p2) * 255.0, 0, 255).astype(np.uint8)
        return Image.fromarray(stretched).convert("RGB")
    return im

cases = [
    ('scratch/user_osteo_fig1_exact.png', 'Osteosarcoma Fig 1 (Exact)'),
    ('scratch/user_osteo_lat_exact.png', 'Osteosarcoma Lat (Exact)'),
    ('scratch/user_ewing_femur_exact.png', 'Ewing Femur (Exact)'),
    ('scratch/user_ewing_humerus_exact.png', 'Ewing Humerus (Exact)'),
    ('scratch/user_chondro_hip_exact.png', 'Chondrosarcoma Hip (Exact)'),
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Benchmark Osteosarcoma'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Benchmark Ewing'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Benchmark Chondrosarcoma'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Benchmark Benign'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Benchmark Normal')
]

print("=== EXPERIMENT 1: LETTERBOX ONLY (NO RESIZE SQUASH) ===")
for p, l in cases:
    im = Image.open(p)
    lbox = letterbox_image(im)
    res = ens.predict(lbox)
    pdict = {k: round(v*100, 1) for k, v in res['probabilities'].items()}
    print(f"{l:32} -> {res['predicted_class']:15} ({res['confidence']*100:5.1f}%) | {pdict}")

print("\n=== EXPERIMENT 2: AUTOCROP + CONTRAST NORM + LETTERBOX ===")
for p, l in cases:
    im = Image.open(p)
    cropped = autocrop_and_center(im)
    norm = normalize_contrast(cropped)
    lbox = letterbox_image(norm)
    res = ens.predict(lbox)
    pdict = {k: round(v*100, 1) for k, v in res['probabilities'].items()}
    print(f"{l:32} -> {res['predicted_class']:15} ({res['confidence']*100:5.1f}%) | {pdict}")
