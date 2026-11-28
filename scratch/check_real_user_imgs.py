import os
from PIL import Image
import numpy as np

for i in range(1, 6):
    p = f"scratch/real_user_{i}.png"
    im = Image.open(p)
    arr = np.array(im)
    print(f"real_user_{i}.png: size={im.size}, mean={arr.mean():.1f}, min={arr.min()}, max={arr.max()}")
