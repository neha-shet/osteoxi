import os
import glob
from collections import Counter

data_sources = {
    "NORMAL": [
        "dataset/normal_bone/*.*",
        "data/external/normal_expansion/*.*"
    ],
    "BENIGN": [
        "dataset/benign_bone_lesion/*.*",
        "data/external/benign_expansion/*.*"
    ],
    "OSTEOSARCOMA": [
        "dataset/osteosarcoma/*.*"
    ],
    "EWING": [
        "dataset/ewings_sarcoma/*.*",
        "data/external/rare_class_expansion_v2/ewing/*.*",
        "data/external/verified_rare_cases/ewing/*.*"
    ],
    "CHONDROSARCOMA": [
        "dataset/chondrosarcoma/*.*",
        "data/external/rare_class_expansion_v2/chondrosarcoma/*.*",
        "data/external/verified_rare_cases/chondrosarcoma/*.*"
    ]
}

print("=== INVENTORY OF ALL AVAILABLE LABELED RADIOGRAPHS ===")
total_files = 0
for cls_name, patterns in data_sources.items():
    all_files = []
    for pat in patterns:
        matched = [f for f in glob.glob(pat) if f.lower().endswith(('.jpg', '.png', '.jpeg'))]
        all_files.extend(matched)
    unique_files = list(set(all_files))
    total_files += len(unique_files)
    print(f"Class {cls_name:15s}: {len(unique_files):5d} distinct images")
print(f"Total labeled images available: {total_files}")
