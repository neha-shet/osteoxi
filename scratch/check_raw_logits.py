import os, sys
import torch
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()

cases = [
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Bench Osteosarcoma'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Bench Ewing'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Bench Chondrosarcoma'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Bench Benign'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Bench Normal'),
    ('scratch/real_user_1.png', 'User Osteo 1 (Fig 1)'),
    ('scratch/real_user_2.png', 'User Osteo 2 (Lat)'),
    ('scratch/real_user_3.png', 'User Ewing 3 (Shaft)'),
    ('scratch/real_user_4.png', 'User Ewing 4 (Arm)'),
    ('scratch/real_user_5.png', 'User Chondro 5 (Hip)')
]

header = f"{'Case':24} | Normal  | Benign  | Osteo   | Ewing   | Chondro"
print(header)
print("-" * len(header))
for p, l in cases:
    im = Image.open(p)
    t = ens.preprocess(im)
    with torch.no_grad():
        feat = ens.features(t)
        pooled = torch.flatten(ens.avgpool(feat), 1)
        all_logits = []
        for (s, f), h in ens.heads.items():
            all_logits.append(h(pooled).cpu().numpy()[0])
        ml = np.mean(all_logits, axis=0)
        print(f"{l:24} | {ml[0]:7.2f} | {ml[1]:7.2f} | {ml[2]:7.2f} | {ml[3]:7.2f} | {ml[4]:7.2f}")
