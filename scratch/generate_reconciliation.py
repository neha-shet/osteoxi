import json
import pandas as pd

master_df = pd.read_csv('outputs/phase31/manifests/MASTER_DATASET_MANIFEST.csv')
dev_df = pd.read_csv('outputs/phase31/manifests/MASTER_DEVELOPMENT_MANIFEST.csv')

total_radiographs = len(master_df)
unique_sha256 = len(master_df['sha256'].unique())
duplicate_images = total_radiographs - unique_sha256
unique_patients_master = len(master_df['patient_group'].dropna().unique())

# Counts by class
class_counts = {}
for c_id in range(5):
    sub = master_df[master_df['class_5'] == c_id]
    c_name = sub['class_name'].iloc[0] if len(sub) > 0 else f"CLASS_{c_id}"
    class_counts[c_name] = {
        "radiograph_count": len(sub),
        "unique_patient_group_count": len(sub['patient_group'].dropna().unique())
    }

# Counts by source_pool
pool_counts = {}
for p in master_df['source_pool'].unique():
    sub = master_df[master_df['source_pool'] == p]
    pool_counts[str(p)] = {
        "radiograph_count": len(sub),
        "unique_patient_group_count": len(sub['patient_group'].dropna().unique())
    }

# Counts by tier
tier_counts = {}
for t in master_df['tier'].unique():
    sub = master_df[master_df['tier'] == t]
    tier_counts[str(t)] = {
        "radiograph_count": len(sub),
        "unique_patient_group_count": len(sub['patient_group'].dropna().unique())
    }

# Counts by anatomical site
site_counts = {}
for s in master_df['anatomical_site'].fillna('Unknown').unique():
    sub = master_df[master_df['anatomical_site'].fillna('Unknown') == s]
    site_counts[str(s)] = {
        "radiograph_count": len(sub),
        "unique_patient_group_count": len(sub['patient_group'].dropna().unique())
    }

# Specific partitions
dev_sub = master_df[master_df['tier'] == 'A']
holdout_sub = master_df[master_df['tier'] == 'B']
locked_sub = master_df[master_df['tier'] == 'C']
quarantine_sub = master_df[master_df['tier'].isin(['D', 'E', 'F', 'G', 'H', 'I'])]

recon_json = {
    "summary": {
        "total_audited_radiographs": total_radiographs,
        "unique_sha256_images": unique_sha256,
        "duplicate_images_quarantined": duplicate_images,
        "unique_patient_group_count_master": unique_patients_master,
        "development_pool_tier_a": {
            "radiograph_count": len(dev_sub),
            "unique_patient_group_count": len(dev_sub['patient_group'].dropna().unique())
        },
        "external_holdout_tier_b": {
            "radiograph_count": len(holdout_sub),
            "unique_patient_group_count": len(holdout_sub['patient_group'].dropna().unique())
        },
        "locked_test_tier_c": {
            "radiograph_count": len(locked_sub),
            "unique_patient_group_count": len(locked_sub['patient_group'].dropna().unique()),
            "status": "SEALED / NOT ACCESSED"
        },
        "quarantined_records_tier_d_to_i": {
            "radiograph_count": len(quarantine_sub),
            "unique_patient_group_count": len(quarantine_sub['patient_group'].dropna().unique())
        }
    },
    "counts_by_class": class_counts,
    "counts_by_tier": tier_counts,
    "counts_by_source_pool": pool_counts,
    "counts_by_anatomical_site": site_counts
}

# Save JSON
with open('outputs/phase31/reports/dataset_reconciliation.json', 'w', encoding='utf-8') as f:
    json.dump(recon_json, f, indent=2)

# Build flattened CSV summary
rows = []
for c_name, counts in class_counts.items():
    rows.append({
        "category": "Class",
        "name": c_name,
        "radiograph_count": counts["radiograph_count"],
        "unique_patient_group_count": counts["unique_patient_group_count"]
    })

for t_name, counts in tier_counts.items():
    rows.append({
        "category": "Governance Tier",
        "name": t_name,
        "radiograph_count": counts["radiograph_count"],
        "unique_patient_group_count": counts["unique_patient_group_count"]
    })

for p_name, counts in pool_counts.items():
    rows.append({
        "category": "Source Pool",
        "name": p_name,
        "radiograph_count": counts["radiograph_count"],
        "unique_patient_group_count": counts["unique_patient_group_count"]
    })

recon_csv = pd.DataFrame(rows)
recon_csv.to_csv('outputs/phase31/reports/dataset_reconciliation.csv', index=False)

print("Saved dataset_reconciliation.json and dataset_reconciliation.csv successfully.")
