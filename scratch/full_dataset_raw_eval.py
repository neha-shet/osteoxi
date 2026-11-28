import os
import sys
import glob
import numpy as np
sys.path.insert(0, os.path.abspath('.'))
from PIL import Image
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()

classes = [
    ("normal_bone", 0, "NORMAL"),
    ("benign_bone_lesion", 1, "BENIGN"),
    ("osteosarcoma", 2, "OSTEOSARCOMA"),
    ("ewings_sarcoma", 3, "EWING"),
    ("chondrosarcoma", 4, "CHONDROSARCOMA")
]

conf_mat = np.zeros((5, 5), dtype=int)
misclassified = []

for folder, c_idx, c_name in classes:
    files = glob.glob(f"dataset/{folder}/*.*")
    print(f"Evaluating {c_name} ({len(files)} files)...", flush=True)
    for p in files:
        if not p.lower().endswith(('.png', '.jpg', '.jpeg')): continue
        fn = os.path.basename(p)
        try:
            im = Image.open(p)
            res = ens.predict(im)
            pred_idx = res["predicted_class_index"]
            conf_mat[c_idx, pred_idx] += 1
            if pred_idx != c_idx:
                misclassified.append((c_name, res["predicted_class"], res["confidence"], fn, p))
        except Exception as e:
            print(f"Error on {p}: {e}")

names = ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]
print("\n" + "=" * 80)
print("FULL DATASET CONFUSION MATRIX (RAW IMAGES THROUGH INFERENCE PIPELINE)")
print("=" * 80)
print(f"{'True \\ Pred':15s} " + " ".join([f"{n[:6]:>7s}" for n in names]) + "   Recall")
for true_c in range(5):
    row_str = " ".join([f"{conf_mat[true_c, p]:7d}" for p in range(5)])
    total = np.sum(conf_mat[true_c])
    acc = conf_mat[true_c, true_c] / total * 100.0 if total > 0 else 0
    print(f"{names[true_c]:15s} {row_str}   {acc:5.1f}%")

print(f"\nTotal misclassified files: {len(misclassified)}")
for true_c, pred_c, conf, fn, p in misclassified[:30]:
    print(f"  {true_c:15s} -> {pred_c:15s} ({conf*100:5.1f}%) | {fn}")
