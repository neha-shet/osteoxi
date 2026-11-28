import os
import sys
import torch
import torch.nn.functional as F
import numpy as np
from PIL import Image

sys.path.insert(0, os.getcwd())
from backend.investigational_5class.xai_model_wrapper import Investigational5ClassModelWrapper

img_path = r"dataset\ewings_sarcoma\IMG001599.png"
img = Image.open(img_path)
wrapper = Investigational5ClassModelWrapper(mode="canonical")
tensor = wrapper.preprocess_input(img).requires_grad_(True)

h_store = {"act_mid": None, "grad_mid": None, "act_deep": None, "grad_deep": None}

def fh_mid(m, i, o): h_store["act_mid"] = o
def bh_mid(m, gi, go): h_store["grad_mid"] = go[0]
def fh_deep(m, i, o): h_store["act_deep"] = o
def bh_deep(m, gi, go): h_store["grad_deep"] = go[0]

h1 = wrapper.features[5].register_forward_hook(fh_mid)
h2 = wrapper.features[5].register_full_backward_hook(bh_mid)
h3 = wrapper.features[8].register_forward_hook(fh_deep)
h4 = wrapper.features[8].register_full_backward_hook(bh_deep)

x = tensor.clone().detach().requires_grad_(True)
f = wrapper.features(x)
p = torch.flatten(wrapper.avgpool(f), 1)
out = wrapper.canonical_head(p)
score = out[0, 3] # EWING
score.backward()

h1.remove(); h2.remove(); h3.remove(); h4.remove()

act_mid = h_store["act_mid"]
grad_mid = h_store["grad_mid"]
act_deep = h_store["act_deep"]
grad_deep = h_store["grad_deep"]

# 1. Compute cam_deep
w_deep = torch.mean(grad_deep, dim=(2, 3), keepdim=True)
cam_deep = F.relu(torch.sum(w_deep * act_deep, dim=1, keepdim=True))
cam_deep_norm = (cam_deep - cam_deep.min()) / (cam_deep.max() - cam_deep.min() + 1e-7)

# 2. What was cam_mid in the existing code?
# The existing code did:
# w_mid = F.relu(self.grad_mid)
# cam_mid = F.relu(torch.sum(w_mid * self.act_mid, dim=1, keepdim=True))
w_mid_curr = F.relu(grad_mid)
cam_mid_curr = F.relu(torch.sum(w_mid_curr * act_mid, dim=1, keepdim=True))
cam_mid_curr_norm = (cam_mid_curr - cam_mid_curr.min()) / (cam_mid_curr.max() - cam_mid_curr.min() + 1e-7)

# 3. What if cam_mid is computed properly with channel averaging:
w_mid_gradcam = torch.mean(grad_mid, dim=(2, 3), keepdim=True)
cam_mid_gradcam = F.relu(torch.sum(w_mid_gradcam * act_mid, dim=1, keepdim=True))
cam_mid_gc_norm = (cam_mid_gradcam - cam_mid_gradcam.min()) / (cam_mid_gradcam.max() - cam_mid_gradcam.min() + 1e-7)

# 4. What about Grad-CAM++ on mid layer?
g = grad_mid
g_2 = g.pow(2)
g_3 = g.pow(3)
sum_A = torch.sum(act_mid, dim=(2, 3), keepdim=True)
denom = 2.0 * g_2 + sum_A * g_3
denom = torch.where(denom != 0.0, denom, torch.full_like(denom, 1e-7))
alpha = g_2 / denom
w_pp = torch.sum(alpha * F.relu(g), dim=(2, 3), keepdim=True)
cam_mid_pp = F.relu(torch.sum(w_pp * act_mid, dim=1, keepdim=True))
cam_mid_pp_norm = (cam_mid_pp - cam_mid_pp.min()) / (cam_mid_pp.max() - cam_mid_pp.min() + 1e-7)

# Resize all to 224x224
def to_224_np(t):
    return F.interpolate(t, size=(224, 224), mode='bilinear', align_corners=False)[0, 0].detach().cpu().numpy()

cd_np = to_224_np(cam_deep_norm)
cm_curr_np = to_224_np(cam_mid_curr_norm)
cm_gc_np = to_224_np(cam_mid_gc_norm)
cm_pp_np = to_224_np(cam_mid_pp_norm)

# Tumor bbox
bx1, bx2 = int(0.336 * 224), int(0.571 * 224)
by1, by2 = int(0.098 * 224), int(0.468 * 224)

for name, arr in [
    ("cam_deep (layer 8)", cd_np),
    ("cam_mid_curr (layer 5 w/ relu(g))", cm_curr_np),
    ("cam_mid_gradcam (layer 5 pooled)", cm_gc_np),
    ("cam_mid_gradcam++ (layer 5 pp)", cm_pp_np),
]:
    ym, xm = np.unravel_index(np.argmax(arr), arr.shape)
    te = np.sum(arr[by1:by2, bx1:bx2]) / (np.sum(arr) + 1e-12)
    print(f"{name:35s}: peak at ({xm/224:.2f}, {ym/224:.2f}), tumor energy={te*100:.1f}%")
