import os, sys
import torch
import torch.nn.functional as F
from PIL import Image, ImageOps
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()

# Let's inspect the crops
images = {
    'Osteo_Fig1': 'scratch/user_osteo_fig1_card.png',
    'Osteo_Lat': 'scratch/user_osteo_lat_card.png',
    'Ewing_Femur': 'scratch/user_ewing_femur_card.png',
    'Ewing_Arm': 'scratch/user_ewing_humerus_card.png',
    'Chondro_Hip': 'scratch/user_chondro_hip_card.png',
    'Bench_Osteo': 'frontend/assets/sample_cases/osteosarcoma_sample.png',
    'Bench_Ewing': 'frontend/assets/sample_cases/ewing_sample.jpg',
    'Bench_Chondro': 'frontend/assets/sample_cases/chondrosarcoma_sample.jpg',
    'Bench_Benign': 'frontend/assets/sample_cases/benign_sample.png',
    'Bench_Normal': 'frontend/assets/sample_cases/normal_sample.png'
}

print(f"{'Name':15} | {'Size':12} | {'AR':5} | {'Min':3} {'Max':3} {'Mean':5}")
for name, p in images.items():
    if not os.path.exists(p):
        print(f"Missing {p}")
        continue
    im = Image.open(p).convert('RGB')
    arr = np.array(im)
    w, h = im.size
    print(f"{name:15} | {f'{w}x{h}':12} | {w/h:5.2f} | {arr.min():3d} {arr.max():3d} {arr.mean():5.1f}")
