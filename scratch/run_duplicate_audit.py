import os, glob, hashlib
from PIL import Image
import numpy as np
import pandas as pd

def compute_dhash(img, hash_size=8):
    img_l = img.convert('L').resize((hash_size + 1, hash_size), Image.Resampling.BILINEAR)
    pixels = np.array(img_l)
    diff = pixels[:, 1:] > pixels[:, :-1]
    return sum([bool(val) << i for i, val in enumerate(diff.flatten())])

def hamming_dist(h1, h2):
    return bin(h1 ^ h2).count('1')

candidates = [
    ('CAND_EW_CCBY_001', 'data/external/verified_rare_cases/ewing/EW_PMC13136729_Fig1.jpg'),
    ('CAND_EW_CCBY_002_Lat', 'data/external/verified_rare_cases/ewing/EW_PMC13381017_Fig1A_Lateral.jpg'),
    ('CAND_EW_CCBY_002_AP', 'data/external/verified_rare_cases/ewing/EW_PMC13381017_Fig1B_AP.jpg'),
    ('CAND_EW_CCBY_003', 'data/external/verified_rare_cases/ewing/EW_PMC12648448_Fig1.jpg'),
    ('CAND_CS_CCBY_001', 'data/external/verified_rare_cases/chondrosarcoma/CS_PMC12867468_Fig1B.jpg'),
    ('CAND_CS_CCBY_002', 'data/external/verified_rare_cases/chondrosarcoma/CS_PMC12996726_Fig1a.jpg'),
    ('CAND_CS_CCBY_004_Knee', 'data/external/verified_rare_cases/chondrosarcoma/CS_PMC12508602_Fig1A.jpg'),
    ('CAND_CS_CCBY_004_Foot', 'data/external/verified_rare_cases/chondrosarcoma/CS_PMC12508602_Fig2A.jpg'),
]

cand_info = {}
for cid, p in candidates:
    with open(p, 'rb') as f:
        data = f.read()
        sha = hashlib.sha256(data).hexdigest()
    with Image.open(p) as img:
        w, h = img.size
        dh = compute_dhash(img)
    cand_info[cid] = {'path': p, 'sha': sha, 'size': (w, h), 'dhash': dh}

print('=== 8 CANDIDATE FINGERPRINTS ===')
for cid, d in cand_info.items():
    print(f'{cid:<22}: Size={d["size"]} SHA={d["sha"][:16]}... dHash={hex(d["dhash"])}')

print('\nScanning dataset/ (3758+ images)...')
sha_matches = []
exact_dim_matches = []
min_dhash_dist = {cid: (999, None) for cid in cand_info}

dataset_files = glob.glob('dataset/*/*', recursive=True)
print(f'Total dataset files in dataset/: {len(dataset_files)}')

for fpath in dataset_files:
    if not os.path.isfile(fpath):
        continue
    try:
        with open(fpath, 'rb') as f:
            f_data = f.read()
            f_sha = hashlib.sha256(f_data).hexdigest()
        
        with Image.open(fpath) as img:
            f_w, f_h = img.size
            f_dh = compute_dhash(img)
            
        for cid, d in cand_info.items():
            if f_sha == d['sha']:
                sha_matches.append((cid, fpath, 'EXACT_SHA'))
            if (f_w, f_h) == d['size']:
                exact_dim_matches.append((cid, fpath, d['size']))
            dist = hamming_dist(d['dhash'], f_dh)
            if dist < min_dhash_dist[cid][0]:
                min_dhash_dist[cid] = (dist, fpath)
    except Exception as e:
        pass

print(f'\nExact SHA matches in dataset/: {len(sha_matches)}')
for m in sha_matches:
    print(' ', m)

print(f'\nExact dimension matches in dataset/: {len(exact_dim_matches)}')
for m in exact_dim_matches:
    print(' ', m)

print('\nMinimum dHash distance to any existing dataset image (threshold <= 5 is near duplicate):')
for cid, (dist, closest_path) in min_dhash_dist.items():
    print(f'{cid:<22}: min_dist={dist} (closest: {closest_path})')

# Check locked test split
test_locked_df = pd.read_csv('outputs/splits/test_split_LOCKED.csv')
print(f'\nChecking locked test split ({len(test_locked_df)} rows)...')
locked_sha_matches = []
for idx, row in test_locked_df.iterrows():
    p = os.path.join('dataset', row['rel_path'])
    if os.path.exists(p):
        with open(p, 'rb') as f:
            s = hashlib.sha256(f.read()).hexdigest()
        for cid, d in cand_info.items():
            if s == d['sha']:
                locked_sha_matches.append((cid, p))

print(f'Locked test collisions: {len(locked_sha_matches)}')
if locked_sha_matches:
    print('CRITICAL ALERT - COLLISION WITH LOCKED TEST SET!')
else:
    print('PERFECT: 0 candidate images in locked test split.')
