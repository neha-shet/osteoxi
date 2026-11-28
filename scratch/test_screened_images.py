import glob
import os
import sys
from PIL import Image

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble
from backend.input_validator import InputValidator

ens = Investigational5ClassEnsemble()
val = InputValidator()

screened = sorted(glob.glob('scratch/screened_images/*.*'))
print(f"Testing {len(screened)} screened images:", flush=True)

for p in screened:
    img = Image.open(p)
    is_v, code, _, _ = val.evaluate(img)
    if is_v:
        res = ens.predict(img)
        pred = res['predicted_class']
        conf = res['confidence'] * 100
        probs = res['probabilities']
        dist = f"Beni:{probs['benign']*100:4.1f}% | Chon:{probs['chondrosarcoma']*100:4.1f}% | Ewin:{probs['ewing']*100:4.1f}% | Oste:{probs['osteosarcoma']*100:4.1f}% | Norm:{probs['normal']*100:4.1f}%"
        print(f"  {os.path.basename(p):35s} | Pred: {pred:14s} ({conf:5.1f}%) | [{dist}]", flush=True)
    else:
        print(f"  {os.path.basename(p):35s} | REJECTED: {code}", flush=True)
