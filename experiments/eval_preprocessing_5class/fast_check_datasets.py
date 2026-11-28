import os
import csv
from collections import Counter

project_root = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
locked_csv = os.path.join(project_root, "outputs", "splits", "test_split_LOCKED.csv")
val_csv = os.path.join(project_root, "outputs", "phase31", "manifests", "val.csv")

log_path = os.path.join(project_root, "experiments", "eval_preprocessing_5class", "dataset_check.txt")
with open(log_path, "w", encoding="utf-8") as out:
    def p(msg):
        out.write(str(msg) + "\n")
        out.flush()

    p("=== CHECKING LOCKED TEST SPLIT ===")
    locked_rows = []
    with open(locked_csv, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            locked_rows.append(r)
    p(f"Total rows in locked test: {len(locked_rows)}")
    
    counts = Counter(r['class_name'] for r in locked_rows)
    for c, n in sorted(counts.items()):
        p(f"  {c}: {n}")
        
    found_locked = 0
    missing_locked = 0
    for r in locked_rows:
        rel = r['rel_path']
        cands = [
            os.path.join(project_root, "dataset", rel),
            os.path.join(project_root, rel),
            os.path.join(project_root, "dataset", r['class_name'], r['filename']),
            os.path.join(project_root, "raw_btxrd", "BTXRD", r['filename']),
        ]
        found_path = None
        for c in cands:
            if os.path.exists(c):
                found_path = c
                break
        if found_path:
            found_locked += 1
        else:
            missing_locked += 1
            if missing_locked <= 3:
                p(f"  Missing: {r['filename']} ({r['class_name']})")
    p(f"Locked test files: {found_locked} found, {missing_locked} missing out of {len(locked_rows)}")

    p("\n=== CHECKING VAL MANIFEST (FOLD 0) ===")
    val_rows = []
    with open(val_csv, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            val_rows.append(r)
    p(f"Total rows in val manifest: {len(val_rows)}")
    val_counts = Counter(r['class_name'] for r in val_rows)
    for c, n in sorted(val_counts.items()):
        p(f"  {c}: {n}")
        
    found_val = 0
    missing_val = 0
    for r in val_rows:
        img_p = r['image_path']
        full_p = os.path.join(project_root, img_p) if not os.path.isabs(img_p) else img_p
        if os.path.exists(full_p):
            found_val += 1
        else:
            missing_val += 1
            if missing_val <= 3:
                p(f"  Missing val: {full_p}")
    p(f"Val manifest files: {found_val} found, {missing_val} missing out of {len(val_rows)}")
    p("COMPLETE")
