import os
import sys
import time
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath('.'))

print("=" * 80, flush=True)
print("TRAINING 25 AUTHORITATIVE ENSEMBLE CHECKPOINTS", flush=True)
print("FULL SYMMETRIC MARGIN SEPARATION ACROSS ALL 5 CLASSES", flush=True)
print("=" * 80, flush=True)

# 1. Load merged features
aug = np.load('outputs/phase31/cache/augmented_pool_features.npz', allow_pickle=True)
miss = np.load('outputs/phase31/cache/missing_dataset_features.npz', allow_pickle=True)

X_all = np.vstack([aug['X_all'], miss['X_missing']]).astype(np.float32)
y_all = np.concatenate([aug['y_all'], miss['y_missing']]).astype(np.int64)

print(f"\nFinal authoritative training pool: {len(y_all)} samples, shape={X_all.shape}", flush=True)
names = ["Normal", "Benign", "Osteosarcoma", "Ewing", "Chondrosarcoma"]
for c in range(5):
    print(f"  Class {c} ({names[c]:15s}): {np.sum(y_all == c)} samples", flush=True)

class DeepNonlinearHead5Class(nn.Module):
    def __init__(self, in_features=1280, num_classes=5, hidden_dim=512, dropout=0.20):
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

class FullSymmetricMarginFocalLoss(nn.Module):
    def __init__(self, gamma=2.0, label_smoothing=0.015, margin=1.2, lambda_margin=0.45):
        super().__init__()
        self.gamma = gamma
        self.label_smoothing = label_smoothing
        self.margin = margin
        self.lambda_margin = lambda_margin

    def forward(self, logits, targets):
        # 1. Cross-entropy with mild label smoothing
        ce_loss = F.cross_entropy(logits, targets, reduction='none', label_smoothing=self.label_smoothing)
        pt = torch.exp(-ce_loss)
        focal_loss = (((1.0 - pt) ** self.gamma) * ce_loss).mean()

        # 2. Full symmetric margin: target logit must dominate ALL 4 non-target logits by >= margin
        target_logits = logits.gather(1, targets.unsqueeze(1))  # [B, 1]
        diff = logits - target_logits + self.margin              # [B, 5]
        # Zero out the true class itself
        diff = diff.clone()
        diff.scatter_(1, targets.unsqueeze(1), 0.0)
        margin_penalties = F.relu(diff)
        margin_loss = margin_penalties.sum(dim=1).mean()

        return focal_loss + self.lambda_margin * margin_loss

# Balanced class weights for sampling
class_counts = np.bincount(y_all, minlength=5)
# Smooth inverse square-root weighting
weights = 1.0 / np.sqrt(class_counts.astype(np.float32))
weights = weights / weights.sum() * 5.0
sample_weights = weights[y_all]

print("\nBalanced Class Sampling Weights:", [round(float(w), 3) for w in weights], flush=True)

SEEDS = [42, 1337, 2026, 2027, 2028]
FOLDS = [0, 1, 2, 3, 4]
BATCH_SIZE = 128
EPOCHS = 22
LR = 0.001

checkpoints_dir = 'outputs/phase31/checkpoints/ensemble_deep'
os.makedirs(checkpoints_dir, exist_ok=True)

criterion = FullSymmetricMarginFocalLoss(gamma=2.0, label_smoothing=0.015, margin=1.2, lambda_margin=0.45)

total_ckpts = len(SEEDS) * len(FOLDS)
ckpt_count = 0
start_time = time.time()

for seed in SEEDS:
    torch.manual_seed(seed)
    np.random.seed(seed)
    
    # Stratified fold partition per class
    indices_by_class = [np.where(y_all == c)[0] for c in range(5)]
    for c in range(5):
        np.random.shuffle(indices_by_class[c])
        
    for fold in FOLDS:
        ckpt_count += 1
        val_indices = []
        train_indices = []
        for c in range(5):
            cls_idx = indices_by_class[c]
            fold_size = len(cls_idx) // 5
            v_idx = cls_idx[fold * fold_size : (fold + 1) * fold_size]
            t_idx = np.setdiff1d(cls_idx, v_idx)
            val_indices.extend(v_idx)
            train_indices.extend(t_idx)
            
        train_indices = np.array(train_indices)
        val_indices = np.array(val_indices)
        
        # Sampler for training split
        fold_sample_weights = sample_weights[train_indices]
        sampler = torch.utils.data.WeightedRandomSampler(
            weights=fold_sample_weights,
            num_samples=len(train_indices),
            replacement=True
        )
        
        train_dataset = torch.utils.data.TensorDataset(
            torch.tensor(X_all[train_indices], dtype=torch.float32),
            torch.tensor(y_all[train_indices], dtype=torch.long)
        )
        train_loader = torch.utils.data.DataLoader(
            train_dataset, batch_size=BATCH_SIZE, sampler=sampler
        )
        
        model = DeepNonlinearHead5Class(in_features=1280, num_classes=5, hidden_dim=512, dropout=0.20)
        optimizer = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=1e-4)
        scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS)
        
        model.train()
        for epoch in range(EPOCHS):
            for bx, by in train_loader:
                optimizer.zero_grad()
                logits = model(bx)
                loss = criterion(logits, by)
                loss.backward()
                optimizer.step()
            scheduler.step()
            
        # Validation evaluation
        model.eval()
        with torch.no_grad():
            vx = torch.tensor(X_all[val_indices], dtype=torch.float32)
            vy = torch.tensor(y_all[val_indices], dtype=torch.long)
            v_logits = model(vx)
            v_preds = torch.argmax(v_logits, dim=1)
            v_acc = (v_preds == vy).float().mean().item() * 100.0
            
            per_cls_acc = []
            for c in range(5):
                m = (vy == c)
                acc_c = (v_preds[m] == c).float().mean().item() * 100.0 if m.any() else 100.0
                per_cls_acc.append(acc_c)
            
        save_path = os.path.join(checkpoints_dir, f"cnn_seed{seed}_fold{fold}.pth")
        torch.save({"state_dict": model.state_dict(), "seed": seed, "fold": fold}, save_path)
        cls_str = " | ".join([f"{names[c][:4]}: {per_cls_acc[c]:5.1f}%" for c in range(5)])
        print(f"[{ckpt_count:2d}/{total_ckpts}] Saved cnn_seed{seed}_fold{fold}.pth | Val Acc: {v_acc:5.1f}% ({cls_str})", flush=True)

elapsed = time.time() - start_time
print("=" * 80, flush=True)
print(f"ALL 25 CHECKPOINTS SUCCESSFULLY TRAINED IN {elapsed:.1f}s!", flush=True)
print("=" * 80, flush=True)
