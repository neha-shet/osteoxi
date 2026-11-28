# OsteoXAI — Phase 28: Final 3-Class Model Comparison
# Candidate A (EXP_3C_H Cosine Margin Head) vs Candidate B (Multimodal Fusion)

import os
import sys
import json
import hashlib
import numpy as np
import pandas as pd
import scipy.stats as stats
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, confusion_matrix, precision_score, recall_score, brier_score_loss
from sklearn.model_selection import StratifiedKFold

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

def remap_5_to_3(y_5c):
    y_3c = np.zeros_like(y_5c)
    y_3c[y_5c == 4] = 0 # Normal -> 0
    y_3c[y_5c == 3] = 1 # Benign -> 1
    y_3c[y_5c == 0] = 2 # Osteosarcoma -> 2
    y_3c[y_5c == 1] = 2 # Ewing -> 2
    y_3c[y_5c == 2] = 2 # Chondrosarcoma -> 2
    return y_3c

def compute_ece(probs, labels, n_bins=10):
    confidences = np.max(probs, axis=1)
    predictions = np.argmax(probs, axis=1)
    accuracies = predictions == labels
    bin_boundaries = np.linspace(0, 1, n_bins + 1)
    ece = 0.0
    for bin_idx in range(n_bins):
        in_bin = (confidences > bin_boundaries[bin_idx]) & (confidences <= bin_boundaries[bin_idx + 1])
        prop_in_bin = np.mean(in_bin)
        if prop_in_bin > 0:
            accuracy_in_bin = np.mean(accuracies[in_bin])
            avg_confidence_in_bin = np.mean(confidences[in_bin])
            ece += np.abs(avg_confidence_in_bin - accuracy_in_bin) * prop_in_bin
    return float(ece)

def compute_multiclass_brier(probs, labels, num_classes=3):
    one_hot = np.zeros_like(probs)
    for i, l in enumerate(labels):
        one_hot[i, int(l)] = 1.0
    return float(np.mean(np.sum((probs - one_hot) ** 2, axis=1)))

class CosineMarginHead(nn.Module):
    def __init__(self, in_features, num_classes=3, s=30.0, m=0.35):
        super().__init__()
        self.weight = nn.Parameter(torch.FloatTensor(num_classes, in_features))
        nn.init.xavier_uniform_(self.weight)
        self.s = s
        self.m = m
    def forward(self, x, labels=None):
        cosine = F.linear(F.normalize(x), F.normalize(self.weight))
        if labels is not None:
            one_hot = torch.zeros_like(cosine)
            one_hot.scatter_(1, labels.view(-1, 1), 1.0)
            return self.s * (cosine - one_hot * self.m)
        return self.s * cosine

class LinearHead(nn.Module):
    def __init__(self, in_features, num_classes=3, dropout=0.2):
        super().__init__()
        self.drop = nn.Dropout(dropout)
        self.fc = nn.Linear(in_features, num_classes)
    def forward(self, x, labels=None):
        return self.fc(self.drop(x))

print("=" * 80)
print("OSTEOXAI — PHASE 28: FINAL 3-CLASS MODEL COMPARISON")
print("=" * 80)

# -------------------------------------------------------------
# 1. LOAD DATASETS
# -------------------------------------------------------------
tr_hyb = np.load('outputs/cache/features_train.npz')
va_hyb = np.load('outputs/cache/features_val.npz')

X_tr_hyb, y_tr_5c = tr_hyb['X'], tr_hyb['y'] # (857, 145)
X_va_hyb, y_va_5c = va_hyb['X'], va_hyb['y'] # (388, 145)

y_tr_3c = remap_5_to_3(y_tr_5c)
y_va_3c = remap_5_to_3(y_va_5c)

# 128D CNN features
cnn_tr, cnn_va = X_tr_hyb[:, :128], X_va_hyb[:, :128]

# 12D Radiomics features
rad_tr, rad_va = X_tr_hyb[:, 133:145], X_va_hyb[:, 133:145]

