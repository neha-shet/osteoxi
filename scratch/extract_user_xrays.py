import os
from PIL import Image
import numpy as np

d = r'C:\Users\motilal\.gemini\antigravity-ide\brain\4ec109dc-69f8-433f-bc36-25ba1240056d\.tempmediaStorage'

media_files = [
    ('media_1791752690076.png', 'xray_1_osteo_fig1'),
    ('media_1791752711377.png', 'xray_2_osteo_lateral'),
    ('media_1791752734611.png', 'xray_3_ewing_shaft'),
    ('media_1791752762809.png', 'xray_4_ewing_arm'),
    ('media_1791752863197.png', 'xray_5_chondro_hip')
]

for fn, name in media_files:
    p = os.path.join(d, fn)
    if not os.path.exists(p):
        print(f"Not found: {fn}")
        continue
    im = Image.open(p)
    arr = np.array(im)
    
    # In each 2880x1512 screenshot, the central card is roughly in [1000..1850, 400..1300]
    # Let's inspect the bounding box of high-entropy / medical radiograph pixels in that region
    sub = arr[450:1350, 1000:1850]
    # Find bounding box where grayscale difference |R-G| < 10 and |G-B| < 10 and brightness in [20, 245]
    diff = np.abs(sub[:, :, 0].astype(int) - sub[:, :, 1].astype(int)) + np.abs(sub[:, :, 1].astype(int) - sub[:, :, 2].astype(int))
    gray_mask = (diff < 15) & (sub[:, :, 0] > 25) & (sub[:, :, 0] < 250)
    
    rows = np.any(gray_mask, axis=1)
    cols = np.any(gray_mask, axis=0)
    if np.any(rows) and np.any(cols):
        y0, y1 = np.where(rows)[0][[0, -1]]
        x0, x1 = np.where(cols)[0][[0, -1]]
        # Map back to full coordinates
        crop_box = (1000 + x0, 450 + y0, 1000 + x1, 450 + y1)
        cropped = im.crop(crop_box)
        cropped.save(f"scratch/{name}.png")
        print(f"Extracted {name}: box={crop_box}, size={cropped.size}")
    else:
        print(f"Could not find mask for {name}")
