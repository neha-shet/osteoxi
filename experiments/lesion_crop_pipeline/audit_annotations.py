import os
import json
from collections import defaultdict

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
EXP_DIR = os.path.join(PROJECT_ROOT, "experiments", "lesion_crop_pipeline")
os.makedirs(EXP_DIR, exist_ok=True)

gt_path = os.path.join(PROJECT_ROOT, "dataset", "ground_truth_annotations.json")
with open(gt_path, "r", encoding="utf-8") as f:
    gt_data = json.load(f)

annot_counts = defaultdict(int)
total_boxes = defaultdict(int)

for rel_p, data in gt_data.items():
    cname = rel_p.split("/")[0]
    shapes = data.get("shapes", [])
    if len(shapes) > 0:
        annot_counts[cname] += 1
        total_boxes[cname] += len(shapes)

print("Annotated image counts per category:")
for c, cnt in annot_counts.items():
    print(f"  {c}: {cnt} images ({total_boxes[c]} total shapes)")