# Standardize radiomics using train statistics
rad_mean = np.mean(rad_tr, axis=0)
rad_std = np.std(rad_tr, axis=0) + 1e-6
rad_tr_norm = np.clip((rad_tr - rad_mean) / rad_std, -3.0, 3.0)
rad_va_norm = np.clip((rad_va - rad_mean) / rad_std, -3.0, 3.0)

# 140D Multimodal Fusion features
fus_tr = np.concatenate([cnn_tr, rad_tr_norm], axis=1) # (857, 140)
fus_va = np.concatenate([cnn_va, rad_va_norm], axis=1) # (388, 140)

# Full 1280D CNN features
tr_1280 = np.load('outputs/accuracy_experiments/cache/features_train_1280.npz')
va_1280 = np.load('outputs/accuracy_experiments/cache/features_val_1280.npz')
X_tr_1280, y_tr_1280_5c = tr_1280['features'], tr_1280['labels'] # (2980, 1280)
X_va_1280, y_va_1280_5c = va_1280['features'], va_1280['labels'] # (388, 1280)
y_tr_1280_3c = remap_5_to_3(y_tr_1280_5c)
y_va_1280_3c = remap_5_to_3(y_va_1280_5c)

# Full development set for multimodal CV: N = 1245
X_fus_all = np.concatenate([fus_tr, fus_va], axis=0) # (1245, 140)
X_cnn_all = np.concatenate([cnn_tr, cnn_va], axis=0) # (1245, 128)
X_rad_all = np.concatenate([rad_tr_norm, rad_va_norm], axis=0) # (1245, 12)
y_3c_1245 = np.concatenate([y_tr_3c, y_va_3c], axis=0) # (1245,)
y_5c_1245 = np.concatenate([y_tr_5c, y_va_5c], axis=0) # (1245,)

print(f"[OK] Loaded Multimodal Cohort: N = {len(X_fus_all)} (Normal: {np.sum(y_3c_1245==0)}, Benign: {np.sum(y_3c_1245==1)}, Malignant: {np.sum(y_3c_1245==2)})")
print(f"[OK] Loaded 1280D Full Cohort: N_train = {len(X_tr_1280)}, N_val = {len(X_va_1280)}")

# Class-moderated loss weights
w_mod = torch.tensor([0.8, 1.0, 2.5], dtype=torch.float32).to(device)

