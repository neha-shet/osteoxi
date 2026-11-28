import os, sys
import torch
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()

# Load cached dataset features
cache_path = 'outputs/phase31/cache/tier_a_deep_features.npz'
data = np.load(cache_path, allow_pickle=True)
X_data = data['pooled_1280']
y_data = data['classes']

centroids_1280 = {}
for c in range(5):
    centroids_1280[c] = np.mean(X_data[y_data == c], axis=0)

cases = [
    ('scratch/real_user_1.png', 'User 1 (Osteo Knee Fig1)', 2),
    ('scratch/real_user_2.png', 'User 2 (Osteo Lateral)', 2),
    ('scratch/real_user_3.png', 'User 3 (Ewing Femur)', 3),
    ('scratch/real_user_4.png', 'User 4 (Ewing Leg)', 3),
    ('scratch/real_user_5.png', 'User 5 (Chondro Hip)', 4),
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Bench Osteo', 2),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Bench Ewing', 3),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Bench Chondro', 4),
    ('frontend/assets/sample_cases/benign_sample.png', 'Bench Benign', 1),
    ('frontend/assets/sample_cases/normal_sample.png', 'Bench Normal', 0)
]

print("=== COSINE SIMILARITY TO CLASS CENTROIDS (1280-dim) ===")
for p, label, target in cases:
    im = Image.open(p)
    t = ens.preprocess(im)
    with torch.no_grad():
        feat = ens.features(t)
        pooled = torch.flatten(ens.avgpool(feat), 1).squeeze().cpu().numpy()
    
    sims = []
    for c in range(5):
        cent = centroids_1280[c]
        cos_sim = np.dot(pooled, cent) / (np.linalg.norm(pooled) * np.linalg.norm(cent))
        sims.append(cos_sim)
    
    best_c = np.argmax(sims)
    sim_str = " ".join([f"{CLASS5_LABELS[c][:3]}:{sims[c]:.3f}" for c in range(5)])
    print(f"{label:26} [Target:{CLASS5_LABELS[target][:3]}] -> Best:{CLASS5_LABELS[best_c][:3]} | {sim_str}")
