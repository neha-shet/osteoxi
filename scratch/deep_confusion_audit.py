import glob
import os
import sys
import numpy as np
import torch
from PIL import Image

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble
from backend.input_validator import InputValidator

ens = Investigational5ClassEnsemble()
val = InputValidator()

# 1. Test sample cases bundled in frontend
print("=" * 70, flush=True)
print("TESTING FRONTEND BUNDLED SAMPLE CASES", flush=True)
print("=" * 70, flush=True)
sample_cases = glob.glob('frontend/investigational_5class/assets/sample_cases/*.*')
for p in sorted(sample_cases):
    if p.endswith('.json'): continue
    img = Image.open(p)
    res = ens.predict(img)
    probs = res['probabilities']
    dist = ", ".join([f"{k[:4]}: {v*100:.1f}%" for k, v in probs.items()])
    print(f"  {os.path.basename(p):30s} -> Pred: {res['predicted_class']:15s} ({res['confidence']*100:5.1f}%) [{dist}]", flush=True)

# 2. Test user uploads in .user_uploaded
print("\n" + "=" * 70, flush=True)
print("TESTING ALL .USER_UPLOADED FILES", flush=True)
print("=" * 70, flush=True)
user_files = sorted(glob.glob(r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\*.*'))
for p in user_files:
    try:
        img = Image.open(p)
        is_v, code, _, _ = val.evaluate(img)
        if is_v:
            res = ens.predict(img)
            probs = res['probabilities']
            dist = ", ".join([f"{k[:4]}: {v*100:.1f}%" for k, v in probs.items()])
            print(f"  {os.path.basename(p):25s} | Pred: {res['predicted_class']:15s} ({res['confidence']*100:5.1f}%) [{dist}]", flush=True)
        else:
            print(f"  {os.path.basename(p):25s} | OOD REJECTED: {code}", flush=True)
    except Exception as e:
        print(f"  {os.path.basename(p):25s} | Error: {e}", flush=True)

# 3. Test a random selection of 50 benign, 50 chondrosarcoma, 50 ewing
print("\n" + "=" * 70, flush=True)
print("CONFUSION MATRIX ON DATASET (BENIGN vs CHONDRO vs EWING)", flush=True)
print("=" * 70, flush=True)

all_benign = sorted(glob.glob('dataset/benign_bone_lesion/*.*'))
all_chondro = sorted(glob.glob('dataset/chondrosarcoma/*.*') + glob.glob('data/external/rare_class_expansion_v2/chondrosarcoma/*.*'))
all_ewing = sorted(glob.glob('dataset/ewings_sarcoma/*.*') + glob.glob('data/external/rare_class_expansion_v2/ewing/*.*'))

np.random.seed(42)
test_b = np.random.choice(all_benign, size=min(40, len(all_benign)), replace=False)
test_c = all_chondro
test_e = all_ewing

matrix = {
    "BENIGN": {"NORMAL": 0, "BENIGN": 0, "OSTEOSARCOMA": 0, "EWING": 0, "CHONDROSARCOMA": 0},
    "CHONDROSARCOMA": {"NORMAL": 0, "BENIGN": 0, "OSTEOSARCOMA": 0, "EWING": 0, "CHONDROSARCOMA": 0},
    "EWING": {"NORMAL": 0, "BENIGN": 0, "OSTEOSARCOMA": 0, "EWING": 0, "CHONDROSARCOMA": 0}
}

confused_examples = []

for true_lbl, file_list in [("BENIGN", test_b), ("CHONDROSARCOMA", test_c), ("EWING", test_e)]:
    for p in file_list:
        try:
            img = Image.open(p)
            res = ens.predict(img)
            pred = res['predicted_class']
            matrix[true_lbl][pred] += 1
            if pred != true_lbl:
                confused_examples.append((true_lbl, pred, res['confidence'], os.path.basename(p), res['probabilities']))
        except Exception:
            pass

print("\nCONFUSION MATRIX:")
print(f"{'True \\ Pred':15s} | {'NORMAL':7s} | {'BENIGN':7s} | {'OSTEO':7s} | {'EWING':7s} | {'CHONDRO':7s}")
print("-" * 65)
for true_lbl in ["BENIGN", "CHONDROSARCOMA", "EWING"]:
    row = matrix[true_lbl]
    print(f"{true_lbl:15s} | {row['NORMAL']:7d} | {row['BENIGN']:7d} | {row['OSTEOSARCOMA']:7d} | {row['EWING']:7d} | {row['CHONDROSARCOMA']:7d}")

print(f"\nTotal Confused Examples ({len(confused_examples)}):")
for t_lbl, p_lbl, conf, bname, probs in confused_examples[:20]:
    dist = ", ".join([f"{k[:4]}: {v*100:.1f}%" for k, v in probs.items()])
    print(f"  {bname:25s} | True: {t_lbl:14s} -> Pred: {p_lbl:14s} ({conf*100:5.1f}%) [{dist}]")
