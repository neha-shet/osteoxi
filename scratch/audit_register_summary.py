import pandas as pd
df = pd.read_csv("outputs/rare_class_expansion/CANDIDATE_DATASET_REGISTER.csv")

print("=== CANDIDATE REGISTER STATUS COUNTS ===")
print(df["inclusion_status"].value_counts())

quar = df[df["inclusion_status"] == "QUARANTINED"]
print(f"\n=== REMAINING QUARANTINED ({len(quar)}) ===")
for _, r in quar.iterrows():
    print(f"[{r['candidate_id']}] {r['PMCID']} ({r['class']}) - {r['image_id']}: {r['notes']}")

rej = df[df["inclusion_status"] == "REJECTED"]
print(f"\n=== REJECTED CASES ({len(rej)}) ===")
for _, r in rej.iterrows():
    print(f"[{r['candidate_id']}] {r['PMCID']} ({r['class']}) - Reason: {r['rejection_reason']}")
