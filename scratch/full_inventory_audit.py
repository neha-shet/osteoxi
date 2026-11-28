import pandas as pd
import os
import hashlib

df = pd.read_csv("outputs/rare_class_expansion/CANDIDATE_DATASET_REGISTER.csv")

print("=================================================================")
print("          OSTEOXAI RARE-CLASS EXPANSION MASTER AUDIT             ")
print("=================================================================")

print(f"Total Rows in Register: {len(df)}")
print("\nInclusion Status Distribution:")
print(df["inclusion_status"].value_counts())

admitted = df[df["inclusion_status"] == "VERIFIED_CANDIDATE_ADMITTED"]
print(f"\nTotal Admitted Verified Candidates in Register: {len(admitted)}")
print(admitted["class"].value_counts())

ew_admitted = admitted[admitted["class"] == "Ewing's Sarcoma"]
ew_admitted_pats = ew_admitted["patient_id"].unique()
leg_ew = df[(df["class"] == "Ewing's Sarcoma") & (df["inclusion_status"].str.startswith("INCLUDED_LEGACY"))]["patient_id"].unique()
all_ew_pats = set(ew_admitted_pats).union(set(leg_ew))

cs_admitted = admitted[admitted["class"] == "Chondrosarcoma"]
cs_admitted_pats = cs_admitted["patient_id"].unique()
leg_cs = df[(df["class"] == "Chondrosarcoma") & (df["inclusion_status"].str.startswith("INCLUDED_LEGACY"))]["patient_id"].unique()
all_cs_pats = set(cs_admitted_pats).union(set(leg_cs))

print("\n--- PATIENT & IMAGE INVENTORY ---")
print(f"Ewing's Sarcoma:")
print(f"  Legacy Cohort Patients:        {len(leg_ew)} (30 radiographs)")
print(f"  External Admitted Patients:    {len(ew_admitted_pats)} ({len(ew_admitted)} radiographs)")
print(f"  Total Unique Ewing Patients:   {len(all_ew_pats)}")
print(f"  Total Ewing Radiographs:       {30 + len(ew_admitted)}")
print(f"  Deficit to >= 50 Patient Gate: {max(0, 50 - len(all_ew_pats))} patients needed (Current: {len(all_ew_pats)}/50)")

print(f"\nChondrosarcoma:")
print(f"  Legacy Cohort Patients:        {len(leg_cs)} (18 radiographs)")
print(f"  External Admitted Patients:    {len(cs_admitted_pats)} ({len(cs_admitted)} radiographs)")
print(f"  Total Unique Chondro Patients: {len(all_cs_pats)}")
print(f"  Total Chondro Radiographs:     {18 + len(cs_admitted)}")
print(f"  Deficit to >= 50 Patient Gate: {max(0, 50 - len(all_cs_pats))} patients needed (Current: {len(all_cs_pats)}/50)")

ew_files = os.listdir("outputs/rare_class_expansion/verified/ewings_sarcoma")
cs_files = os.listdir("outputs/rare_class_expansion/verified/chondrosarcoma")
print(f"\nFilesystem Check:")
print(f"  outputs/rare_class_expansion/verified/ewings_sarcoma/: {len(ew_files)} files")
print(f"  outputs/rare_class_expansion/verified/chondrosarcoma/: {len(cs_files)} files")

checkpoints = [
    ("backend/weights/bone_tumor_efficientnet.pth", "aef6822ecde06ebc9eeeb2423984534a"),
    ("models/3class/checkpoints/final_frozen_3class_candidate.pth", "d61109db8b4382348aa218ee6501c64e"),
    ("models/3class/checkpoints/EXP_3C_B2.pth", "b87fa658ca1fc74bbf3df91795c612ea")
]
print("\nCheckpoint Integrity Verification:")
for path, expected in checkpoints:
    if os.path.exists(path):
        h = hashlib.md5(open(path, "rb").read()).hexdigest()
        match = "VERIFIED (INVARIANT)" if h == expected else f"MISMATCH: {h}"
        print(f"  {path}: {match}")
    else:
        print(f"  {path}: NOT FOUND")
