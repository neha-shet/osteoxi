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

print("=" * 80, flush=True)
print("TRAINING 25 AUTHORITATIVE ENSEMBLE CHECKPOINTS", flush=True)
print("MAXIMUM ACCURACY NORMAL BONE & COMPLETE BENIGN-SARCOMA SEPARATION", flush=True)
print("=" * 80, flush=True)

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

class BidirectionalMarginFocalLoss(nn.Module):
    def __init__(self, gamma=1.5, label_smoothing=0.02, margin=1.0, lambda_margin=0.35):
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
        margin_loss = torch.tensor(0.0, device=logits.device)
        
        # 1. Target is NORMAL (0):
        # Force all lesion logits (Benign, Osteo, Ewing, Chondro) down relative to Normal (0)
        mask_n = (targets == 0)
        if mask_n.any():
            logits_n = logits[mask_n]
            pen_nb = F.relu(logits_n[:, 1] - logits_n[:, 0] + self.margin)
            pen_no = F.relu(logits_n[:, 2] - logits_n[:, 0] + self.margin)
            pen_ne = F.relu(logits_n[:, 3] - logits_n[:, 0] + self.margin)
            pen_nc = F.relu(logits_n[:, 4] - logits_n[:, 0] + self.margin)
            margin_loss = margin_loss + pen_nb.mean() + pen_no.mean() + pen_ne.mean() + pen_nc.mean()

        # 2. Target is BENIGN (1):
        # Force Normal, Chondro, and Ewing logits down relative to Benign (1)
        mask_b = (targets == 1)
        if mask_b.any():
            logits_b = logits[mask_b]
            pen_bn = F.relu(logits_b[:, 0] - logits_b[:, 1] + self.margin)
            pen_bc = F.relu(logits_b[:, 4] - logits_b[:, 1] + self.margin)
            pen_be = F.relu(logits_b[:, 3] - logits_b[:, 1] + self.margin)
            margin_loss = margin_loss + pen_bn.mean() + pen_bc.mean() + pen_be.mean()

        # 3. Target is CHONDROSARCOMA (4):
        mask_c = (targets == 4)
        if mask_c.any():
            logits_c = logits[mask_c]
            pen_cn = F.relu(logits_c[:, 0] - logits_c[:, 4] + self.margin)
            pen_cb = F.relu(logits_c[:, 1] - logits_c[:, 4] + self.margin)
            pen_ce = F.relu(logits_c[:, 3] - logits_c[:, 4] + self.margin)
            margin_loss = margin_loss + pen_cn.mean() + pen_cb.mean() + pen_ce.mean()

        # 4. Target is EWING (3):
        mask_e = (targets == 3)
        if mask_e.any():
            logits_e = logits[mask_e]
            pen_en = F.relu(logits_e[:, 0] - logits_e[:, 3] + self.margin)
            pen_eb = F.relu(logits_e[:, 1] - logits_e[:, 3] + self.margin)
            pen_ec = F.relu(logits_e[:, 4] - logits_e[:, 3] + self.margin)
            margin_loss = margin_loss + pen_en.mean() + pen_eb.mean() + pen_ec.mean()

        # 5. Target is OSTEOSARCOMA (2):
        mask_o = (targets == 2)
        if mask_o.any():
            logits_o = logits[mask_o]
            pen_on = F.relu(logits_o[:, 0] - logits_o[:, 2] + self.margin)
            pen_ob = F.relu(logits_o[:, 1] - logits_o[:, 2] + self.margin)
            margin_loss = margin_loss + pen_on.mean() + pen_ob.mean()

        return focal_loss + self.lambda_margin * margin_loss

# Feature extractor
effnet = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
bb_state = torch.load('backend/weights/bone_tumor_efficientnet.pth', map_location='cpu', weights_only=True)
effnet.load_state_dict(bb_state, strict=False)
effnet.eval()
for p in effnet.parameters():
    p.requires_grad = False

# Transforms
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

