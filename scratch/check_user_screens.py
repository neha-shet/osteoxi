import os, sys
from PIL import Image
import numpy as np

d = r'C:\Users\motilal\.gemini\antigravity-ide\brain\4ec109dc-69f8-433f-bc36-25ba1240056d\.tempmediaStorage'
latest_media = [
    'media_1791773644340.png', # Osteo -> Chondro 62.62%
    'media_1791773664844.png', # Osteo -> Benign 75.72%
    'media_1791773696496.png', # Ewing -> Benign 80.92%
    'media_1791773725289.png', # Ewing -> Osteo 90.99%
    'media_1791773819051.png'  # Chondro -> Osteo 51.02%
]

for m in latest_media:
    p = os.path.join(d, m)
    if os.path.exists(p):
        im = Image.open(p)
        print(f"File {m}: size {im.size}")
