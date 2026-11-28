import hashlib
import os

protected_files = [
    ("backend/weights/bone_tumor_efficientnet.pth", "aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90"),
    ("models/3class/checkpoints/final_frozen_3class_candidate.pth", "d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f"),
    ("models/3class/checkpoints/EXP_3C_B2.pth", "b87fa6586f79a1d131136eeba79abb41bbedf98e49a9cd5b9aa0282fc74c8ece"),
    ("outputs/phase36/checkpoints/P36_C3_seed_42.pth", "39eed018a1a2b270764b85a3c638e4a9e338166c43312c1d32a05cf6cb98f62f"),
    ("outputs/splits/test_split_LOCKED.csv", "66dae0ea3bc220c35faea7d4e32349071fe2bc7faeeaf7b653195f134db2fe87"),
    ("backend/hybrid_classifier.py", "46f3eb53da918070921a8bf909a3dc8f64585698b63e157790b9f1d04cb53531")
]

print("=== CHECKING PROTECTED ASSETS INTEGRITY ===")
for path, expected_hash in protected_files:
    if not os.path.exists(path):
        print(f"[ERROR] Missing: {path}")
        continue
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if h == expected_hash:
        print(f"[SAFEGUARD OK] {path}: Verified ({h[:16]}...)")
    else:
        print(f"[MISMATCH] {path}: Expected {expected_hash}, Got {h}")
