import os
import sys
import pandas as pd

project_root = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
locked_csv = os.path.join(project_root, "outputs", "splits", "test_split_LOCKED.csv")
val_csv = os.path.join(project_root, "outputs", "phase31", "manifests", "val.csv")

log_path = os.path.join(project_root, "experiments", "eval_preprocessing_5class", "verify_splits.log")
with open(log_path, "w", encoding="utf-8") as log:
    def p(msg):
        log.write(str(msg) + "\n")
        log.flush()
        print(msg, flush=True)

    p("=== CHECKING LOCKED TEST SPLIT ===")
    df_locked = pd.read_csv(locked_csv)
    p(f"Total rows: {len(df_locked)}")
    p(f"Class name counts:\n{df_locked['class_name'].value_counts()}")
    
    # Check paths
    found_locked = 0
    missing_locked = 0
    for idx, row in df_locked.iterrows():
        rel = row['rel_path']
        # Try candidate paths
        cands = [
            os.path.join(project_root, "dataset", rel),
            os.path.join(project_root, rel),
            os.path.join(project_root, "dataset", row['class_name'], row['filename']),
            os.path.join(project_root, "raw_btxrd", "BTXRD", row['filename']),
        ]
        found = any(os.path.exists(c) for c in cands)
        if found:
            found_locked += 1
        else:
            missing_locked += 1
            if missing_locked <= 5:
                p(f"Missing sample: {row['filename']}, candidates tested: {cands[:2]}")
    p(f"Locked test: {found_locked} found, {missing_locked} missing out of {len(df_locked)}")

    p("\n=== CHECKING VAL MANIFEST (FOLD 0) ===")
    df_val = pd.read_csv(val_csv)
    p(f"Total rows: {len(df_val)}")
    p(f"Class name counts:\n{df_val['class_name'].value_counts()}")
    found_val = 0
    missing_val = 0
    for idx, row in df_val.iterrows():
        img_path = row['image_path']
        full_path = os.path.join(project_root, img_path) if not os.path.isabs(img_path) else img_path
        if os.path.exists(full_path):
            found_val += 1
        else:
            missing_val += 1
            if missing_val <= 5:
                p(f"Missing val sample: {full_path}")
    p(f"Val manifest: {found_val} found, {missing_val} missing out of {len(df_val)}")
    p("DONE")