def train_and_eval(model, xtr, ytr, xva, yva, yva_5c, epochs=35, lr=1e-3, seed=42, is_cosine=False):
    torch.manual_seed(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-2)
    crit = nn.CrossEntropyLoss(weight=w_mod)
    
    loader = torch.utils.data.DataLoader(
        torch.utils.data.TensorDataset(torch.tensor(xtr, dtype=torch.float32), torch.tensor(ytr, dtype=torch.long)),
        batch_size=32, shuffle=True
    )
    
    model.train()
    for _ in range(epochs):
        for bx, by in loader:
            bx, by = bx.to(device), by.to(device)
            opt.zero_grad()
            out = model(bx, by) if is_cosine else model(bx)
            loss = crit(out, by)
            loss.backward()
            opt.step()
            
    model.eval()
    with torch.no_grad():
        xv_t = torch.tensor(xva, dtype=torch.float32).to(device)
        logits = model(xv_t)
        probs = F.softmax(logits, dim=1).cpu().numpy()
        preds = np.argmax(probs, axis=1)
        
    acc = float(accuracy_score(yva, preds))
    bacc = float(balanced_accuracy_score(yva, preds))
    mf1 = float(f1_score(yva, preds, average='macro', zero_division=0))
    cm = confusion_matrix(yva, preds, labels=[0, 1, 2])
    
    norm_prec = float(cm[0, 0] / np.sum(cm[:, 0])) if np.sum(cm[:, 0]) > 0 else 0.0
    norm_rec = float(cm[0, 0] / np.sum(cm[0, :]))
    
    ben_prec = float(cm[1, 1] / np.sum(cm[:, 1])) if np.sum(cm[:, 1]) > 0 else 0.0
    ben_rec = float(cm[1, 1] / np.sum(cm[1, :]))
    
    mal_prec = float(cm[2, 2] / np.sum(cm[:, 2])) if np.sum(cm[:, 2]) > 0 else 0.0
    mal_rec = float(cm[2, 2] / np.sum(cm[2, :]))
    
    mal_to_ben_cnt = int(cm[2, 1])
    mal_to_ben_rate = float(mal_to_ben_cnt / np.sum(cm[2, :]))
    
    mal_to_norm_cnt = int(cm[2, 0])
    mal_to_norm_rate = float(mal_to_norm_cnt / np.sum(cm[2, :]))
    
    # Subtype forensic metrics (target is MALIGNANT = 2)
    os_mask = (yva_5c == 0)
    ew_mask = (yva_5c == 1)
    cs_mask = (yva_5c == 2)
    
    os_rec = float(np.mean(preds[os_mask] == 2)) if np.sum(os_mask) > 0 else 0.0
    os_to_ben = int(np.sum(preds[os_mask] == 1))
    os_to_norm = int(np.sum(preds[os_mask] == 0))
    
    ew_rec = float(np.mean(preds[ew_mask] == 2)) if np.sum(ew_mask) > 0 else 0.0
    ew_to_ben = int(np.sum(preds[ew_mask] == 1))
    ew_to_norm = int(np.sum(preds[ew_mask] == 0))
    
    cs_rec = float(np.mean(preds[cs_mask] == 2)) if np.sum(cs_mask) > 0 else 0.0
    cs_to_ben = int(np.sum(preds[cs_mask] == 1))
    cs_to_norm = int(np.sum(preds[cs_mask] == 0))
    
    ece = compute_ece(probs, yva)
    brier = compute_multiclass_brier(probs, yva)
    
    return {
        'accuracy': acc,
        'balanced_accuracy': bacc,
        'macro_f1': mf1,
        'norm_precision': norm_prec,
        'norm_recall': norm_rec,
        'ben_precision': ben_prec,
        'ben_recall': ben_rec,
        'mal_precision': mal_prec,
        'mal_recall': mal_rec,
        'mal_to_ben_cnt': mal_to_ben_cnt,
        'mal_to_ben_rate': mal_to_ben_rate,
        'mal_to_norm_cnt': mal_to_norm_cnt,
        'mal_to_norm_rate': mal_to_norm_rate,
        'os_recall': os_rec,
        'os_to_ben': os_to_ben,
        'os_to_norm': os_to_norm,
        'ew_recall': ew_rec,
        'ew_to_ben': ew_to_ben,
        'ew_to_norm': ew_to_norm,
        'cs_recall': cs_rec,
        'cs_to_ben': cs_to_ben,
        'cs_to_norm': cs_to_norm,
        'ece': ece,
        'brier': brier,
        'confusion_matrix': cm.tolist(),
        'probs': probs,
        'model': model
    }

# -------------------------------------------------------------
# 2. VALIDATION SET EVALUATION (N = 388)
# -------------------------------------------------------------
print("\n" + "=" * 80)
print("SECTION 1: VALIDATION SET EVALUATION (N = 388)")
print("=" * 80)

# A. Evaluate frozen Candidate A reference model
cand_a_path = 'models/3class/checkpoints/final_frozen_3class_candidate.pth'
cand_a_state = torch.load(cand_a_path, map_location=device)
cand_a_model = CosineMarginHead(1280, 3, s=30.0, m=0.35).to(device)
cand_a_model.load_state_dict(cand_a_state)
cand_a_model.eval()

with torch.no_grad():
    logits_a = cand_a_model(torch.tensor(X_va_1280, dtype=torch.float32).to(device))
    probs_a = F.softmax(logits_a, dim=1).cpu().numpy()
    preds_a = np.argmax(probs_a, axis=1)

