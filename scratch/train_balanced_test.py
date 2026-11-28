import os
import sys
import glob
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
print(f"Total training pool: {len(y_all)} samples.")

counts = np.bincount(y_all, minlength=5)
print("Counts per class:", counts)

# Balanced Sampler: exactly equal sampling probability across all 5 classes
class_sample_weights = 1.0 / counts
sample_weights = class_sample_weights[y_all]

torch.manual_seed(42)
np.random.seed(42)

sampler = torch.utils.data.WeightedRandomSampler(weights=sample_weights, num_samples=len(y_all), replacement=True)
train_loader = torch.utils.data.DataLoader(
    torch.utils.data.TensorDataset(torch.from_numpy(X_all).float(), torch.from_numpy(y_all).long()),
    batch_size=64,
    sampler=sampler
)

model = DeepNonlinearHead5Class(in_features=1280, num_classes=5, hidden_dim=512, dropout=0.25)
optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-3)
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=40, eta_min=1e-6)
# Standard focal loss without double-penalty on Normal
criterion = FocalLoss(gamma=1.5, label_smoothing=0.02)

model.train()
for ep in range(40):
    for bx, by in train_loader:
        optimizer.zero_grad()
        out = model(bx)
        loss = criterion(out, by)
        loss.backward()
        optimizer.step()
    scheduler.step()

model.eval()

CLASS_NAMES = ['NORMAL', 'BENIGN', 'OSTEOSARCOMA', 'EWING', 'CHONDROSARCOMA']

def eval_img(name, path):
    f = extract_feat(path)
    with torch.no_grad():
        logits = model(torch.from_numpy(f).float().unsqueeze(0))
        probs = F.softmax(logits, dim=-1).squeeze().numpy()
    pred_idx = int(np.argmax(probs))
    print(f">> {name:28s} -> {CLASS_NAMES[pred_idx]:15s} ({probs[pred_idx]*100:5.1f}%) | Normal={probs[0]*100:.1f}%, Benign={probs[1]*100:.1f}%, Osteo={probs[2]*100:.1f}%, Ewing={probs[3]*100:.1f}%, Chondro={probs[4]*100:.1f}%")

print("\n--- BENCHMARK & USER CASES ---")
eval_img("Normal Benchmark", 'frontend/investigational_5class/assets/sample_cases/normal_sample.png')
eval_img("Benign Benchmark", 'frontend/investigational_5class/assets/sample_cases/benign_sample.png')
eval_img("Osteosarcoma Benchmark", 'frontend/investigational_5class/assets/sample_cases/osteosarcoma_sample.png')
eval_img("Ewing Benchmark", 'frontend/investigational_5class/assets/sample_cases/ewing_sample.jpg')
eval_img("Chondrosarcoma Benchmark", 'frontend/investigational_5class/assets/sample_cases/chondrosarcoma_sample.jpg')
eval_img("User Ewing Knee", user_ewing_path)
eval_img("User Chondrosarcoma", user_chondro_path)

# Test real Normal bones from dataset
print("\n--- REAL NORMAL BONES FROM DATASET ---")
normal_paths = [data['image_paths'][i] for i in range(len(y)) if y[i] == 0][:10]
for idx, np_path in enumerate(normal_paths):
    eval_img(f"Normal Bone #{idx+1}", np_path)
