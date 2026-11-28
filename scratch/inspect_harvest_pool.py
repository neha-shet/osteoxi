import json
import os
import re
import urllib.request
import sys

sys.stdout.reconfigure(encoding="utf-8")

with open("scratch/prospective_harvest_pool.json", "r", encoding="utf-8") as f:
    pool = json.load(f)

print(f"Total Ewing candidates in pool: {len(pool.get('ewing', []))}")
print(f"Total Chondrosarcoma candidates in pool: {len(pool.get('chondrosarcoma', []))}")

def scan_article(pid, cls_name):
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pid}/fullTextXML"
    req = urllib.request.Request(url, headers={"User-Agent": "OsteoXAI-Acquisition/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            xml = resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        return None, f"Fetch error: {e}"

    if re.search(r"\b(canine|feline|dogs?|cats?|veterinary|mouse|rat|murine|bovine)\b", xml, re.I):
        return None, "Animal/Veterinary"

    has_path = bool(re.search(r"\b(biopsy|histopathol|immunohistochem|ewsr1|cd99|resection)\b", xml, re.I))
    if not has_path:
        return None, "No biopsy/pathology mention"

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

        is_xr = any(w in cap_l for w in ["radiograph", "plain film", "x-ray", "ap view", "lateral view", "anteroposterior", "axial radiograph", "oblique view"])
        is_pure_mri_ct = (("mri" in cap_l or "magnetic resonance" in cap_l or "ct scan" in cap_l or "computed tomography" in cap_l) and not is_xr)
        is_postop = any(w in cap_l for w in ["postoperative", "post-operative", "following surgery", "after surgery", "endoprosthesis", "prosthetic", "reconstruction", "hardware", "fixation"])

        if is_xr and not is_postop and not is_pure_mri_ct:
            plain_figs.append({"id": fid, "label": lbl, "caption": cap})

    if plain_figs:
        return plain_figs, "OK"
    else:
        return None, "No suitable plain radiograph figures"

print("\n--- Scanning Ewing Candidates ---")
ew_found = []
for item in pool.get('ewing', []):
    pid = item['pmcid']
    figs, status = scan_article(pid, "Ewing")
    if figs:
        print(f"[FOUND EWING] {pid}: {item['title'][:70]}")
        for fig in figs:
            print(f"   -> {fig['label']}: {fig['caption'][:90]}...")
        ew_found.append({"article": item, "figs": figs})
        if len(ew_found) >= 12:
            break

print(f"\n--- Scanning Chondrosarcoma Candidates ---")
cs_found = []
for item in pool.get('chondrosarcoma', []):
    pid = item['pmcid']
    figs, status = scan_article(pid, "Chondrosarcoma")
    if figs:
        print(f"[FOUND CHONDRO] {pid}: {item['title'][:70]}")
        for fig in figs:
            print(f"   -> {fig['label']}: {fig['caption'][:90]}...")
        cs_found.append({"article": item, "figs": figs})
        if len(cs_found) >= 12:
            break

with open("scratch/screened_verified_candidates.json", "w", encoding="utf-8") as f:
    json.dump({"ewing": ew_found, "chondrosarcoma": cs_found}, f, indent=2)

print(f"\nScreening done! Saved {len(ew_found)} Ewing and {len(cs_found)} Chondrosarcoma candidates.")
