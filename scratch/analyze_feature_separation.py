import os, sys
import torch
import torch.nn.functional as F
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()
head = ens.heads[(42, 0)]

cases = [
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Bench Ost'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Bench Cho'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Bench Ewi'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Bench Ben'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Bench Nor'),
    ('scratch/user_osteo_fig1_exact.png', 'User Ost1'),
    ('scratch/user_osteo_lat_exact.png', 'User Ost2'),
    ('scratch/user_chondro_hip_exact.png', 'User Cho'),
    ('scratch/user_ewing_femur_exact.png', 'User Ew1'),
    ('scratch/user_ewing_humerus_exact.png', 'User Ew2')
]

embs = []
names = []
for p, n in cases:
    im = Image.open(p)
    t = ens.preprocess(im)
    with torch.no_grad():
        feat = ens.features(t)
        pooled = torch.flatten(ens.avgpool(feat), 1)
        h1 = head.block1(pooled)
        h2 = head.block2(h1)
        embs.append(F.normalize(h2, dim=-1))
        names.append(n)

embs = torch.cat(embs, dim=0) # [10, 256]
sim = torch.mm(embs, embs.t()).cpu().numpy()

header = f"{'Image':12} | " + " | ".join([f"{n:>9}" for n in names])
print(header)
print("-" * len(header))
for i, n in enumerate(names):
    row_str = " | ".join([f"{sim[i, j]:9.2f}" for j in range(len(names))])
    print(f"{n:12} | {row_str}")
