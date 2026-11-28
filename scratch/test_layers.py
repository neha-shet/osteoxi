import os
import sys
import torch
import torch.nn.functional as F
import numpy as np
from PIL import Image

sys.path.insert(0, os.getcwd())
from backend.investigational_5class.xai_model_wrapper import Investigational5ClassModelWrapper, CLASS5_LABELS

img_path = r"dataset\ewings_sarcoma\IMG001599.png"
img = Image.open(img_path)
wrapper = Investigational5ClassModelWrapper(mode="canonical")
tensor = wrapper.preprocess_input(img).requires_grad_(True)

# Tumor bbox in 1242x958: [x: 417..710, y: 95..448]
bbox_x1, bbox_x2 = int(0.336 * 224), int(0.571 * 224)
bbox_y1, bbox_y2 = int(0.098 * 224), int(0.468 * 224)

# Let's inspect raw activations & gradients at features[4], features[5], features[6], features[7], features[8]
for layer_idx in [4, 5, 6, 7, 8]:
    target_layer = wrapper.features[layer_idx]
    
    holder = {"act": None, "grad": None}
    def fhook(m, i, o):
        holder["act"] = o
    def bhook(m, gi, go):
        holder["grad"] = go[0]
        
    h1 = target_layer.register_forward_hook(fhook)
    h2 = target_layer.register_full_backward_hook(bhook)
    
    wrapper.features.zero_grad()
    wrapper.canonical_head.zero_grad()
    if tensor.grad is not None:
        tensor.grad.zero_()
        
    x = tensor.clone().detach().requires_grad_(True)
    f = wrapper.features(x)
    p = torch.flatten(wrapper.avgpool(f), 1)
    out = wrapper.canonical_head(p)
    
    # Target: EWING (class 3)
    score = out[0, 3]
    score.backward()
    
    h1.remove()
    h2.remove()
    
    act = holder["act"]
    grad = holder["grad"]
    
    # Standard Grad-CAM: w = mean(grad), cam = relu(sum(w * act))
    w = torch.mean(grad, dim=(2, 3), keepdim=True)
    cam = F.relu(torch.sum(w * act, dim=1, keepdim=True))
    cam_up = F.interpolate(cam, size=(224, 224), mode="bilinear", align_corners=False)
    cam_norm = (cam_up - cam_up.min()) / (cam_up.max() - cam_up.min() + 1e-7)
    cam_np = cam_norm[0, 0].detach().cpu().numpy()
    
    # Grad-CAM++:
    g = grad
    g_2 = g.pow(2)
    g_3 = g.pow(3)
    sum_A = torch.sum(act, dim=(2, 3), keepdim=True)
    denom = 2.0 * g_2 + sum_A * g_3
    denom = torch.where(denom != 0.0, denom, torch.full_like(denom, 1e-7))
    alpha = g_2 / denom
    w_pp = torch.sum(alpha * F.relu(g), dim=(2, 3), keepdim=True)
    cam_pp = F.relu(torch.sum(w_pp * act, dim=1, keepdim=True))
    cam_pp_up = F.interpolate(cam_pp, size=(224, 224), mode="bilinear", align_corners=False)
    cam_pp_norm = (cam_pp_up - cam_pp_up.min()) / (cam_pp_up.max() - cam_pp_up.min() + 1e-7)
    cam_pp_np = cam_pp_norm[0, 0].detach().cpu().numpy()
    
    # Find argmax
    y_g, x_g = np.unravel_index(np.argmax(cam_np), cam_np.shape)
    y_pp, x_pp = np.unravel_index(np.argmax(cam_pp_np), cam_pp_np.shape)
    
    # Tumor bbox energy
    e_tumor_g = np.sum(cam_np[bbox_y1:bbox_y2, bbox_x1:bbox_x2]) / (np.sum(cam_np) + 1e-12)
    e_tumor_pp = np.sum(cam_pp_np[bbox_y1:bbox_y2, bbox_x1:bbox_x2]) / (np.sum(cam_pp_np) + 1e-12)
    
    print(f"Layer features[{layer_idx}] ({act.shape[1]}ch, {act.shape[2]}x{act.shape[3]}):")
    print(f"  Grad-CAM:   peak at (x={x_g/224:.2f}, y={y_g/224:.2f}), tumor energy={e_tumor_g*100:.1f}%")
    print(f"  Grad-CAM++: peak at (x={x_pp/224:.2f}, y={y_pp/224:.2f}), tumor energy={e_tumor_pp*100:.1f}%")
