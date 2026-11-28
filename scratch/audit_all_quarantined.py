import os
import sys
import pandas as pd
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8")

df = pd.read_csv("outputs/rare_class_expansion/CANDIDATE_DATASET_REGISTER.csv")
quar = df[df["inclusion_status"] == "QUARANTINED"]

quar_dir = "outputs/rare_class_expansion/quarantined"
raw_dir = "outputs/rare_class_expansion/raw_candidates"

results = []
for idx, (_, r) in enumerate(quar.iterrows()):
    cid = r["candidate_id"]
    pmcid = r["PMCID"]
    cls = r["class"]
    fig = r["figure_number"]
    img_name = r["image_id"]
    notes = str(r["notes"])
    
    # Locate image
    img_path = None
    for d in [quar_dir, raw_dir, os.path.join(raw_dir, "PMC_OPEN_ACCESS")]:
        p = os.path.join(d, img_name)
        if os.path.exists(p):
            img_path = p
            break
        # Check without prefix
        base = os.path.basename(img_name)
        p = os.path.join(d, base)
        if os.path.exists(p):
            img_path = p
            break

    im_info = "FILE_NOT_FOUND"
    w, h, mode = 0, 0, ""
    if img_path and os.path.exists(img_path):
        try:
            im = Image.open(img_path)
            w, h, mode = im.width, im.height, im.mode
            im_info = f"{w}x{h} ({mode})"
        except Exception as e:
            im_info = f"ERROR: {e}"

    results.append({
        "cid": cid,
        "pmcid": pmcid,
        "class": cls,
        "fig": fig,
        "img_name": img_name,
        "img_path": img_path,
        "im_info": im_info,
        "w": w, "h": h,
        "notes": notes
    })

print(f"Audited {len(results)} quarantined items.\n")
for r in results:
    print("=" * 80)
    print(f"Candidate: {r['cid']} | PMCID: {r['pmcid']} | Class: {r['class']} | Fig: {r['fig']}")
    print(f"Image File: {r['img_name']} -> {r['im_info']}")
    print(f"Notes/Caption: {r['notes']}")
