import json, sys
sys.stdout.reconfigure(encoding="utf-8")
with open("scratch/verified_clean_pool.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for i, c in enumerate(data["ewing"][:8]):
    print(f"\n[{i+1}] {c['pmcid']} | {c['fig_label']} | {c['filename']}")
    print(f"Title: {c['title']}")
    print(f"Caption: {c['caption']}")
