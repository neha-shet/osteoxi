import os
from PIL import Image
import numpy as np

d = r'C:\Users\motilal\.gemini\antigravity-ide\brain\4ec109dc-69f8-433f-bc36-25ba1240056d\.user_uploaded'
files = [
    ('media_1791774453391.png', 'real_user_1'),
    ('media_1791774453453.png', 'real_user_2'),
    ('media_1791774574525.png', 'real_user_3'),
    ('media_1791774574551.png', 'real_user_4'),
    ('media_1791774625888.png', 'real_user_5')
]

for fn, out_name in files:
    p = os.path.join(d, fn)
    im = Image.open(p).convert('RGB')
    arr = np.array(im)
    
    # In each 1024x640 screenshot, the central radiograph is in x: [250..650], y: [180..580]
    sub = arr[180:580, 250:650]
    diff = np.abs(sub[:, :, 0].astype(int) - sub[:, :, 1].astype(int)) + np.abs(sub[:, :, 1].astype(int) - sub[:, :, 2].astype(int))
    gray_mask = (diff < 10) & (sub[:, :, 0] > 25)
    
    row_sums = gray_mask.sum(axis=1)
    col_sums = gray_mask.sum(axis=0)
    rows = np.where(row_sums > 20)[0]
    cols = np.where(col_sums > 20)[0]
    if len(rows) > 0 and len(cols) > 0:
        y0, y1 = 180 + rows[0], 180 + rows[-1]
        x0, x1 = 250 + cols[0], 250 + cols[-1]
        crop = im.crop((x0, y0, x1, y1))
        crop.save(f'scratch/{out_name}.png')
        print(f'{out_name} ({fn}): Radiograph bbox=({x0}, {y0}, {x1}, {y1}), size={crop.size}')
    else:
        print(f'{out_name} ({fn}): No radiograph found')