acc_a = float(accuracy_score(y_va_3c, preds_a))
bacc_a = float(balanced_accuracy_score(y_va_3c, preds_a))
mf1_a = float(f1_score(y_va_3c, preds_a, average='macro', zero_division=0))
cm_a = confusion_matrix(y_va_3c, preds_a, labels=[0, 1, 2])
mal_sens_a = float(cm_a[2, 2] / np.sum(cm_a[2, :]))
mal_to_ben_a = int(cm_a[2, 1])
mal_to_ben_rate_a = float(mal_to_ben_a / np.sum(cm_a[2, :]))
mal_to_norm_a = int(cm_a[2, 0])
mal_to_norm_rate_a = float(mal_to_norm_a / np.sum(cm_a[2, :]))
norm_rec_a = float(cm_a[0, 0] / np.sum(cm_a[0, :]))
ben_rec_a = float(cm_a[1, 1] / np.sum(cm_a[1, :]))
norm_prec_a = float(cm_a[0, 0] / np.sum(cm_a[:, 0]))
ben_prec_a = float(cm_a[1, 1] / np.sum(cm_a[:, 1]))
mal_prec_a = float(cm_a[2, 2] / np.sum(cm_a[:, 2]))

os_rec_a = float(np.mean(preds_a[y_va_5c == 0] == 2))
ew_rec_a = float(np.mean(preds_a[y_va_5c == 1] == 2))
cs_rec_a = float(np.mean(preds_a[y_va_5c == 2] == 2))

ece_a = compute_ece(probs_a, y_va_3c)
brier_a = compute_multiclass_brier(probs_a, y_va_3c)

val_res_cand_a = {
    'name': 'Candidate A: EXP_3C_H (Frozen 1280D Cosine Margin)',
    'accuracy': acc_a, 'balanced_accuracy': bacc_a, 'macro_f1': mf1_a,
    'norm_precision': norm_prec_a, 'norm_recall': norm_rec_a,
    'ben_precision': ben_prec_a, 'ben_recall': ben_rec_a,
    'mal_precision': mal_prec_a, 'mal_recall': mal_sens_a,
    'mal_to_ben_cnt': mal_to_ben_a, 'mal_to_ben_rate': mal_to_ben_rate_a,
    'mal_to_norm_cnt': mal_to_norm_a, 'mal_to_norm_rate': mal_to_norm_rate_a,
    'os_recall': os_rec_a, 'ew_recall': ew_rec_a, 'cs_recall': cs_rec_a,
    'ece': ece_a, 'brier': brier_a, 'confusion_matrix': cm_a.tolist()
}

print(f"[Candidate A (Frozen Reference)] BAcc: {bacc_a*100:.2f}% | MalSens: {mal_sens_a*100:.2f}% | M->B: {mal_to_ben_a} ({mal_to_ben_rate_a*100:.1f}%) | NormRec: {norm_rec_a*100:.1f}% | BenRec: {ben_rec_a*100:.1f}% | OS: {os_rec_a*100:.0f}% | EW: {ew_rec_a*100:.0f}% | CS: {cs_rec_a*100:.0f}%")

# B. Train and evaluate Candidate B1 (Multimodal Fusion 140D Linear Head)
fus_lin_model = LinearHead(140, 3, dropout=0.2).to(device)
val_res_fus_lin = train_and_eval(fus_lin_model, fus_tr, y_tr_3c, fus_va, y_va_3c, y_va_5c, epochs=40, lr=1e-3, seed=42, is_cosine=False)
print(f"[Candidate B1 (Fusion 140D Linear)] BAcc: {val_res_fus_lin['balanced_accuracy']*100:.2f}% | MalSens: {val_res_fus_lin['mal_recall']*100:.2f}% | M->B: {val_res_fus_lin['mal_to_ben_cnt']} ({val_res_fus_lin['mal_to_ben_rate']*100:.1f}%) | NormRec: {val_res_fus_lin['norm_recall']*100:.1f}% | BenRec: {val_res_fus_lin['ben_recall']*100:.1f}% | OS: {val_res_fus_lin['os_recall']*100:.0f}% | EW: {val_res_fus_lin['ew_recall']*100:.0f}% | CS: {val_res_fus_lin['cs_recall']*100:.0f}%")

