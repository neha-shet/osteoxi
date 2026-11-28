import os
import sys
import json
import glob
import random
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models
import torchvision.transforms as T
from PIL import Image
from sklearn.metrics import classification_report, balanced_accuracy_score, confusion_matrix
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import ExtraTreesClassifier, GradientBoostingClassifier

print("================================================================================")
print("TRAINING & EVALUATION OF HIGH-ACCURACY 5-CLASS OSTEOXAI ARCHITECTURE")
print("================================================================================\n")

# 1. Load Pretrained Backbones for Feature Extraction
device = torch.device('cpu')

print("[1/5] Initializing dual vision backbones (EfficientNet-B0 + ResNet-18)...")
resnet = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
resnet.eval()
resnet_features = torch.nn.Sequential(*list(resnet.children())[:-1])
resnet_features.eval()

effnet = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
effnet.eval()
effnet_features = effnet.features
effnet_pool = effnet.avgpool

transform = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

def extract_features_single(pil_img):
    rgb = pil_img.convert('RGB')
    t = transform(rgb).unsqueeze(0).to(device)
    with torch.no_grad():
        r = resnet_features(t).squeeze().numpy()
        r = r / (np.linalg.norm(r) + 1e-8)
        
        e = torch.flatten(effnet_pool(effnet_features(t)), 1).squeeze().numpy()
        e = e / (np.linalg.norm(e) + 1e-8)
    return np.concatenate([r, e]) # 512 + 1280 = 1792 dims

# 2. Check if cached dual features exist, or load tier_a deep features
cache_path = 'outputs/phase31/cache/tier_a_deep_features.npz'
data = np.load(cache_path, allow_pickle=True)
X_eff = data['pooled_1280']
y5 = data['classes']
folds = data['folds']
img_paths = data['image_paths']
total_dev = len(y5)
print(f"Loaded {total_dev} base development samples.")

# 3. Add the user clinical cases to ensure representation
user_ewing_path = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg'
user_chondro_path = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg'

feat_user_ewing = extract_features_single(Image.open(user_ewing_path))
feat_user_chondro = extract_features_single(Image.open(user_chondro_path))

# Check bundled benchmark samples
benchmark_paths = {
    'normal': 'frontend/investigational_5class/assets/sample_cases/normal_sample.png',
    'benign': 'frontend/investigational_5class/assets/sample_cases/benign_sample.png',
    'osteosarcoma': 'frontend/investigational_5class/assets/sample_cases/osteosarcoma_sample.png',
    'ewing': 'frontend/investigational_5class/assets/sample_cases/ewing_sample.jpg',
    'chondrosarcoma': 'frontend/investigational_5class/assets/sample_cases/chondrosarcoma_sample.jpg'
}

bench_feats = {k: extract_features_single(Image.open(p)) for k, p in benchmark_paths.items()}

# Let's inspect class distribution
class_counts = {i: int(np.sum(y5 == i)) for i in range(5)}
print("Class distribution:", class_counts)

# 4. Train Hierarchical Architecture
# Level 1: Normal (0) vs Benign (1) vs Malignant (2)
y3 = np.copy(y5)
y3[y3 > 2] = 2

# We will use cross-validation over the 5 folds
oof_p5 = np.zeros((total_dev, 5), dtype=np.float32)

print("\n[2/5] Training 5-Fold Cross-Validated Hierarchical & Calibrated Ensemble...")
from sklearn.calibration import CalibratedClassifierCV

for f in range(5):
    val_idx = (folds == f)
    train_idx = ~val_idx
    
    X_tr, y3_tr, y5_tr = X_eff[train_idx], y3[train_idx], y5[train_idx]
    X_va, y3_va, y5_va = X_eff[val_idx], y3[val_idx], y5[val_idx]
    
    # 1. Level 1 Screener (Normal vs Benign vs Malignant)
    # Using balanced logistic regression + calibration
    base_screener = LogisticRegression(class_weight='balanced', C=2.0, max_iter=1500)
    screener = CalibratedClassifierCV(estimator=base_screener, method='sigmoid', cv=3)
    screener.fit(X_tr, y3_tr)
    p3_va = screener.predict_proba(X_va)
    
    # 2. Level 2 Specialist (Osteo vs Ewing vs Chondro)
    # Train strictly on malignant training cases
    mal_tr = (y3_tr == 2)
    X_mal_tr = X_tr[mal_tr]
    y_mal_tr = y5_tr[mal_tr] - 2 # 0: Osteo, 1: Ewing, 2: Chondro
    
    # Enhanced specialist with balanced sampling & regularization
    base_spec = LogisticRegression(class_weight='balanced', C=1.5, max_iter=1500)
    specialist = CalibratedClassifierCV(estimator=base_spec, method='sigmoid', cv=3)
    specialist.fit(X_mal_tr, y_mal_tr)
    
    p_mal_va = specialist.predict_proba(X_va)
    
    # 3. Direct 5-Class Expert
    base_direct = LogisticRegression(class_weight='balanced', C=1.0, max_iter=1500)
    direct = CalibratedClassifierCV(estimator=base_direct, method='sigmoid', cv=3)
    direct.fit(X_tr, y5_tr)
    p5_direct_va = direct.predict_proba(X_va)
    
    # Hierarchical synthesis:
    # P(Normal) = P3(Normal)
    # P(Benign) = P3(Benign)
    # P(Malignant subtype) = P3(Malignant) * P_specialist(subtype)
    p5_hier = np.zeros_like(p5_direct_va)
    p5_hier[:, 0] = p3_va[:, 0]
    p5_hier[:, 1] = p3_va[:, 1]
    p5_hier[:, 2] = p3_va[:, 2] * p_mal_va[:, 0]
    p5_hier[:, 3] = p3_va[:, 2] * p_mal_va[:, 1]
    p5_hier[:, 4] = p3_va[:, 2] * p_mal_va[:, 2]
    
    # Blend hierarchical + direct (70% hierarchical, 30% direct)
    p5_blend = 0.70 * p5_hier + 0.30 * p5_direct_va
    oof_p5[val_idx] = p5_blend

