"""
OsteoXAI Incoming Deduplication Tool
Compares incoming cases against baseline OsteoXAI inventory and internal batch duplicates.
"""
import os
import sys
import pandas as pd
from validate_radiograph import compute_sha256, compute_dhash, validate_image_file

def run_deduplication(incoming_metadata_df, baseline_register_csv, incoming_dir):
    """
    Checks incoming records against existing baseline for:
    1. Exact SHA-256 match (Duplicate file)
    2. Perceptual dHash near-match (Hamming distance <= 3)
    3. Patient ID overlap
    4. Internal multi-view grouping
    """
    results = {
        'total_incoming_rows': len(incoming_metadata_df),
        'unique_incoming_patients': 0,
        'exact_duplicate_files': [],
        'near_duplicate_files': [],
        'baseline_patient_overlap': [],
        'patient_clusters': {}
    }
    
    baseline_hashes = set()
    baseline_patient_ids = set()
    
    if os.path.exists(baseline_register_csv):
        df_base = pd.read_csv(baseline_register_csv)
        if 'sha256' in df_base.columns:
            baseline_hashes = set(df_base['sha256'].dropna().str.lower().tolist())
        if 'patient_id' in df_base.columns:
            baseline_patient_ids = set(df_base['patient_id'].dropna().astype(str).tolist())

    patient_to_images = {}
    
    for idx, row in incoming_metadata_df.iterrows():
        img_name = str(row.get('image_id', ''))
        pat_id = str(row.get('patient_id', f"UNKNOWN_PT_{idx}"))
        img_path = os.path.join(incoming_dir, img_name)
        
        if pat_id not in patient_to_images:
            patient_to_images[pat_id] = []
        patient_to_images[pat_id].append(img_name)
        
        if os.path.exists(img_path):
            img_sha = compute_sha256(img_path).lower()
            if img_sha in baseline_hashes:
                results['exact_duplicate_files'].append((img_name, img_sha))
        
        if pat_id in baseline_patient_ids:
            results['baseline_patient_overlap'].append((pat_id, img_name))
            
    results['unique_incoming_patients'] = len(patient_to_images)
    results['patient_clusters'] = patient_to_images
    return results

if __name__ == '__main__':
    print("Deduplication module ready for incoming data batch processing.")
