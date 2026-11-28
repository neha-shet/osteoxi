import os, sys
import torch
import torch.nn.functional as F
from PIL import Image, ImageOps
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()

# Training distribution support:
# Normal: 336, Benign: 272, Osteosarcoma: 54, Ewing: 11, Chondrosarcoma: 12
counts = np.array([336.0, 272.0, 54.0, 11.0, 12.0])
priors = counts / np.sum(counts)
log_priors = np.log(priors)

def autocrop(im: Image.Image) -> Image.Image:
    gray = np.array(im.convert("L"))
    h, w = gray.shape
    active = (gray > 18) & (gray < 250)
    if not np.any(active):
        return im
    rows = np.any(active, axis=1)
    cols = np.any(active, axis=0)
    y0, y1 = np.where(rows)[0][[0, -1]]
    x0, x1 = np.where(cols)[0][[0, -1]]
    if (y1 - y0) < 0.96 * h or (x1 - x0) < 0.96 * w:
        pad_y = int(0.015 * (y1 - y0))
        pad_x = int(0.015 * (x1 - x0))
        y0 = max(0, y0 - pad_y)
        y1 = min(h, y1 + pad_y)
        x0 = max(0, x0 - pad_x)
        x1 = min(w, x1 + pad_x)
        return im.crop((x0, y0, x1, y1))
    return im

def letterbox(im: Image.Image, size: int = 224) -> Image.Image:
    w, h = im.size
    ar = w / float(h)
    if 0.85 <= ar <= 1.15:
        return im.resize((size, size), Image.Resampling.BILINEAR)
    scale = size / max(w, h)
    nw = max(1, int(round(w * scale)))
    nh = max(1, int(round(h * scale)))
    resized = im.resize((nw, nh), Image.Resampling.BILINEAR)
    canvas = Image.new("RGB", (size, size), (0, 0, 0))
    canvas.paste(resized, ((size - nw) // 2, (size - nh) // 2))
    return canvas

cases = [
    ('scratch/real_user_1.png', 'User 1 (Osteo)', 'OSTEOSARCOMA'),
    ('scratch/real_user_2.png', 'User 2 (Osteo)', 'OSTEOSARCOMA'),
    ('scratch/real_user_3.png', 'User 3 (Ewing)', 'EWING'),
    ('scratch/real_user_4.png', 'User 4 (Ewing)', 'EWING'),
    ('scratch/real_user_5.png', 'User 5 (Chondro)', 'CHONDROSARCOMA'),
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Bench Osteo', 'OSTEOSARCOMA'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Bench Ewing', 'EWING'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Bench Chondro', 'CHONDROSARCOMA'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Bench Benign', 'BENIGN'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Bench Normal', 'NORMAL')
]

# Let's extract logits for all views for all cases
case_data = []
for p, label, target in cases:
    im = Image.open(p)
    clean = autocrop(im.convert("RGB"))
    v1 = letterbox(clean)
    v2 = ImageOps.mirror(v1)
    
    # Also standard direct resize
    v3 = clean.resize((224, 224), Image.Resampling.BILINEAR)
    v4 = ImageOps.mirror(v3)
    
    views = [v1, v2, v3, v4]
    
    with torch.no_grad():
        all_logits = []
        for v in views:
            t = ens.transform(v).unsqueeze(0).to(ens.device)
            feat = ens.features(t)
            pooled = torch.flatten(ens.avgpool(feat), 1)
            for (s, f), h in ens.heads.items():
                l = h(pooled).cpu().numpy()[0]
                all_logits.append(l)
    
    mean_raw_logits = np.mean(all_logits, axis=0)
    case_data.append((label, target, mean_raw_logits))

print("=== AVERAGE POOLED LOGITS PER CASE ACROSS 25 HEADS & 4 VIEWS ===")
for label, target, l in case_data:
    print(f"{label:20} [Target: {target:15}] -> Logits: {np.round(l, 2)}")
