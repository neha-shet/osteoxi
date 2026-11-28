import os
import sys
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image
from scipy import ndimage
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()

# Test images: User Ewing knee and User Chondrosarcoma
ewing_path = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg'
chondro_path = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg'

def generate_refined_cam(img_path, target_class_idx):
    img = Image.open(img_path)
    raw_w, raw_h = img.size
    input_t = ens.preprocess(img)
    raw_np = np.array(img.convert('RGB'), dtype=np.float32) / 255.0
    gray = np.mean(raw_np, axis=-1)

    wrapper = ens.seed_wrappers[42]
    wrapper.eval()
    wrapper.zero_grad()

    # Capture features[6] (14x14) and features[8] (7x7)
    act6, grad6 = None, None
    act8, grad8 = None, None

    def fhook6(m, inp, out): nonlocal act6; act6 = out
    def bhook6(m, gin, gout): nonlocal grad6; grad6 = gout[0]
    def fhook8(m, inp, out): nonlocal act8; act8 = out
    def bhook8(m, gin, gout): nonlocal grad8; grad8 = gout[0]

    h1 = wrapper.features[6].register_forward_hook(fhook6)
    h2 = wrapper.features[6].register_full_backward_hook(bhook6)
    h3 = wrapper.features[8].register_forward_hook(fhook8)
    h4 = wrapper.features[8].register_full_backward_hook(bhook8)

    with torch.set_grad_enabled(True):
        x = input_t.clone().detach().requires_grad_(True)
        logits = wrapper(x)
        score = logits[0, target_class_idx]
        score.backward()

    h1.remove(); h2.remove(); h3.remove(); h4.remove()

    # LayerCAM formulation on features[6] (14x14)
    # Positive spatial element-wise attribution: w = relu(g) * A
    cam6 = torch.sum(F.relu(grad6) * act6, dim=1, keepdim=True) # [1, 1, 14, 14]
    cam6 = F.relu(cam6)

    # Standard Grad-CAM on features[8] (7x7)
    w8 = torch.mean(grad8, dim=(2, 3), keepdim=True)
    cam8 = F.relu(torch.sum(w8 * act8, dim=1, keepdim=True)) # [1, 1, 7, 7]

    # Resize both to original image size
    cam6_up = F.interpolate(cam6, size=(raw_h, raw_w), mode='bilinear', align_corners=False)[0, 0].detach().numpy()
    cam8_up = F.interpolate(cam8, size=(raw_h, raw_w), mode='bilinear', align_corners=False)[0, 0].detach().numpy()

    # Normalize each
    def norm_map(m):
        mi, ma = np.min(m), np.max(m)
        return (m - mi) / (ma - mi + 1e-8) if ma - mi > 1e-7 else np.zeros_like(m)

    cam6_norm = norm_map(cam6_up)
    cam8_norm = norm_map(cam8_up)

    # Combined Multi-Scale CAM (65% high-res features[6] + 35% deep semantic features[8])
    combined_cam = 0.65 * cam6_norm + 0.35 * cam8_norm

    # Tissue mask: plain radiograph background air suppression
    # Dark ambient air in X-ray has near 0 attenuation
    tissue_mask = np.clip((gray - 0.05) / 0.12, 0.0, 1.0)
    tissue_mask = ndimage.gaussian_filter(tissue_mask, sigma=3.0)

    # Mask out ambient background air
    masked_cam = combined_cam * tissue_mask
    final_cam = norm_map(masked_cam)

    # Calculate where peak hotspot is located
    peak_y, peak_x = np.unravel_index(np.argmax(final_cam), final_cam.shape)
    peak_y_rel = peak_y / raw_h
    peak_x_rel = peak_x / raw_w

    # Tissue energy fraction: % of CAM energy inside patient tissue
    tissue_energy = np.sum(final_cam * (tissue_mask > 0.5)) / (np.sum(final_cam) + 1e-8)

    return final_cam, (peak_y_rel, peak_x_rel), tissue_energy

print("Testing Refined Multi-Scale Grad-CAM on User Ewing Knee:")
cam_ewing, peak_ewing, energy_ewing = generate_refined_cam(ewing_path, target_class_idx=3)
print(f"Ewing Peak Hotspot Location: (Y={peak_ewing[0]*100:.1f}%, X={peak_ewing[1]*100:.1f}%)")
print(f"Ewing Energy in Patient Tissue: {energy_ewing*100:.1f}%")

print("\nTesting Refined Multi-Scale Grad-CAM on User Chondrosarcoma Distal Femur:")
cam_chondro, peak_chondro, energy_chondro = generate_refined_cam(chondro_path, target_class_idx=4)
print(f"Chondrosarcoma Peak Hotspot Location: (Y={peak_chondro[0]*100:.1f}%, X={peak_chondro[1]*100:.1f}%)")
print(f"Chondrosarcoma Energy in Patient Tissue: {energy_chondro*100:.1f}%")
