import os
import sys
import torch
import torch.nn.functional as F
import numpy as np
import json
from PIL import Image

sys.path.insert(0, os.getcwd())
from backend.investigational_5class.xai_model_wrapper import Investigational5ClassModelWrapper

wrapper = Investigational5ClassModelWrapper(mode="canonical")

# Test suite: IMG001599 + first 5 ground-truth cases
test_cases = [
    ("IMG001599 (User Case)", r"dataset\ewings_sarcoma\IMG001599.png", 3, (0.336, 0.571, 0.098, 0.468)),
    ("IMG000001", r"raw_btxrd\BTXRD\images\IMG000001.jpeg", 2, (0.61, 0.91, 0.26, 0.52)),
    ("IMG000002", r"raw_btxrd\BTXRD\images\IMG000002.jpeg", 2, (0.54, 0.68, 0.11, 0.39)),
    ("IMG000003", r"raw_btxrd\BTXRD\images\IMG000003.jpeg", 2, (0.34, 0.48, 0.18, 0.35)),
    ("IMG000004", r"raw_btxrd\BTXRD\images\IMG000004.jpeg", 2, (0.49, 0.59, 0.44, 0.63)),
    ("IMG000005", r"raw_btxrd\BTXRD\images\IMG000005.jpeg", 2, (0.48, 0.57, 0.47, 0.68)),
]

def compute_gcam_variants(img_path, target_cls):
    img = Image.open(img_path)
    tensor = wrapper.preprocess_input(img).requires_grad_(True)
    
    store = {}
    handles = []
    for l in [5, 7, 8]:
        def get_h(idx):
            return (
                lambda m, i, o: store.update({f"act_{idx}": o}),
                lambda m, gi, go: store.update({f"grad_{idx}": go[0]})
            )
        fh, bh = get_h(l)
        handles.append(wrapper.features[l].register_forward_hook(fh))
        handles.append(wrapper.features[l].register_full_backward_hook(bh))

    x = tensor.clone().detach().requires_grad_(True)
    f = wrapper.features(x)
    p = torch.flatten(wrapper.avgpool(f), 1)
    out = wrapper.canonical_head(p)
    out[0, target_cls].backward()
    for h in handles: h.remove()
    
    # Baseline Current: Layer 8 Grad-CAM w/o relu on gradients
    w8_base = torch.mean(store["grad_8"], dim=(2, 3), keepdim=True)
    cam_base = F.relu(torch.sum(w8_base * store["act_8"], dim=1, keepdim=True))
    
    # Variant A: Layer 8 Grad-CAM++
    g8 = store["grad_8"]
    a8 = store["act_8"]
    sum_a8 = torch.sum(a8, dim=(2, 3), keepdim=True)
    denom8 = 2.0 * g8.pow(2) + sum_a8 * g8.pow(3)
    denom8 = torch.where(denom8 != 0.0, denom8, torch.full_like(denom8, 1e-7))
    alpha8 = g8.pow(2) / denom8
    w_pp8 = torch.sum(alpha8 * F.relu(g8), dim=(2, 3), keepdim=True)
    cam_gpp8 = F.relu(torch.sum(w_pp8 * a8, dim=1, keepdim=True))
    
    # Variant B: Layer 5 Grad-CAM++ (14x14 high resolution)
    g5 = store["grad_5"]
    a5 = store["act_5"]
    sum_a5 = torch.sum(a5, dim=(2, 3), keepdim=True)
    denom5 = 2.0 * g5.pow(2) + sum_a5 * g5.pow(3)
    denom5 = torch.where(denom5 != 0.0, denom5, torch.full_like(denom5, 1e-7))
    alpha5 = g5.pow(2) / denom5
    w_pp5 = torch.sum(alpha5 * F.relu(g5), dim=(2, 3), keepdim=True)
    cam_gpp5 = F.relu(torch.sum(w_pp5 * a5, dim=1, keepdim=True))
    
    # Variant C: Layer 8 Grad-CAM with Positive Gradients (relu(g))
    w8_pos = torch.mean(F.relu(g8), dim=(2, 3), keepdim=True)
    cam_gc8_pos = F.relu(torch.sum(w8_pos * a8, dim=1, keepdim=True))
    
    # Variant D: Multi-Scale Additive Fusion (Layer 8 + Layer 5)
    up_gpp8 = F.interpolate(cam_gpp8, size=(14, 14), mode="bilinear", align_corners=False)
    up_gpp8_n = (up_gpp8 - up_gpp8.min()) / (up_gpp8.max() - up_gpp8.min() + 1e-7)
    gpp5_n = (cam_gpp5 - cam_gpp5.min()) / (cam_gpp5.max() - cam_gpp5.min() + 1e-7)
    cam_fused_pp = up_gpp8_n * 0.45 + gpp5_n * 0.55
    
    # Variant E: Multi-Scale Additive Fusion for Standard Grad-CAM
    up_gc8 = F.interpolate(cam_gc8_pos, size=(14, 14), mode="bilinear", align_corners=False)
    up_gc8_n = (up_gc8 - up_gc8.min()) / (up_gc8.max() - up_gc8.min() + 1e-7)
    w5_pos = torch.mean(F.relu(g5), dim=(2, 3), keepdim=True)
    cam_gc5 = F.relu(torch.sum(w5_pos * a5, dim=1, keepdim=True))
    gc5_n = (cam_gc5 - cam_gc5.min()) / (cam_gc5.max() - cam_gc5.min() + 1e-7)
    cam_fused_gc = up_gc8_n * 0.45 + gc5_n * 0.55
    
    variants = {
        "1_Baseline_GradCAM": cam_base,
        "2_GradCAM_PositiveGrad": cam_gc8_pos,
        "3_GradCAM_Fused_MS": cam_fused_gc,
        "4_GradCAMPlusPlus_Deep": cam_gpp8,
        "5_GradCAMPlusPlus_Mid14x14": cam_gpp5,
        "6_GradCAMPlusPlus_Fused_MS": cam_fused_pp,
    }
    
    results = {}
    for k, c in variants.items():
        c_up = F.interpolate(c, size=(224, 224), mode="bilinear", align_corners=False)
        c_norm = (c_up - c_up.min()) / (c_up.max() - c_up.min() + 1e-7)
        results[k] = c_norm[0, 0].detach().cpu().numpy()
        
    return results

