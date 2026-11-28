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

def autocrop_radiograph_borders(im: Image.Image, margin_thresh_dark: int = 18, margin_thresh_bright: int = 250) -> Image.Image:
    """Removes uniform black letterbox/pillarbox margins or white journal borders."""
    rgb = im.convert("RGB")
    gray = np.array(rgb.convert("L"))
    h, w = gray.shape
    
    # Active bone pixels
    active = (gray > margin_thresh_dark) & (gray < margin_thresh_bright)
    if not np.any(active):
        return rgb
    
    rows = np.any(active, axis=1)
    cols = np.any(active, axis=0)
    y0, y1 = np.where(rows)[0][[0, -1]]
    x0, x1 = np.where(cols)[0][[0, -1]]
    
    crop_h = y1 - y0
    crop_w = x1 - x0
    
    # Only crop if dead margins occupy at least 3% on any axis
    if crop_h < 0.97 * h or crop_w < 0.97 * w:
        pad_y = int(0.015 * crop_h)
        pad_x = int(0.015 * crop_w)
        y0 = max(0, y0 - pad_y)
        y1 = min(h, y1 + pad_y)
        x0 = max(0, x0 - pad_x)
        x1 = min(w, x1 + pad_x)
        return rgb.crop((x0, y0, x1, y1))
    return rgb

def letterbox_anatomical(im: Image.Image, target_size: int = 224) -> Image.Image:
    """Pads non-square radiographs to 224x224 preserving anatomical geometry."""
    w, h = im.size
    ar = w / float(h)
    # If already close to square (0.85 - 1.15), direct resize preserves morphology without padding
    if 0.85 <= ar <= 1.15:
        return im.resize((target_size, target_size), Image.Resampling.BILINEAR)
    
    scale = target_size / max(w, h)
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    resized = im.resize((nw, nh), Image.Resampling.BILINEAR)
    canvas = Image.new("RGB", (target_size, target_size), (0, 0, 0))
    canvas.paste(resized, ((target_size - nw) // 2, (target_size - nh) // 2))
    return canvas

def evaluate_pipeline(im: Image.Image, tau: float = 0.28, use_tta: bool = True) -> dict:
    cropped = autocrop_radiograph_borders(im)
    views = [letterbox_anatomical(cropped)]
    if use_tta:
        views.append(letterbox_anatomical(ImageOps.mirror(cropped)))
    
    all_probs = []
    with torch.no_grad():
        for v in views:
            t = ens.transform(v).unsqueeze(0).to(ens.device)
            feat = ens.features(t)
            pooled = torch.flatten(ens.avgpool(feat), 1)
            for (s, f), head in ens.heads.items():
                logits = head(pooled).cpu().numpy()[0]
                if tau > 0:
                    adj_logits = logits - tau * log_priors
                else:
                    adj_logits = logits
                probs = F.softmax(torch.from_numpy(adj_logits), dim=-1).numpy()
                all_probs.append(probs)
    
    mean_probs = np.mean(all_probs, axis=0)
    pred_idx = int(np.argmax(mean_probs))
    return {
        "pred_class": CLASS5_LABELS[pred_idx],
        "confidence": float(mean_probs[pred_idx]),
        "probs": {CLASS5_LABELS[i].lower(): float(mean_probs[i]) for i in range(5)}
    }

# Test cases: benchmarks + user cases
benchmarks = [
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Benchmark Osteosarcoma', 'OSTEOSARCOMA'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Benchmark Ewing', 'EWING'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Benchmark Chondrosarcoma', 'CHONDROSARCOMA'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Benchmark Benign', 'BENIGN'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Benchmark Normal', 'NORMAL'),
]

user_cases = [
    ('scratch/user_osteo_fig1_exact.png', 'User Osteo Fig 1', 'OSTEOSARCOMA'),
    ('scratch/user_osteo_lat_exact.png', 'User Osteo Lateral', 'OSTEOSARCOMA'),
    ('scratch/user_ewing_femur_exact.png', 'User Ewing Femur', 'EWING'),
    ('scratch/user_ewing_humerus_exact.png', 'User Ewing Humerus', 'EWING'),
    ('scratch/user_chondro_hip_exact.png', 'User Chondrosarcoma Hip', 'CHONDROSARCOMA')
]

print("Scanning tau values [0.0, 0.15, 0.25, 0.30, 0.35, 0.40]...")
for tau_val in [0.0, 0.15, 0.25, 0.30, 0.35, 0.40]:
    print(f"\n==================== TAU = {tau_val:.2f} ====================")
    correct_bench = 0
    for p, label, expected in benchmarks:
        im = Image.open(p)
        res = evaluate_pipeline(im, tau=tau_val)
        ok = "PASS" if res["pred_class"] == expected else "FAIL"
        if ok == "PASS": correct_bench += 1
        p_str = " ".join([f"{k[:3]}:{v*100:4.1f}%" for k, v in res['probs'].items()])
        print(f"[{ok}] {label:24} -> {res['pred_class']:15} ({res['confidence']*100:5.1f}%) | {p_str}")
    
    print("--- User Cases ---")
    correct_user = 0
    for p, label, expected in user_cases:
        if not os.path.exists(p): continue
        im = Image.open(p)
        res = evaluate_pipeline(im, tau=tau_val)
        ok = "MATCH" if res["pred_class"] == expected else "MISS"
        if ok == "MATCH": correct_user += 1
        p_str = " ".join([f"{k[:3]}:{v*100:4.1f}%" for k, v in res['probs'].items()])
        print(f"[{ok}] {label:24} -> {res['pred_class']:15} ({res['confidence']*100:5.1f}%) | {p_str}")
    print(f"Benchmark: {correct_bench}/5 | User: {correct_user}/5")
