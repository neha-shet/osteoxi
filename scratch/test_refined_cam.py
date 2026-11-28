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
    ("IMG001599 (User Case)", r"dataset\ewings_sarcoma\IMG001599.png", 3, (0.336, 0.571, 0.098, 0.468)),
    ("IMG000001", r"raw_btxrd\BTXRD\images\IMG000001.jpeg", 2, (0.61, 0.91, 0.26, 0.52)),
    ("IMG000002", r"raw_btxrd\BTXRD\images\IMG000002.jpeg", 2, (0.54, 0.68, 0.11, 0.39)),
    ("IMG000003", r"raw_btxrd\BTXRD\images\IMG000003.jpeg", 2, (0.34, 0.48, 0.18, 0.35)),
    ("IMG000004", r"raw_btxrd\BTXRD\images\IMG000004.jpeg", 2, (0.49, 0.59, 0.44, 0.63)),
    ("IMG000005", r"raw_btxrd\BTXRD\images\IMG000005.jpeg", 2, (0.48, 0.57, 0.47, 0.68)),
]

def run_pipeline(img_path, target_cls, is_plusplus=False):
    img = Image.open(img_path)
    tensor = wrapper.preprocess_input(img).requires_grad_(True)
    target_w, target_h = img.size
    
    store = {}
    handles = []
    for l in [5, 8]:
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
    
    def norm_cam(c):
        c_min = c.amin(dim=(2, 3), keepdim=True)
        c_max = c.amax(dim=(2, 3), keepdim=True)
        diff = c_max - c_min
        return torch.where(diff > 1e-7, (c - c_min) / (diff + 1e-7), torch.zeros_like(c))
    
    if not is_plusplus:
        # Standard Grad-CAM with positive gradient weighting
        w_deep = torch.mean(F.relu(store["grad_8"]), dim=(2, 3), keepdim=True)
        cam_deep = F.relu(torch.sum(w_deep * store["act_8"], dim=1, keepdim=True))
        w_mid = torch.mean(F.relu(store["grad_5"]), dim=(2, 3), keepdim=True)
        cam_mid = F.relu(torch.sum(w_mid * store["act_5"], dim=1, keepdim=True))
    else:
        # Grad-CAM++ with Chattopadhyay higher-order weights
        def compute_gpp(a, g):
            g_2 = g.pow(2)
            g_3 = g.pow(3)
            sum_A = torch.sum(a, dim=(2, 3), keepdim=True)
            denom = 2.0 * g_2 + sum_A * g_3
            denom = torch.where(denom != 0.0, denom, torch.full_like(denom, 1e-7))
            alpha = g_2 / denom
            w_pp = torch.sum(alpha * F.relu(g), dim=(2, 3), keepdim=True)
            return F.relu(torch.sum(w_pp * a, dim=1, keepdim=True))
        cam_deep = compute_gpp(store["act_8"], store["grad_8"])
        cam_mid = compute_gpp(store["act_5"], store["grad_5"])
        
    cam_deep_norm = norm_cam(cam_deep)
    cam_mid_norm = norm_cam(cam_mid)
    
    cam_deep_up = F.interpolate(cam_deep_norm, size=cam_mid_norm.shape[2:], mode="bilinear", align_corners=False)
    focal_cam_mid = 0.40 * cam_deep_up + 0.60 * cam_mid_norm
    focal_cam = F.interpolate(focal_cam_mid, size=(target_h, target_w), mode="bilinear", align_corners=False)
    focal_cam_norm = norm_cam(focal_cam)
    
    # Air and annot masks
    mean_t = torch.tensor([0.485, 0.456, 0.406], device=tensor.device).view(1, 3, 1, 1)
    std_t = torch.tensor([0.229, 0.224, 0.225], device=tensor.device).view(1, 3, 1, 1)
    unnorm = torch.clamp(tensor * std_t + mean_t, 0.0, 1.0)
    gray = torch.mean(unnorm, dim=1, keepdim=True)
    gray_up = F.interpolate(gray, size=(target_h, target_w), mode="bilinear", align_corners=False)
    air_mask = torch.clamp(gray_up / 0.04, 0.0, 1.0)
    
    sat = torch.max(unnorm, dim=1, keepdim=True)[0] - torch.min(unnorm, dim=1, keepdim=True)[0]
    sat_up = F.interpolate(sat, size=(target_h, target_w), mode="bilinear", align_corners=False)
    annot_mask = torch.clamp(1.0 - (sat_up / 0.15), 0.0, 1.0)
    
    masked_cam = focal_cam_norm * air_mask * annot_mask
    calibrated_cam = torch.clamp((masked_cam - 0.12) / 0.88, 0.0, 1.0)
    final_cam = norm_cam(calibrated_cam)
    
    return final_cam[0, 0].detach().cpu().numpy()

print(f"{'Case':25s} | {'Method':12s} | {'Peak (x, y)':14s} | {'Hit?':5s} | {'Tumor Energy':12s}")
print("="*75)

hits_gc = 0
hits_gpp = 0
energies_gc = []
energies_gpp = []

for title, path, target_cls, (x1, x2, y1, y2) in test_cases:
    if not os.path.exists(path): continue
    
    for is_pp, mname in [(False, "Grad-CAM"), (True, "Grad-CAM++")]:
        cam_arr = run_pipeline(path, target_cls, is_plusplus=is_pp)
        h, w = cam_arr.shape
        bx1, bx2 = int(x1 * w), int(x2 * w)
        by1, by2 = int(y1 * h), int(y2 * h)
        
        ym, xm = np.unravel_index(np.argmax(cam_arr), cam_arr.shape)
        rx, ry = xm / w, ym / h
        
        is_hit = (x1 - 0.08 <= rx <= x2 + 0.08) and (y1 - 0.08 <= ry <= y2 + 0.08)
        energy = np.sum(cam_arr[by1:by2, bx1:bx2]) / np.sum(cam_arr)
        
        if is_pp:
            hits_gpp += int(is_hit)
            energies_gpp.append(energy)
        else:
            hits_gc += int(is_hit)
            energies_gc.append(energy)
            
        print(f"{title:25s} | {mname:12s} | ({rx:.2f}, {ry:.2f})    | {'YES' if is_hit else 'NO ':5s} | {energy*100:6.1f}%")
    print("-" * 75)

n = len(test_cases)
print(f"Refined Grad-CAM:   Hit Rate = {hits_gc}/{n} ({hits_gc/n*100:.1f}%), Mean Tumor Energy = {np.mean(energies_gc)*100:.1f}%")
print(f"Refined Grad-CAM++: Hit Rate = {hits_gpp}/{n} ({hits_gpp/n*100:.1f}%), Mean Tumor Energy = {np.mean(energies_gpp)*100:.1f}%")
