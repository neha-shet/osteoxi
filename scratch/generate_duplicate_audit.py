import pandas as pd

master_df = pd.read_csv('outputs/phase31/manifests/MASTER_DATASET_MANIFEST.csv')

rows = []
for _, r in master_df.iterrows():
    tier = str(r.get('tier', ''))
    source = str(r.get('source_pool', ''))
    fn = str(r.get('filename', ''))
    sha = str(r.get('sha256', ''))
    phash = str(r.get('dhash', ''))
    pt = str(r.get('patient_group', ''))
    c5 = int(r.get('class_5', -1))

    is_dup = False
    reason = "Unique diagnostic plain radiograph admitted to development pool."

    if tier == 'D':
        is_dup = True
        if 'raw_btxrd' in source:
            reason = "Exact SHA-256 byte duplicate from raw_btxrd mirror directory of canonical dataset/"
        else:
            reason = "Perceptual / byte duplicate collision detected and quarantined."
    elif tier == 'C':
        reason = "Locked test split asset (Permanently sealed, zero development access)."
    elif tier == 'B':
        reason = "External holdout dataset (Permanently isolated, zero development access)."
    elif tier in ['E', 'F', 'G', 'H', 'I']:
        reason = f"Quarantined due to data governance rules: {r.get('exclusion_reason', 'Governance quarantine')}."

    rows.append({
        'filename': fn,
        'sha256': sha,
        'perceptual_hash': phash,
        'patient_group': pt,
        'class_5': c5,
        'source_pool': source,
        'governance_tier': tier,
        'duplicate_candidate': 'YES' if is_dup else 'NO',
        'reason': reason
    })

dup_df = pd.DataFrame(rows)
dup_df.to_csv('outputs/phase31/reports/duplicate_audit_candidate_report.csv', index=False)
dup_df.to_csv('outputs/phase31/manifests/duplicate_audit_candidates.csv', index=False)

n_dups = len(dup_df[dup_df['duplicate_candidate'] == 'YES'])
print(f"Generated duplicate audit candidate report: {len(dup_df)} total records, {n_dups} duplicate candidates flagged.")
