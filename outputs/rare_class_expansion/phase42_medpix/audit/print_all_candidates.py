import pandas as pd
from summarize_candidate_images import analyze_cohort, ew_uids, cs_uids

df_ew = analyze_cohort(ew_uids, 'Ewing Sarcoma')
print("=== ALL EWING SARCOMA CANDIDATE IMAGES ===")
for idx, r in df_ew.iterrows():
    print(f"Case: {r['case_id']} | Img: {r['image_id']} | Diag: '{r['diagnosis']}' | Title: '{r['title']}' | Modality: '{r['modality']}' | Plane: '{r['plane']}' | Loc: '{r['location']}'")

df_cs = analyze_cohort(cs_uids, 'Chondrosarcoma')
print("\n=== ALL CHONDROSARCOMA CANDIDATE IMAGES ===")
for idx, r in df_cs.iterrows():
    print(f"Case: {r['case_id']} | Img: {r['image_id']} | Diag: '{r['diagnosis']}' | Title: '{r['title']}' | Modality: '{r['modality']}' | Plane: '{r['plane']}' | Loc: '{r['location']}'")
