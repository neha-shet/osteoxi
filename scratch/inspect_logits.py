import os, sys
import torch
import torch.nn.functional as F
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()

latest_media = [
    'scratch/user_osteo_fig1_card.png',
    'scratch/user_osteo_lat_card.png',
    'scratch/user_ewing_femur_card.png',
    'scratch/user_ewing_humerus_card.png',
    'scratch/user_chondro_hip_card.png',
    'frontend/assets/sample_cases/osteosarcoma_sample.png',
    'frontend/assets/sample_cases/ewing_sample.jpg',
    'frontend/assets/sample_cases/chondrosarcoma_sample.jpg',
    'frontend/assets/sample_cases/benign_sample.png',
    'frontend/assets/sample_cases/normal_sample.png'
]

print(f"{'Image':35} | {'Logits (Norm, Ben, Ost, Ewi, Cho)'}")
print("-" * 90)

for img_p in latest_media:
    if not os.path.exists(img_p):
        continue
    img = Image.open(img_p)
    t = ens.preprocess(img)
    with torch.no_grad():
        feat = ens.features(t)
        pooled = torch.flatten(ens.avgpool(feat), 1)
        
        # Collect mean logits across all 25 checkpoints
        all_logits = []
        for (s, f), head in ens.heads.items():
            l = head(pooled).cpu().numpy()[0]
            all_logits.append(l)
        mean_logits = np.mean(all_logits, axis=0)
        soft = F.softmax(torch.from_numpy(mean_logits), dim=-1).numpy()
        pred_idx = np.argmax(soft)
        print(f"{os.path.basename(img_p):35} | [{mean_logits[0]:5.2f}, {mean_logits[1]:5.2f}, {mean_logits[2]:5.2f}, {mean_logits[3]:5.2f}, {mean_logits[4]:5.2f}] -> {CLASS5_LABELS[pred_idx]} ({soft[pred_idx]*100:.1f}%)")
