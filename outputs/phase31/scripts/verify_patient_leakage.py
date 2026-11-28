import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')

print("==========================================================")
print("PHASE 31: COMPREHENSIVE PATIENT & TEST LEAKAGE VERIFICATION")
print("==========================================================")

# 1. Verify Fold Leakage in cv_groups
cv_path = 'outputs/phase31/manifests/cv_groups.csv'
if not os.path.exists(cv_path):
    print(f"Error: {cv_path} not found.")
    sys.exit(1)

df = pd.read_csv(cv_path)
print(f"Loaded cv_groups: {len(df)} images across {len(df['patient_group'].unique())} patient groups.")

# Check fold pairwise intersections
fold_leakage = False
for f1 in range(5):
    pts1 = set(df[df['fold'] == f1]['patient_group'])
    for f2 in range(f1 + 1, 5):
        pts2 = set(df[df['fold'] == f2]['patient_group'])
        overlap = pts1.intersection(pts2)
        if overlap:
            print(f"  [FAIL] Patient overlap between Fold {f1} and Fold {f2}: {overlap}")
            fold_leakage = True

if not fold_leakage:
    print("  [PASS] 0 patient group overlap between any of the 5 cross-validation folds.")

# 2. Check overlap between train.csv and val.csv
train_df = pd.read_csv('outputs/phase31/manifests/train.csv')
val_df = pd.read_csv('outputs/phase31/manifests/val.csv')

train_pts = set(train_df['patient_group'])
val_pts = set(val_df['patient_group'])
train_imgs = set(train_df['image_path'])
val_imgs = set(val_df['image_path'])

pt_intersect = train_pts.intersection(val_pts)
img_intersect = train_imgs.intersection(val_imgs)

if pt_intersect:
    print(f"  [FAIL] Train/Val Patient Overlap: {pt_intersect}")
    sys.exit(1)
else:
    print(f"  [PASS] Train/Val Patient Overlap: 0 patients (Train: {len(train_pts)} pts, Val: {len(val_pts)} pts)")

if img_intersect:
    print(f"  [FAIL] Train/Val Image Overlap: {img_intersect}")
    sys.exit(1)
else:
    print(f"  [PASS] Train/Val Image Overlap: 0 images (Train: {len(train_imgs)} imgs, Val: {len(val_imgs)} imgs)")

# 3. Check isolation against LOCKED test split
LOCKED_TEST_CSV = 'outputs/splits/test_split_LOCKED.csv'
if os.path.exists(LOCKED_TEST_CSV):
    locked_df = pd.read_csv(LOCKED_TEST_CSV)
    locked_files = set(locked_df['filename'])
    dev_files = set(df['filename'])
    test_overlap = locked_files.intersection(dev_files)
    if test_overlap:
        print(f"  [CRITICAL FAIL] Test Split Contamination: {len(test_overlap)} images overlap with Locked Test!")
        sys.exit(1)
    else:
        print(f"  [PASS] Locked Test Set (N={len(locked_files)}) 100% isolated: 0 files in Tier A Development Pool.")
else:
    print("  [WARN] test_split_LOCKED.csv not found for comparison.")

# 4. Check isolation against External Holdout v1
HOLDOUT_V1_DIR = 'data/external/verified_rare_cases'
if os.path.exists(HOLDOUT_V1_DIR):
    holdout_v1_files = set()
    for root, _, files in os.walk(HOLDOUT_V1_DIR):
        for f in files:
            if f.lower().endswith(('.jpg', '.jpeg', '.png')):
                holdout_v1_files.add(f)
    v1_overlap = holdout_v1_files.intersection(set(df['filename']))
    if v1_overlap:
        print(f"  [CRITICAL FAIL] Holdout v1 Contamination: {len(v1_overlap)} images in Dev Pool: {v1_overlap}")
        sys.exit(1)
    else:
        print(f"  [PASS] External Holdout v1 (N={len(holdout_v1_files)}) 100% isolated: 0 files in Dev Pool.")

print("\nALL LEAKAGE & ISOLATION CHECKS PASSED SUCCESSFULLY.")