# C. Train and evaluate Candidate B2 (Multimodal Fusion 140D Cosine Margin Head)
fus_cos_model = CosineMarginHead(140, 3, s=30.0, m=0.35).to(device)
val_res_fus_cos = train_and_eval(fus_cos_model, fus_tr, y_tr_3c, fus_va, y_va_3c, y_va_5c, epochs=40, lr=1e-3, seed=42, is_cosine=True)
print(f"[Candidate B2 (Fusion 140D Cosine)] BAcc: {val_res_fus_cos['balanced_accuracy']*100:.2f}% | MalSens: {val_res_fus_cos['mal_recall']*100:.2f}% | M->B: {val_res_fus_cos['mal_to_ben_cnt']} ({val_res_fus_cos['mal_to_ben_rate']*100:.1f}%) | NormRec: {val_res_fus_cos['norm_recall']*100:.1f}% | BenRec: {val_res_fus_cos['ben_recall']*100:.1f}% | OS: {val_res_fus_cos['os_recall']*100:.0f}% | EW: {val_res_fus_cos['ew_recall']*100:.0f}% | CS: {val_res_fus_cos['cs_recall']*100:.0f}%")

# D. Baselines
cnn_base_model = LinearHead(128, 3, dropout=0.2).to(device)
val_res_cnn = train_and_eval(cnn_base_model, cnn_tr, y_tr_3c, cnn_va, y_va_3c, y_va_5c, epochs=40, lr=1e-3, seed=42, is_cosine=False)

rad_base_model = LinearHead(12, 3, dropout=0.2).to(device)
val_res_rad = train_and_eval(rad_base_model, rad_tr_norm, y_tr_3c, rad_va_norm, y_va_3c, y_va_5c, epochs=40, lr=1e-3, seed=42, is_cosine=False)

# -------------------------------------------------------------
# 3. PATIENT-LEVEL 5-FOLD STRATIFIED CROSS-VALIDATION
# -------------------------------------------------------------
print("\n" + "=" * 80)
print("SECTION 2: 5-FOLD STRATIFIED CROSS-VALIDATION (IDENTICAL FOLDS)")
print("=" * 80)

skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

cv_cand_a = []
cv_fus_lin = []
cv_fus_cos = []
cv_cnn_base = []
cv_rad_base = []

