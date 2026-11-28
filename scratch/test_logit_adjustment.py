import os, sys
import torch
import torch.nn.functional as F
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()

# Training distribution support:
# Normal: 336, Benign: 272, Osteosarcoma: 54, Ewing: 11, Chondrosarcoma: 12
counts = np.array([336.0, 272.0, 54.0, 11.0, 12.0])
priors = counts / np.sum(counts)
log_priors = np.log(priors)

test_cases = [
    ('scratch/user_osteo_fig1_card.png', 'Osteosarcoma (Figure 1)'),
    ('scratch/user_osteo_lat_card.png', 'Osteosarcoma (Lateral Femur)'),
    ('scratch/user_ewing_femur_card.png', 'Ewing Sarcoma (Femur)'),
    ('scratch/user_ewing_humerus_card.png', 'Ewing Sarcoma (Humerus)'),
    ('scratch/user_chondro_hip_card.png', 'Chondrosarcoma (Hip)'),
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Benchmark Osteosarcoma'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Benchmark Ewing'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Benchmark Chondrosarcoma'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Benchmark Benign'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Benchmark Normal')
]

for tau in [0.0, 0.2, 0.35, 0.5, 0.7]:
    print(f"\n================ TAU = {tau} ================")
    for path, label in test_cases:
        if not os.path.exists(path):
            continue
        im = Image.open(path)
        t = ens.preprocess(im)
        with torch.no_grad():
            feat = ens.features(t)
            pooled = torch.flatten(ens.avgpool(feat), 1)
            all_probs = []
            for (s, f), head in ens.heads.items():
                logits = head(pooled).cpu().numpy()[0]
                adj_logits = logits - tau * log_priors
                p = F.softmax(torch.from_numpy(adj_logits), dim=-1).numpy()
                all_probs.append(p)
            mean_p = np.mean(all_probs, axis=0)
            pred_idx = np.argmax(mean_p)
            print(f"{label:30} -> {CLASS5_LABELS[pred_idx]:15} {mean_p[pred_idx]*100:5.1f}% | Ost: {mean_p[2]*100:4.1f}% | Ewi: {mean_p[3]*4:.1f}% | Cho: {mean_p[4]*100:4.1f}% | Ben: {mean_p[1]*100:4.1f}% | Nor: {mean_p[0]*100:4.1f}%")
