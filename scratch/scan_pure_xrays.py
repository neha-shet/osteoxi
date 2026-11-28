import json
import os
import re
import urllib.request
import sys

sys.stdout.reconfigure(encoding="utf-8")

with open("scratch/prospective_harvest_pool.json", "r", encoding="utf-8") as f:
    pool = json.load(f)

def scan_article_pure_xray(pid, cls_name):
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pid}/fullTextXML"
    req = urllib.request.Request(url, headers={"User-Agent": "OsteoXAI-Acquisition/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            xml = resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        return None

    if re.search(r"\b(canine|feline|dogs?|cats?|veterinary|murine|bovine)\b", xml, re.I):
        return None

    # Check biopsy/histology
    if not re.search(r"\b(biopsy|histopathol|immunohistochem|ewsr1|cd99|resection)\b", xml, re.I):
        return None

    figs = re.finditer(r"<fig[^>]*id=[\"']?([^\"'>\s]+)[\"']?[^>]*>(.*?)</fig>", xml, re.DOTALL)
    plain_figs = []
    for m in figs:
        fid = m.group(1)
        fc = m.group(2)
        lbl_m = re.search(r"<label>(.*?)</label>", fc)
        cap_m = re.search(r"<caption>(.*?)</caption>", fc, re.DOTALL)
        lbl = re.sub(r"<[^>]+>", "", lbl_m.group(1)).strip() if lbl_m else fid
        cap = re.sub(r"<[^>]+>", "", cap_m.group(1)).strip() if cap_m else ""
        cap_l = cap.lower()

        # Pure radiograph checks
        is_xr = any(w in cap_l for w in ["radiograph", "plain film", "x-ray", "ap view", "lateral view", "anteroposterior", "plain transmission"])
        has_postop = any(w in cap_l for w in ["postoperative", "post-operative", "following surgery", "after surgery", "endoprosthesis", "prosthetic", "reconstruction", "hardware", "fixation", "amputation"])
        has_mri_ct = any(w in cap_l for w in ["mri", "magnetic resonance", "computed tomography", "ct scan", "pet-ct", "spect", "photomicrograph", "histolog"])

        # We prefer figures where ONLY radiograph is present, NO MRI/CT in the caption
        if is_xr and not has_postop and not has_mri_ct:
            plain_figs.append({"id": fid, "label": lbl, "caption": cap})

    return plain_figs

print("Scanning all remaining Ewing candidates for PURE plain radiograph figures (NO MRI/CT composite in figure)...")
pure_ew = []
for item in pool.get('ewing', []):
    pid = item['pmcid']
    figs = scan_article_pure_xray(pid, "Ewing")
    if figs:
        print(f"[PURE EWING FIG] {pid}: {item['title'][:65]}")
        for f in figs:
            print(f"   -> {f['label']}: {f['caption'][:100]}...")
        pure_ew.append({"article": item, "figs": figs})

print(f"\nTotal Pure Ewing candidates found: {len(pure_ew)}")

print("\nScanning all remaining Chondrosarcoma candidates for PURE plain radiograph figures (NO MRI/CT composite in figure)...")
pure_cs = []
for item in pool.get('chondrosarcoma', []):
    pid = item['pmcid']
    figs = scan_article_pure_xray(pid, "Chondrosarcoma")
    if figs:
        print(f"[PURE CHONDRO FIG] {pid}: {item['title'][:65]}")
        for f in figs:
            print(f"   -> {f['label']}: {f['caption'][:100]}...")
        pure_cs.append({"article": item, "figs": figs})

print(f"\nTotal Pure Chondrosarcoma candidates found: {len(pure_cs)}")

with open("scratch/pure_screened_candidates.json", "w", encoding="utf-8") as f:
    json.dump({"ewing": pure_ew, "chondrosarcoma": pure_cs}, f, indent=2)
