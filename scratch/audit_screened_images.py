import json
import urllib.request
import zipfile
import io
import os
import re
from PIL import Image
import numpy as np

with open("scratch/screened_verified_candidates.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Screened Ewing articles:", len(data["ewing"]))
print("Screened Chondrosarcoma articles:", len(data["chondrosarcoma"]))

def check_pmc_supp(pid):
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pid}/supplementaryFiles"
    req = urllib.request.Request(url, headers={"User-Agent": "OsteoXAI-Acquisition/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            zbytes = resp.read()
        with zipfile.ZipFile(io.BytesIO(zbytes)) as z:
            imgs = [n for n in z.namelist() if any(n.lower().endswith(ext) for ext in [".jpg", ".png", ".webp"])]
            return imgs
    except Exception as e:
        return f"Error: {e}"

print("\n--- EWING ARTICLES ---")
for item in data["ewing"]:
    art = item["article"]
    pid = art["pmcid"]
    imgs = check_pmc_supp(pid)
    print(f"\n[{pid}] {art['title'][:70]}")
    for fig in item["figs"]:
        print(f"   Fig: {fig['label']} | Cap: {fig['caption'][:120]}")
    print(f"   Available images in zip: {imgs}")

print("\n--- CHONDROSARCOMA ARTICLES ---")
for item in data["chondrosarcoma"]:
    art = item["article"]
    pid = art["pmcid"]
    imgs = check_pmc_supp(pid)
    print(f"\n[{pid}] {art['title'][:70]}")
    for fig in item["figs"]:
        print(f"   Fig: {fig['label']} | Cap: {fig['caption'][:120]}")
    print(f"   Available images in zip: {imgs}")
