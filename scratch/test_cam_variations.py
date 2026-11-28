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

# We want to test different combinations on features[8] and features[7] and features[5]
# Tumor bbox in 1242x958: x in [417..710], y in [95..448] -> rel x: [0.336..0.571], rel y: [0.098..0.468]
# In 224x224:
bx1, bx2 = int(0.336 * 224), int(0.571 * 224)
by1, by2 = int(0.098 * 224), int(0.468 * 224)

# Hook layers 5, 7, 8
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
out[0, 3].backward() # EWING

for h in handles: h.remove()

def eval_cam(cam_tensor, name):
    cam_up = F.interpolate(cam_tensor, size=(224, 224), mode="bilinear", align_corners=False)
    cam_norm = (cam_up - cam_up.min()) / (cam_up.max() - cam_up.min() + 1e-7)
    cam_np = cam_norm[0, 0].detach().cpu().numpy()
    ym, xm = np.unravel_index(np.argmax(cam_np), cam_np.shape)
    te = np.sum(cam_np[by1:by2, bx1:bx2]) / np.sum(cam_np)
    # Also check shoulder region [y: 0..0.5, x: 0.25..0.75]
    se = np.sum(cam_np[0:int(0.5*224), int(0.25*224):int(0.75*224)]) / np.sum(cam_np)
    print(f"{name:45s}: peak at ({xm/224:.2f}, {ym/224:.2f}) | Tumor BBox: {te*100:4.1f}% | Prox Humerus Region: {se*100:4.1f}%")
    return cam_np

print("--- Testing Grad-CAM Formulations ---")
# 1. Layer 8 standard Grad-CAM
w8 = torch.mean(store["grad_8"], dim=(2, 3), keepdim=True)
eval_cam(F.relu(torch.sum(w8 * store["act_8"], dim=1, keepdim=True)), "Layer 8 Standard Grad-CAM")

# 2. Layer 8 Grad-CAM++
g8 = store["grad_8"]
a8 = store["act_8"]
sum_a8 = torch.sum(a8, dim=(2, 3), keepdim=True)
denom8 = 2.0 * g8.pow(2) + sum_a8 * g8.pow(3)
denom8 = torch.where(denom8 != 0.0, denom8, torch.full_like(denom8, 1e-7))
alpha8 = g8.pow(2) / denom8
w_pp8 = torch.sum(alpha8 * F.relu(g8), dim=(2, 3), keepdim=True)
cam_pp8 = F.relu(torch.sum(w_pp8 * a8, dim=1, keepdim=True))
eval_cam(cam_pp8, "Layer 8 Grad-CAM++")

# 3. Layer 7 Grad-CAM++
g7 = store["grad_7"]
a7 = store["act_7"]
sum_a7 = torch.sum(a7, dim=(2, 3), keepdim=True)
denom7 = 2.0 * g7.pow(2) + sum_a7 * g7.pow(3)
denom7 = torch.where(denom7 != 0.0, denom7, torch.full_like(denom7, 1e-7))
alpha7 = g7.pow(2) / denom7
w_pp7 = torch.sum(alpha7 * F.relu(g7), dim=(2, 3), keepdim=True)
cam_pp7 = F.relu(torch.sum(w_pp7 * a7, dim=1, keepdim=True))
eval_cam(cam_pp7, "Layer 7 Grad-CAM++")

# 4. Layer 5 Grad-CAM++
g5 = store["grad_5"]
a5 = store["act_5"]
sum_a5 = torch.sum(a5, dim=(2, 3), keepdim=True)
denom5 = 2.0 * g5.pow(2) + sum_a5 * g5.pow(3)
denom5 = torch.where(denom5 != 0.0, denom5, torch.full_like(denom5, 1e-7))
alpha5 = g5.pow(2) / denom5
w_pp5 = torch.sum(alpha5 * F.relu(g5), dim=(2, 3), keepdim=True)
cam_pp5 = F.relu(torch.sum(w_pp5 * a5, dim=1, keepdim=True))
eval_cam(cam_pp5, "Layer 5 Grad-CAM++")

# 5. Layer 8 Grad-CAM with Positive Gradients Only (w_k = mean(relu(g)))
w8_pos = torch.mean(F.relu(store["grad_8"]), dim=(2, 3), keepdim=True)
eval_cam(F.relu(torch.sum(w8_pos * store["act_8"], dim=1, keepdim=True)), "Layer 8 Grad-CAM (relu(g) channel weight)")

# 6. HiResCAM (Element-wise multiplication before channel sum)
eval_cam(F.relu(torch.sum(store["grad_8"] * store["act_8"], dim=1, keepdim=True)), "Layer 8 HiResCAM")
eval_cam(F.relu(torch.sum(F.relu(store["grad_8"]) * store["act_8"], dim=1, keepdim=True)), "Layer 8 HiResCAM (relu(g))")

# 7. Layer 5 HiResCAM
eval_cam(F.relu(torch.sum(F.relu(store["grad_5"]) * store["act_5"], dim=1, keepdim=True)), "Layer 5 HiResCAM (relu(g))")

# 8. Multi-layer Fusion: Layer 8 Grad-CAM++ and Layer 5 Grad-CAM++
cam_pp8_up = F.interpolate(cam_pp8, size=(14, 14), mode="bilinear", align_corners=False)
cam_pp8_up = (cam_pp8_up - cam_pp8_up.min()) / (cam_pp8_up.max() - cam_pp8_up.min() + 1e-7)
cam_pp5_norm = (cam_pp5 - cam_pp5.min()) / (cam_pp5.max() - cam_pp5.min() + 1e-7)
fused_pp = cam_pp8_up * 0.4 + cam_pp5_norm * 0.6
eval_cam(fused_pp, "Fused Grad-CAM++ (Layer 8 + Layer 5)")
