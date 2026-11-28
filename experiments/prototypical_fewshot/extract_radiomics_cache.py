import os
import sys
import time
import json
import numpy as np
import pandas as pd
from PIL import Image
from concurrent.futures import ProcessPoolExecutor

# Firewall check
PROHIBITED = ["test_split_LOCKED.csv", "features_test_locked.npz", "TEST_LOCKED"]
for arg in sys.argv:
    for p in PROHIBITED:
        if p.lower() in arg.lower():
            raise RuntimeError(f"FATAL: Prohibited path '{p}' detected!")

project_root = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.radiomics_engine import RadiomicsEngine

def _extract_single(rel_p):
    full_p = os.path.join(project_root, "dataset", rel_p)
    try:
        im = Image.open(full_p).convert("L").resize((256, 256))
        im_arr = np.array(im, dtype=np.float32) / 255.0
        engine = RadiomicsEngine()
        feats = engine.extract_features(im_arr)
        vec = engine.vector_from_features(feats)
        vec = np.nan_to_num(vec, nan=0.0, posinf=1.0, neginf=-1.0)
        return vec
    except Exception as e:
        print(f"Error extracting {rel_p}: {e}")
        return np.zeros(26, dtype=np.float32)

def extract_split(df, name, max_workers=6):
    print(f"\n--- Extracting Radiomics for {name} (N={len(df)}) using {max_workers} workers ---")
    t0 = time.time()
    paths = list(df["rel_path"])
    
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(_extract_single, paths))
        
    feats = np.stack(results, axis=0).astype(np.float32)
    elapsed = time.time() - t0
    print(f"Finished {name}: {feats.shape} in {elapsed:.2f}s ({elapsed/len(df):.3f}s/sample)")
    return feats

def main():
    cache_dir = os.path.join(project_root, "experiments", "prototypical_fewshot", "cache")
    os.makedirs(cache_dir, exist_ok=True)
    
    train_csv = os.path.join(project_root, "outputs", "splits", "phase32_clean_train.csv")
    val_csv = os.path.join(project_root, "outputs", "splits", "phase32_clean_val.csv")
    
    df_tr = pd.read_csv(train_csv)
    df_va = pd.read_csv(val_csv)
    
    out_tr_p = os.path.join(cache_dir, "radiomics_clean_train.npz")
    out_va_p = os.path.join(cache_dir, "radiomics_clean_val.npz")
    
    if os.path.exists(out_tr_p) and os.path.exists(out_va_p):
        print("Radiomics cache files already exist. Loading to verify.")
        tr_data = np.load(out_tr_p)
        va_data = np.load(out_va_p)
        print(f"Train radiomics: {tr_data['features'].shape}, Val radiomics: {va_data['features'].shape}")
        return
        
    feats_tr = extract_split(df_tr, "Clean Train", max_workers=6)
    np.savez_compressed(out_tr_p, features=feats_tr, rel_paths=np.array(df_tr["rel_path"]))
    print(f"Saved: {out_tr_p}")
    
    feats_va = extract_split(df_va, "Clean Val", max_workers=6)
    np.savez_compressed(out_va_p, features=feats_va, rel_paths=np.array(df_va["rel_path"]))
    print(f"Saved: {out_va_p}")
    
    # Save feature names
    engine = RadiomicsEngine()
    meta_p = os.path.join(cache_dir, "radiomics_metadata.json")
    with open(meta_p, "w") as f:
        json.dump({"feature_names": engine.feature_names, "dimension": 26}, f, indent=2)
    print(f"Saved metadata: {meta_p}")

if __name__ == "__main__":
    main()
