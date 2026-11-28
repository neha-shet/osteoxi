import os
import hashlib
import json

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"

def get_hashes(d):
    h = {}
    full_d = os.path.join(PROJECT_ROOT, d)
    if not os.path.exists(full_d):
        return h
    for root, _, files in os.walk(full_d):
        for f in files:
            if f.lower().endswith(('.png', '.jpg', '.jpeg')):
                p = os.path.join(root, f)
                with open(p, 'rb') as fp:
                    h[hashlib.sha256(fp.read()).hexdigest()] = os.path.relpath(p, full_d)
    return h

ds_hashes = get_hashes('dataset')
print(f"Total dataset images hashed: {len(ds_hashes)}", flush=True)

for sub in ['verified_rare_cases', 'rare_class_expansion_v2', 'normal_expansion', 'benign_expansion']:
    p = os.path.join('data', 'external', sub)
    sub_hashes = get_hashes(p)
    overlap = set(sub_hashes.keys()) & set(ds_hashes.keys())
    print(f"{sub}: total={len(sub_hashes)}, overlap with dataset={len(overlap)}", flush=True)
    if len(overlap) > 0:
        for o in list(overlap)[:5]:
            print(f"   Leakage: {sub_hashes[o]} <===> {ds_hashes[o]}", flush=True)

# Also check 152 evaluation cases from calibrate_and_evaluate_classifier.py
# Check where the 152 samples came from:
# - 8 verified PMC rare cases
# - 69 rare v2 cases (43 chondrosarcoma, 26 ewing)
# - 30 external normal
# - 20 external benign
# - 25 osteosarcoma from dataset/osteosarcoma
print("\n--- 152 EVALUATION COHORT COMPOSITION ---", flush=True)
print("1. Osteosarcoma (N=25): Taken DIRECTLY from dataset/osteosarcoma/ -> 100% TRAINED ON by ensemble checkpoints!", flush=True)
