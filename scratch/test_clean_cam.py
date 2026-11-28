import os
import sys
import torch
import torch.nn.functional as F
import numpy as np
from PIL import Image

sys.path.insert(0, os.getcwd())
from backend.investigational_5class.xai_model_wrapper import Investigational5ClassModelWrapper
from backend.investigational_5class.xai_multi import render_overlay

wrapper = Investigational5ClassModelWrapper(mode="canonical")
img = Image.open(r"dataset\ewings_sarcoma\IMG001599.png")
target_w, target_h = img.size
tensor = wrapper.preprocess_input(img).requires_grad_(True)

# Hook features[5] (14x14) and features[8] (7x7)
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
out[0, 3].backward() # EWING
for h in handles: h.remove()

def compute_gcam_clean(act, grad):
    # w = mean(relu(g))
    w = torch.mean(F.relu(grad), dim=(2, 3), keepdim=True)
    cam = F.relu(torch.sum(w * act, dim=1, keepdim=True))
    return cam

def compute_gpp_clean(act, grad):
    g = grad
    g_2 = g.pow(2)
    g_3 = g.pow(3)
    sum_A = torch.sum(act, dim=(2, 3), keepdim=True)
    denom = 2.0 * g_2 + sum_A * g_3
    denom = torch.where(denom != 0.0, denom, torch.full_like(denom, 1e-7))
    alpha = g_2 / denom
    w_pp = torch.sum(alpha * F.relu(g), dim=(2, 3), keepdim=True)
    cam = F.relu(torch.sum(w_pp * act, dim=1, keepdim=True))
    return cam

def norm_tensor(t):
    mn = t.amin(dim=(2, 3), keepdim=True)
    mx = t.amax(dim=(2, 3), keepdim=True)
    diff = mx - mn
    return torch.where(diff > 1e-7, (t - mn) / (diff + 1e-7), torch.zeros_like(t))

# Multi-scale Grad-CAM
gc_deep = norm_tensor(compute_gcam_clean(store["act_8"], store["grad_8"]))
gc_mid = norm_tensor(compute_gcam_clean(store["act_5"], store["grad_5"]))
gc_deep_up = F.interpolate(gc_deep, size=(14, 14), mode="bilinear", align_corners=False)
gc_fused = norm_tensor(gc_deep_up * 0.40 + gc_mid * 0.60)
gc_final = F.interpolate(gc_fused, size=(target_h, target_w), mode="bilinear", align_corners=False)[0, 0].detach().cpu().numpy()

# Multi-scale Grad-CAM++
gpp_deep = norm_tensor(compute_gpp_clean(store["act_8"], store["grad_8"]))
gpp_mid = norm_tensor(compute_gpp_clean(store["act_5"], store["grad_5"]))
gpp_deep_up = F.interpolate(gpp_deep, size=(14, 14), mode="bilinear", align_corners=False)
gpp_fused = norm_tensor(gpp_deep_up * 0.40 + gpp_mid * 0.60)
gpp_final = F.interpolate(gpp_fused, size=(target_h, target_w), mode="bilinear", align_corners=False)[0, 0].detach().cpu().numpy()

# Tumor bbox: x in [417..710], y in [95..448] in (1242, 958)
bx1, bx2 = 417, 710
by1, by2 = 95, 448

ym_gc, xm_gc = np.unravel_index(np.argmax(gc_final), gc_final.shape)
ym_gpp, xm_gpp = np.unravel_index(np.argmax(gpp_final), gpp_final.shape)

egc = np.sum(gc_final[by1:by2, bx1:bx2]) / np.sum(gc_final)
egpp = np.sum(gpp_final[by1:by2, bx1:bx2]) / np.sum(gpp_final)

print(f"Clean Multi-scale Grad-CAM:   peak at (x={xm_gc}, y={ym_gc}) [rel: {xm_gc/target_w:.2f}, {ym_gc/target_h:.2f}] | Tumor energy: {egc*100:.1f}%")
print(f"Clean Multi-scale Grad-CAM++: peak at (x={xm_gpp}, y={ym_gpp}) [rel: {xm_gpp/target_w:.2f}, {ym_gpp/target_h:.2f}] | Tumor energy: {egpp*100:.1f}%")

# Save overlays to test visually
img_rgb = np.array(img.convert("RGB"))
ov_gc = render_overlay(img_rgb, gc_final, colormap="jet", alpha=0.55)
ov_gpp = render_overlay(img_rgb, gpp_final, colormap="jet", alpha=0.55)

Image.fromarray(ov_gc).save("scratch/test_ov_gc_clean.png")
Image.fromarray(ov_gpp).save("scratch/test_ov_gpp_clean.png")
print("Saved overlays: scratch/test_ov_gc_clean.png and scratch/test_ov_gpp_clean.png")
