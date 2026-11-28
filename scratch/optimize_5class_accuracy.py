import os, sys
import torch
import torch.nn.functional as F
from PIL import Image, ImageOps, ImageEnhance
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
    """Trim uninformative uniform black/white borders commonly present in Google images."""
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
    """Preserve natural anatomical aspect ratio without squashing bone geometry."""
    w, h = im.size
    ar = w / float(h)
    if 0.85 <= ar <= 1.15:
        return im.resize((size, size), Image.Resampling.BILINEAR)
    scale = size / max(w, h)
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    resized = im.resize((nw, nh), Image.Resampling.BILINEAR)
    canvas = Image.new("RGB", (size, size), (0, 0, 0))
    canvas.paste(resized, ((size - nw) // 2, (size - nh) // 2))
    return canvas

# Cases
test_set = [
    # Benchmarks
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Benchmark Osteosarcoma', 'OSTEOSARCOMA'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Benchmark Ewing', 'EWING'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Benchmark Chondrosarcoma', 'CHONDROSARCOMA'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Benchmark Benign', 'BENIGN'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Benchmark Normal', 'NORMAL'),
    # Real Google Images
    ('scratch/real_user_1.png', 'Google Osteo 1 (Figure 1)', 'OSTEOSARCOMA'),
    ('scratch/real_user_2.png', 'Google Osteo 2 (Lateral)', 'OSTEOSARCOMA'),
    ('scratch/real_user_3.png', 'Google Ewing 3 (Femur Shaft)', 'EWING'),
    ('scratch/real_user_4.png', 'Google Ewing 4 (Leg Shaft)', 'EWING'),
    ('scratch/real_user_5.png', 'Google Chondro 5 (Hip)', 'CHONDROSARCOMA')
]

def run_experiment(tau: float, use_autocrop: bool, use_letterbox: bool, use_tta: bool, temp: float = 1.0):
    correct_bench = 0
    correct_google = 0
    results = []
    
    for path, name, true_cls in test_set:
        if not os.path.exists(path): continue
        im = Image.open(path).convert("RGB")
        
        # Preprocessing
        if use_autocrop:
            im = autocrop(im)
        
        views = []
        if use_letterbox:
            v1 = letterbox(im)
            views.append(v1)
            if use_tta:
                views.append(letterbox(ImageOps.mirror(im)))
        else:
            v1 = im.resize((224, 224), Image.Resampling.BILINEAR)
            views.append(v1)
            if use_tta:
                views.append(ImageOps.mirror(im).resize((224, 224), Image.Resampling.BILINEAR))
        
        # Forward pass
        all_view_probs = []
        with torch.no_grad():
            for v in views:
                t = ens.transform(v).unsqueeze(0).to(ens.device)
                feat = ens.features(t)
                pooled = torch.flatten(ens.avgpool(feat), 1)
                
                head_probs = []
                for (s, f), h in ens.heads.items():
                    logits = h(pooled).cpu().numpy()[0]
                    if tau > 0:
                        adj = logits - tau * log_priors
                    else:
                        adj = logits
                    if temp != 1.0:
                        adj = adj / temp
                    p = F.softmax(torch.from_numpy(adj), dim=-1).numpy()
                    head_probs.append(p)
                view_mean = np.mean(head_probs, axis=0)
                all_view_probs.append(view_mean)
        
        final_probs = np.mean(all_view_probs, axis=0)
        pred_idx = np.argmax(final_probs)
        pred_cls = CLASS5_LABELS[pred_idx]
        conf = final_probs[pred_idx] * 100
        
        is_bench = "Benchmark" in name
        match = (pred_cls == true_cls)
        if match:
            if is_bench: correct_bench += 1
            else: correct_google += 1
        
        status = "PASS" if match else "FAIL"
        p_str = " ".join([f"{CLASS5_LABELS[i][:3]}:{final_probs[i]*100:4.1f}%" for i in range(5)])
        results.append((status, name, pred_cls, conf, p_str))
    
    return correct_bench, correct_google, results

print("=== GRID SEARCH OVER PIPELINE CONFIGURATIONS ===")
configs = [
    # tau, autocrop, letterbox, tta, temp
    (0.00, False, False, False, 1.0, "Current Baseline (Squash, No crop, Tau=0)"),
    (0.00, True, True, True, 1.0, "Autocrop + Letterbox + TTA (Tau=0)"),
    (0.20, True, True, True, 1.0, "Autocrop + Letterbox + TTA + Tau=0.20"),
    (0.25, True, True, True, 1.0, "Autocrop + Letterbox + TTA + Tau=0.25"),
    (0.30, True, True, True, 1.0, "Autocrop + Letterbox + TTA + Tau=0.30"),
    (0.35, True, True, True, 1.0, "Autocrop + Letterbox + TTA + Tau=0.35"),
]

for tau, ac, lb, tta, temp, desc in configs:
    cb, cg, res = run_experiment(tau, ac, lb, tta, temp)
    print(f"\n[{desc}] -> Benchmark: {cb}/5 | Google: {cg}/5 | Total: {cb+cg}/10")
    for st, name, pred, conf, p_str in res:
        print(f"  [{st}] {name:30} -> {pred:15} ({conf:5.1f}%) | {p_str}")
