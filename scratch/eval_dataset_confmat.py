import os, sys
import torch
import torch.nn.functional as F
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()

data = np.load('outputs/phase31/cache/tier_a_deep_features.npz', allow_pickle=True)
X_data = torch.from_numpy(data['pooled_1280']).float().to(ens.device)
y_data = data['classes']

all_head_logits = []
with torch.no_grad():
    for (s, f), h in ens.heads.items():
        logits = h(X_data).cpu().numpy()
        all_head_logits.append(logits)

mean_logits = np.mean(all_head_logits, axis=0)
preds = np.argmax(mean_logits, axis=1)

print("=== CONFUSION MATRIX ON 3,423 DATASET SAMPLES ===")
from sklearn.metrics import classification_report, confusion_matrix
print(classification_report(y_data, preds, target_names=CLASS5_LABELS, digits=3))
print("Confusion Matrix:")
print(confusion_matrix(y_data, preds))
