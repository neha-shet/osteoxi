import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

with open("scratch/screened_verified_candidates.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("=== DETAILED CAPTION & MODALITY AUDIT ===")
all_arts = {item["article"]["pmcid"]: item for item in data["ewing"] + data["chondrosarcoma"]}

screened_files = [
    ("PMC10090420", "fonc-13-1134324-g001.jpg", "Figure 1"),
    ("PMC11285137", "13256_2024_4670_Fig1_HTML.jpg", "Fig. 1"),
    ("PMC9372841", "WJCC-10-7960-g001.jpg", "Figure 1"),
    ("PMC10781019", "cureus-0015-00000050339-i01.jpg", "Figure 1"),
    ("PMC11735376", "OS-17-288-g001.jpg", "FIGURE 1"),
    ("PMC10823202", "cureus-0015-00000051251-i01.jpg", "Figure 1"),
    ("PMC11087689", "gr3.jpg", "Fig. 3"),
    ("PMC11471749", "gr2.jpg", "Fig. 2"),
    ("PMC11625115", "gr2.jpg", "Fig. 2"),
    ("PMC10046282", "cancers-15-01703-g002.jpg", "Figure 2"),
    ("PMC10046282", "cancers-15-01703-g005.jpg", "Figure 5"),
    ("PMC10046282", "cancers-15-01703-g006.jpg", "Figure 6"),
    ("PMC10046282", "cancers-15-01703-g011.jpg", "Figure 11"),
    ("PMC10046282", "cancers-15-01703-g013.jpg", "Figure 13"),
    ("PMC10046282", "cancers-15-01703-g018.jpg", "Figure 18"),
    ("PMC10095313", "jcm-12-02506-g001.jpg", "Figure 1"),
    ("PMC10095313", "jcm-12-02506-g002.jpg", "Figure 2")
]

for pid, fname, fig_label in screened_files:
    item = all_arts.get(pid)
    if not item:
        continue
    for fig in item["figs"]:
        if fig_label.lower() in fig["label"].lower():
            print(f"\n[{pid}] {fname} -> {fig['label']}")
            print(f"Title: {item['article']['title']}")
            print(f"Caption: {fig['caption']}")
