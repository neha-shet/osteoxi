import json
import re

with open("scratch/pure_screened_candidates.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print(f"Total Ewing raw hits: {len(data['ewing'])}")
print(f"Total Chondro raw hits: {len(data['chondrosarcoma'])}")

# Strict diagnosis filter
def is_true_ewing(title, caption):
    t_l = (title + " " + caption).lower()
    # Must explicitly mention ewing
    if "ewing" not in t_l:
        return False
    # Must NOT be a mimic or another diagnosis
    mimics = ["mimic", "osteomyelitis", "lymphoma", "rosai-dorfman", "osteosarcoma", "adamantinoma", "chordoma", "tuberculosis", "carcinoma", "cysts"]
    for m in mimics:
        if m in title.lower():
            return False
    return True

def is_true_chondro(title, caption):
    t_l = (title + " " + caption).lower()
    if not any(k in t_l for k in ["chondrosarcoma", "atypical cartilaginous"]):
        return False
    mimics = ["mimic", "mimicking", "enchondroma", "osteochondroma", "giant cell tumor", "chordoma", "osteosarcoma", "melanoma", "gouty", "adenocarcinoma", "chondroblastoma"]
    for m in mimics:
        if m in title.lower() and not any(k in title.lower() for k in ["degenerated", "dedifferentiated", "transformed"]):
            return False
    return True

ew_verified_arts = []
for item in data["ewing"]:
    art = item["article"]
    title = art["title"]
    valid_figs = []
    for fig in item["figs"]:
        if is_true_ewing(title, fig["caption"]):
            valid_figs.append(fig)
    if valid_figs and is_true_ewing(title, ""):
        ew_verified_arts.append({"article": art, "figs": valid_figs})

cs_verified_arts = []
for item in data["chondrosarcoma"]:
    art = item["article"]
    title = art["title"]
    valid_figs = []
    for fig in item["figs"]:
        if is_true_chondro(title, fig["caption"]):
            valid_figs.append(fig)
    if valid_figs and is_true_chondro(title, ""):
        cs_verified_arts.append({"article": art, "figs": valid_figs})

print(f"\nStrictly verified Ewing articles: {len(ew_verified_arts)}")
for a in ew_verified_arts:
    print(f"  [{a['article']['pmcid']}] {a['article']['title'][:75]}")

print(f"\nStrictly verified Chondrosarcoma articles: {len(cs_verified_arts)}")
for a in cs_verified_arts:
    print(f"  [{a['article']['pmcid']}] {a['article']['title'][:75]}")

with open("scratch/strictly_verified_pool.json", "w", encoding="utf-8") as f:
    json.dump({"ewing": ew_verified_arts, "chondrosarcoma": cs_verified_arts}, f, indent=2)
