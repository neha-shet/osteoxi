import pandas as pd
import numpy as np

cv_df = pd.read_csv('outputs/phase31/manifests/cv_groups.csv')

# Verify patient isolation
fold_leakage = False
for f1 in range(5):
    pts1 = set(cv_df[cv_df['fold'] == f1]['patient_group'])
    for f2 in range(f1 + 1, 5):
        pts2 = set(cv_df[cv_df['fold'] == f2]['patient_group'])
        intersect = pts1.intersection(pts2)
        if intersect:
            print(f"Leakage detected between fold {f1} and {f2}: {intersect}")
            fold_leakage = True

assert not fold_leakage, "Cross-fold patient leakage detected!"

rows = []
for f in range(5):
    f_df = cv_df[cv_df['fold'] == f]
    n_rads = len(f_df)
    n_pts = len(f_df['patient_group'].unique())
    counts_5 = f_df['class_5'].value_counts().to_dict()

    rows.append({
        'fold': f,
        'total_radiographs': n_rads,
        'unique_patient_groups': n_pts,
        'support_NORMAL': counts_5.get(0, 0),
        'support_BENIGN': counts_5.get(1, 0),
        'support_OSTEOSARCOMA': counts_5.get(2, 0),
        'support_EWING': counts_5.get(3, 0),
        'support_CHONDROSARCOMA': counts_5.get(4, 0),
        'pct_NORMAL': f"{(counts_5.get(0, 0)/n_rads)*100:.1f}%",
        'pct_BENIGN': f"{(counts_5.get(1, 0)/n_rads)*100:.1f}%",
        'pct_OSTEOSARCOMA': f"{(counts_5.get(2, 0)/n_rads)*100:.1f}%",
        'pct_EWING': f"{(counts_5.get(3, 0)/n_rads)*100:.2f}%",
        'pct_CHONDROSARCOMA': f"{(counts_5.get(4, 0)/n_rads)*100:.2f}%"
    })

summary_df = pd.DataFrame(rows)
summary_df.to_csv('outputs/phase31/reports/cv_fold_summary.csv', index=False)
print("Generated outputs/phase31/reports/cv_fold_summary.csv:")
print(summary_df.to_string(index=False))
