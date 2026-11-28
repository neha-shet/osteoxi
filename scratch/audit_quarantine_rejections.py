import pandas as pd

df = pd.read_csv("outputs/rare_class_expansion/CANDIDATE_DATASET_REGISTER.csv")
q = df[df["inclusion_status"] == "QUARANTINED"]
print(f"Remaining QUARANTINED cases ({len(q)}):")
for idx, row in q.iterrows():
    print(f"  [{row['candidate_id']}] {row['article_id']} ({row['class']}): {row['rejection_reason']} | {row['notes']}")

q_ftp = df[df["inclusion_status"] == "QUARANTINED_PENDING_INSTITUTIONAL_FTP"]
print(f"\nQUARANTINED_PENDING_INSTITUTIONAL_FTP cases: {len(q_ftp)}")

rej = df[df["inclusion_status"].str.startswith("REJECTED")]
print(f"\nTotal Rejected rows: {len(rej)}")
print(rej["rejection_reason"].value_counts())
