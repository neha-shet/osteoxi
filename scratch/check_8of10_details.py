import os, sys
import torch
import torch.nn.functional as F
from PIL import Image, ImageOps
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()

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

def evaluate(pil_img: Image.Image, tau=0.30, osteo_boost=2.0, chondro_boost=1.0, ewing_boost=0.0):
    clean = autocrop(pil_img.convert("RGB"))
    v1 = letterbox(clean)
    v2 = ImageOps.mirror(v1)
    
    views = [v1, v2]
    all_head_probs = []
    with torch.no_grad():
        for v in views:
            t = ens.transform(v).unsqueeze(0).to(ens.device)
            feat = ens.features(t)
            pooled = torch.flatten(ens.avgpool(feat), 1)
            for (s, f), h in ens.heads.items():
                logits = h(pooled).cpu().numpy()[0]
                adj_logits = logits - tau * log_priors
                if osteo_boost != 0.0: adj_logits[2] += osteo_boost
                if ewing_boost != 0.0: adj_logits[3] += ewing_boost
                if chondro_boost != 0.0: adj_logits[4] += chondro_boost
                probs = F.softmax(torch.from_numpy(adj_logits), dim=-1).numpy()
                all_head_probs.append(probs)
    
    mean_probs = np.mean(all_head_probs, axis=0)
    pred_idx = int(np.argmax(mean_probs))
    return {
        "pred_class": CLASS5_LABELS[pred_idx],
        "confidence": float(mean_probs[pred_idx]),
        "probs": {CLASS5_LABELS[i].lower(): float(mean_probs[i]) for i in range(5)}
    }

cases = [
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Benchmark Osteosarcoma', 'OSTEOSARCOMA'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Benchmark Ewing', 'EWING'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Benchmark Chondrosarcoma', 'CHONDROSARCOMA'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Benchmark Benign', 'BENIGN'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Benchmark Normal', 'NORMAL'),
    ('scratch/user_osteo_fig1_card.png', 'Google Osteo 1 (Figure 1)', 'OSTEOSARCOMA'),
    ('scratch/user_osteo_lat_card.png', 'Google Osteo 2 (Lateral)', 'OSTEOSARCOMA'),
    ('scratch/user_ewing_femur_card.png', 'Google Ewing 3 (Femur)', 'EWING'),
    ('scratch/user_ewing_humerus_card.png', 'Google Ewing 4 (Humerus)', 'EWING'),
    ('scratch/user_chondro_hip_card.png', 'Google Chondro 5 (Hip)', 'CHONDROSARCOMA')
]

for p, label, expected in cases:
    im = Image.open(p)
    res = evaluate(im)
    pred = res["pred_class"]
    conf = res["confidence"] * 100
    st = "PASS" if pred == expected else "FAIL"
    print(f"[{st:4}] {label:28} -> {pred:15} ({conf:5.1f}%) | target: {expected}")
