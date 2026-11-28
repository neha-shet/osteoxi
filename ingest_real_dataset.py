"""
OsteoXAI Real Dataset Ingestion & Preprocessing Pipeline
Supports ingesting open-source bone oncology datasets (BTXRD, TCIA, Kaggle Bone Cancer, Stanford MURA, DICOM/PNG/JPG exports)
and organizing them into standardized OsteoXAI 5-class diagnostic folders.
"""

import os
import sys
import shutil
import argparse
from pathlib import Path
from PIL import Image

# Import BTXRD organizer if available
try:
    from download_and_setup_btxd import organize_dataset as organize_btxrd_dataset
except ImportError:
    organize_btxrd_dataset = None

# Precise class mappings with exact tokens to avoid substring confusion (e.g. osteochondroma vs osteosarcoma)
CLASS_MAPPINGS = {
    "osteosarcoma": [
        "osteosarcoma", "osteogenic_sarcoma", "high_grade_osteosarcoma", "conventional_osteosarcoma", "telangiectatic_osteosarcoma"
    ],
    "ewings_sarcoma": [
        "ewings_sarcoma", "ewing_sarcoma", "ewings", "ewing", "pnet", "small_round_cell"
    ],
    "chondrosarcoma": [
        "chondrosarcoma", "chondroid_sarcoma", "clear_cell_chondrosarcoma", "dedifferentiated_chondrosarcoma"
    ],
    "benign_bone_lesion": [
        "benign", "osteochondroma", "multiple_osteochondromas", "giant_cell_tumor", "gct", 
        "simple_bone_cyst", "sbc", "bone_cyst", "aneurysmal_bone_cyst", "abc", 
        "enchondroma", "osteofibroma", "fibrous_dysplasia", "non_ossifying_fibroma", 
        "nof", "osteoid_osteoma", "osteoblastoma", "synovial_osteochondroma", "other_bt"
    ],
    "normal_bone": [
        "normal", "healthy", "no_tumor", "negative", "normal_bone", "non_lesion", "control"
    ]
}

def map_name_to_class(name: str) -> str | None:
    """
    Deterministically maps folder or file name to one of 5 classes without substring collisions.
    """
    clean_name = name.lower().replace("-", "_").replace(" ", "_")
    
    # Check Benign specific names first to prevent false matching with malignant substrings
    for benign_token in CLASS_MAPPINGS["benign_bone_lesion"]:
        if benign_token in clean_name:
            return "benign_bone_lesion"

    # Check other classes
    for standard_class in ["osteosarcoma", "ewings_sarcoma", "chondrosarcoma", "normal_bone"]:
        for alias in CLASS_MAPPINGS[standard_class]:
            if alias in clean_name:
                return standard_class

    return None

def ingest_dataset(source_dir: str, target_dir: str = "dataset", copy_files: bool = True):
    source_path = Path(source_dir)
    target_path = Path(target_dir)
    
    if not source_path.exists():
        print(f"[ERROR] Source directory does not exist: {source_dir}")
        return

    # Check if this is a BTXRD directory (has dataset.xlsx or raw_btxrd/BTXRD)
    excel_candidates = list(source_path.glob("**/dataset.xlsx"))
    if excel_candidates and organize_btxrd_dataset is not None:
        btxrd_root = excel_candidates[0].parent
        print(f"[INFO] Detected official BTXRD dataset at: {btxrd_root}")
        print("[INFO] Running high-precision BTXRD parser with clinical annotations...")
        organize_btxrd_dataset(raw_dir=str(btxrd_root), target_dir=str(target_path))
        return

    # General directory tree parser (Kaggle, TCIA, custom folder structure)
    for cls in CLASS_MAPPINGS.keys():
        (target_path / cls).mkdir(parents=True, exist_ok=True)
        
    valid_extensions = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}
    ingested_counts = {cls: 0 for cls in CLASS_MAPPINGS.keys()}
    unmapped_count = 0
    
    print(f"Scanning source directory: {source_path}")
    
    for root, dirs, files in os.walk(source_path):
        current_dir_name = os.path.basename(root)
        matched_class = map_name_to_class(current_dir_name)
        
        for file in files:
            ext = os.path.splitext(file)[1].lower()
            if ext not in valid_extensions:
                continue
                
            src_file_path = os.path.join(root, file)
            file_class = matched_class or map_name_to_class(file)
            
            if file_class:
                dest_file_name = f"{Path(root).name}_{file}" if root != str(source_path) else file
                dest_path = target_path / file_class / dest_file_name
                
                try:
                    if copy_files:
                        with Image.open(src_file_path) as img:
                            img_converted = img.convert("L")
                            img_converted.save(dest_path.with_suffix(".png"))
                    ingested_counts[file_class] += 1
                except Exception as e:
                    print(f"  [Warning] Could not process {file}: {e}")
            else:
                unmapped_count += 1

    print("\n" + "=" * 60)
    print("  OsteoXAI Dataset Ingestion Summary")
    print("=" * 60)
    for cls, count in ingested_counts.items():
        print(f"  * {cls.replace('_', ' ').title():<22}: {count} images")
    print(f"  * Unmapped / Skipped Files: {unmapped_count}")
    print("=" * 60)
    print(f"Dataset ready at: {target_path.absolute()}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest real bone tumor X-ray dataset into OsteoXAI")
    parser.add_argument("--source", type=str, default="raw_btxrd", help="Path to raw dataset folder (BTXRD, Kaggle, etc.)")
    parser.add_argument("--target", type=str, default="dataset", help="Target dataset directory (default: dataset)")
    args = parser.parse_args()
    
    ingest_dataset(args.source, args.target)
