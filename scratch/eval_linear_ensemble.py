import os
import sys
import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import BoneTumorHead5Class, SEEDS, FOLDS

cache_path = 'outputs/phase31/cache/tier_a_deep_features.npz'
data = np.load(cache_path, allow_pickle=True)
X = data['pooled_1280']
y = data['classes']

heads = []
for seed in SEEDS:
    for fold in FOLDS:
        ckpt_path = f"outputs/phase31/checkpoints/ensemble/cnn_seed{seed}_fold{fold}.pth"
        ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        head = BoneTumorHead5Class(in_features=1280, num_classes=5)
        head.load_state_dict(ckpt["state_dict"])
        head.eval()
        heads.append(head)

with torch.no_grad():
    all_probs = []
    X_tensor = torch.tensor(X, dtype=torch.float32)
    for head in heads:
        logits = head(X_tensor)
        probs = F.softmax(logits, dim=-1).numpy()
        all_probs.append(probs)
    ensemble_probs = np.mean(all_probs, axis=0)
    preds = np.argmax(ensemble_probs, axis=-1)

names = ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]
print("\n=== CONFUSION MATRIX FOR LINEAR ENSEMBLE (3423 samples) ===")
conf_mat = np.zeros((5, 5), dtype=int)
for true_c in range(5):
    for pred_c in range(5):
        conf_mat[true_c, pred_c] = np.sum((y == true_c) & (preds == pred_c))

print(f"{'True \\ Pred':15s} " + " ".join([f"{n[:6]:>7s}" for n in names]) + "   Recall")
for true_c in range(5):
    row_str = " ".join([f"{conf_mat[true_c, p]:7d}" for p in range(5)])
    total = np.sum(y == true_c)
    acc = conf_mat[true_c, true_c] / total * 100.0 if total > 0 else 0
    print(f"{names[true_c]:15s} {row_str}   {acc:5.1f}%")

print(f"\nOverall Accuracy: {np.mean(preds == y)*100:.2f}%")
