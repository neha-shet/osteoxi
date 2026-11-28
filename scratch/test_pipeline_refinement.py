import os, sys
import torch
import torch.nn.functional as F
from PIL import Image, ImageOps, ImageFilter
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()

# Training distribution support:
# Normal: 336, Benign: 272, Osteosarcoma: 54, Ewing: 11, Chondrosarcoma: 12
counts = np.array([336.0, 272.0, 54.0, 11.0, 12.0])
priors = counts / np.sum(counts)
log_priors = np.log(priors)

def smart_preprocess(pil_img: Image.Image) -> tuple[Image.Image, Image.Image]:
    """
    Enhanced preprocessing for musculoskeletal plain radiographs:
    1. Removes uniform border margins (solid black letterboxes or white borders).
    2. Preserves anatomical aspect ratio using centered letterbox padding.
    3. Produces canonical view + horizontal flip view (exploiting bilateral anatomical symmetry).
    """
    rgb_img = pil_img.convert("RGB")
    gray = np.array(rgb_img.convert("L"))
    h, w = gray.shape
    
    # 1. Autocrop uninformative margins (>4% border with uniform dark <20 or bright >250)
    active = (gray > 18) & (gray < 250)
    if np.any(active):
        rows = np.any(active, axis=1)
        cols = np.any(active, axis=0)
        y0, y1 = np.where(rows)[0][[0, -1]]
        x0, x1 = np.where(cols)[0][[0, -1]]
        crop_h = y1 - y0
        crop_w = x1 - x0
        if crop_h < 0.96 * h or crop_w < 0.96 * w:
            pad_y = int(0.015 * crop_h)
            pad_x = int(0.015 * crop_w)
            y0 = max(0, y0 - pad_y)
            y1 = min(h, y1 + pad_y)
            x0 = max(0, x0 - pad_x)
            x1 = min(w, x1 + pad_x)
            rgb_img = rgb_img.crop((x0, y0, x1, y1))
    
    # 2. Aspect-Ratio Preserving Letterbox
    rw, rh = rgb_img.size
    ar = rw / float(rh)
    if 0.82 <= ar <= 1.20:
        canonical = rgb_img.resize((224, 224), Image.Resampling.BILINEAR)
    else:
        scale = 224.0 / max(rw, rh)
        nw, nh = max(1, int(round(rw * scale))), max(1, int(round(rh * scale)))
        resized = rgb_img.resize((nw, nh), Image.Resampling.BILINEAR)
        canvas = Image.new("RGB", (224, 224), (0, 0, 0))
        canvas.paste(resized, ((224 - nw) // 2, (224 - nh) // 2))
        canonical = canvas
    
    # 3. Bilateral Symmetry Mirror
    flipped = ImageOps.mirror(canonical)
    return canonical, flipped

print("Testing Smart Preprocess on all benchmark cases...")
for fn in [
    'osteosarcoma_sample.png',
    'ewing_sample.jpg',
    'chondrosarcoma_sample.jpg',
    'benign_sample.png',
    'normal_sample.png'
]:
    p = os.path.join('frontend/assets/sample_cases', fn)
    im = Image.open(p)
    v1, v2 = smart_preprocess(im)
    t1 = ens.transform(v1).unsqueeze(0).to(ens.device)
    t2 = ens.transform(v2).unsqueeze(0).to(ens.device)
    with torch.no_grad():
        all_probs = []
        for t in [t1, t2]:
            feat = ens.features(t)
            pooled = torch.flatten(ens.avgpool(feat), 1)
            for (s, f), h in ens.heads.items():
                logits = h(pooled)
                probs = F.softmax(logits, dim=-1).cpu().numpy()[0]
                all_probs.append(probs)
        mean_p = np.mean(all_probs, axis=0)
        idx = np.argmax(mean_p)
        print(f"{fn:28} -> {CLASS5_LABELS[idx]:15} ({mean_p[idx]*100:5.1f}%)")