print("\n" + "="*80)
print(f"{'Case':25s} | {'Variant':26s} | {'Peak (x,y)':12s} | {'Hit?':5s} | {'Tumor Energy':12s}")
print("="*80)

summary_hits = {}
summary_energy = {}

for title, path, target_cls, (x1, x2, y1, y2) in test_cases:
    if not os.path.exists(path): continue
    res = compute_gcam_variants(path, target_cls)
    
    bx1, bx2 = int(x1 * 224), int(x2 * 224)
    by1, by2 = int(y1 * 224), int(y2 * 224)
    
    for vname, arr in sorted(res.items()):
        ym, xm = np.unravel_index(np.argmax(arr), arr.shape)
        rx, ry = xm / 224, ym / 224
        
        # Check if peak is inside or within 10% margin of bbox
        is_hit = (x1 - 0.08 <= rx <= x2 + 0.08) and (y1 - 0.08 <= ry <= y2 + 0.08)
        energy = np.sum(arr[by1:by2, bx1:bx2]) / np.sum(arr)
        
        summary_hits[vname] = summary_hits.get(vname, 0) + int(is_hit)
        summary_energy.setdefault(vname, []).append(energy)
        
        print(f"{title:25s} | {vname:26s} | ({rx:.2f}, {ry:.2f})  | {'YES' if is_hit else 'NO ':5s} | {energy*100:6.1f}%")
    print("-" * 80)

print("\n=== SUMMARY ACROSS ALL TEST CASES ===")
for vname in sorted(summary_hits.keys()):
    n = len(summary_energy[vname])
    hits = summary_hits[vname]
    avg_e = np.mean(summary_energy[vname]) * 100
    print(f"{vname:28s}: Hit Rate = {hits}/{n} ({hits/n*100:5.1f}%), Mean Tumor Energy = {avg_e:5.1f}%")