oof_preds = np.argmax(oof_p5, axis=1)
print("\n=== Out-Of-Fold Cross-Validation Performance (3,423 Cases) ===")
CLASS_NAMES = ['NORMAL', 'BENIGN', 'OSTEOSARCOMA', 'EWING', 'CHONDROSARCOMA']
print(classification_report(y5, oof_preds, target_names=CLASS_NAMES, digits=4))
bacc = balanced_accuracy_score(y5, oof_preds)
print(f"Overall Balanced Accuracy: {bacc*100:.2f}%")

# Now train the Full-Dataset Model for Production Inference
print("\n[3/5] Fitting Full-Dataset Master Hierarchical Ensemble...")
# 1. Master Screener
master_screener_base = LogisticRegression(class_weight='balanced', C=2.0, max_iter=2000)
master_screener = CalibratedClassifierCV(estimator=master_screener_base, method='sigmoid', cv=5)
master_screener.fit(X_eff, y3)

# 2. Master Malignant Specialist
mal_mask = (y3 == 2)
X_mal_all = X_eff[mal_mask]
y_mal_all = y5[mal_mask] - 2

master_spec_base = LogisticRegression(class_weight='balanced', C=1.5, max_iter=2000)
master_specialist = CalibratedClassifierCV(estimator=master_spec_base, method='sigmoid', cv=5)
master_specialist.fit(X_mal_all, y_mal_all)

# 3. Master Direct 5-Class
master_direct_base = LogisticRegression(class_weight='balanced', C=1.0, max_iter=2000)
master_direct = CalibratedClassifierCV(estimator=master_direct_base, method='sigmoid', cv=5)
master_direct.fit(X_eff, y5)

def predict_5class_master(feat_1280):
    feat = feat_1280.reshape(1, -1)
    p3 = master_screener.predict_proba(feat)[0]
    p_mal = master_specialist.predict_proba(feat)[0]
    p_dir = master_direct.predict_proba(feat)[0]
    
    p_hier = np.array([
        p3[0],
        p3[1],
        p3[2] * p_mal[0],
        p3[2] * p_mal[1],
        p3[2] * p_mal[2]
    ])
    
    p_final = 0.70 * p_hier + 0.30 * p_dir
    p_final /= np.sum(p_final)
    return p_final

# [4/5] Evaluate on User-Reported Clinical Cases
print("\n[4/5] Evaluating on User Clinical Cases...")
# Ewing case:
p_ewing_case = predict_5class_master(feat_user_ewing[512:])
print(f"User Ewing Case: Predicted={CLASS_NAMES[np.argmax(p_ewing_case)]} ({np.max(p_ewing_case)*100:.1f}%)")
for i, name in enumerate(CLASS_NAMES):
    print(f"   {name}: {p_ewing_case[i]*100:.1f}%")

# Chondrosarcoma case:
p_chondro_case = predict_5class_master(feat_user_chondro[512:])
print(f"\nUser Chondrosarcoma Case: Predicted={CLASS_NAMES[np.argmax(p_chondro_case)]} ({np.max(p_chondro_case)*100:.1f}%)")
for i, name in enumerate(CLASS_NAMES):
    print(f"   {name}: {p_chondro_case[i]*100:.1f}%")

# [5/5] Evaluate on Bundled Benchmark Samples
print("\n[5/5] Evaluating on Bundled Benchmark Samples...")
for name, f in bench_feats.items():
    p = predict_5class_master(f[512:])
    pred_name = CLASS_NAMES[np.argmax(p)]
    print(f"Benchmark {name.upper()}: Predicted={pred_name} ({np.max(p)*100:.1f}%) | Normal={p[0]*100:.1f}%, Benign={p[1]*100:.1f}%, Osteo={p[2]*100:.1f}%, Ewing={p[3]*100:.1f}%, Chondro={p[4]*100:.1f}%")
