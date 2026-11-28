import os
import sys
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.metrics import classification_report, balanced_accuracy_score, confusion_matrix
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.neural_network import MLPClassifier

# Load tier_a deep features
cache_path = 'outputs/phase31/cache/tier_a_deep_features.npz'
data = np.load(cache_path, allow_pickle=True)
X = data['pooled_1280']
y5 = data['classes']
folds = data['folds']

print(f"Loaded {X.shape[0]} samples with 1280 features.")

# Define 3-class target: 0: Normal, 1: Benign, 2: Malignant (classes 2, 3, 4)
y3 = np.copy(y5)
y3[y3 > 2] = 2  # 2, 3, 4 all map to 2 (Malignant)

# Split train/val by fold (e.g., fold 0 as val, folds 1..4 as train)
val_mask = (folds == 0)
train_mask = ~val_mask

X_train, y5_train, y3_train = X[train_mask], y5[train_mask], y3[train_mask]
X_val, y5_val, y3_val = X[val_mask], y5[val_mask], y3[val_mask]

print(f"Train samples: {len(y5_train)}, Val samples: {len(y5_val)}")

# 1. Level 1 Screener: Normal (0) vs Benign (1) vs Malignant (2)
screener = LogisticRegression(class_weight='balanced', max_iter=1000, C=1.0)
screener.fit(X_train, y3_train)
p3_val = screener.predict_proba(X_val)
pred3_val = np.argmax(p3_val, axis=1)
print("\n--- Level 1 Screener (Normal vs Benign vs Malignant) ---")
print(classification_report(y3_val, pred3_val, target_names=['Normal', 'Benign', 'Malignant']))

# 2. Level 2 Specialist: Osteosarcoma (2) vs Ewing (3) vs Chondrosarcoma (4)
# Train ONLY on malignant samples in training set
mal_train_mask = (y3_train == 2)
X_mal_train = X_train[mal_train_mask]
y_mal_train = y5_train[mal_train_mask] - 2 # Map to 0 (Osteo), 1 (Ewing), 2 (Chondro)

specialist = LogisticRegression(class_weight='balanced', max_iter=1000, C=0.5)
specialist.fit(X_mal_train, y_mal_train)

# Evaluate specialist on malignant validation samples
mal_val_mask = (y3_val == 2)
X_mal_val = X_val[mal_val_mask]
y_mal_val = y5_val[mal_val_mask] - 2
p_mal_val = specialist.predict_proba(X_mal_val)
pred_mal_val = np.argmax(p_mal_val, axis=1)
print("\n--- Level 2 Malignant Specialist (Osteo vs Ewing vs Chondro) ---")
print(classification_report(y_mal_val, pred_mal_val, target_names=['Osteosarcoma', 'Ewing', 'Chondrosarcoma']))

# 3. Full 5-Class Hierarchical Fusion
p_mal_all = specialist.predict_proba(X_val) # (N_val, 3)

# Synthesis
p5_hierarchical = np.zeros((len(X_val), 5))
p5_hierarchical[:, 0] = p3_val[:, 0] # Normal
p5_hierarchical[:, 1] = p3_val[:, 1] # Benign
p5_hierarchical[:, 2] = p3_val[:, 2] * p_mal_all[:, 0] # Osteosarcoma
p5_hierarchical[:, 3] = p3_val[:, 2] * p_mal_all[:, 1] # Ewing
p5_hierarchical[:, 4] = p3_val[:, 2] * p_mal_all[:, 2] # Chondrosarcoma

pred5_val = np.argmax(p5_hierarchical, axis=1)
print("\n--- Full 5-Class Hierarchical System on Validation ---")
print(classification_report(y5_val, pred5_val, target_names=['Normal', 'Benign', 'Osteosarcoma', 'Ewing', 'Chondrosarcoma']))
bacc = balanced_accuracy_score(y5_val, pred5_val)
print(f"Balanced Accuracy: {bacc*100:.2f}%")
