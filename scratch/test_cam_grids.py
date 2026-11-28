import os
import sys
import torch
import torch.nn.functional as F
import numpy as np
from PIL import Image

sys.path.insert(0, os.getcwd())
from backend.investigational_5class.xai_model_wrapper import Investigational5ClassModelWrapper

wrapper = Investigational5ClassModelWrapper(mode="canonical")
img = Image.open(r"dataset\ewings_sarcoma\IMG001599.png")
tensor = wrapper.preprocess_input(img).requires_grad_(True)

# Look at layer 5 (14x14) and layer 7/8 (7x7)
for l in [5, 7, 8]:
    h_dict = {"act": None, "grad": None}
    def fh(m, i, o): h_dict["act"] = o
    def bh(m, gi, go): h_dict["grad"] = go[0]
    h1 = wrapper.features[l].register_forward_hook(fh)
    h2 = wrapper.features[l].register_full_backward_hook(bh)
    
    x = tensor.clone().detach().requires_grad_(True)
    f = wrapper.features(x)
    p = torch.flatten(wrapper.avgpool(f), 1)
    out = wrapper.canonical_head(p)
    out[0, 3].backward() # EWING
    h1.remove(); h2.remove()
    
    act = h_dict["act"]
    grad = h_dict["grad"]
    
    # 1. Channel sum of activations
    act_sum = torch.sum(act, dim=1)[0].detach().cpu().numpy()
    
    # 2. Channel sum of abs gradients
    grad_abs_sum = torch.sum(torch.abs(grad), dim=1)[0].detach().cpu().numpy()
    
    # 3. Channel weights: w_k = mean_{i,j}(grad_{k,i,j})
    w = torch.mean(grad, dim=(2, 3), keepdim=True)
    # What fraction of w are positive vs negative?
    pos_w = (w > 0).float().sum().item() / w.numel()
    
    # 4. Grad-CAM: relu(sum(w * act))
    cam = F.relu(torch.sum(w * act, dim=1))[0].detach().cpu().numpy()
    
    # 5. What if we use positive gradients only in the weights (relu(grad)) or score-cam or HiResCAM?
    # HiResCAM: sum_{k} (grad_{k,i,j} * act_{k,i,j})
    hires = F.relu(torch.sum(grad * act, dim=1))[0].detach().cpu().numpy()
    
    # Grad-CAM++:
    g = grad
    denom = 2.0 * g.pow(2) + torch.sum(act, dim=(2, 3), keepdim=True) * g.pow(3)
    denom = torch.where(denom != 0.0, denom, torch.full_like(denom, 1e-7))
    alpha = g.pow(2) / denom
    w_pp = torch.sum(alpha * F.relu(g), dim=(2, 3), keepdim=True)
    cam_pp = F.relu(torch.sum(w_pp * act, dim=1))[0].detach().cpu().numpy()
    
    print(f"\n--- Layer {l} ({act.shape[1]}ch, {act.shape[2]}x{act.shape[3]}) ---")
    print(f"Positive weight fraction: {pos_w*100:.1f}%")
    print(f"Act Sum grid (max={act_sum.max():.1f}):\n", np.round(act_sum / (act_sum.max() + 1e-7), 2))
    print(f"Grad-CAM grid (max={cam.max():.4f}):\n", np.round(cam / (cam.max() + 1e-7), 2))
    print(f"Grad-CAM++ grid (max={cam_pp.max():.4f}):\n", np.round(cam_pp / (cam_pp.max() + 1e-7), 2))
    print(f"HiResCAM grid (max={hires.max():.4f}):\n", np.round(hires / (hires.max() + 1e-7), 2))
