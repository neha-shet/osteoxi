import sys
import urllib.request
import json
import re
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")

df = pd.read_csv("outputs/rare_class_expansion/CANDIDATE_DATASET_REGISTER.csv")
quar = df[df["inclusion_status"] == "QUARANTINED"]

pmcids = list(quar["PMCID"].unique())
print(f"Fetching metadata for {len(pmcids)} PMCIDs...")

info_map = {}
for pid in pmcids:
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={pid}&format=json&resultType=core"
    req = urllib.request.Request(url, headers={"User-Agent": "OsteoXAI-Audit/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.loads(r.read().decode("utf-8"))
            results = data.get("resultList", {}).get("result", [])
            if results:
                info_map[pid] = {
                    "title": results[0].get("title", ""),
                    "journal": results[0].get("journalTitle", ""),
                    "doi": results[0].get("doi", "")
                }
    except Exception as e:
        info_map[pid] = {"error": str(e)}

with open("scratch/quarantine_metadata.json", "w", encoding="utf-8") as f:
    json.dump(info_map, f, indent=2)

for idx, (_, r) in enumerate(quar.iterrows()):
    pid = r["PMCID"]
    m = info_map.get(pid, {})
    print(f"[{r['candidate_id']}] {pid} | {r['class']} | Fig: {r['figure_number']}")
    print(f"  Title: {m.get('title', '')}")
    print(f"  Journal: {m.get('journal', '')}")
    print(f"  Notes: {str(r['notes'])[:120]}\n")
