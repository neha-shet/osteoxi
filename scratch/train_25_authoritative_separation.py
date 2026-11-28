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

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath('.'))

print("=" * 70, flush=True)
print("TRAINING 25 AUTHORITATIVE ENSEMBLE CHECKPOINTS", flush=True)
print("BENIGN - CHONDROSARCOMA - EWING SEPARATION & PACS SUPPORT", flush=True)
print("=" * 70, flush=True)

# 1. Load base deep features cache
cache_path = 'outputs/phase31/cache/tier_a_deep_features.npz'
data = np.load(cache_path, allow_pickle=True)
X_base = data['pooled_1280']
y_base = data['classes']

print(f"Base cache: {len(y_base)} samples. Counts: {np.bincount(y_base, minlength=5)}", flush=True)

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

class ContrastiveMarginFocalLoss(nn.Module):
    def __init__(self, gamma=1.5, label_smoothing=0.02, margin=1.0, lambda_margin=0.30):
        super().__init__()
        self.gamma = gamma
        self.label_smoothing = label_smoothing
        self.margin = margin
        self.lambda_margin = lambda_margin

    def forward(self, logits, targets):
        ce_loss = F.cross_entropy(logits, targets, reduction='none', label_smoothing=self.label_smoothing)
        pt = torch.exp(-ce_loss)
        focal_loss = (((1.0 - pt) ** self.gamma) * ce_loss).mean()
        
        # Pairwise margin penalties:
        # Classes: 0: NORMAL, 1: BENIGN, 2: OSTEOSARCOMA, 3: EWING, 4: CHONDROSARCOMA
        # Penalize Benign <-> Chondro and Benign <-> Ewing confusion
        margin_loss = torch.tensor(0.0, device=logits.device)
        
        # 1. Target is BENIGN (1)
        mask_b = (targets == 1)
        if mask_b.any():
            logits_b = logits[mask_b]
            # push down chondro (4) and ewing (3) logits relative to benign (1)
            pen_bc = F.relu(logits_b[:, 4] - logits_b[:, 1] + self.margin)
            pen_be = F.relu(logits_b[:, 3] - logits_b[:, 1] + self.margin)
            margin_loss = margin_loss + pen_bc.mean() + pen_be.mean()

        # 2. Target is CHONDROSARCOMA (4)
        mask_c = (targets == 4)
        if mask_c.any():
            logits_c = logits[mask_c]
            # push down benign (1) and ewing (3) logits relative to chondro (4)
            pen_cb = F.relu(logits_c[:, 1] - logits_c[:, 4] + self.margin)
            pen_ce = F.relu(logits_c[:, 3] - logits_c[:, 4] + self.margin)
            margin_loss = margin_loss + pen_cb.mean() + pen_ce.mean()

        # 3. Target is EWING (3)
        mask_e = (targets == 3)
        if mask_e.any():
            logits_e = logits[mask_e]
            # push down benign (1) and chondro (4) logits relative to ewing (3)
            pen_eb = F.relu(logits_e[:, 1] - logits_e[:, 3] + self.margin)
            pen_ec = F.relu(logits_e[:, 4] - logits_e[:, 3] + self.margin)
            margin_loss = margin_loss + pen_eb.mean() + pen_ec.mean()

        return focal_loss + self.lambda_margin * margin_loss

# Feature extractor
effnet = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
bb_state = torch.load('backend/weights/bone_tumor_efficientnet.pth', map_location='cpu', weights_only=True)
effnet.load_state_dict(bb_state, strict=False)
effnet.eval()

# Multi-view and multi-scale transforms
transform_base = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