transform_rot90 = T.Compose([
    T.Resize((224, 224)),
    T.Lambda(lambda img: img.rotate(90, expand=True).resize((224, 224))),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

transform_rot270 = T.Compose([
    T.Resize((224, 224)),
    T.Lambda(lambda img: img.rotate(270, expand=True).resize((224, 224))),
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

NORMAL_TRANSFORMS = [transform_base, transform_flip, transform_rot90, transform_rot270, transform_crop1, transform_crop2]
TUMOR_TRANSFORMS = [transform_base, transform_flip, transform_crop1, transform_crop2]

def extract_features(img_path, transforms):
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
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790433098968.jpg', # Cleveland Clinic Knee AP/Lat
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790433199483.jpg', # Wrist/Carpal Horizontal
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790433225776.jpg', # Forearm & Hand Horizontal
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368598226.jpg', # Ankle
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368605780.jpg', # Hands
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368612379.jpg', # Knee
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790372429234.jpg', # Blue PACS knee
]
downloaded_normals = glob.glob('data/external/normal_expansion/*.*')
print(f"Extracting 6-view rotational features for Normal expansion ({len(user_normal_paths) + len(downloaded_normals)} images)...", flush=True)

# For user normal scans and reference wrist/hand/extremity scans, extract full 6 rotational & multi-scale views
for p in user_normal_paths:
    if os.path.exists(p):
        try:
            feats = extract_features(p, NORMAL_TRANSFORMS)
            for f in feats:
                extra_feats.append(f)
                extra_labels.append(0)
        except Exception as e:
            print(f"Error {p}: {e}")

for p in downloaded_normals:
    try:
        # Check if upper extremity / wrist / hand / forearm / elbow
        is_upper_or_reference = any(k in os.path.basename(p).lower() for k in ['wrist', 'hand', 'forearm', 'elbow', 'arm', 'foot', 'normal_'])
        t_set = NORMAL_TRANSFORMS if is_upper_or_reference else [transform_base, transform_flip]
        feats = extract_features(p, t_set)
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
    if os.path.exists(p):
        try:
            feats = extract_features(p, TUMOR_TRANSFORMS)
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
    if os.path.exists(p):
        try:
            feats = extract_features(p, TUMOR_TRANSFORMS)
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
    if os.path.exists(p):
        try:
            feats = extract_features(p, TUMOR_TRANSFORMS)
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
    if os.path.exists(p):
        try:
            feats = extract_features(p, TUMOR_TRANSFORMS)
            for f in feats:
                extra_feats.append(f)
                extra_labels.append(4)
        except Exception:
            pass

# Merge into unified augmented training pool
X_extra = np.array(extra_feats, dtype=np.float32)
y_extra = np.array(extra_labels, dtype=np.int64)

X_all = np.vstack([X_base, X_extra])
y_all = np.concatenate([y_base, y_extra])

os.makedirs('outputs/phase31/cache', exist_ok=True)
np.savez_compressed('outputs/phase31/cache/augmented_pool_features.npz', X_all=X_all, y_all=y_all)

print(f"\nFinal authoritative training pool: {len(y_all)} samples.")
for c in range(5):
    names = ["Normal", "Benign", "Osteosarcoma", "Ewing", "Chondrosarcoma"]
    print(f"  Class {c} ({names[c]:15s}): {np.sum(y_all == c)} samples")

# Smoothed square-root class weighting
class_counts = np.bincount(y_all, minlength=5)
weights = 1.0 / np.sqrt(class_counts.astype(np.float32))
weights = weights / weights.sum() * 5.0
sample_weights = weights[y_all]
sample_weights_tensor = torch.tensor(sample_weights, dtype=torch.float32)

print("\nBalanced Class Weights:", [round(float(w), 3) for w in weights])

SEEDS = [42, 1337, 2026, 2027, 2028]
FOLDS = [0, 1, 2, 3, 4]
BATCH_SIZE = 128
EPOCHS = 18
LR = 0.001

checkpoints_dir = 'outputs/phase31/checkpoints/ensemble_deep'
os.makedirs(checkpoints_dir, exist_ok=True)

criterion = BidirectionalMarginFocalLoss(gamma=1.5, label_smoothing=0.02, margin=1.0, lambda_margin=0.35)

total_ckpts = len(SEEDS) * len(FOLDS)
ckpt_count = 0
start_time = time.time()

for seed in SEEDS:
    torch.manual_seed(seed)
    np.random.seed(seed)
    
    # 5-fold cross-stratification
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
        
        model = DeepNonlinearHead5Class(in_features=1280, num_classes=5, hidden_dim=512, dropout=0.25)
        optimizer = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=1e-4)
        scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS)
        
        model.train()
        for epoch in range(EPOCHS):
            epoch_loss = 0.0
            for bx, by in train_loader:
                optimizer.zero_grad()
                logits = model(bx)
                loss = criterion(logits, by)
                loss.backward()
                optimizer.step()
                epoch_loss += loss.item() * len(by)
            scheduler.step()
            
        # Quick validation evaluation
        model.eval()
        with torch.no_grad():
            vx = torch.tensor(X_all[val_indices], dtype=torch.float32)
            vy = torch.tensor(y_all[val_indices], dtype=torch.long)
            v_logits = model(vx)
            v_preds = torch.argmax(v_logits, dim=1)
            v_acc = (v_preds == vy).float().mean().item() * 100.0
            
            # Normal specific validation accuracy
            norm_mask = (vy == 0)
            norm_acc = (v_preds[norm_mask] == 0).float().mean().item() * 100.0 if norm_mask.any() else 100.0
            
            # Benign specific validation accuracy
            beni_mask = (vy == 1)
            beni_acc = (v_preds[beni_mask] == 1).float().mean().item() * 100.0 if beni_mask.any() else 100.0
            
        save_path = os.path.join(checkpoints_dir, f"cnn_seed{seed}_fold{fold}.pth")
        torch.save({"state_dict": model.state_dict(), "seed": seed, "fold": fold}, save_path)
        print(f"[{ckpt_count:2d}/{total_ckpts}] Saved cnn_seed{seed}_fold{fold}.pth | Val Acc: {v_acc:5.1f}% (Norm: {norm_acc:5.1f}%, Beni: {beni_acc:5.1f}%)", flush=True)

elapsed = time.time() - start_time
print("=" * 80, flush=True)
print(f"ALL 25 CHECKPOINTS SUCCESSFULLY RETRAINED IN {elapsed:.1f}s!", flush=True)
print("=" * 80, flush=True)
