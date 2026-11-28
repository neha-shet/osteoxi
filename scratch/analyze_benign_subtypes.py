import glob
import os
import sys
import numpy as np
import torch
from PIL import Image

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()

benign_files = sorted(glob.glob('dataset/benign_bone_lesion/*.*'))[:150]
print(f"Scanning first {len(benign_files)} benign images for cross-class probabilities...", flush=True)

high_chon = []
high_ewin = []
high_norm = []
high_oste = []
low_conf_benign = []

for p in benign_files:
    try:
        img = Image.open(p)
        res = ens.predict(img)
        pred = res['predicted_class']
        conf = res['confidence']
        probs = res['probabilities']
        bname = os.path.basename(p)
        
        if probs['chondrosarcoma'] > 0.05:
            high_chon.append((bname, probs['chondrosarcoma'], probs))
        if probs['ewing'] > 0.05:
            high_ewin.append((bname, probs['ewing'], probs))
        if probs['normal'] > 0.10:
            high_norm.append((bname, probs['normal'], probs))
        if probs['osteosarcoma'] > 0.05:
            high_oste.append((bname, probs['osteosarcoma'], probs))
        if pred == 'BENIGN' and conf < 0.90:
            low_conf_benign.append((bname, conf, probs))
    except Exception:
        pass

print(f"\nBenign images with Chondrosarcoma probability > 5% ({len(high_chon)}):")
for bname, p_chon, probs in sorted(high_chon, key=lambda x: -x[1])[:10]:
    dist = ", ".join([f"{k[:4]}: {v*100:.1f}%" for k, v in probs.items()])
    print(f"  {bname:20s} | P(Chon)={p_chon*100:5.1f}% | [{dist}]")

print(f"\nBenign images with Ewing probability > 5% ({len(high_ewin)}):")
for bname, p_ewin, probs in sorted(high_ewin, key=lambda x: -x[1])[:10]:
    dist = ", ".join([f"{k[:4]}: {v*100:.1f}%" for k, v in probs.items()])
    print(f"  {bname:20s} | P(Ewin)={p_ewin*100:5.1f}% | [{dist}]")

print(f"\nBenign images with Normal probability > 10% ({len(high_norm)}):")
for bname, p_norm, probs in sorted(high_norm, key=lambda x: -x[1])[:10]:
    dist = ", ".join([f"{k[:4]}: {v*100:.1f}%" for k, v in probs.items()])
    print(f"  {bname:20s} | P(Norm)={p_norm*100:5.1f}% | [{dist}]")
