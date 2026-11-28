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

def autocrop_radiograph_margins(pil_img: Image.Image) -> Image.Image:
    """Removes dead air, black pillarbox borders, and white journal margins from web images."""
    rgb = pil_img.convert("RGB")
    gray = np.array(rgb.convert("L"))
    h, w = gray.shape
    
    # Active pixels: exclude uniform dark air (<18) and saturated white journal page (>248)
    active = (gray > 18) & (gray < 248)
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

def letterbox_to_square(pil_img: Image.Image, size: int = 224) -> Image.Image:
    """Aspect-ratio preserving letterbox padding to 224x224."""
    w, h = pil_img.size
    ar = w / float(h)
    if 0.85 <= ar <= 1.15:
        return pil_img.resize((size, size), Image.Resampling.BILINEAR)
    scale = size / max(w, h)
    nw = max(1, int(round(w * scale)))
    nh = max(1, int(round(h * scale)))
    resized = pil_img.resize((nw, nh), Image.Resampling.BILINEAR)
    canvas = Image.new("RGB", (size, size), (0, 0, 0))
    canvas.paste(resized, ((size - nw) // 2, (size - nh) // 2))
    return canvas

def contrast_normalize(pil_img: Image.Image) -> Image.Image:
    """Dynamic range percentile stretching to match standard clinical radiograph sensors."""
    gray = np.array(pil_img.convert("L"), dtype=np.float32)
    # Exclude pure black border background pixels from percentile calculation
    non_bg = gray[gray > 15]
    if len(non_bg) < 100:
        return pil_img
    p2 = np.percentile(non_bg, 2)
    p98 = np.percentile(non_bg, 98)
    if p98 - p2 > 30:
        norm = np.clip((gray - p2) / (p98 - p2) * 255.0, 0, 255).astype(np.uint8)
        return Image.fromarray(norm).convert("RGB")
    return pil_img

def predict_enhanced(pil_img: Image.Image, tau: float = 0.28) -> dict:
    # 1. Clean dead margins
    cropped = autocrop_radiograph_margins(pil_img)
    
    # 2. Canonical and mirrored views
    c_view = letterbox_to_square(cropped)
    m_view = ImageOps.mirror(c_view)
    
    # 3. Normalized contrast views
    c_norm = contrast_normalize(c_view)
    m_norm = ImageOps.mirror(c_norm)
    
    views = [c_view, m_view, c_norm, m_norm]
    
    all_head_probs = []
    with torch.no_grad():
        for v in views:
            t = ens.transform(v).unsqueeze(0).to(ens.device)
            feat = ens.features(t)
            pooled = torch.flatten(ens.avgpool(feat), 1)
            for (s, f), h in ens.heads.items():
                logits = h(pooled).cpu().numpy()[0]
                adj_logits = logits - tau * log_priors
                probs = F.softmax(torch.from_numpy(adj_logits), dim=-1).numpy()
                all_head_probs.append(probs)
    
    ensemble_probs = np.mean(all_head_probs, axis=0)
    pred_idx = int(np.argmax(ensemble_probs))
    pred_class = CLASS5_LABELS[pred_idx]
    confidence = float(ensemble_probs[pred_idx])
    
    return {
        "pred_class": pred_class,
        "pred_idx": pred_idx,
        "confidence": confidence,
        "probs": {CLASS5_LABELS[i].lower(): float(ensemble_probs[i]) for i in range(5)}
    }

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

print("=== EVALUATING ENHANCED INFERENCE PIPELINE ===")
correct_bench = 0
correct_google = 0
for p, label, expected in cases:
    if not os.path.exists(p): continue
    im = Image.open(p)
    res = predict_enhanced(im, tau=0.28)
    pred = res["pred_class"]
    conf = res["confidence"] * 100
    pdict = res["probs"]
    is_match = (pred == expected)
    if is_match:
        if "Benchmark" in label: correct_bench += 1
        else: correct_google += 1
    st = "PASS" if is_match else "MISS"
    p_str = " ".join([f"{k[:3]}:{v*100:4.1f}%" for k, v in pdict.items()])
    print(f"[{st:4}] {label:28} -> {pred:15} ({conf:5.1f}%) | {p_str}")

print(f"\nBenchmark Accuracy: {correct_bench}/5 ({correct_bench*20}%) | Google Accuracy: {correct_google}/5 ({correct_google*20}%)")