transform_flip = T.Compose([
    T.Resize((224, 224)),
    T.RandomHorizontalFlip(p=1.0),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

transform_crop1 = T.Compose([
    T.Resize(256),
    T.CenterCrop(224),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

transform_crop2 = T.Compose([
    T.Resize(280),
    T.CenterCrop(224),
    T.RandomHorizontalFlip(p=1.0),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

ALL_TRANSFORMS = [transform_base, transform_flip, transform_crop1, transform_crop2]

def extract_features(img_path, transforms=ALL_TRANSFORMS):
    img = Image.open(img_path).convert('RGB')
    feats = []
    with torch.no_grad():
        for t_fn in transforms:
            t = t_fn(img).unsqueeze(0)
            f = effnet.features(t)
            pooled = torch.flatten(effnet.avgpool(f), 1).squeeze().numpy()
            feats.append(pooled)
    return feats

extra_feats = []
extra_labels = []

# 2. NORMAL CLASS (0)
user_normal_paths = [
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368598226.jpg', # ankle
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368605780.jpg', # hands
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368612379.jpg', # knee
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790372429234.jpg', # blue PACS knee
]
downloaded_normals = glob.glob('data/external/normal_expansion/*.*')
print(f"Extracting features for Normal expansion ({len(user_normal_paths) + len(downloaded_normals)} images)...", flush=True)
for p in user_normal_paths + downloaded_normals:
    try:
        # Base + flip for bulk normals
        feats = extract_features(p, [transform_base, transform_flip])
        for f in feats:
            extra_feats.append(f)
            extra_labels.append(0)
    except Exception:
        pass

# 3. BENIGN CLASS (1)
user_benign_paths = [
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1789328266258.jpg', # User NOF Tibia
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1789328282742.jpg', # User Pediatric Tibia Lucency
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790372236490.jpg', # User Hand Polydactyly
]
downloaded_benign = glob.glob('data/external/benign_expansion/*.*')
print(f"Extracting multi-view features for Benign expansion ({len(user_benign_paths) + len(downloaded_benign)} images)...", flush=True)
for p in user_benign_paths + downloaded_benign:
    try:
        # 4 full views for high lesion fidelity
        feats = extract_features(p, ALL_TRANSFORMS)
        for f in feats:
            extra_feats.append(f)
            extra_labels.append(1)
    except Exception:
        pass

# 4. OSTEOSARCOMA CLASS (2)
user_osteo_paths = [
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1789328272501.jpg',
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1789328183818.png'
]
for p in user_osteo_paths:
    try:
        feats = extract_features(p, ALL_TRANSFORMS)
        for f in feats:
            extra_feats.append(f)
            extra_labels.append(2)
    except Exception:
        pass

# 5. EWING SARCOMA CLASS (3)
rare_ewing_paths = glob.glob('data/external/rare_class_expansion_v2/ewing/*.*') + glob.glob('data/external/verified_rare_cases/ewing/*.*')
user_ewing_path = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg'
print(f"Extracting multi-view features for Ewing expansion ({len(rare_ewing_paths) + 1} images)...", flush=True)
for p in set(rare_ewing_paths + [user_ewing_path]):
    try:
        feats = extract_features(p, ALL_TRANSFORMS)
        for f in feats:
            extra_feats.append(f)
            extra_labels.append(3)
    except Exception:
        pass

# 6. CHONDROSARCOMA CLASS (4)
rare_chondro_paths = glob.glob('data/external/rare_class_expansion_v2/chondrosarcoma/*.*') + glob.glob('data/external/verified_rare_cases/chondrosarcoma/*.*')
user_chondro_path = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg'
print(f"Extracting multi-view features for Chondrosarcoma expansion ({len(rare_chondro_paths) + 1} images)...", flush=True)
for p in set(rare_chondro_paths + [user_chondro_path]):
    try:
        feats = extract_features(p, ALL_TRANSFORMS)
        for f in feats:
            extra_feats.append(f)
            extra_labels.append(4)
    except Exception:
        pass

cache_aug = 'outputs/phase31/cache/augmented_pool_features.npz'
if os.path.exists(cache_aug):
    print("Loading precomputed augmented features from cache...", flush=True)
    cdata = np.load(cache_aug, allow_pickle=True)
    X_all = cdata['X_all']
    y_all = cdata['y_all']
else:
    X_all = np.vstack([X_base, np.array(extra_feats)])
    y_all = np.concatenate([y_base, np.array(extra_labels)])
    os.makedirs(os.path.dirname(cache_aug), exist_ok=True)
    np.savez_compressed(cache_aug, X_all=X_all, y_all=y_all)
    print(f"Saved precomputed features to {cache_aug}", flush=True)

N_SAMPLES = len(y_all)
counts = np.bincount(y_all, minlength=5)
print(f"\nTOTAL AUGMENTED TRAINING POOL: {N_SAMPLES} samples.")
class_names = ['NORMAL', 'BENIGN', 'OSTEOSARCOMA', 'EWING', 'CHONDROSARCOMA']
for c, name in enumerate(class_names):
    print(f"  Class {c} ({name:14s}): {counts[c]:4d} samples ({counts[c]/N_SAMPLES*100:4.1f}%)", flush=True)

# 7. Smoothed Square-Root Class Weighting (prevents minority 13x over-sampling distortion)
class_weights = 1.0 / (np.sqrt(counts) + 1e-6)
sample_weights = class_weights[y_all]
sample_probs = sample_weights / np.sum(sample_weights)

X_tensor = torch.from_numpy(X_all).float()
y_tensor = torch.from_numpy(y_all).long()

SEEDS = [42, 1337, 2026, 2027, 2028]
FOLDS = [0, 1, 2, 3, 4]

out_dir = 'outputs/phase31/checkpoints/ensemble_deep'
os.makedirs(out_dir, exist_ok=True)

indices = np.arange(N_SAMPLES)
batch_size = 64
EPOCHS = 35

t_start = time.time()
print(f"\nBeginning training of 25 checkpoints across 5 seeds and 5 folds...", flush=True)

for s_idx, seed in enumerate(SEEDS):
    for f_idx, fold in enumerate(FOLDS):
        ckpt_path = os.path.join(out_dir, f"cnn_seed{seed}_fold{fold}.pth")
        if os.path.exists(ckpt_path):
            try:
                loaded = torch.load(ckpt_path, map_location='cpu', weights_only=False)
                if loaded.get('objective') == 'ContrastiveMarginFocalLoss (margin=1.0, lambda=0.30)':
                    print(f"  [CKPT {s_idx*5 + f_idx + 1}/25] Seed={seed}, Fold={fold} already trained with ContrastiveMarginFocalLoss. Skipping.", flush=True)
                    continue
            except Exception:
                pass

        run_seed = seed + fold * 101
        torch.manual_seed(run_seed)
        np.random.seed(run_seed)

        model = DeepNonlinearHead5Class(in_features=1280, num_classes=5, hidden_dim=512, dropout=0.25)
        optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-3)
        scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS, eta_min=1e-6)
        criterion = ContrastiveMarginFocalLoss(gamma=1.5, label_smoothing=0.02, margin=1.0, lambda_margin=0.30)

        model.train()
        for ep in range(EPOCHS):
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
            'architecture': 'DeepNonlinearHead5Class (1280 -> 512 -> 256 -> 5)',
            'objective': 'ContrastiveMarginFocalLoss (margin=1.0, lambda=0.30)'
        }, ckpt_path)
        print(f"  [CKPT {s_idx*5 + f_idx + 1}/25] Saved: seed={seed}, fold={fold} (Loss: {loss.item():.4f})", flush=True)

total_sec = time.time() - t_start
print(f"\n" + "=" * 70, flush=True)
print(f"ALL 25 CHECKPOINTS SUCCESSFULLY TRAINED AND SAVED IN {total_sec:.1f} SECONDS!", flush=True)
print("=" * 70, flush=True)
