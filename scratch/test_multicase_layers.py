import os
import sys
import torch
import torch.nn.functional as F
import numpy as np
from PIL import Image

sys.path.insert(0, os.getcwd())
from backend.investigational_5class.xai_model_wrapper import Investigational5ClassModelWrapper

wrapper = Investigational5ClassModelWrapper(mode="canonical")

test_cases = [
    ("Ewing Prox Humerus (IMG001599)", r"dataset\ewings_sarcoma\IMG001599.png", 3, (0.336, 0.571, 0.098, 0.468)),
    ("Osteo Distal Femur (Sample)", r"frontend\investigational_5class\assets\sample_cases\osteosarcoma_sample.png", 2, None),
    ("Ewing Foot (Sample)", r"frontend\investigational_5class\assets\sample_cases\ewing_sample.jpg", 3, None),
    ("Chondro Hip (Sample)", r"frontend\investigational_5class\assets\sample_cases\chondrosarcoma_sample.jpg", 4, None),
]

for title, path, target_cls, bbox in test_cases:
    if not os.path.exists(path): continue
    img = Image.open(path)
    tensor = wrapper.preprocess_input(img).requires_grad_(True)
    
    # Collect hooks for layers 5, 6, 7, 8
    layers = [5, 6, 7, 8]
    acts = {}
    grads = {}
    handles = []
    
    for l in layers:
        def make_hooks(idx):
            def fh(m, i, o): acts[idx] = o
            def bh(m, gi, go): grads[idx] = go[0]
            return fh, bh
        fh, bh = make_hooks(l)
        handles.append(wrapper.features[l].register_forward_hook(fh))
        handles.append(wrapper.features[l].register_full_backward_hook(bh))
        
    x = tensor.clone().detach().requires_grad_(True)
    f = wrapper.features(x)
    p = torch.flatten(wrapper.avgpool(f), 1)
    out = wrapper.canonical_head(p)
    score = out[0, target_cls]
    score.backward()
    
    for h in handles: h.remove()
    
    print(f"\n=== {title} (Target Class: {target_cls}) ===")
    for l in layers:
        a = acts[l]
        g = grads[l]
        
        # 1. Standard Grad-CAM
        w_gc = torch.mean(g, dim=(2, 3), keepdim=True)
        cam_gc = F.relu(torch.sum(w_gc * a, dim=1, keepdim=True))
        cam_gc_up = F.interpolate(cam_gc, size=(224, 224), mode='bilinear', align_corners=False)
        cam_gc_norm = (cam_gc_up - cam_gc_up.min()) / (cam_gc_up.max() - cam_gc_up.min() + 1e-7)
        np_gc = cam_gc_norm[0, 0].detach().cpu().numpy()
        
        # 2. Grad-CAM++
        g_2 = g.pow(2)
        g_3 = g.pow(3)
        sum_A = torch.sum(a, dim=(2, 3), keepdim=True)
        denom = 2.0 * g_2 + sum_A * g_3
        denom = torch.where(denom != 0.0, denom, torch.full_like(denom, 1e-7))
        alpha = g_2 / denom
        w_pp = torch.sum(alpha * F.relu(g), dim=(2, 3), keepdim=True)
        cam_pp = F.relu(torch.sum(w_pp * a, dim=1, keepdim=True))
        cam_pp_up = F.interpolate(cam_pp, size=(224, 224), mode='bilinear', align_corners=False)
        cam_pp_norm = (cam_pp_up - cam_pp_up.min()) / (cam_pp_up.max() - cam_pp_up.min() + 1e-7)
        np_pp = cam_pp_norm[0, 0].detach().cpu().numpy()
        
        yg, xg = np.unravel_index(np.argmax(np_gc), np_gc.shape)
        ypp, xpp = np.unravel_index(np.argmax(np_pp), np_pp.shape)
        
        line = f"  Layer {l}: Grad-CAM peak=({xg/224:.2f}, {yg/224:.2f}) | Grad-CAM++ peak=({xpp/224:.2f}, {ypp/224:.2f})"
        if bbox:
            bx1, bx2, by1, by2 = [int(v*224) for v in bbox]
            eg = np.sum(np_gc[by1:by2, bx1:bx2]) / np.sum(np_gc)
            epp = np.sum(np_pp[by1:by2, bx1:bx2]) / np.sum(np_pp)
            line += f" | Bbox Energy: GC={eg*100:.1f}%, GPP={epp*100:.1f}%"
        print(line)
