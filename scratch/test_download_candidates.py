import os
import sys
import io
import re
import json
import urllib.request
import zipfile
import hashlib
from PIL import Image
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

project_root = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
reg_path = os.path.join(project_root, "outputs", "rare_class_expansion", "CANDIDATE_DATASET_REGISTER.csv")
verified_ew_dir = os.path.join(project_root, "outputs", "rare_class_expansion", "verified", "ewings_sarcoma")
verified_cs_dir = os.path.join(project_root, "outputs", "rare_class_expansion", "verified", "chondrosarcoma")
quar_dir = os.path.join(project_root, "outputs", "rare_class_expansion", "quarantined")
rej_dir = os.path.join(project_root, "outputs", "rare_class_expansion", "rejected")

for d in [verified_ew_dir, verified_cs_dir, quar_dir, rej_dir]:
    os.makedirs(d, exist_ok=True)

df_reg = pd.read_csv(reg_path)

def download_pmc_fig(pid, fig_search_num, preferred_exts=(".jpg", ".png", ".webp", ".jpeg")):
    supp_url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pid}/supplementaryFiles"
    req = urllib.request.Request(supp_url, headers={"User-Agent": "OsteoXAI-Acquisition/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            zbytes = resp.read()
        with zipfile.ZipFile(io.BytesIO(zbytes)) as z:
            names = z.namelist()
            matched = None
            f_num = str(fig_search_num)
            for n in names:
                n_l = n.lower()
                if any(n_l.endswith(ext) for ext in preferred_exts):
                    if f"fig{f_num}" in n_l or f"fig_{f_num}" in n_l or f"fig-{f_num}" in n_l or f"0{f_num}.jpg" in n_l or f"-{f_num}." in n_l:
                        matched = n
                        break
            if not matched:
                for n in names:
                    n_l = n.lower()
                    if any(n_l.endswith(ext) for ext in preferred_exts):
                        matched = n
                        break
            if matched:
                return z.read(matched), os.path.basename(matched)
    except Exception as e:
        print(f"  Error downloading supp for {pid}: {e}")
    return None, None

print("Testing download of PMC13552168, PMC13552156, PMC13244543...")
for pid, fnum in [("PMC13552168", "1"), ("PMC13552156", "1"), ("PMC13244543", "1")]:
    b, name = download_pmc_fig(pid, fnum)
    if b:
        im = Image.open(io.BytesIO(b))
        print(f"[{pid}] Downloaded {name}: size={im.size}, mode={im.mode}")
    else:
        print(f"[{pid}] Failed download")
