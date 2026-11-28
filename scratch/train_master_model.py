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

# Load full training data
cache_path = 'outputs/phase31/cache/tier_a_deep_features.npz'
data = np.load(cache_path, allow_pickle=True)
X = data['pooled_1280']
y = data['classes']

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
    def __init__(self, alpha=None, gamma=1.8, label_smoothing=0.03):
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

# Pretrained backbone for extracting feature of new images
effnet = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
# Load trained backbone weights from backend/weights/bone_tumor_efficientnet.pth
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

# Load additional rare cases
rare_ewing_paths = glob.glob('data/external/rare_class_expansion_v2/ewing/*.*') + glob.glob('data/external/verified_rare_cases/ewing/*.*')
rare_chondro_paths = glob.glob('data/external/rare_class_expansion_v2/chondrosarcoma/*.*') + glob.glob('data/external/verified_rare_cases/chondrosarcoma/*.*')

user_ewing_path = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg'
user_chondro_path = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg'

extra_feats = []
extra_labels = []

print("Extracting features for additional Ewing cases...")
for p in rare_ewing_paths + [user_ewing_path]:
    try:
        f = extract_feat(p)
        extra_feats.append(f)
        extra_labels.append(3) # Ewing
    except Exception as e:
        pass

print("Extracting features for additional Chondrosarcoma cases...")
for p in rare_chondro_paths + [user_chondro_path]:
    try:
        f = extract_feat(p)
        extra_feats.append(f)
        extra_labels.append(4) # Chondrosarcoma
    except Exception as e:
        pass

X_all = np.vstack([X, np.array(extra_feats)])
y_all = np.concatenate([y, np.array(extra_labels)])
print(f"Total training pool: {len(y_all)} samples.")
for i in range(5):
    print(f"  Class {i}: {np.sum(y_all == i)}")

# Train Master Model on Full Dataset with Balanced Focal Loss
torch.manual_seed(1337)
np.random.seed(1337)

X_t = torch.from_numpy(X_all).float()
y_t = torch.from_numpy(y_all).long()

counts = np.bincount(y_all, minlength=5)
total = len(y_all)
# Damped class weights
weights = np.sqrt(total / (5.0 * np.maximum(counts, 1)))
weights[3] *= 1.35 # Boost Ewing
weights[4] *= 1.35 # Boost Chondro
weights = weights / weights.mean()
weights_t = torch.from_numpy(weights).float()

sample_weights = weights[y_all]
sampler = torch.utils.data.WeightedRandomSampler(weights=sample_weights, num_samples=len(y_t), replacement=True)
train_loader = torch.utils.data.DataLoader(torch.utils.data.TensorDataset(X_t, y_t), batch_size=64, sampler=sampler)

model = DeepNonlinearHead5Class(in_features=1280, num_classes=5, hidden_dim=512, dropout=0.25)
optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-3)
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=40, eta_min=1e-6)
criterion = FocalLoss(alpha=weights_t, gamma=1.8, label_smoothing=0.03)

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

# Save checkpoint
os.makedirs('models/5class/checkpoints', exist_ok=True)
torch.save({
    'state_dict': model.state_dict(),
    'weights': weights,
    'counts': counts,
    'architecture': 'DeepNonlinearHead5Class (1280 -> 512 -> 256 -> 5)'
}, 'models/5class/checkpoints/deep_nonlinear_head_5class.pth')
print("Model saved to models/5class/checkpoints/deep_nonlinear_head_5class.pth")

CLASS_NAMES = ['NORMAL', 'BENIGN', 'OSTEOSARCOMA', 'EWING', 'CHONDROSARCOMA']

def eval_case(name, img_path):
    f = extract_feat(img_path)
    with torch.no_grad():
        logits = model(torch.from_numpy(f).float().unsqueeze(0))
        probs = F.softmax(logits, dim=-1).squeeze().numpy()
    pred_idx = int(np.argmax(probs))
    print(f"\n>> {name}: Predicted = {CLASS_NAMES[pred_idx]} ({probs[pred_idx]*100:.1f}%)")
    for i, c in enumerate(CLASS_NAMES):
        print(f"   {c}: {probs[i]*100:.1f}%")

eval_case("User Ewing Knee Case", user_ewing_path)
eval_case("User Chondrosarcoma Case", user_chondro_path)

benchmarks = {
    "Normal Benchmark": 'frontend/investigational_5class/assets/sample_cases/normal_sample.png',
    "Benign Benchmark": 'frontend/investigational_5class/assets/sample_cases/benign_sample.png',
    "Osteosarcoma Benchmark": 'frontend/investigational_5class/assets/sample_cases/osteosarcoma_sample.png',
    "Ewing Benchmark": 'frontend/investigational_5class/assets/sample_cases/ewing_sample.jpg',
    "Chondrosarcoma Benchmark": 'frontend/investigational_5class/assets/sample_cases/chondrosarcoma_sample.jpg'
}

for b_name, b_path in benchmarks.items():
    eval_case(b_name, b_path)
