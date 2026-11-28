import os
import sys
import glob
import time
import numpy as np
import torch
import torchvision.models as models
import torchvision.transforms as T
from PIL import Image

sys.path.insert(0, os.path.abspath('.'))

print("=" * 80)
print("EXTRACTING FEATURES FOR 408 MISSING DATASET RADIOGRAPHS")
print("=" * 80)

# 1. Load existing tier_a cache filenames
tier_a = np.load('outputs/phase31/cache/tier_a_deep_features.npz', allow_pickle=True)
cached_fns = set(tier_a['filenames'])
print(f"Tier A cache has {len(cached_fns)} files.")

# 2. Find missing files in dataset/
classes = [
    ("normal_bone", 0, "NORMAL"),
    ("benign_bone_lesion", 1, "BENIGN"),
    ("osteosarcoma", 2, "OSTEOSARCOMA"),
    ("ewings_sarcoma", 3, "EWING"),
    ("chondrosarcoma", 4, "CHONDROSARCOMA")
]

missing_items = []
for folder, c_idx, c_name in classes:
    files = glob.glob(f"dataset/{folder}/*.*")
    for p in files:
        if not p.lower().endswith(('.jpg', '.png', '.jpeg')): continue
        fn = os.path.basename(p)
        if fn not in cached_fns:
            missing_items.append((p, fn, c_idx, c_name))

print(f"Total missing images found across all classes: {len(missing_items)}")
for c_idx in range(5):
    count_c = sum(1 for item in missing_items if item[2] == c_idx)
    print(f"  Class {c_idx} ({classes[c_idx][2]}): {count_c} missing")

# 3. Load backbone
effnet = models.efficientnet_b0(weights=None)
bb_state = torch.load('backend/weights/bone_tumor_efficientnet.pth', map_location='cpu', weights_only=True)
effnet.load_state_dict(bb_state, strict=False)
effnet.eval()
for p in effnet.parameters():
    p.requires_grad = False

transform = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

t0 = time.time()
batch_tensors = []
batch_meta = []

X_missing = []
y_missing = []
meta_missing = []

for i, (p, fn, c_idx, c_name) in enumerate(missing_items):
    try:
        img = Image.open(p).convert('RGB')
        t = transform(img)
        batch_tensors.append(t)
        batch_meta.append((fn, c_idx, c_name))
    except Exception as e:
        print(f"Error loading {p}: {e}")
        continue
        
    if len(batch_tensors) == 32 or i == len(missing_items) - 1:
        with torch.no_grad():
            batch_t = torch.stack(batch_tensors)
            feat = effnet.features(batch_t)
            pooled = torch.flatten(effnet.avgpool(feat), 1).numpy()
            for k in range(len(batch_meta)):
                X_missing.append(pooled[k])
                y_missing.append(batch_meta[k][1])
                meta_missing.append(batch_meta[k][0])
        batch_tensors = []
        batch_meta = []

X_missing = np.array(X_missing, dtype=np.float32)
y_missing = np.array(y_missing, dtype=np.int64)
meta_missing = np.array(meta_missing, dtype=object)

elapsed = time.time() - t0
print(f"Extracted {len(y_missing)} features in {elapsed:.1f}s.")

save_path = 'outputs/phase31/cache/missing_dataset_features.npz'
np.savez_compressed(save_path, X_missing=X_missing, y_missing=y_missing, filenames=meta_missing)
print(f"Saved to {save_path}")