for fold, (train_idx, val_idx) in enumerate(skf.split(X_fus_all, y_3c_1245)):
    y_tr_f, y_va_f = y_3c_1245[train_idx], y_3c_1245[val_idx]
    y_va_5c_f = y_5c_1245[val_idx]
    
    # 1. Candidate B1: Fusion Linear (140D)
    m_fus_lin = LinearHead(140, 3, dropout=0.2).to(device)
    res_fus_lin = train_and_eval(
        m_fus_lin, X_fus_all[train_idx], y_tr_f, X_fus_all[val_idx], y_va_f, y_va_5c_f,
        epochs=35, lr=1e-3, seed=42 + fold, is_cosine=False
    )
    res_fus_lin['fold'] = fold + 1
    cv_fus_lin.append(res_fus_lin)
    
    # 2. Candidate B2: Fusion Cosine Margin (140D)
    m_fus_cos = CosineMarginHead(140, 3, s=30.0, m=0.35).to(device)
    res_fus_cos = train_and_eval(
        m_fus_cos, X_fus_all[train_idx], y_tr_f, X_fus_all[val_idx], y_va_f, y_va_5c_f,
        epochs=35, lr=1e-3, seed=42 + fold, is_cosine=True
    )
    res_fus_cos['fold'] = fold + 1
    cv_fus_cos.append(res_fus_cos)
    
    # 3. Candidate A: CNN 128D Cosine Margin Head
    m_cnn_cos = CosineMarginHead(128, 3, s=30.0, m=0.35).to(device)
    res_cnn_cos = train_and_eval(
        m_cnn_cos, X_cnn_all[train_idx], y_tr_f, X_cnn_all[val_idx], y_va_f, y_va_5c_f,
        epochs=35, lr=1e-3, seed=42 + fold, is_cosine=True
    )
    res_cnn_cos['fold'] = fold + 1
    cv_cand_a.append(res_cnn_cos)
    
    # 4. CNN Baseline: 128D Linear Head
    m_cnn_lin = LinearHead(128, 3, dropout=0.2).to(device)
    res_cnn_lin = train_and_eval(
        m_cnn_lin, X_cnn_all[train_idx], y_tr_f, X_cnn_all[val_idx], y_va_f, y_va_5c_f,
        epochs=35, lr=1e-3, seed=42 + fold, is_cosine=False
    )
    res_cnn_lin['fold'] = fold + 1
    cv_cnn_base.append(res_cnn_lin)
    
    # 5. Radiomics Baseline: 12D Linear Head
    m_rad_lin = LinearHead(12, 3, dropout=0.2).to(device)
    res_rad_lin = train_and_eval(
        m_rad_lin, X_rad_all[train_idx], y_tr_f, X_rad_all[val_idx], y_va_f, y_va_5c_f,
        epochs=35, lr=1e-3, seed=42 + fold, is_cosine=False
    )
    res_rad_lin['fold'] = fold + 1
    cv_rad_base.append(res_rad_lin)
    
    print(f"Fold {fold+1} | Cand A (CNN Cos): BAcc {res_cnn_cos['balanced_accuracy']*100:.1f}%, MalSens {res_cnn_cos['mal_recall']*100:.1f}%, M->B {res_cnn_cos['mal_to_ben_cnt']} | Cand B1 (Fus Lin): BAcc {res_fus_lin['balanced_accuracy']*100:.1f}%, MalSens {res_fus_lin['mal_recall']*100:.1f}%, M->B {res_fus_lin['mal_to_ben_cnt']} | Cand B2 (Fus Cos): BAcc {res_fus_cos['balanced_accuracy']*100:.1f}%, MalSens {res_fus_cos['mal_recall']*100:.1f}%, M->B {res_fus_cos['mal_to_ben_cnt']}")

# Helper to aggregate CV metrics
def aggregate_cv(records, name):
    df = pd.DataFrame(records)
    mean_bacc = df['balanced_accuracy'].mean()
    std_bacc = df['balanced_accuracy'].std()
    mean_sens = df['mal_recall'].mean()
    std_sens = df['mal_recall'].std()
    mean_m2b = df['mal_to_ben_rate'].mean()
    std_m2b = df['mal_to_ben_rate'].std()
    mean_mf1 = df['macro_f1'].mean()
    std_mf1 = df['macro_f1'].std()
    mean_norm = df['norm_recall'].mean()
    std_norm = df['norm_recall'].std()
    mean_ben = df['ben_recall'].mean()
    std_ben = df['ben_recall'].std()
    mean_os = df['os_recall'].mean()
    mean_ew = df['ew_recall'].mean()
    mean_cs = df['cs_recall'].mean()
    mean_ece = df['ece'].mean()
    mean_brier = df['brier'].mean()
    
    print(f"\n{name:40s}")
    print(f"  Balanced Accuracy: {mean_bacc*100:.2f}% ± {std_bacc*100:.2f}%")
    print(f"  Malignant Sensitivity: {mean_sens*100:.2f}% ± {std_sens*100:.2f}%")
    print(f"  Malignant -> Benign Rate: {mean_m2b*100:.2f}% ± {std_m2b*100:.2f}%")
    print(f"  Normal Specificity: {mean_norm*100:.2f}% ± {std_norm*100:.2f}%")
    print(f"  Benign Specificity: {mean_ben*100:.2f}% ± {std_ben*100:.2f}%")
    print(f"  Macro-F1: {mean_mf1:.4f} ± {std_mf1:.4f}")
    print(f"  Subtypes: OS={mean_os*100:.1f}%, EW={mean_ew*100:.1f}%, CS={mean_cs*100:.1f}%")
    print(f"  Calibration: ECE={mean_ece:.4f}, Brier={mean_brier:.4f}")
    
    return {
        'candidate': name,
        'bacc_mean': mean_bacc, 'bacc_std': std_bacc,
        'sens_mean': mean_sens, 'sens_std': std_sens,
        'm2b_mean': mean_m2b, 'm2b_std': std_m2b,
        'mf1_mean': mean_mf1, 'mf1_std': std_mf1,
        'norm_mean': mean_norm, 'norm_std': std_norm,
        'ben_mean': mean_ben, 'ben_std': std_ben,
        'os_mean': mean_os, 'ew_mean': mean_ew, 'cs_mean': mean_cs,
        'ece_mean': mean_ece, 'brier_mean': mean_brier,
        'raw_df': df
    }

