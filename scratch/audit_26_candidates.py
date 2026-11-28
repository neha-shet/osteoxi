import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

with open("scratch/verified_clean_pool.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("=== DETAILED CLINICAL & RADIOLOGICAL AUDIT ===")

print("\n--- EWING CANDIDATES (10) ---")
for i, c in enumerate(data["ewing"]):
    print(f"\n[{i+1}] {c['pmcid']} | {c['fig_label']} | {c['filename']}")
    print(f"Title: {c['title']}")
    print(f"Caption: {c['caption']}")

print("\n--- CHONDROSARCOMA CANDIDATES (16) ---")
for i, c in enumerate(data["chondrosarcoma"]):
    print(f"\n[{i+1}] {c['pmcid']} | {c['fig_label']} | {c['filename']}")
    print(f"Title: {c['title']}")
    print(f"Caption: {c['caption']}")
