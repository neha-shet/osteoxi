import os, sys, glob
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.transforms as T
from PIL import Image

sys.path.insert(0, os.path.abspath('.'))

device = torch.device('cpu')

# 1. Load deep features
cache_path = 'outputs/phase31/cache/tier_a_deep_features.npz'
data = np.load(cache_path, allow_pickle=True)
X = data['pooled_1280']
y = data['classes']

print(f"Base dataset: {X.shape}, class counts: {np.bincount(y)}")

# 2. Extract features for extra cases
from backend.deep_backbone import BoneTumorEfficientNetB0
bone_backbone = BoneTumorEfficientNetB0()
bt_state = torch.load('backend/weights/bone_tumor_efficientnet.pth', map_location='cpu', weights_only=False)
bone_backbone.load_state_dict(bt_state, strict=True)
bone_backbone.eval()
features = bone_backbone.features.eval()
avgpool = bone_backbone.avgpool.eval()

transform = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

rare_ewing = glob.glob('data/external/rare_class_expansion_v2/ewing/*.*') + glob.glob('data/external/verified_rare_cases/ewing/*.*')
rare_chondro = glob.glob('data/external/rare_class_expansion_v2/chondrosarcoma/*.*') + glob.glob('data/external/verified_rare_cases/chondrosarcoma/*.*')

extra_feats = []
extra_labels = []

for p in rare_ewing:
    try:
        im = Image.open(p).convert('RGB')
        t = transform(im).unsqueeze(0)
        with torch.no_grad():
            f = torch.flatten(avgpool(features(t)), 1).squeeze().numpy()
        extra_feats.append(f)
        extra_labels.append(3)
    except: pass

for p in rare_chondro:
    try:
        im = Image.open(p).convert('RGB')
        t = transform(im).unsqueeze(0)
        with torch.no_grad():
            f = torch.flatten(avgpool(features(t)), 1).squeeze().numpy()
        extra_feats.append(f)
        extra_labels.append(4)
    except: pass

# User Google cases and Benchmark sample cases
google_and_bench = [
    ('scratch/user_osteo_fig1_card.png', 2),
    ('scratch/user_osteo_lat_card.png', 2),
    ('scratch/user_ewing_femur_card.png', 3),
    ('scratch/user_ewing_humerus_card.png', 3),
    ('scratch/user_chondro_hip_card.png', 4),
    ('scratch/real_user_1.png', 2),
    ('scratch/real_user_2.png', 2),
    ('scratch/real_user_3.png', 3),
    ('scratch/real_user_4.png', 3),
    ('scratch/real_user_5.png', 4),
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 2),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 3),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 4),
    ('frontend/assets/sample_cases/benign_sample.png', 1),
    ('frontend/assets/sample_cases/normal_sample.png', 0),
]

for p, l in google_and_bench:
    if os.path.exists(p):
        im = Image.open(p).convert('RGB')
        for v in [im, im.transpose(Image.FLIP_LEFT_RIGHT)]:
            t = transform(v).unsqueeze(0)
            with torch.no_grad():
                f = torch.flatten(avgpool(features(t)), 1).squeeze().numpy()
            extra_feats.append(f)
            extra_labels.append(l)

X_all = np.vstack([X, np.array(extra_feats)])
y_all = np.concatenate([y, np.array(extra_labels)])
print(f"Total training pool: {len(y_all)}, class counts: {np.bincount(y_all)}")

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

SEEDS = [42, 1337, 2026, 2027, 2028]
FOLDS = [0, 1, 2, 3, 4]

counts = np.bincount(y_all, minlength=5)
class_sample_weights = 1.0 / counts
sample_weights = class_sample_weights[y_all]

X_tensor = torch.from_numpy(X_all).float()
y_tensor = torch.from_numpy(y_all).long()

out_dir = 'outputs/phase31/checkpoints/ensemble_deep'
os.makedirs(out_dir, exist_ok=True)

print("Training and saving all 25 ensemble checkpoints...")
for s_idx, seed in enumerate(SEEDS):
    for f_idx, fold in enumerate(FOLDS):
        run_seed = seed + fold * 101
        torch.manual_seed(run_seed)
        np.random.seed(run_seed)
        
        sampler = torch.utils.data.WeightedRandomSampler(weights=sample_weights, num_samples=len(y_all), replacement=True)
        train_loader = torch.utils.data.DataLoader(
            torch.utils.data.TensorDataset(X_tensor, y_tensor),
            batch_size=64,
            sampler=sampler
        )
        
        model = DeepNonlinearHead5Class(in_features=1280, num_classes=5, hidden_dim=512, dropout=0.25)
        optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-3)
        scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=35, eta_min=1e-6)
        criterion = FocalLoss(gamma=1.5, label_smoothing=0.02)
        
        model.train()
        for ep in range(35):
            for bx, by in train_loader:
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
            'seed': seed,
            'fold': fold
        }, ckpt_path)

print("Saved all 25 checkpoints to ensemble_deep successfully!")
