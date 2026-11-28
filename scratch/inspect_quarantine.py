import sys
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')

df = pd.read_csv("outputs/rare_class_expansion/CANDIDATE_DATASET_REGISTER.csv")
quar = df[df["inclusion_status"] == "QUARANTINED"]
print(f"Total Quarantined: {len(quar)}")
for idx, (_, r) in enumerate(quar.iterrows()):
    cid = r["candidate_id"]
    pmcid = r["PMCID"]
    cls = r["class"]
    fig = r["figure_number"]
    img = r["image_id"]
    notes = str(r["notes"])[:120].replace('\n', ' ')
    print(f"{idx+1:2d}. [{cid}] {pmcid} ({cls}) - Fig: {fig}")
    print(f"    Image: {img}")
    print(f"    Notes: {notes}\n")
