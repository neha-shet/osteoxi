import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import matplotlib.cm as cm
from backend.deep_backbone import DeepBackbone
from backend.gradcam_pp import GradCAMPlusPlus

bb = DeepBackbone()

img_path = r"C:\Users\motilal\.gemini\antigravity-ide\brain\39f1ef16-bf3a-40a4-b3bc-fac0f489b744\.user_uploaded\media_1786877291928.jpg"
im = Image.open(img_path).convert("L")
img_np = np.array(im, dtype=np.float32) / 255.0

# Class 0: Osteosarcoma
cam_data = bb.compute_saliency_and_cam(img_np, class_idx=0)
cam_pp = cam_data["grad_cam_pp"]
cam_std = cam_data["grad_cam"]
saliency = cam_data["saliency"]

print("cam_pp min, max, mean:", cam_pp.min(), cam_pp.max(), cam_pp.mean())
print("cam_std min, max, mean:", cam_std.min(), cam_std.max(), cam_std.mean())
print("saliency min, max, mean:", saliency.min(), saliency.max(), saliency.mean())

# Save colored heatmaps and overlays to inspect
cmap = cm.get_cmap('jet')
cam_colored = (cmap(cam_pp)[:, :, :3] * 255).astype(np.uint8)
overlay = GradCAMPlusPlus.create_overlay(img_np, cam_pp, colormap='jet', alpha=0.5)

Image.fromarray(cam_colored).save("test_cam_colored.png")
Image.fromarray(overlay).save("test_overlay.png")
print("Saved test_cam_colored.png and test_overlay.png")
