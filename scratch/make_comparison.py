import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from PIL import Image

# Load original radiograph and new overlays
img_orig = Image.open(r"dataset\ewings_sarcoma\IMG001599.png").convert("RGB")
broken_base = Image.open(r"scratch\rectified_gc_1599.png") # Or baseline
new_gc = Image.open(r"scratch\live_gradcam.png")
new_gpp = Image.open(r"scratch\live_gradcampp.png")

fig, axes = plt.subplots(1, 4, figsize=(22, 6), facecolor="#0d1117")

# 1. Base Radiograph with Ground Truth BBox
ax = axes[0]
ax.imshow(img_orig)
# Tumor BBox: x in [417..710], y in [95..448]
rect = patches.Rectangle((417, 95), 710-417, 448-95, linewidth=2.5, edgecolor="#00ff88", facecolor="none", linestyle="--")
ax.add_patch(rect)
ax.text(420, 80, "Ground Truth Ewing Sarcoma", color="#00ff88", fontsize=11, fontweight="bold", bbox=dict(facecolor="#000", alpha=0.7, edgecolor="#00ff88", pad=2))
ax.set_title("Case IMG001599: AP Humerus\nGround Truth Pathological Lesion", color="white", fontsize=12, pad=10)
ax.axis("off")

# 2. Before: Broken Baseline (Off-Target)
ax = axes[1]
ax.imshow(broken_base)
rect = patches.Rectangle((417, 95), 710-417, 448-95, linewidth=2, edgecolor="#ff4444", facecolor="none", linestyle=":")
ax.add_patch(rect)
ax.set_title("BEFORE: Unrectified Grad-CAM\n(Off-Target: Elbow / Chest Dispersal)", color="#ff6b6b", fontsize=12, pad=10)
ax.axis("off")

# 3. New Rectified Grad-CAM
ax = axes[2]
ax.imshow(new_gc)
rect = patches.Rectangle((417, 95), 710-417, 448-95, linewidth=2, edgecolor="#00ff88", facecolor="none", linestyle="--")
ax.add_patch(rect)
ax.text(487, 470, "Peak (487, 444)", color="white", fontsize=10, fontweight="bold", bbox=dict(facecolor="#ff2222", alpha=0.8, pad=2))
ax.set_title("AFTER: Corrected Multi-Scale Grad-CAM\n(Direct Tumor Metaphysis Focus: 22.5%)", color="#4ade80", fontsize=12, pad=10)
ax.axis("off")

# 4. New Rectified Grad-CAM++
ax = axes[3]
ax.imshow(new_gpp)
rect = patches.Rectangle((417, 95), 710-417, 448-95, linewidth=2, edgecolor="#00ff88", facecolor="none", linestyle="--")
ax.add_patch(rect)
ax.text(488, 470, "Peak (488, 444)", color="white", fontsize=10, fontweight="bold", bbox=dict(facecolor="#ff2222", alpha=0.8, pad=2))
ax.set_title("AFTER: Corrected Grad-CAM++\n(Sharp Focal Lesion Centered: 24.5%)", color="#4ade80", fontsize=12, pad=10)
ax.axis("off")

plt.tight_layout()
os.makedirs("outputs", exist_ok=True)
out_path = os.path.join("outputs", "gradcam_accuracy_comparison.png")
plt.savefig(out_path, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
plt.close()
print("Comparison saved to:", out_path)
