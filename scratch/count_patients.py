import pandas as pd
df = pd.read_csv("outputs/rare_class_expansion/CANDIDATE_DATASET_REGISTER.csv")

for cls in ["Ewing's Sarcoma", "Chondrosarcoma"]:
    df_cls = df[df["class"] == cls]
    admitted = df_cls[df_cls["inclusion_status"].isin(["INCLUDED_LEGACY_TRAIN", "INCLUDED_LEGACY_VAL", "VERIFIED_CANDIDATE_ADMITTED"])]
    print(f"\n=== {cls} Admitted in Register ===")
    print("Total admitted images:", len(admitted))
    print("Unique patients:", admitted["patient_id"].nunique())
    print("Status counts:\n", admitted["inclusion_status"].value_counts())
    print("Sample patient IDs:", admitted["patient_id"].dropna().unique()[:10])
