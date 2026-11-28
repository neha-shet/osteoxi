import os
from PIL import Image
import numpy as np

img_dir = "scratch/screened_images"
files = [f for f in os.listdir(img_dir) if f.endswith((".jpg", ".png", ".webp"))]

print(f"Inspecting {len(files)} downloaded screened images:\n")
for f in sorted(files):
    p = os.path.join(img_dir, f)
    im = Image.open(p)
    arr = np.array(im.convert("RGB"))
    # Check dimensions, aspect ratio
    w, h = im.size
    aspect = w / h
    # Check grayscale purity
    cdiff = float(np.mean(np.abs(arr[:, :, 0].astype(float) - arr[:, :, 1].astype(float))))
    print(f"{f}: size=({w}, {h}), aspect={aspect:.2f}, mode={im.mode}, color_diff={cdiff:.2f}")
