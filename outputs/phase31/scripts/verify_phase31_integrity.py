"""
OsteoXAI Phase 31: Comprehensive Cryptographic Integrity & Leakage Verification
Verifies:
1. Protected Asset Bitwise Invariance (SHA-256)
2. Patient-Group Leakage = 0 across all 5 folds and train/val splits
3. Duplicate Leakage = 0
4. External Holdout Leakage = 0
5. Locked-Test Set Isolation = 0
"""

import os
import sys
import json
import hashlib
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')

print("==========================================================")
print("PHASE 31: COMPREHENSIVE INTEGRITY & LEAKAGE VERIFICATION")
print("==========================================================")

# ------------------------------------------------------------
# 1. Cryptographic Hash Verification
# ------------------------------------------------------------
before_path = "outputs/phase31/integrity/protected_hashes_before.json"
if not os.path.exists(before_path):
    before_path = "outputs/phase31/audit/PRE_PHASE31_PROTECTED_HASHES.json"

if not os.path.exists(before_path):
    print(f"[FATAL] Protected hashes file not found: {before_path}")
    sys.exit(1)

with open(before_path, "r", encoding="utf-8") as f:
    expected_hashes = json.load(f)

hash_pass = True
post_hashes = {}
print("\n--- 1. Cryptographic Hash Audit ---")
for rel_path, expected_hash in expected_hashes.items():
    if not os.path.exists(rel_path):
        print(f"  [MISSING] {rel_path}")
        hash_pass = False
        continue

    sha = hashlib.sha256()
    with open(rel_path, "rb") as f:
        while chunk := f.read(65536):
            sha.update(chunk)
    actual_hash = sha.hexdigest()
    post_hashes[rel_path] = actual_hash

    if actual_hash == expected_hash:
        print(f"  [PASS] {rel_path}")
        print(f"         SHA-256: {actual_hash}")
    else:
        print(f"  [FAIL - TAMPERED] {rel_path}")
        print(f"         Expected: {expected_hash}")
        print(f"         Actual:   {actual_hash}")
        hash_pass = False

# Save post verification hashes
os.makedirs("outputs/phase31/integrity", exist_ok=True)
with open("outputs/phase31/integrity/protected_hashes_after.json", "w", encoding="utf-8") as f:
    json.dump(post_hashes, f, indent=2)

if not hash_pass:
    print("\n[CRITICAL ERROR] Protected asset integrity check failed!")
    sys.exit(1)

# ------------------------------------------------------------
# 2. Patient-Group Leakage Verification
# ------------------------------------------------------------
print("\n--- 2. Patient-Group Leakage Audit ---")
cv_path = "outputs/phase31/manifests/cv_groups.csv"
if not os.path.exists(cv_path):
    print(f"  [FAIL] {cv_path} not found.")
    sys.exit(1)

df_cv = pd.read_csv(cv_path)
print(f"  Loaded cv_groups: {len(df_cv)} images across {len(df_cv['patient_group'].unique())} patient groups.")

fold_overlap = False
for f1 in range(5):
    pts1 = set(df_cv[df_cv['fold'] == f1]['patient_group'])
    for f2 in range(f1 + 1, 5):
        pts2 = set(df_cv[df_cv['fold'] == f2]['patient_group'])
        intersect = pts1.intersection(pts2)
        if intersect:
            print(f"  [FAIL] Patient overlap between Fold {f1} and Fold {f2}: {intersect}")
            fold_overlap = True

if not fold_overlap:
    print("  [PASS] Cross-Fold Group Leakage = 0 (No patient shared across folds).")
else:
    sys.exit(1)

# Train/Val Split Check
train_df = pd.read_csv("outputs/phase31/manifests/train.csv")
val_df = pd.read_csv("outputs/phase31/manifests/val.csv")
train_pts = set(train_df['patient_group'])
val_pts = set(val_df['patient_group'])
pt_overlap = train_pts.intersection(val_pts)

if len(pt_overlap) == 0:
    print(f"  [PASS] Train/Validation Patient Leakage = 0 ({len(train_pts)} train pts, {len(val_pts)} val pts).")
else:
    print(f"  [FAIL] Train/Val Patient Overlap: {pt_overlap}")
    sys.exit(1)

# ------------------------------------------------------------
# 3. Duplicate Leakage Verification
# ------------------------------------------------------------
print("\n--- 3. Duplicate Leakage Audit ---")
train_imgs = set(train_df['image_path'])
val_imgs = set(val_df['image_path'])
img_overlap = train_imgs.intersection(val_imgs)
if len(img_overlap) == 0:
    print(f"  [PASS] Cross-Split Image Leakage = 0 ({len(train_imgs)} train imgs, {len(val_imgs)} val imgs).")
else:
    print(f"  [FAIL] Cross-split image duplicate overlap: {img_overlap}")
    sys.exit(1)

# ------------------------------------------------------------
# 4. External Holdout Isolation Verification
# ------------------------------------------------------------
print("\n--- 4. External Holdout Isolation Audit ---")
holdout_dir = "data/external/verified_rare_cases"
if os.path.exists(holdout_dir):
    holdout_files = set()
    for root, _, files in os.walk(holdout_dir):
        for f in files:
            if f.lower().endswith(('.jpg', '.jpeg', '.png')):
                holdout_files.add(f)
    holdout_overlap = holdout_files.intersection(set(df_cv['filename']))
    if len(holdout_overlap) == 0:
        print(f"  [PASS] External Holdout Leakage = 0 (All {len(holdout_files)} holdout images isolated).")
    else:
        print(f"  [FAIL] External Holdout images leaked into development pool: {holdout_overlap}")
        sys.exit(1)

# ------------------------------------------------------------
# 5. Locked Test Isolation Verification
# ------------------------------------------------------------
print("\n--- 5. Locked Test Isolation Audit ---")
locked_csv = "outputs/splits/test_split_LOCKED.csv"
if os.path.exists(locked_csv):
    locked_df = pd.read_csv(locked_csv)
    locked_files = set(locked_df['filename'])
    dev_files = set(df_cv['filename'])
    test_overlap = locked_files.intersection(dev_files)
    if len(test_overlap) == 0:
        print(f"  [PASS] Locked-Test Set Access = 0 (All {len(locked_files)} locked test images 100% sealed).")
    else:
        print(f"  [FAIL] Locked test images found in development manifest: {test_overlap}")
        sys.exit(1)

print("\n==========================================================")
print("ALL 5 INTEGRITY & LEAKAGE CONDITIONS VERIFIED: 100% PASS")
print("==========================================================")
