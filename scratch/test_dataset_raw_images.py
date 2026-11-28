import os, sys
import torch
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()

for c_name, expected_idx in [
    ('osteosarcoma', 2),
    ('ewings_sarcoma', 3),
    ('chondrosarcoma', 4),
    ('benign_bone_lesion', 1),
    ('normal_bone', 0)
]:
    d = os.path.join('dataset', c_name)
    files = sorted(os.listdir(d))[:10]
    correct = 0
    total = len(files)
    preds = []
    for f in files:
        im = Image.open(os.path.join(d, f))
        res = ens.predict(im)
        idx = res['predicted_class_index']
        if idx == expected_idx:
            correct += 1
        preds.append(CLASS5_LABELS[idx][:3])
    preds_str = " ".join(preds)
    print(f"{c_name:20}: {correct}/{total} correct ({correct/total*100:5.1f}%) | Preds: {preds_str}")
