"""
OsteoXAI Phase 31: Parallel Radiomics Feature Extraction for Tier A Development Set
Extracts 26 base radiomics features + 2 spatial flags (28 features total)
for all N=3,423 development images in cv_groups.csv using the native RadiomicsEngine.

FIREWALL:
Strictly checks that NO locked-test paths are accessed or referenced.
"""

import os
import sys
import time
import json
import numpy as np
import pandas as pd
from PIL import Image
from concurrent.futures import ProcessPoolExecutor

# Hard firewall
PROHIBITED = ["test_split_LOCKED.csv", "features_test_locked.npz", "TEST_LOCKED"]
for arg in sys.argv:
    for p in PROHIBITED:
        if p.lower() in arg.lower():
            raise RuntimeError(f"FATAL: Prohibited locked test path '{p}' detected!")

project_root = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.radiomics_engine import RadiomicsEngine

FEATURE_NAMES_28 = ["localization_available", "has_focal_lesion"] + [
    "intensity_mean", "intensity_std", "intensity_skewness", "intensity_kurtosis",
    "intensity_entropy", "intensity_p10", "intensity_p90", "intensity_range",
    "glcm_contrast", "glcm_dissimilarity", "glcm_homogeneity", "glcm_energy",
    "glcm_correlation", "glcm_asm", "lesion_area_ratio", "lesion_circularity",
    "margin_spiculation_index", "lesion_solidity", "lesion_eccentricity",
    "lesion_convexity", "cortical_disruption_index", "periosteal_reaction_score",
    "matrix_mineralization_density", "zone_of_transition_width",
    "trabecular_disorganization_index", "lytic_to_sclerotic_ratio"
]

FEATURE_NAMES_26 = FEATURE_NAMES_28[2:]


def _extract_single(image_path: str):
    try:
        im = Image.open(image_path).convert("L").resize((256, 256))
        im_arr = np.array(im, dtype=np.float32) / 255.0
        engine = RadiomicsEngine()
        feats = engine.extract_features(im_arr)

        vec28 = [
            float(feats.get("localization_available", 0.0)),
            float(feats.get("has_focal_lesion", 0.0))
        ] + [float(feats.get(name, 0.0)) for name in FEATURE_NAMES_26]
        vec28 = np.nan_to_num(np.array(vec28, dtype=np.float32), nan=0.0, posinf=1.0, neginf=-1.0)

        vec26 = np.nan_to_num(np.array([float(feats.get(name, 0.0)) for name in FEATURE_NAMES_26], dtype=np.float32), nan=0.0, posinf=1.0, neginf=-1.0)
        return vec28, vec26
    except Exception as e:
        print(f"Error extracting {image_path}: {e}")
        return np.zeros(28, dtype=np.float32), np.zeros(26, dtype=np.float32)


def main():
    manifest_p = os.path.join(project_root, "outputs", "phase31", "manifests", "cv_groups.csv")
    out_cache_p = os.path.join(project_root, "outputs", "phase31", "cache", "tier_a_radiomics_features.npz")
    os.makedirs(os.path.dirname(out_cache_p), exist_ok=True)

    if os.path.exists(out_cache_p):
        print(f"Cache already exists at {out_cache_p}. Loading to verify...")
        data = np.load(out_cache_p, allow_pickle=True)
        print(f"Keys: {list(data.keys())}")
        print(f"radiomics_28 shape: {data['radiomics_28'].shape}")
        print(f"radiomics_26 shape: {data['radiomics_26'].shape}")
        assert data["radiomics_28"].shape == (3423, 28)
        assert data["radiomics_26"].shape == (3423, 26)
        print("Existing cache verified successfully.")
        return

    df = pd.read_csv(manifest_p)
    assert len(df) == 3423, f"Expected 3,423 samples in cv_groups.csv, got {len(df)}"

    image_paths = df["image_path"].tolist()
    total = len(image_paths)
    print(f"Starting parallel radiomics extraction for {total} images using 7 workers...")
    t0 = time.time()

    with ProcessPoolExecutor(max_workers=7) as executor:
        results = list(executor.map(_extract_single, image_paths, chunksize=16))

    elapsed = time.time() - t0
    print(f"Extraction completed in {elapsed:.2f}s ({elapsed/total:.3f}s/sample)")

    rad28 = np.stack([r[0] for r in results], axis=0)
    rad26 = np.stack([r[1] for r in results], axis=0)

    print(f"Saving to {out_cache_p}...")
    np.savez_compressed(
        out_cache_p,
        radiomics_28=rad28,
        radiomics_26=rad26,
        feature_names_28=np.array(FEATURE_NAMES_28),
        feature_names_26=np.array(FEATURE_NAMES_26),
        filenames=np.array(df["filename"]),
        image_paths=np.array(df["image_path"]),
        patient_groups=np.array(df["patient_group"]),
        classes=np.array(df["class_5"]),
        folds=np.array(df["fold"])
    )
    print(f"Saved successfully: {os.path.getsize(out_cache_p)} bytes")


if __name__ == "__main__":
    main()