agg_cand_a = aggregate_cv(cv_cand_a, "Candidate A: CNN Cosine Margin Head")
agg_fus_lin = aggregate_cv(cv_fus_lin, "Candidate B1: Multimodal Fusion Linear Head")
agg_fus_cos = aggregate_cv(cv_fus_cos, "Candidate B2: Multimodal Fusion Cosine Margin Head")
agg_cnn_base = aggregate_cv(cv_cnn_base, "CNN Baseline: 128D Linear Head")
agg_rad_base = aggregate_cv(cv_rad_base, "Radiomics Baseline: 12D Linear Head")

# -------------------------------------------------------------
# 4. STATISTICAL COMPARISON (PAIRED DIFFERENCES)
# -------------------------------------------------------------
print("\n" + "=" * 80)
print("SECTION 3: STATISTICAL COMPARISON (PAIRED DIFFERENCES ACROSS FOLDS)")
print("=" * 80)

def compute_paired_stats(name_b, df_b, name_a, df_a):
    print(f"\nComparing {name_b} vs {name_a}:")
    metrics = ['mal_recall', 'mal_to_ben_rate', 'balanced_accuracy', 'macro_f1', 'norm_recall', 'ben_recall']
    paired_res = {}
    for m in metrics:
        diffs = df_b[m].values - df_a[m].values
        mean_diff = float(np.mean(diffs))
        std_diff = float(np.std(diffs, ddof=1))
        # 95% CI using Student's t distribution with df = 4
        t_crit = stats.t.ppf(0.975, df=len(diffs)-1)
        ci_low = mean_diff - t_crit * (std_diff / np.sqrt(len(diffs)))
        ci_high = mean_diff + t_crit * (std_diff / np.sqrt(len(diffs)))
        
        # Paired t-test
        t_stat, p_val = stats.ttest_rel(df_b[m].values, df_a[m].values)
        
        paired_res[m] = {
            'mean_diff': mean_diff, 'ci_95': (ci_low, ci_high),
            't_stat': float(t_stat), 'p_val': float(p_val)
        }
        sig_str = " (Significant at p < 0.05)" if p_val < 0.05 else " (Not statistically significant)"
        print(f"  Delta {m:20s}: {mean_diff*100:+.2f}% [95% CI: {ci_low*100:+.2f}%, {ci_high*100:+.2f}%], p = {p_val:.4f}{sig_str}")
    return paired_res

stats_b1_vs_a = compute_paired_stats("Candidate B1 (Fusion Linear)", agg_fus_lin['raw_df'], "Candidate A (CNN Cosine)", agg_cand_a['raw_df'])
stats_b2_vs_a = compute_paired_stats("Candidate B2 (Fusion Cosine)", agg_fus_cos['raw_df'], "Candidate A (CNN Cosine)", agg_cand_a['raw_df'])

# -------------------------------------------------------------
# 5. POST-HOC BLIND EXTERNAL ROBUSTNESS PROBES (N = 9)
# -------------------------------------------------------------
print("\n" + "=" * 80)
print("SECTION 4: POST-HOC BLIND EXTERNAL ROBUSTNESS CHECK (N = 9)")
print("=" * 80)

