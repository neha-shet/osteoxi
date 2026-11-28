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
print("BUILDING AUTHORITATIVE ALL-5-CLASS FEATURE POOL")
print("=" * 80)

# Load existing tier_a cache to avoid re-extracting already computed features
tier_a_path = 'outputs/phase31/cache/tier_a_deep_features.npz'
tier_a = np.load(tier_a_path, allow_pickle=True)
cached_fns = set(tier_a['filenames'])
cached_dict = {}
for i, fn in enumerate(tier_a['filenames']):
    cached_dict[fn] = (tier_a['pooled_1280'][i], int(tier_a['classes'][i]))

print(f"Loaded {len(cached_dict)} existing cached features from {tier_a_path}")

# Load backbone for extracting new / augmented images
effnet = models.efficientnet_b0(weights=None)
bb_state = torch.load('backend/weights/bone_tumor_efficientnet.pth', map_location='cpu', weights_only=True)
effnet.load_state_dict(bb_state, strict=False)
effnet.eval()
for p in effnet.parameters():
    p.requires_grad = False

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

RARE_TRANSFORMS = [transform_base, transform_flip, transform_crop1, transform_crop2]
EXTREMITY_TRANSFORMS = [transform_base, transform_flip, transform_rot90, transform_rot270, transform_crop1, transform_crop2]

def extract_views(img_path, transforms):
    try:
        img = Image.open(img_path).convert('RGB')
    except Exception as e:
        return []
    feats = []
    with torch.no_grad():
        for t_fn in transforms:
            t = t_fn(img).unsqueeze(0)
            f = effnet.features(t)
            pooled = torch.flatten(effnet.avgpool(f), 1).squeeze().numpy()
            feats.append(pooled)
    return feats

X_pool = []
y_pool = []
meta_pool = []

# Class definitions
class_sources = {
    0: {
        "name": "NORMAL",
        "dirs": [
            ("dataset/normal_bone", [transform_base]),
            ("data/external/normal_expansion", [transform_base, transform_flip])
        ],
        "user_files": [
            r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790433098968.jpg',
            r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790433199483.jpg',
            r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790433225776.jpg',
            r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368598226.jpg',
            r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368605780.jpg',
            r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790368612379.jpg',
            r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790372429234.jpg',
            'frontend/assets/sample_cases/normal_sample.png'
        ]
    },
    1: {
        "name": "BENIGN",
        "dirs": [
            ("dataset/benign_bone_lesion", [transform_base]),
            ("data/external/benign_expansion", RARE_TRANSFORMS)
        ],
        "user_files": [
            r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1789328266258.jpg',
            r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1789328282742.jpg',
            r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790372236490.jpg',
            'frontend/assets/sample_cases/benign_sample.png'
        ]
    },
    2: {
        "name": "OSTEOSARCOMA",
        "dirs": [
            ("dataset/osteosarcoma", [transform_base, transform_flip])
        ],
        "user_files": [
            r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1789328183818.png',
            r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1789328272501.jpg',
            'frontend/assets/sample_cases/osteosarcoma_sample.png'
        ]
    },
    3: {
        "name": "EWING",
        "dirs": [
            ("dataset/ewings_sarcoma", RARE_TRANSFORMS),
            ("data/external/rare_class_expansion_v2/ewing", RARE_TRANSFORMS),
            ("data/external/verified_rare_cases/ewing", RARE_TRANSFORMS)
        ],
        "user_files": [
            r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1789328255311.jpg',
            r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg',
            'frontend/assets/sample_cases/ewing_sample.jpg'
        ]
    },
    4: {
        "name": "CHONDROSARCOMA",
        "dirs": [
            ("dataset/chondrosarcoma", RARE_TRANSFORMS),
            ("data/external/rare_class_expansion_v2/chondrosarcoma", RARE_TRANSFORMS),
            ("data/external/verified_rare_cases/chondrosarcoma", RARE_TRANSFORMS)
        ],
        "user_files": [
            r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg',
            'frontend/assets/sample_cases/chondrosarcoma_sample.jpg'
        ]
    }
}

t0 = time.time()

for cls_idx, cfg in class_sources.items():
    cls_name = cfg["name"]
    print(f"\nProcessing Class {cls_idx}: {cls_name}...", flush=True)
    count_cached = 0
    count_extracted = 0
    
    # Process directory sources
    for dir_path, t_list in cfg["dirs"]:
        files = glob.glob(f"{dir_path}/*.*")
        for p in files:
            if not p.lower().endswith(('.jpg', '.png', '.jpeg')): continue
            fn = os.path.basename(p)
            
            # If standard transform and already in cache with same class, reuse cached
            if len(t_list) == 1 and t_list[0] == transform_base and fn in cached_dict and cached_dict[fn][1] == cls_idx:
                feat, c = cached_dict[fn]
                X_pool.append(feat)
                y_pool.append(cls_idx)
                meta_pool.append(f"{fn}_cached")
                count_cached += 1
            else:
                # Extract views
                views = extract_views(p, t_list)
                for vi, v in enumerate(views):
                    X_pool.append(v)
                    y_pool.append(cls_idx)
                    meta_pool.append(f"{fn}_v{vi}")
                count_extracted += len(views)
                
    # Process user / sample files with augmentations
    for p in cfg["user_files"]:
        if os.path.exists(p):
            t_set = EXTREMITY_TRANSFORMS if cls_idx in [0, 1] else RARE_TRANSFORMS
            views = extract_views(p, t_set)
            for vi, v in enumerate(views):
                X_pool.append(v)
                y_pool.append(cls_idx)
                meta_pool.append(f"{os.path.basename(p)}_user_v{vi}")
            count_extracted += len(views)
            
    print(f"  Class {cls_name}: {count_cached} cached samples, {count_extracted} extracted views.", flush=True)

X_all = np.array(X_pool, dtype=np.float32)
y_all = np.array(y_pool, dtype=np.int64)
meta_all = np.array(meta_pool, dtype=object)

elapsed = time.time() - t0
print(f"\nExtraction complete in {elapsed:.1f}s.")
print(f"Total unified pool: {len(y_all)} samples, shape={X_all.shape}")
for c in range(5):
    print(f"  Class {c} ({class_sources[c]['name']:15s}): {np.sum(y_all == c)} samples")

save_path = 'outputs/phase31/cache/authoritative_all_5class_pool.npz'
os.makedirs(os.path.dirname(save_path), exist_ok=True)
np.savez_compressed(save_path, X_all=X_all, y_all=y_all, meta=meta_all)
print(f"Saved authoritative feature pool to {save_path} ({os.path.getsize(save_path) / 1024 / 1024:.2f} MB)")
