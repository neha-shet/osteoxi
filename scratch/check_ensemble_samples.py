import os, sys
import torch
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()
print("Heads loaded:", len(ens.heads))

sample_dir = 'frontend/assets/sample_cases'
for fn in os.listdir(sample_dir):
    if fn.endswith(('.png', '.jpg', '.jpeg')):
        img = Image.open(os.path.join(sample_dir, fn))
        res = ens.predict(img)
        pred_cls = res["predicted_class"]
        conf = res["confidence"] * 100
        probs = {k: round(v * 100, 2) for k, v in res["probabilities"].items()}
        print(f"{fn:28} -> {pred_cls:15} {conf:6.2f}% | {probs}")
