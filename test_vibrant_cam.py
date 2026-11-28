import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import matplotlib
from backend.deep_backbone import DeepBackbone
from backend.gradcam_pp import GradCAMPlusPlus

bb = DeepBackbone()

img_path = r"C:\Users\motilal\.gemini\antigravity-ide\brain\39f1ef16-bf3a-40a4-b3bc-fac0f489b744\.user_uploaded\media_1786877291928.jpg"
im = Image.open(img_path).convert("L")
img_np = np.array(im, dtype=np.float32) / 255.0

# Class 0: Osteosarcoma
cam_data = bb.compute_saliency_and_cam(img_np, class_idx=0)
cam_pp = cam_data["grad_cam_pp"]

# Use matplotlib colormap to generate RGB heatmap
cmap = matplotlib.colormaps['jet']
heatmap_rgb = (cmap(cam_pp)[:, :, :3] * 255).astype(np.uint8)
overlay_rgb = GradCAMPlusPlus.create_overlay(img_np, cam_pp, colormap='jet', alpha=0.55)

Image.fromarray(heatmap_rgb).save("test_vibrant_cam.png")
Image.fromarray(overlay_rgb).save("test_vibrant_overlay.png")
print(f"cam_pp min={cam_pp.min():.3f}, max={cam_pp.max():.3f}, mean={cam_pp.mean():.3f}")
print("Saved test_vibrant_cam.png and test_vibrant_overlay.png")
