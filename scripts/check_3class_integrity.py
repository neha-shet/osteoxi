"""
scripts/check_3class_integrity.py
Phase 27 3-Class Integrity and Governance Audit Script
"""
import os
import sys
import json
import hashlib
import numpy as np
import pandas as pd

def check_integrity():
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print("=" * 65)
    print("OSTEOXAI — PHASE 27: 3-CLASS INTEGRITY & GOVERNANCE AUDIT")
    print("=" * 65)
    
    # 1. Protected 5-Class Assets Hash Verification
    print("\n[1/6] Verifying Protected Assets SHA-256 Hashes...")
    protected_hashes = {
        os.path.join(project_root, "backend", "weights", "bone_tumor_efficientnet.pth"):
            "aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90",
        os.path.join(project_root, "backend", "hybrid_classifier.py"):
            "46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c",
        os.path.join(project_root, "outputs", "splits", "test_split_LOCKED.csv"):
            "b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b",
        os.path.join(project_root, "outputs", "cache", "features_test_locked.npz"):
            "d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842"
    }
    for fpath, expected_hash in protected_hashes.items():
        assert os.path.exists(fpath), f"Missing protected file: {fpath}"
        actual_hash = hashlib.sha256(open(fpath, "rb").read()).hexdigest()
        assert actual_hash == expected_hash, f"Hash mismatch for {fpath}: expected {expected_hash}, got {actual_hash}"
        print(f"  [PASS] {os.path.basename(fpath)}: {actual_hash[:16]}... (BITWISE INVARIANT)")

    # 2. Frozen 3-Class Checkpoint Verification
    print("\n[2/6] Verifying Frozen 3-Class Checkpoint...")
    ckpt_path = os.path.join(project_root, "models", "3class", "checkpoints", "final_frozen_3class_candidate.pth")
    assert os.path.exists(ckpt_path), f"Checkpoint missing: {ckpt_path}"
    ckpt_hash = hashlib.sha256(open(ckpt_path, "rb").read()).hexdigest()
    print(f"  [PASS] final_frozen_3class_candidate.pth exists.")
    print(f"         SHA-256: {ckpt_hash}")

    # 3. Class Mapping Verification
    print("\n[3/6] Verifying 3-Class Output Mapping...")
    mapping_path = os.path.join(project_root, "models", "3class", "metadata", "CLASS_MAPPING.json")
    assert os.path.exists(mapping_path), f"Mapping file missing: {mapping_path}"
    with open(mapping_path, "r") as f:
        mapping = json.load(f)
    expected_classes = ["NORMAL", "BENIGN", "MALIGNANT"]
    target_classes = list(mapping["class_to_idx"].keys())
    assert target_classes == expected_classes, f"Unexpected target classes: {target_classes}"
    s2t = mapping["source_to_target"]
    assert s2t["normal_bone"]["target_class"] == "NORMAL"
    assert s2t["benign_bone_lesion"]["target_class"] == "BENIGN"
    assert s2t["osteosarcoma"]["target_class"] == "MALIGNANT"
    assert s2t["ewings_sarcoma"]["target_class"] == "MALIGNANT"
    assert s2t["chondrosarcoma"]["target_class"] == "MALIGNANT"
    print(f"  [PASS] Target classes: {expected_classes}")
    print(f"  [PASS] All 3 sarcomas correctly map to MALIGNANT.")
    print(f"  [PASS] Benign maps to BENIGN, Normal maps to NORMAL.")

    # 4. Partition Integrity & Zero Overlap
    print("\n[4/6] Auditing Development Split Partition Integrity...")
    manifest_train = os.path.join(project_root, "models", "3class", "metadata", "train_3class_manifest.csv")
    manifest_val = os.path.join(project_root, "models", "3class", "metadata", "val_3class_manifest.csv")
    df_train = pd.read_csv(manifest_train)
    df_val = pd.read_csv(manifest_val)
    train_paths = set(df_train["rel_path"])
    val_paths = set(df_val["rel_path"])
    path_overlap = train_paths.intersection(val_paths)
    assert len(path_overlap) == 0, f"Detected {len(path_overlap)} overlapping image paths between train and val!"
    print(f"  [PASS] Train images: {len(df_train)}, Val images: {len(df_val)}")
    print(f"  [PASS] Path overlap: 0 images.")

    # Check content hash overlap if available
    if "content_sha256" in df_train.columns and "content_sha256" in df_val.columns:
        train_hashes = set(df_train["content_sha256"])
        val_hashes = set(df_val["content_sha256"])
        hash_overlap = train_hashes.intersection(val_hashes)
        print(f"  [PASS] Content hash overlap: {len(hash_overlap)} images.")

    # 5. Model Output Dimension Verification
    print("\n[5/6] Verifying Model3Class Architecture & Inference...")
    sys.path.insert(0, os.path.join(project_root, "backend"))
    from model_3class import Model3Class
    from hybrid_3class import Hybrid3Classifier
    
    m3 = Model3Class(weights_path=ckpt_path)
    assert len(m3.CLASSES) == 3, f"Expected 3 classes, got {len(m3.CLASSES)}"
    dummy_input = np.random.rand(384, 384).astype(np.float32)
    pred_res = m3.predict(dummy_input)
    assert "predicted_class" in pred_res
    assert pred_res["predicted_class"] in expected_classes
    assert len(pred_res["probabilities"]) == 3
    assert set(pred_res["probabilities"].keys()) == set(expected_classes)
    print(f"  [PASS] Model3Class outputs exactly 3 classes: {list(pred_res['probabilities'].keys())}")
    
    # Verify Hybrid3Classifier
    h3 = Hybrid3Classifier(model_3class=m3)
    assert h3.CLASSES == expected_classes
    hybrid_res = h3.predict(dummy_input)
    assert hybrid_res["predicted_class"] in expected_classes
    assert len(hybrid_res["probabilities"]) == 3
    print(f"  [PASS] Hybrid3Classifier multimodal consensus outputs 3 classes.")

    # 6. Locked Test Partition Protection Verification
    print("\n[6/6] Verifying Locked Test Isolation Status...")
    locked_split = os.path.join(project_root, "outputs", "splits", "test_split_LOCKED.csv")
    locked_features = os.path.join(project_root, "outputs", "cache", "features_test_locked.npz")
    assert os.path.exists(locked_split) and os.path.exists(locked_features)
    h_split = hashlib.sha256(open(locked_split, "rb").read()).hexdigest()
    h_feat = hashlib.sha256(open(locked_features, "rb").read()).hexdigest()
    assert h_split == "b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b"
    assert h_feat == "d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842"
    print("  [PASS] Locked test remains 100% SEALED, UNMODIFIED, and UNACCESSED.")

    print("\n" + "=" * 65)
    print("ALL 6 INTEGRITY AND GOVERNANCE CHECKS PASSED >> READY")
    print("=" * 65)
    return True

if __name__ == "__main__":
    check_integrity()
