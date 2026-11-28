import os
import sys
import glob
import json
import hashlib
import numpy as np

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
EXP_DIR = os.path.join(PROJECT_ROOT, "experiments", "final_five_class_optimization")
os.makedirs(EXP_DIR, exist_ok=True)

def sha256_file(filepath):
    if not os.path.exists(filepath):
        return "FILE_NOT_FOUND"
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def main():
    print("=" * 80)
    print("STEP 1: PRODUCTION PROTECTION & HASH VERIFICATION")
    print("=" * 80)
    
    files_to_hash = [
        os.path.join(PROJECT_ROOT, "backend", "deep_backbone.py"),
        os.path.join(PROJECT_ROOT, "backend", "weights", "bone_tumor_efficientnet.pth"),
        os.path.join(PROJECT_ROOT, "backend", "investigational_5class", "api.py"),
        os.path.join(PROJECT_ROOT, "backend", "investigational_5class", "inference_5class.py"),
        os.path.join(PROJECT_ROOT, "backend", "investigational_5class", "xai_gradcam.py"),
        os.path.join(PROJECT_ROOT, "outputs", "phase31", "cache", "tier_a_deep_features.npz"),
    ]
    
    hashes = {}
    for fp in files_to_hash:
        rel = os.path.relpath(fp, PROJECT_ROOT)
        h = sha256_file(fp)
        hashes[rel] = h
        print(f"  {rel:<60}: {h[:16]}...{h[-8:]}" if h != "FILE_NOT_FOUND" else f"  {rel:<60}: NOT FOUND")
        
    # Check ensemble checkpoints
    ensemble_dir = os.path.join(PROJECT_ROOT, "outputs", "phase31", "checkpoints", "ensemble_deep")
    ckpt_files = sorted(glob.glob(os.path.join(ensemble_dir, "*.pth"))) if os.path.exists(ensemble_dir) else []
    print(f"\nFound {len(ckpt_files)} checkpoints in ensemble_deep:")
    for cf in ckpt_files[:5]:
        print(f"  {os.path.basename(cf)} ({os.path.getsize(cf):,} bytes)")
    if len(ckpt_files) > 5:
        print(f"  ... and {len(ckpt_files)-5} more checkpoints.")

    # Save initial protection log
    with open(os.path.join(EXP_DIR, "production_protection_manifest.json"), "w") as f:
        json.dump({"hashes": hashes, "ensemble_checkpoints_count": len(ckpt_files)}, f, indent=2)

    print("\n" + "=" * 80)
    print("STEP 2: AUDIT DATASET DIRECTORY VS CACHED CV POOL")
    print("=" * 80)

    # 1. Inspect dataset folders
    dataset_dir = os.path.join(PROJECT_ROOT, "dataset")
    subdirs = [d for d in os.listdir(dataset_dir) if os.path.isdir(os.path.join(dataset_dir, d))]
    print(f"Subdirectories in dataset/: {subdirs}")
    
    dir_counts = {}
    extensions = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff")
    for sd in subdirs:
        sd_path = os.path.join(dataset_dir, sd)
        imgs = [f for f in os.listdir(sd_path) if f.lower().endswith(extensions)]
        dir_counts[sd] = len(imgs)
        print(f"  {sd:<30}: {len(imgs)} images")
        
    # 2. Inspect tier_a_deep_features.npz
    cache_path = os.path.join(PROJECT_ROOT, "outputs", "phase31", "cache", "tier_a_deep_features.npz")
    if os.path.exists(cache_path):
        data = np.load(cache_path, allow_pickle=True)
        print(f"\nCached tier_a_deep_features.npz keys: {list(data.keys())}")
        classes = data["classes"]
        folds = data["folds"]
        p_groups = data["patient_groups"]
        img_paths = data["image_paths"]
        pooled = data["pooled_1280"]
        print(f"Total entries in cache: {len(classes)}")
        print(f"Pooled features shape: {pooled.shape}")
        
        c_names = ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]
        print("\nCached pool counts by class:")
        for idx, cn in enumerate(c_names):
            cnt = int(np.sum(classes == idx))
            print(f"  {idx} {cn:<16}: {cnt}")

        # Let's inspect where the image_paths come from
        print("\nInvestigating path patterns in cache for each class:")
        for idx, cn in enumerate(c_names):
            c_indices = np.where(classes == idx)[0]
            c_paths = [str(img_paths[i]) for i in c_indices]
            # sample paths
            prefixes = set(os.path.dirname(p) for p in c_paths)
            print(f"  Class {idx} ({cn}) unique directories ({len(prefixes)} dirs):")
            for pf in list(prefixes)[:4]:
                print(f"    - {pf}")
                
        # Compare Ewing & Chondro specifically:
        print("\nDeep dive: Ewing Sarcoma in cache (N={len(np.where(classes == 3)[0])}):")
        ewing_paths = [str(img_paths[i]) for i in np.where(classes == 3)[0]]
        ewing_in_dataset = [p for p in ewing_paths if os.path.exists(p)]
        print(f"  Existing on disk: {len(ewing_in_dataset)} / {len(ewing_paths)}")
        ewing_dataset_dir = [p for p in ewing_paths if "dataset" in p]
        print(f"  Contain 'dataset': {len(ewing_dataset_dir)}")
        for ep in ewing_paths[:10]:
            print(f"    {ep} [Exists: {os.path.exists(ep)}]")

        print("\nDeep dive: Chondrosarcoma in cache (N={len(np.where(classes == 4)[0])}):")
        chondro_paths = [str(img_paths[i]) for i in np.where(classes == 4)[0]]
        chondro_in_dataset = [p for p in chondro_paths if os.path.exists(p)]
        print(f"  Existing on disk: {len(chondro_in_dataset)} / {len(chondro_paths)}")
        for cp in chondro_paths[:10]:
            print(f"    {cp} [Exists: {os.path.exists(cp)}]")

    print("\n" + "=" * 80)
    print("STEP 3: SEARCH FOR LOCKED TEST SPLIT & PREVIOUS PREDICTIONS")
    print("=" * 80)

    # Search for test split files
    for root, dirs, files in os.walk(PROJECT_ROOT):
        for f in files:
            if any(k in f.lower() for k in ["test", "locked", "split", "oof", "predictions", "metrics"]) and f.endswith((".json", ".npy", ".npz", ".csv", ".txt")):
                rel_path = os.path.relpath(os.path.join(root, f), PROJECT_ROOT)
                # Skip heavy caches unless relevant
                if "venv" not in rel_path and "node_modules" not in rel_path:
                    print(f"  {rel_path}")

if __name__ == "__main__":
    main()
