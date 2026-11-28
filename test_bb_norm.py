from pathlib import Path
from PIL import Image
import numpy as np
from backend.deep_backbone import DeepBackbone

bb = DeepBackbone()
files = list(Path('dataset/normal_bone').glob('*.png'))[:10]
for f in files:
    with Image.open(f) as im:
        img_np = np.array(im.convert('L').resize((384, 384)), dtype=np.float32) / 255.0
    fwd = bb.forward(img_np)
    print(f"{f.name}: multi={np.round(fwd['multi_probabilities'], 3)}, bin={np.round(fwd['binary_probabilities'], 3)}")
