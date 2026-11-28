import glob
import os
import sys
from PIL import Image

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()

chondro_rare = sorted(glob.glob('data/external/rare_class_expansion_v2/chondrosarcoma/*.*'))
ewing_rare = sorted(glob.glob('data/external/rare_class_expansion_v2/ewing/*.*'))

print("=== EVALUATING RARE EXPANSION CHONDROSARCOMA ===", flush=True)
c_match, c_confused = 0, {}
for p in chondro_rare:
    img = Image.open(p)
    res = ens.predict(img)
    pred = res['predicted_class']
    conf = res['confidence'] * 100
    probs = res['probabilities']
    dist = ", ".join([f"{k[:4]}: {v*100:.1f}%" for k, v in probs.items()])
    if pred == 'CHONDROSARCOMA':
        c_match += 1
    else:
        c_confused[pred] = c_confused.get(pred, 0) + 1
    print(f"  {os.path.basename(p):25s} | Pred: {pred:14s} ({conf:5.1f}%) | [{dist}]", flush=True)
print(f"Chondro Rare: {c_match}/{len(chondro_rare)} (Confused: {c_confused})\n", flush=True)

print("=== EVALUATING RARE EXPANSION EWING ===", flush=True)
e_match, e_confused = 0, {}
for p in ewing_rare:
    img = Image.open(p)
    res = ens.predict(img)
    pred = res['predicted_class']
    conf = res['confidence'] * 100
    probs = res['probabilities']
    dist = ", ".join([f"{k[:4]}: {v*100:.1f}%" for k, v in probs.items()])
    if pred == 'EWING':
        e_match += 1
    else:
        e_confused[pred] = e_confused.get(pred, 0) + 1
    print(f"  {os.path.basename(p):25s} | Pred: {pred:14s} ({conf:5.1f}%) | [{dist}]", flush=True)
print(f"Ewing Rare: {e_match}/{len(ewing_rare)} (Confused: {e_confused})", flush=True)
