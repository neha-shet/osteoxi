import json
import os
import sys
import io
import re
import urllib.request
import zipfile
from PIL import Image
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

with open("scratch/strictly_verified_pool.json", "r", encoding="utf-8") as f:
    pool = json.load(f)

def get_zip_images(pid):
    supp_url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pid}/supplementaryFiles"
    req = urllib.request.Request(supp_url, headers={"User-Agent": "OsteoXAI-Acquisition/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            zbytes = resp.read()
        with zipfile.ZipFile(io.BytesIO(zbytes)) as z:
            imgs = {}
            for n in z.namelist():
                if any(n.lower().endswith(ext) for ext in [".jpg", ".png", ".webp"]):
                    imgs[os.path.basename(n)] = z.read(n)
            return imgs
    except Exception as e:
        return None

print("=== CHECKING CANDIDATES FOR PURE DIAGNOSTIC RADIOGRAPHS ===")

viable_ewing = []
for item in pool["ewing"]:
    pid = item["article"]["pmcid"]
    imgs = get_zip_images(pid)
    if not imgs:
        continue
    for fig in item["figs"]:
        cap = fig["caption"]
        if any(w in cap.lower() for w in ["postoperative", "post-operative", "post-tumor", "after 2 years", "after 4 months", "day 1 postop", "healed", "reconstruction"]):
            continue
        if "chest" in cap.lower() and "clavicle" not in item["article"]["title"].lower() and "rib" not in item["article"]["title"].lower():
            continue
        matching_fn = None
        num_match = re.search(r"\d+", fig["label"])
        if num_match:
            n = num_match.group(0)
            for fn in imgs.keys():
                fn_l = fn.lower()
                if f"fig{n}" in fn_l or f"fig_{n}" in fn_l or f"fig-{n}" in fn_l or f"g0{n}" in fn_l or f"g{n}." in fn_l or f"0{n}.jpg" in fn_l:
                    matching_fn = fn
                    break
        if matching_fn:
            im = Image.open(io.BytesIO(imgs[matching_fn]))
            arr = np.array(im.convert("RGB"))
            cdiff = float(np.mean(np.abs(arr[:, :, 0].astype(float) - arr[:, :, 1].astype(float))))
            if cdiff < 15.0 and min(im.size) >= 200:
                viable_ewing.append({
                    "pmcid": pid,
                    "title": item["article"]["title"],
                    "fig_label": fig["label"],
                    "caption": cap,
                    "filename": matching_fn,
                    "size": im.size
                })
                print(f"[VIABLE EWING] {pid} {fig['label']}: {item['article']['title'][:55]} | {matching_fn} | size={im.size}")

viable_cs = []
for item in pool["chondrosarcoma"]:
    pid = item["article"]["pmcid"]
    imgs = get_zip_images(pid)
    if not imgs:
        continue
    for fig in item["figs"]:
        cap = fig["caption"]
        if any(w in cap.lower() for w in ["postoperative", "post-operative", "follow-up", "follow up", "postsurgery", "prosthesis", "reconstruction"]):
            continue
        matching_fn = None
        num_match = re.search(r"\d+", fig["label"])
        if num_match:
            n = num_match.group(0)
            for fn in imgs.keys():
                fn_l = fn.lower()
                if f"fig{n}" in fn_l or f"fig_{n}" in fn_l or f"fig-{n}" in fn_l or f"g0{n}" in fn_l or f"g{n}." in fn_l or f"0{n}.jpg" in fn_l:
                    matching_fn = fn
                    break
        if matching_fn:
            im = Image.open(io.BytesIO(imgs[matching_fn]))
            arr = np.array(im.convert("RGB"))
            cdiff = float(np.mean(np.abs(arr[:, :, 0].astype(float) - arr[:, :, 1].astype(float))))
            if cdiff < 15.0 and min(im.size) >= 200:
                viable_cs.append({
                    "pmcid": pid,
                    "title": item["article"]["title"],
                    "fig_label": fig["label"],
                    "caption": cap,
                    "filename": matching_fn,
                    "size": im.size
                })
                print(f"[VIABLE CHONDRO] {pid} {fig['label']}: {item['article']['title'][:55]} | {matching_fn} | size={im.size}")

print(f"\nSummary of viable clean plain radiographs:")
print(f"Ewing candidates: {len(viable_ewing)}")
print(f"Chondrosarcoma candidates: {len(viable_cs)}")

with open("scratch/verified_clean_pool.json", "w", encoding="utf-8") as f:
    json.dump({"ewing": viable_ewing, "chondrosarcoma": viable_cs}, f, indent=2)
