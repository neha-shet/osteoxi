import os, sys
import torch
import torch.nn.functional as F
from PIL import Image, ImageOps, ImageEnhance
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

def test_transform_options(im_path, name):
    im = Image.open(im_path).convert("RGB")
    w, h = im.size
    print(f"\n=================== {name} (size: {w}x{h}) ===================")
    
    options = {}
    
    # Option 0: Raw
    options["0. Raw Baseline"] = im
    
    # Option 1: Letterbox to 224x224
    scale = 224.0 / max(w, h)
    nw, nh = max(1, int(w*scale)), max(1, int(h*scale))
    lbox = Image.new("RGB", (224, 224), (0,0,0))
    lbox.paste(im.resize((nw, nh), Image.Resampling.BILINEAR), ((224-nw)//2, (224-nh)//2))
    options["1. Letterbox (no aspect warp)"] = lbox
    
    # Option 2: Center crop 80% (focus on central bone)
    cw, ch = int(w * 0.8), int(h * 0.8)
    ccrop = im.crop(((w-cw)//2, (h-ch)//2, (w+cw)//2, (h+ch)//2))
    options["2. Center Crop 80%"] = ccrop
    
    # Option 3: CLAHE contrast enhancement
    gray = np.array(im.convert("L"))
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = Image.fromarray(clahe.apply(gray)).convert("RGB")
    options["3. CLAHE (clip=2.0)"] = enhanced
    
    # Option 4: Percentile stretch (p2, p98)
    p2, p98 = np.percentile(gray, (2, 98))
    if p98 > p2:
        stretched = np.clip((gray.astype(np.float32) - p2) / (p98 - p2) * 255.0, 0, 255).astype(np.uint8)
        options["4. Contrast Stretch (p2..p98)"] = Image.fromarray(stretched).convert("RGB")
    
    # Option 5: Sharpness enhancement (factor 1.5)
    sharp = ImageEnhance.Sharpness(im).enhance(1.5)
    options["5. Sharpness x1.5"] = sharp

    for opt_name, opt_img in options.items():
        t = ens.transform(opt_img).unsqueeze(0).to(ens.device)
        with torch.no_grad():
            feat = ens.features(t)
            pooled = torch.flatten(ens.avgpool(feat), 1)
            
            # 1. Uncalibrated logits
            raw_logits = []
            cal_logits = []
            for (s, f), h in ens.heads.items():
                l = h(pooled).cpu().numpy()[0]
                raw_logits.append(l)
                cal_logits.append(l - 0.30 * log_priors)
            
            raw_ml = np.mean(raw_logits, axis=0)
            raw_probs = F.softmax(torch.from_numpy(raw_ml), dim=-1).numpy()
            raw_idx = np.argmax(raw_probs)
            
            cal_ml = np.mean(cal_logits, axis=0)
            cal_probs = F.softmax(torch.from_numpy(cal_ml), dim=-1).numpy()
            cal_idx = np.argmax(cal_probs)
            
            p_str_raw = f"{CLASS5_LABELS[raw_idx][:4]}:{raw_probs[raw_idx]*100:4.1f}% [O:{raw_probs[2]*100:4.1f}% E:{raw_probs[3]*100:4.1f}% C:{raw_probs[4]*100:4.1f}% B:{raw_probs[1]*100:4.1f}% N:{raw_probs[0]*100:4.1f}%]"
            p_str_cal = f"{CLASS5_LABELS[cal_idx][:4]}:{cal_probs[cal_idx]*100:4.1f}% [O:{cal_probs[2]*100:4.1f}% E:{cal_probs[3]*100:4.1f}% C:{cal_probs[4]*100:4.1f}% B:{cal_probs[1]*100:4.1f}% N:{cal_probs[0]*100:4.1f}%]"
            print(f"{opt_name:32} | Raw: {p_str_raw}")
            print(f"{'':32} | Cal: {p_str_cal}")

test_transform_options('scratch/real_user_1.png', 'User Osteo 1 (Figure 1)')
test_transform_options('scratch/real_user_2.png', 'User Osteo 2 (Lateral Femur)')
test_transform_options('scratch/real_user_3.png', 'User Ewing 3 (Shaft)')
test_transform_options('scratch/real_user_5.png', 'User Chondro 5 (Hip)')
