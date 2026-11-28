import os
import sys
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import TensorDataset, DataLoader, WeightedRandomSampler
from sklearn.metrics import classification_report, balanced_accuracy_score, confusion_matrix

# Load tier_a deep features
cache_path = 'outputs/phase31/cache/tier_a_deep_features.npz'
data = np.load(cache_path, allow_pickle=True)
X = data['pooled_1280']
y = data['classes']
folds = data['folds']

print(f"Loaded {X.shape[0]} samples with 1280 features.")
for i in range(5):
    print(f"Class {i}: {np.sum(y == i)}")

class DeepNonlinearHead5Class(nn.Module):
    def __init__(self, in_features=1280, num_classes=5, hidden_dim=512, dropout=0.3):
        super().__init__()
        self.block1 = nn.Sequential(
            nn.Linear(in_features, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.GELU(),
            nn.Dropout(dropout)
        )
        self.block2 = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.LayerNorm(hidden_dim // 2),
            nn.GELU(),
            nn.Dropout(dropout * 0.5)
        )
        self.classifier = nn.Linear(hidden_dim // 2, num_classes)

    def forward(self, x):
        h = self.block1(x)
        h = self.block2(h)
        return self.classifier(h)

class FocalLoss(nn.Module):
    def __init__(self, alpha=None, gamma=2.0, label_smoothing=0.03):
        super().__init__()
        self.alpha = alpha
        self.gamma = gamma
        self.label_smoothing = label_smoothing

    def forward(self, logits, targets):
        ce_loss = F.cross_entropy(logits, targets, reduction='none', label_smoothing=self.label_smoothing)
        pt = torch.exp(-ce_loss)
        focal_loss = ((1 - pt) ** self.gamma) * ce_loss
        
        if self.alpha is not None:
            alpha_t = self.alpha[targets]
            focal_loss = alpha_t * focal_loss
            
        return focal_loss.mean()

# Cross-Validation over all 5 folds
all_val_preds = np.zeros(len(y), dtype=np.int64)
all_val_probs = np.zeros((len(y), 5), dtype=np.float32)

torch.manual_seed(42)
np.random.seed(42)

for f in range(5):
    train_mask = (folds != f)
    val_mask = (folds == f)
    val_indices = np.where(val_mask)[0]
    
    X_tr = torch.from_numpy(X[train_mask]).float()
    y_tr = torch.from_numpy(y[train_mask]).long()
    X_va = torch.from_numpy(X[val_mask]).float()
    y_va = y[val_mask]
    
    # Class weights for focal loss
    counts = np.bincount(y[train_mask], minlength=5)
    total = len(y_tr)
    weights = np.sqrt(total / (5.0 * np.maximum(counts, 1)))
    weights = weights / weights.mean()
    weights_t = torch.from_numpy(weights).float()
    
    # Sampler
    sample_weights = weights[y[train_mask]]
    sampler = WeightedRandomSampler(weights=sample_weights, num_samples=len(y_tr), replacement=True)
    
    train_loader = DataLoader(TensorDataset(X_tr, y_tr), batch_size=64, sampler=sampler)
    
    model = DeepNonlinearHead5Class(in_features=1280, num_classes=5, hidden_dim=512, dropout=0.3)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-3)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=30, eta_min=1e-6)
    criterion = FocalLoss(alpha=weights_t, gamma=1.5, label_smoothing=0.03)
    
    model.train()
    for ep in range(30):
        for bx, by in train_loader:
            optimizer.zero_grad()
            out = model(bx)
            loss = criterion(out, by)
            loss.backward()
            optimizer.step()
        scheduler.step()
        
    model.eval()
    with torch.no_grad():
        val_logits = model(X_va)
        val_probs = F.softmax(val_logits, dim=-1).numpy()
        val_preds = np.argmax(val_probs, axis=1)
        
    all_val_probs[val_indices] = val_probs
    all_val_preds[val_indices] = val_preds

CLASS_NAMES = ['NORMAL', 'BENIGN', 'OSTEOSARCOMA', 'EWING', 'CHONDROSARCOMA']
print("\n=== Deep Non-linear MLP Cross-Validation Results ===")
print(classification_report(y, all_val_preds, target_names=CLASS_NAMES, digits=4))
bacc = balanced_accuracy_score(y, all_val_preds)
print(f"Overall Balanced Accuracy: {bacc*100:.2f}%")