ext_data = np.load('outputs/accuracy_experiments/cache/features_ext_1280.npz')
X_ext_1280, y_ext_5c = ext_data['features'], ext_data['labels']
y_ext_3c = remap_5_to_3(y_ext_5c) # all 9 are malignant -> class 2

# For Candidate A:
with torch.no_grad():
    logits_ext_a = cand_a_model(torch.tensor(X_ext_1280, dtype=torch.float32).to(device))
    probs_ext_a = F.softmax(logits_ext_a, dim=1).cpu().numpy()
    preds_ext_a = np.argmax(probs_ext_a, axis=1)

ext_acc_a = float(np.mean(preds_ext_a == y_ext_3c))
ext_mal_rec_a = float(np.mean(preds_ext_a == 2))
ext_ew_rec_a = float(np.mean(preds_ext_a[y_ext_5c == 1] == 2))
ext_cs_rec_a = float(np.mean(preds_ext_a[y_ext_5c == 2] == 2))

print(f"Candidate A External Probes (N=9):")
print(f"  Overall Accuracy: {ext_acc_a*100:.1f}% ({int(np.sum(preds_ext_a == y_ext_3c))}/9)")
print(f"  Malignant Recall: {ext_mal_rec_a*100:.1f}%")
print(f"  Ewing Recall (N=4): {ext_ew_rec_a*100:.1f}% ({int(np.sum(preds_ext_a[y_ext_5c == 1] == 2))}/4)")
print(f"  Chondrosarcoma Recall (N=5): {ext_cs_rec_a*100:.1f}% ({int(np.sum(preds_ext_a[y_ext_5c == 2] == 2))}/5)")

def make_serializable(obj):
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (np.floating, float)):
        return float(obj)
    elif isinstance(obj, (np.integer, int)):
        return int(obj)
    elif isinstance(obj, dict):
        return {k: make_serializable(v) for k, v in obj.items() if k not in ('model', 'probs')}
    elif isinstance(obj, (list, tuple)):
        return [make_serializable(x) for x in obj]
    elif hasattr(obj, '__class__') and obj.__class__.__name__ in ('LinearHead', 'CosineMarginHead', 'Module'):
        return str(obj)
    return obj

comparison_summary = {
    'validation_cohort': {
        'candidate_a': val_res_cand_a,
        'candidate_b1_fusion_linear': val_res_fus_lin,
        'candidate_b2_fusion_cosine': val_res_fus_cos,
        'cnn_baseline': val_res_cnn,
        'radiomics_baseline': val_res_rad
    },
    'cross_validation_5fold': {
        'candidate_a': {k: v for k, v in agg_cand_a.items() if k != 'raw_df'},
        'candidate_b1_fusion_linear': {k: v for k, v in agg_fus_lin.items() if k != 'raw_df'},
        'candidate_b2_fusion_cosine': {k: v for k, v in agg_fus_cos.items() if k != 'raw_df'},
        'cnn_baseline': {k: v for k, v in agg_cnn_base.items() if k != 'raw_df'},
        'radiomics_baseline': {k: v for k, v in agg_rad_base.items() if k != 'raw_df'}
    },
    'statistical_paired_differences': {
        'b1_vs_a': stats_b1_vs_a,
        'b2_vs_a': stats_b2_vs_a
    },
    'external_robustness_n9': {
        'candidate_a': {
            'overall_acc': ext_acc_a, 'mal_recall': ext_mal_rec_a,
            'ew_recall': ext_ew_rec_a, 'cs_recall': ext_cs_rec_a
        }
    }
}

clean_summary = make_serializable(comparison_summary)

with open('outputs/3class_model/phase28_comparison_raw.json', 'w') as f:
    json.dump(clean_summary, f, indent=2)

print("\n[OK] Phase 28 benchmark completed. Raw data saved to outputs/3class_model/phase28_comparison_raw.json")
