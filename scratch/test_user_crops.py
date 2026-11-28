import os, sys
from PIL import Image
import numpy as np

d = r'C:\Users\motilal\.gemini\antigravity-ide\brain\4ec109dc-69f8-433f-bc36-25ba1240056d\.tempmediaStorage'
latest_media = [
    ('media_1791773644340.png', 'user_osteo_fig1'),
    ('media_1791773664844.png', 'user_osteo_lat'),
    ('media_1791773696496.png', 'user_ewing_femur'),
    ('media_1791773725289.png', 'user_ewing_humerus'),
    ('media_1791773819051.png', 'user_chondro_hip')
]

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()

# The center radiograph card in 2884x1532 viewport is roughly:
# X: [800, 1800], Y: [460, 1370]
# Let's crop the center card and detect the inner X-ray image bounds
for m, name in latest_media:
    p = os.path.join(d, m)
    im = Image.open(p)
    # Crop the central card area
    card = im.crop((810, 465, 1800, 1380))
    # Find non-black / non-dark background within the card if needed
    card.save(f"scratch/{name}_card.png")
    
    # Run prediction directly on card crop
    res = ens.predict(card)
    pred_cls = res["predicted_class"]
    conf = res["confidence"] * 100
    probs = {k: round(v * 100, 2) for k, v in res["probabilities"].items()}
    print(f"{name:20} -> {pred_cls:15} {conf:6.2f}% | {probs}")
