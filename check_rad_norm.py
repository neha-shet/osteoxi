from pathlib import Path
from PIL import Image
import numpy as np
from backend.radiomics_engine import RadiomicsEngine

re = RadiomicsEngine()
files = list(Path('dataset/normal_bone').glob('*.png'))[:10]
for f in files:
    with Image.open(f) as im:
        img_np = np.array(im.convert('L').resize((384, 384)), dtype=np.float32) / 255.0
    rad = re.extract_features(img_np)
    m = re._auto_segment_lesion(img_np)
    print(f"{f.name}: mask_pixels={np.sum(m)} | disrupt={rad['cortical_disruption_index']} | react={rad['periosteal_reaction_score']} | min={rad['matrix_mineralization_density']}")
