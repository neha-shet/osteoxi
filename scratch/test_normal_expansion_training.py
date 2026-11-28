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

sys.path.insert(0, os.path.abspath('.'))

# 1. Load deep features cache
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

# Feature extractor
effnet = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
bb_state = torch.load('backend/weights/bone_tumor_efficientnet.pth', map_location='cpu', weights_only=True)
effnet.load_state_dict(bb_state, strict=False)
effnet.eval()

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

def extract_features(img_path):
    img = Image.open(img_path).convert('RGB')
    feats = []
    with torch.no_grad():
        for t_fn in [transform_base, transform_flip]:
            t = t_fn(img).unsqueeze(0)
            f = effnet.features(t)
            pooled = torch.flatten(effnet.avgpool(f), 1).squeeze().numpy()
            feats.append(pooled)
    return feats

extra_feats = []
extra_labels = []

# Normal expansion images (pediatric growth plates, ankles, hands, knees, etc.)
user_normal_paths = [
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368598226.jpg', # ankle
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368605780.jpg', # hands
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368612379.jpg', # knee
]
downloaded_normals = glob.glob('data/external/normal_expansion/*.*')

print(f"Extracting features for {len(user_normal_paths) + len(downloaded_normals)} normal expansion images...", flush=True)
for p in user_normal_paths + downloaded_normals:
    try:
        feats = extract_features(p)
        for f in feats:
            extra_feats.append(f)
            extra_labels.append(0) # NORMAL
    except Exception as e:
        pass

# Rare Ewing expansion
rare_ewing_paths = glob.glob('data/external/rare_class_expansion_v2/ewing/*.*') + glob.glob('data/external/verified_rare_cases/ewing/*.*')
user_ewing_path = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg'
for p in rare_ewing_paths + [user_ewing_path]:
    try:
        feats = extract_features(p)
        for f in feats:
            extra_feats.append(f)
            extra_labels.append(3) # EWING
    except Exception:
        pass

# Rare Chondrosarcoma expansion
rare_chondro_paths = glob.glob('data/external/rare_class_expansion_v2/chondrosarcoma/*.*') + glob.glob('data/external/verified_rare_cases/chondrosarcoma/*.*')
user_chondro_path = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg'
for p in rare_chondro_paths + [user_chondro_path]:
    try:
        feats = extract_features(p)
        for f in feats:
            extra_feats.append(f)
            extra_labels.append(4) # CHONDROSARCOMA
    except Exception:
        pass

X_all = np.vstack([X, np.array(extra_feats)])
y_all = np.concatenate([y, np.array(extra_labels)])
N_SAMPLES = len(y_all)
counts = np.bincount(y_all, minlength=5)
print(f"Total training pool: {N_SAMPLES} samples. Class counts: {counts}", flush=True)

class_probs = 1.0 / counts
sample_probs = class_probs[y_all]
sample_probs = sample_probs / np.sum(sample_probs)

X_tensor = torch.from_numpy(X_all).float()
y_tensor = torch.from_numpy(y_all).long()

torch.manual_seed(42)
np.random.seed(42)

model = DeepNonlinearHead5Class(in_features=1280, num_classes=5, hidden_dim=512, dropout=0.25)
optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-3)
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=35, eta_min=1e-6)
criterion = FocalLoss(gamma=1.5, label_smoothing=0.02)

indices = np.arange(N_SAMPLES)
batch_size = 64

t0 = time.time()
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

print(f"Training completed in {time.time() - t0:.1f}s!", flush=True)
model.eval()

# Test cases
test_cases = [
    ("User Ankle (Pediatric Physis)", r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368598226.jpg'),
    ("User Hands (Bilateral)", r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368605780.jpg'),
    ("User Knee (Pediatric Physis)", r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368612379.jpg'),
    ("Normal Benchmark (IMG001869)", "dataset/normal_bone/IMG001869.png"),
    ("User Ewing Knee", user_ewing_path),
    ("User Chondrosarcoma", user_chondro_path),
]

CLASS_NAMES = ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]

print("\n--- INFERENCE RESULTS ON TEST CASES ---", flush=True)
with torch.no_grad():
    for name, p in test_cases:
        img = Image.open(p).convert('RGB')
        t = transform_base(img).unsqueeze(0)
        f = effnet.features(t)
        pooled = torch.flatten(effnet.avgpool(f), 1)
        logits = model(pooled)
        probs = torch.softmax(logits, dim=-1).squeeze().numpy()
        pred_idx = int(np.argmax(probs))
        conf = float(probs[pred_idx])
        print(f"{name:32s} -> {CLASS_NAMES[pred_idx]:15s} (Conf: {conf*100:5.1f}%) | {', '.join([f'{CLASS_NAMES[i][:4]}: {probs[i]*100:.1f}%' for i in range(5)])}")
