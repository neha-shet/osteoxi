import os
import sys
import csv
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

sys.stdout.reconfigure(encoding='utf-8')

print("==========================================================")
print("PHASE 31: PATIENT-AWARE STRATIFIED 5-FOLD CV GENERATION")
print("==========================================================")

manifest_path = 'outputs/phase31/manifests/MASTER_DEVELOPMENT_MANIFEST.csv'
if not os.path.exists(manifest_path):
    print(f"Error: Manifest not found at {manifest_path}")
    sys.exit(1)

df = pd.read_csv(manifest_path)
print(f"Loaded {len(df)} Tier A records from {manifest_path}")

# Display initial class counts
print("\nClass distribution in Tier A Development Pool:")
for c, sub in [(0, 'NORMAL'), (1, 'BENIGN'), (2, 'OSTEOSARCOMA'), (3, 'EWING'), (4, 'CHONDROSARCOMA')]:
    cnt = len(df[df['class_5'] == c])
    pats = len(df[df['class_5'] == c]['patient_group'].unique())
    print(f"  Class {c} ({sub:14s}): {cnt:5d} images | {pats:4d} unique patient groups")

# Deterministic StratifiedGroupKFold
sgkf = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)

# Assign fold numbers
df['fold'] = -1
X = df['image_path'].values
y = df['class_5'].values
groups = df['patient_group'].values

for fold, (train_idx, val_idx) in enumerate(sgkf.split(X, y, groups)):
    df.loc[val_idx, 'fold'] = fold

# Verification of fold assignment
print("\nFold Assignment Summary:")
print("-------------------------------------------------------------------------------")
print(f"{'Fold':<6} | {'Total':<7} | {'Normal':<8} | {'Benign':<8} | {'Osteo':<8} | {'Ewing':<8} | {'Chondro':<8} | {'Patients':<8}")
print("-------------------------------------------------------------------------------")

for fold in range(5):
    fdf = df[df['fold'] == fold]
    n_tot = len(fdf)
    n_c0 = len(fdf[fdf['class_5'] == 0])
    n_c1 = len(fdf[fdf['class_5'] == 1])
    n_c2 = len(fdf[fdf['class_5'] == 2])
    n_c3 = len(fdf[fdf['class_5'] == 3])
    n_c4 = len(fdf[fdf['class_5'] == 4])
    n_pts = len(fdf['patient_group'].unique())
    print(f"{fold:<6} | {n_tot:<7} | {n_c0:<8} | {n_c1:<8} | {n_c2:<8} | {n_c3:<8} | {n_c4:<8} | {n_pts:<8}")
print("-------------------------------------------------------------------------------")

# Check patient group leakage across folds
all_ok = True
for f1 in range(5):
    pts1 = set(df[df['fold'] == f1]['patient_group'])
    for f2 in range(f1 + 1, 5):
        pts2 = set(df[df['fold'] == f2]['patient_group'])
        intersect = pts1 & pts2
        if len(intersect) > 0:
            print(f"CRITICAL ERROR: Leakage detected between Fold {f1} and Fold {f2}! Overlapping patients: {intersect}")
            all_ok = False

if all_ok:
    print("\n[SUCCESS] Patient-level isolation verified across all 5 folds: ZERO patient leakage.")
else:
    print("\n[FAILURE] Patient leakage detected!")
    sys.exit(1)

# Save cv_groups.csv
cv_groups_path = 'outputs/phase31/manifests/cv_groups.csv'
df.to_csv(cv_groups_path, index=False)
print(f"Saved {cv_groups_path}")

# Save default train.csv (folds 1,2,3,4) and val.csv (fold 0)
train_df = df[df['fold'] != 0].copy()
val_df = df[df['fold'] == 0].copy()

train_path = 'outputs/phase31/manifests/train.csv'
val_path = 'outputs/phase31/manifests/val.csv'

train_df.to_csv(train_path, index=False)
val_df.to_csv(val_path, index=False)

print(f"Saved default train split (Folds 1-4, N={len(train_df)}): {train_path}")
print(f"Saved default val split (Fold 0, N={len(val_df)}): {val_path}")
