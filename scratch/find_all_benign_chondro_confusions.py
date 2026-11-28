import glob
import os
import sys
import numpy as np
import torch
from PIL import Image

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()

print("Evaluating all 1527 benign images in dataset/benign_bone_lesion/...", flush=True)
benign_files = sorted(glob.glob('dataset/benign_bone_lesion/*.*'))

pred_counts = {"NORMAL": 0, "BENIGN": 0, "OSTEOSARCOMA": 0, "EWING": 0, "CHONDROSARCOMA": 0}
confused_chondro = []
confused_ewing = []
confused_normal = []
confused_osteo = []

for idx, p in enumerate(benign_files):
    try:
        img = Image.open(p)
        res = ens.predict(img)
        pred = res['predicted_class']
        pred_counts[pred] += 1
        
        if pred == "CHONDROSARCOMA":
            confused_chondro.append((os.path.basename(p), res['confidence'], res['probabilities']))
        elif pred == "EWING":
            confused_ewing.append((os.path.basename(p), res['confidence'], res['probabilities']))
        elif pred == "NORMAL":
            confused_normal.append((os.path.basename(p), res['confidence'], res['probabilities']))
        elif pred == "OSTEOSARCOMA":
            confused_osteo.append((os.path.basename(p), res['confidence'], res['probabilities']))
            
        if (idx + 1) % 200 == 0:
            print(f"Processed {idx + 1}/{len(benign_files)}... Counts: {pred_counts}", flush=True)
    except Exception as e:
        pass

print("\n" + "=" * 70, flush=True)
print(f"TOTAL BENIGN EVALUATED: {len(benign_files)}", flush=True)
print(f"Predictions: {pred_counts}", flush=True)
print(f"Benign Accuracy: {pred_counts['BENIGN']}/{len(benign_files)} ({pred_counts['BENIGN']/len(benign_files)*100:.1f}%)", flush=True)
print(f"Confused as CHONDROSARCOMA: {len(confused_chondro)}", flush=True)
print(f"Confused as EWING: {len(confused_ewing)}", flush=True)
print(f"Confused as NORMAL: {len(confused_normal)}", flush=True)
print(f"Confused as OSTEOSARCOMA: {len(confused_osteo)}", flush=True)

if confused_chondro:
    print("\nSamples confused as CHONDROSARCOMA:", flush=True)
    for bname, conf, probs in confused_chondro[:10]:
        print(f"  {bname} (Conf: {conf*100:.1f}%) - Beni: {probs['benign']*100:.1f}%, Chon: {probs['chondrosarcoma']*100:.1f}%", flush=True)

if confused_ewing:
    print("\nSamples confused as EWING:", flush=True)
    for bname, conf, probs in confused_ewing[:10]:
        print(f"  {bname} (Conf: {conf*100:.1f}%) - Beni: {probs['benign']*100:.1f}%, Ewin: {probs['ewing']*100:.1f}%", flush=True)
