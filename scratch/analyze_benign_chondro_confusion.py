import glob
import os
import sys
import numpy as np
import torch
from PIL import Image

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()

print("Searching for images in dataset...", flush=True)
benign_imgs = sorted(glob.glob('dataset/benign_bone_lesion/*.*'))
chondro_imgs = sorted(glob.glob('dataset/chondrosarcoma/*.*'))
ewing_imgs = sorted(glob.glob('dataset/ewings_sarcoma/*.*'))

print(f"Found: {len(benign_imgs)} benign, {len(chondro_imgs)} chondro, {len(ewing_imgs)} ewing", flush=True)

def test_samples(img_list, expected_label, count=25):
    print(f"\n--- EVALUATING {count} SAMPLES OF {expected_label} ---", flush=True)
    correct = 0
    confusions = {}
    for p in img_list[:count]:
        try:
            img = Image.open(p)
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
            match = (pred == expected_label)
            if match:
                correct += 1
            else:
                confusions[pred] = confusions.get(pred, 0) + 1
            status = "MATCH" if match else f"MISCLASSIFIED -> {pred}"
            print(f"  {os.path.basename(p)[:24]:24s} | Pred: {pred:14s} ({conf:5.1f}%) | [{dist}] -> {status}", flush=True)
        except Exception as e:
            print(f"  Error reading {p}: {e}", flush=True)
    total = min(count, len(img_list))
    if total > 0:
        print(f"Summary for {expected_label}: {correct}/{total} ({correct/total*100:.1f}% accurate). Misclassifications: {confusions}", flush=True)

test_samples(benign_imgs, "BENIGN", 25)
test_samples(chondro_imgs, "CHONDROSARCOMA", 25)
test_samples(ewing_imgs, "EWING", 25)
