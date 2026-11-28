import glob
import os
import sys
from PIL import Image

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble
from backend.input_validator import InputValidator

ens = Investigational5ClassEnsemble()
val = InputValidator()

user_files = sorted(glob.glob(r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\*.*'))
print(f"Evaluating {len(user_files)} user uploaded files:", flush=True)
for p in user_files:
    try:
        img = Image.open(p)
        is_v, code, _, _ = val.evaluate(img)
        if is_v:
            res = ens.predict(img)
            pred = res['predicted_class']
            conf = res['confidence'] * 100
            probs = res['probabilities']
            norm_p = probs.get('normal', 0) * 100
            beni_p = probs.get('benign', 0) * 100
            oste_p = probs.get('osteosarcoma', 0) * 100
            ewin_p = probs.get('ewing', 0) * 100
            chon_p = probs.get('chondrosarcoma', 0) * 100
            dist = f"Beni:{beni_p:4.1f}% | Chon:{chon_p:4.1f}% | Ewin:{ewin_p:4.1f}% | Oste:{oste_p:4.1f}% | Norm:{norm_p:4.1f}%"
            print(f"  {os.path.basename(p):25s} | Valid: True  | Pred: {pred:14s} ({conf:5.1f}%) | {dist}", flush=True)
        else:
            print(f"  {os.path.basename(p):25s} | Valid: False | Code: {code}", flush=True)
    except Exception as e:
        print(f"  {os.path.basename(p):25s} | Error: {e}", flush=True)
