import pandas as pd
import hashlib

df = pd.read_csv("outputs/rare_class_expansion/CANDIDATE_DATASET_REGISTER.csv")
legacy = df[df["inclusion_status"].str.startswith("INCLUDED_LEGACY")]
print("Legacy sample rows:")
print(legacy[["candidate_id", "class", "patient_id", "image_id"]].head(10))
print("\nUnique legacy patient_id values:")
print(legacy.groupby("class")["patient_id"].nunique())
print("Value counts of patient_id in legacy:")
print(legacy["patient_id"].value_counts().head(5))

print("\nSHA-256 Checkpoint Verification:")
checkpoints = [
    ("backend/weights/bone_tumor_efficientnet.pth", "aef6822ecde06ebc9eeeb2423984534a"),
    ("models/3class/checkpoints/final_frozen_3class_candidate.pth", "d61109db8b4382348aa218ee6501c64e"),
    ("models/3class/checkpoints/EXP_3C_B2.pth", "b87fa658ca1fc74bbf3df91795c612ea")
]
for path, expected_prefix in checkpoints:
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    match = "VERIFIED INVARIANT" if sha.startswith(expected_prefix[:16]) else f"FAIL ({sha})"
    print(f"  {path}: {match} (SHA256: {sha})")
