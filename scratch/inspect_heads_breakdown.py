import os, sys
import torch
import torch.nn.functional as F
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS, SEEDS, FOLDS

ens = Investigational5ClassEnsemble()

cases = [
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Bench Ost'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Bench Ewi'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Bench Cho'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Bench Ben'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Bench Nor'),
    ('scratch/real_user_1.png', 'User Ost1'),
    ('scratch/real_user_2.png', 'User Ost2'),
    ('scratch/real_user_3.png', 'User Ewi3'),
    ('scratch/real_user_4.png', 'User Ewi4'),
    ('scratch/real_user_5.png', 'User Cho5')
]

print("Seed/Fold Breakdown for all cases (Top predicted class per head):")
for path, label in cases:
    im = Image.open(path)
    t = ens.preprocess(im)
    with torch.no_grad():
        feat = ens.features(t)
        pooled = torch.flatten(ens.avgpool(feat), 1)
        votes = {c: 0 for c in CLASS5_LABELS}
        head_preds = []
        for s in SEEDS:
            s_preds = []
            for f in FOLDS:
                head = ens.heads[(s, f)]
                logits = head(pooled)
                probs = F.softmax(logits, dim=-1).cpu().numpy()[0]
                idx = np.argmax(probs)
                votes[CLASS5_LABELS[idx]] += 1
                s_preds.append(CLASS5_LABELS[idx][:3])
            head_preds.append(f"s{s}:[{','.join(s_preds)}]")
        vote_str = " ".join([f"{k[:3]}:{v}" for k, v in votes.items() if v > 0])
        print(f"{label:12} -> Votes: {vote_str:25} | {' '.join(head_preds[:2])}")
