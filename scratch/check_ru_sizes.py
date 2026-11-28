import os, sys
from PIL import Image

for i in range(1, 6):
    im = Image.open(f"scratch/real_user_{i}.png")
    print(f"real_user_{i}: {im.size}")
