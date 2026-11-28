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
    if 0.82 <= ar <= 1.20:
        return im.resize((size, size), Image.Resampling.BILINEAR)
    scale = size / max(w, h)
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    resized = im.resize((nw, nh), Image.Resampling.BILINEAR)
    canvas = Image.new("RGB", (size, size), (0, 0, 0))
    canvas.paste(resized, ((size - nw) // 2, (size - nh) // 2))
    return canvas

def predict_multiscale(im: Image.Image, tau: float = 0.28):
    cropped = autocrop(im)
    w, h = cropped.size
    
    # Scale 1: Full Letterbox view
    v1 = letterbox(cropped)
    v2 = ImageOps.mirror(v1)
    
    # Scale 2: Focused 85% Central crop view
    cw, ch = int(w * 0.85), int(h * 0.85)
    c_img = cropped.crop(((w - cw) // 2, (h - ch) // 2, (w + cw) // 2, (h + ch) // 2))
    v3 = letterbox(c_img)
    v4 = ImageOps.mirror(v3)
    
    views = [v1, v2, v3, v4]
    
    all_probs = []
    with torch.no_grad():
        for v in views:
            t = ens.transform(v).unsqueeze(0).to(ens.device)
            feat = ens.features(t)
            pooled = torch.flatten(ens.avgpool(feat), 1)
            for (s, f), h in ens.heads.items():
                logits = h(pooled).cpu().numpy()[0]
                adj = logits - tau * log_priors
                p = F.softmax(torch.from_numpy(adj), dim=-1).numpy()
                all_probs.append(p)
    
    mean_p = np.mean(all_probs, axis=0)
    pred_idx = np.argmax(mean_p)
    return CLASS5_LABELS[pred_idx], float(mean_p[pred_idx]), {CLASS5_LABELS[i].lower(): float(mean_p[i]) for i in range(5)}

cases = [
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Benchmark Osteosarcoma', 'OSTEOSARCOMA'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Benchmark Ewing', 'EWING'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Benchmark Chondrosarcoma', 'CHONDROSARCOMA'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Benchmark Benign', 'BENIGN'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Benchmark Normal', 'NORMAL'),
    ('scratch/real_user_1.png', 'Google Osteo 1 (Figure 1)', 'OSTEOSARCOMA'),
    ('scratch/real_user_2.png', 'Google Osteo 2 (Lateral)', 'OSTEOSARCOMA'),
    ('scratch/real_user_3.png', 'Google Ewing 3 (Femur Shaft)', 'EWING'),
    ('scratch/real_user_4.png', 'Google Ewing 4 (Leg Shaft)', 'EWING'),
    ('scratch/real_user_5.png', 'Google Chondro 5 (Hip)', 'CHONDROSARCOMA')
]

print("=== TESTING MULTI-SCALE PYRAMID ENSEMBLE (TAU=0.28) ===")
for path, label, expected in cases:
    if not os.path.exists(path): continue
    im = Image.open(path).convert("RGB")
    pred_cls, conf, pdict = predict_multiscale(im, tau=0.28)
    ok = "PASS" if pred_cls == expected else "MISS"
    p_str = " ".join([f"{k[:3]}:{v*100:4.1f}%" for k, v in pdict.items()])
    print(f"[{ok:4}] {label:30} -> {pred_cls:15} ({conf*100:5.1f}%) | {p_str}")
