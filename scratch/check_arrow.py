from PIL import Image
import numpy as np

im = Image.open("scratch/screened_images/PMC10781019_cureus-0015-00000050339-i01.jpg")
print("Size:", im.size, "Mode:", im.mode)
# Check if grayscale except green arrow
arr = np.array(im)
r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
diff_rg = np.abs(r.astype(int) - g.astype(int))
diff_rb = np.abs(r.astype(int) - b.astype(int))
colored_pixels = np.sum((diff_rg > 20) | (diff_rb > 20))
total_pixels = im.size[0] * im.size[1]
print(f"Colored pixel fraction: {colored_pixels / total_pixels:.4f}")
