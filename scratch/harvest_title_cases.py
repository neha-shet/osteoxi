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

pmc_candidates = [
    # Ewing's Sarcoma candidates
    ("PMC12648448", "Ewing's Sarcoma", "Ewing sarcoma of Calcaneus"),
    ("PMC9372841", "Ewing's Sarcoma", "Ewing sarcoma of Proximal Tibia"),
    ("PMC11043969", "Ewing's Sarcoma", "Ewing sarcoma of Distal Fibula"),
    ("PMC11735376", "Ewing's Sarcoma", "Ewing sarcoma of Talus-Calcaneus"),
    # Chondrosarcoma candidates
    ("PMC11760296", "Chondrosarcoma", "Chondrosarcoma of Proximal Tibia"),
    ("PMC10569363", "Chondrosarcoma", "Chondrosarcoma of Iliac Bone"),
    ("PMC11381066", "Chondrosarcoma", "Chondrosarcoma of Proximal Humerus"),
    ("PMC10823202", "Chondrosarcoma", "Chondrosarcoma of Fourth Rib"),
    ("PMC11563767", "Chondrosarcoma", "Chondrosarcoma of Scapula"),
    ("PMC12276759", "Chondrosarcoma", "Chondrosarcoma of Acetabulum"),
    ("PMC10226635", "Chondrosarcoma", "Chondrosarcoma of Great Toe")
]

def audit_case(pid, tumor_cls, desc):
    print(f"\n--- Checking {pid} ({tumor_cls}): {desc} ---")
    xml_url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pid}/fullTextXML"
    req = urllib.request.Request(xml_url, headers={"User-Agent": "OsteoXAI-Acquisition/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            xml = resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"  Failed XML fetch: {e}")
        return None

    # Check for veterinary exclusion
    if re.search(r"\b(canine|feline|dogs?|cats?|veterinary)\b", xml, re.I):
        print("  Excluded: Veterinary terms detected.")
        return None

    # Find plain radiograph figures
    figs = re.finditer(r"<fig[^>]*id=[\"']?([^\"'>\s]+)[\"']?[^>]*>(.*?)</fig>", xml, re.DOTALL)
    matched_figs = []
    for m in figs:
        fid = m.group(1)
        fc = m.group(2)
        lbl_m = re.search(r"<label>(.*?)</label>", fc)
        cap_m = re.search(r"<caption>(.*?)</caption>", fc, re.DOTALL)
        lbl = re.sub(r"<[^>]+>", "", lbl_m.group(1)).strip() if lbl_m else fid
        cap = re.sub(r"<[^>]+>", "", cap_m.group(1)).strip() if cap_m else ""
        cap_l = cap.lower()

        # Must be radiograph/X-ray, not pure CT/MRI/Histology, not post-operative
        has_xr = any(k in cap_l for k in ["radiograph", "plain film", "x-ray", "ap view", "lateral view", "anteroposterior"])
        has_postop = any(k in cap_l for k in ["postoperative", "post-operative", "following resection", "after surgery", "prosthesis in place", "cement spacer"])
        is_pure_ct_mri = any(k in cap_l for k in ["computed tomography", "mri", "magnetic resonance", "histology", "photomicrograph"]) and not has_xr

        if has_xr and not has_postop and not is_pure_ct_mri:
            matched_figs.append((lbl, cap))
            print(f"  Found Plain Radiograph Fig: {lbl} -> {cap[:120]}...")

    return matched_figs

for pid, cls, desc in pmc_candidates:
    audit_case(pid, cls, desc)
