import os
import sys
import torch
import torch.nn.functional as F
import numpy as np
from PIL import Image

sys.path.insert(0, os.getcwd())
from backend.investigational_5class.api import get_ensemble
from backend.investigational_5class.xai_model_wrapper import Investigational5ClassModelWrapper

ens = get_ensemble()
img_path = r"dataset\ewings_sarcoma\IMG001599.png"
img = Image.open(img_path)
wrapper = Investigational5ClassModelWrapper(mode="canonical")
tensor = wrapper.preprocess_input(img).requires_grad_(True)

# Tumor bbox: [x: 417..710, y: 95..448] in 1242x958
bbox_x1, bbox_x2 = int(0.336 * 224), int(0.571 * 224)
bbox_y1, bbox_y2 = int(0.098 * 224), int(0.468 * 224)

# Test each head in ensemble for target class EWING (class 3)
head_results = []
for (seed, fold), head in ens.heads.items():
    wrapper.features.zero_grad()
    head.zero_grad()
    
    holder = {"act": None, "grad": None}
    def fhook(m, i, o):
        holder["act"] = o
    def bhook(m, gi, go):
        holder["grad"] = go[0]
        
    h1 = wrapper.features[8].register_forward_hook(fhook)
    h2 = wrapper.features[8].register_full_backward_hook(bhook)
    
    x = tensor.clone().detach().requires_grad_(True)
    f = wrapper.features(x)
    p = torch.flatten(wrapper.avgpool(f), 1)
    out = head(p)
    score = out[0, 3] # EWING
    score.backward()
    
    h1.remove()
    h2.remove()
    
    act = holder["act"]
    grad = holder["grad"]
    
    w = torch.mean(grad, dim=(2, 3), keepdim=True)
    cam = F.relu(torch.sum(w * act, dim=1, keepdim=True))
    cam_up = F.interpolate(cam, size=(224, 224), mode="bilinear", align_corners=False)
    cam_norm = (cam_up - cam_up.min()) / (cam_up.max() - cam_up.min() + 1e-7)
    cam_np = cam_norm[0, 0].detach().cpu().numpy()
    
    y_max, x_max = np.unravel_index(np.argmax(cam_np), cam_np.shape)
    tumor_energy = np.sum(cam_np[bbox_y1:bbox_y2, bbox_x1:bbox_x2]) / (np.sum(cam_np) + 1e-12)
    
    head_results.append((seed, fold, x_max/224, y_max/224, tumor_energy, cam_np))
    print(f"Seed {seed} Fold {fold}: peak at ({x_max/224:.2f}, {y_max/224:.2f}), tumor energy={tumor_energy*100:.1f}%")

# Ensemble average CAM
avg_cam = np.mean([r[5] for r in head_results], axis=0)
y_avg, x_avg = np.unravel_index(np.argmax(avg_cam), avg_cam.shape)
e_avg = np.sum(avg_cam[bbox_y1:bbox_y2, bbox_x1:bbox_x2]) / (np.sum(avg_cam) + 1e-12)
print(f"\n--- ENSEMBLE MEAN CAM (25 heads) ---")
print(f"Peak at ({x_avg/224:.2f}, {y_avg/224:.2f}), tumor energy={e_avg*100:.1f}%")
