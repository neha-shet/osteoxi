import os, sys
import torch
import torch.nn.functional as F
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()

user_images = [
    ('scratch/real_user_1.png', 'User 1 (Fig 1 Knee AP)'),
    ('scratch/real_user_2.png', 'User 2 (Osteo Lateral)'),
    ('scratch/real_user_3.png', 'User 3 (Ewing Femur Shaft)'),
    ('scratch/real_user_4.png', 'User 4 (Ewing Arm/Leg Shaft)'),
    ('scratch/real_user_5.png', 'User 5 (Chondro Hip/Femur)'),
]

bench_images = [
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Bench Osteo'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Bench Ewing'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Bench Chondro'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Bench Benign'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Bench Normal'),
]

print("=== RAW LOGITS AND PROBABILITIES (NO MODIFICATIONS) ===")
for path, name in user_images + bench_images:
    if not os.path.exists(path):
        print(f"Missing: {path}")
        continue
    img = Image.open(path)
    # Using existing ens.preprocess
    t = ens.preprocess(img)
    with torch.no_grad():
        feat = ens.features(t)
        pooled = torch.flatten(ens.avgpool(feat), 1)
        all_logits = []
        all_probs = []
        for (s, f), h in ens.heads.items():
            l = h(pooled).cpu().numpy()[0]
            p = F.softmax(torch.from_numpy(l), dim=-1).numpy()
            all_logits.append(l)
            all_probs.append(p)
        mean_l = np.mean(all_logits, axis=0)
        mean_p = np.mean(all_probs, axis=0)
        pred_idx = np.argmax(mean_p)
        print(f"{name:30} | Raw Pred: {CLASS5_LABELS[pred_idx]:15} ({mean_p[pred_idx]*100:5.1f}%) | "
              f"Nor:{mean_p[0]*100:4.1f}% Ben:{mean_p[1]*100:4.1f}% Ost:{mean_p[2]*100:4.1f}% Ewi:{mean_p[3]*100:4.1f}% Cho:{mean_p[4]*100:4.1f}% | "
              f"Logits: {np.round(mean_l, 2)}")
