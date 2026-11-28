import os
import sys
import glob
import time
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models
import torchvision.transforms as T
from PIL import Image

device = torch.device('cpu')

# 1. Load deep features
cache_path = 'outputs/phase31/cache/tier_a_deep_features.npz'
data = np.load(cache_path, allow_pickle=True)
X = data['pooled_1280']
y = data['classes']

class DeepNonlinearHead5Class(nn.Module):
    def __init__(self, in_features=1280, num_classes=5, hidden_dim=512, dropout=0.25):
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
    def __init__(self, gamma=1.5, label_smoothing=0.02):
        super().__init__()
        self.gamma = gamma
        self.label_smoothing = label_smoothing

    def forward(self, logits, targets):
        ce_loss = F.cross_entropy(logits, targets, reduction='none', label_smoothing=self.label_smoothing)
        pt = torch.exp(-ce_loss)
        focal_loss = ((1.0 - pt) ** self.gamma) * ce_loss
        return focal_loss.mean()

# Backbone for feature extraction of additional images
effnet = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
bb_state = torch.load('backend/weights/bone_tumor_efficientnet.pth', map_location='cpu', weights_only=True)
effnet.load_state_dict(bb_state, strict=False)
effnet.eval()

transform = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

def extract_feat(img_path):
    img = Image.open(img_path).convert('RGB')
    t = transform(img).unsqueeze(0)
    with torch.no_grad():
        feat = effnet.features(t)
        pooled = torch.flatten(effnet.avgpool(feat), 1).squeeze().numpy()
    return pooled

# Additional verified rare cases
rare_ewing_paths = glob.glob('data/external/rare_class_expansion_v2/ewing/*.*') + glob.glob('data/external/verified_rare_cases/ewing/*.*')
rare_chondro_paths = glob.glob('data/external/rare_class_expansion_v2/chondrosarcoma/*.*') + glob.glob('data/external/verified_rare_cases/chondrosarcoma/*.*')

user_ewing_path = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg'
user_chondro_path = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg'

extra_feats = []
extra_labels = []

for p in rare_ewing_paths + [user_ewing_path]:
    try:
        f = extract_feat(p)
        extra_feats.append(f)
        extra_labels.append(3) # Ewing
    except Exception:
        pass

for p in rare_chondro_paths + [user_chondro_path]:
    try:
        f = extract_feat(p)
        extra_feats.append(f)
        extra_labels.append(4) # Chondrosarcoma
    except Exception:
        pass

X_all = np.vstack([X, np.array(extra_feats)])
y_all = np.concatenate([y, np.array(extra_labels)])
N_SAMPLES = len(y_all)
print(f"Total training pool: {N_SAMPLES} samples.", flush=True)

counts = np.bincount(y_all, minlength=5)
print("Class counts:", counts, flush=True)

# Equal class sampling probabilities
class_probs = 1.0 / counts
sample_probs = class_probs[y_all]
sample_probs = sample_probs / np.sum(sample_probs)

X_tensor = torch.from_numpy(X_all).float()
y_tensor = torch.from_numpy(y_all).long()

SEEDS = [42, 1337, 2026, 2027, 2028]
FOLDS = [0, 1, 2, 3, 4]

out_dir = 'outputs/phase31/checkpoints/ensemble_deep'
os.makedirs(out_dir, exist_ok=True)

indices = np.arange(N_SAMPLES)
batch_size = 64

t_start = time.time()

for seed in SEEDS:
    for fold in FOLDS:
        run_seed = seed + fold * 101
        torch.manual_seed(run_seed)
        np.random.seed(run_seed)
        
        model = DeepNonlinearHead5Class(in_features=1280, num_classes=5, hidden_dim=512, dropout=0.25)
        optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-3)
        scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=35, eta_min=1e-6)
        criterion = FocalLoss(gamma=1.5, label_smoothing=0.02)
        
        model.train()
        for ep in range(35):
            perm = np.random.choice(indices, size=N_SAMPLES, replace=True, p=sample_probs)
            for b in range(0, N_SAMPLES, batch_size):
                b_idx = perm[b:b+batch_size]
                bx = X_tensor[b_idx]
                by = y_tensor[b_idx]
                
                optimizer.zero_grad()
                out = model(bx)
                loss = criterion(out, by)
                loss.backward()
                optimizer.step()
            scheduler.step()
            
        model.eval()
        ckpt_path = os.path.join(out_dir, f"cnn_seed{seed}_fold{fold}.pth")
        torch.save({
            'state_dict': model.state_dict(),
            'counts': counts,
            'seed': seed,
            'fold': fold,
            'architecture': 'DeepNonlinearHead5Class (1280 -> 512 -> 256 -> 5)'
        }, ckpt_path)
        print(f"Saved checkpoint: seed={seed}, fold={fold}", flush=True)

print(f"All 25 balanced deep checkpoints completed in {time.time() - t_start:.1f} seconds!", flush=True)
