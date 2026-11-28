import urllib.request
import urllib.parse
import json
import re
import pandas as pd

df = pd.read_csv("outputs/rare_class_expansion/CANDIDATE_DATASET_REGISTER.csv")
existing_pmcids = set(df["PMCID"].dropna().unique())

queries_ew = [
    '(TITLE:"Ewing sarcoma" OR TITLE:"Ewing\'s sarcoma") AND ("radiograph" OR "plain X-ray" OR "plain film") AND OPEN_ACCESS:Y',
    '("Ewing sarcoma" OR "Ewing\'s sarcoma") AND ("femur" OR "tibia" OR "fibula") AND ("plain radiograph" OR "anteroposterior" OR "X-ray") AND ("biopsy" OR "EWSR1") AND ("case report" OR "case series") AND OPEN_ACCESS:Y',
    '("Ewing sarcoma" OR "Ewing\'s sarcoma") AND ("pelvis" OR "ilium" OR "sacrum") AND ("plain radiograph" OR "X-ray") AND ("biopsy" OR "EWSR1") AND ("case report" OR "case series") AND OPEN_ACCESS:Y',
    '("Ewing sarcoma" OR "Ewing\'s sarcoma") AND ("humerus" OR "scapula" OR "rib" OR "clavicle") AND ("plain radiograph" OR "X-ray") AND ("biopsy" OR "EWSR1") AND ("case report" OR "case series") AND OPEN_ACCESS:Y',
    '("Ewing sarcoma" OR "Ewing\'s sarcoma") AND ("calcaneus" OR "talus" OR "metatarsal" OR "metacarpal") AND ("plain radiograph" OR "X-ray") AND ("biopsy" OR "EWSR1") AND OPEN_ACCESS:Y'
]

queries_cs = [
    'TITLE:"chondrosarcoma" AND ("radiograph" OR "plain X-ray" OR "plain film") AND OPEN_ACCESS:Y',
    '("chondrosarcoma") AND ("femur" OR "tibia") AND ("plain radiograph" OR "anteroposterior" OR "X-ray") AND ("biopsy" OR "histology" OR "resection") AND ("case report" OR "case series") AND OPEN_ACCESS:Y',
    '("chondrosarcoma") AND ("pelvis" OR "ilium" OR "acetabulum") AND ("plain radiograph" OR "X-ray") AND ("biopsy" OR "histology" OR "resection") AND ("case report" OR "case series") AND OPEN_ACCESS:Y',
    '("chondrosarcoma") AND ("humerus" OR "scapula" OR "rib" OR "sternum") AND ("plain radiograph" OR "X-ray") AND ("biopsy" OR "histology") AND ("case report" OR "case series") AND OPEN_ACCESS:Y',
    '("chondrosarcoma") AND ("phalanx" OR "metacarpal" OR "metatarsal") AND ("plain radiograph" OR "X-ray") AND ("biopsy" OR "histology") AND OPEN_ACCESS:Y'
]

def search_unique(queries, cls_name):
    unique_hits = {}
    for q in queries:
        enc = urllib.parse.quote(q)
        url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={enc}&format=json&pageSize=50&resultType=core"
        req = urllib.request.Request(url, headers={"User-Agent": "OsteoXAI-Acquisition/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                for h in data.get("resultList", {}).get("result", []):
                    pid = h.get("pmcid")
                    if pid and pid not in existing_pmcids and pid not in unique_hits:
                        unique_hits[pid] = {
                            "pmcid": pid,
                            "title": h.get("title", ""),
                            "journal": h.get("journalTitle", ""),
                            "doi": h.get("doi", ""),
                            "class": cls_name
                        }
        except Exception as e:
            print(f"Error querying {cls_name}: {e}")
    return unique_hits

hits_ew = search_unique(queries_ew, "Ewing's Sarcoma")
hits_cs = search_unique(queries_cs, "Chondrosarcoma")

print(f"New candidate articles found for Ewing's Sarcoma: {len(hits_ew)}")
print(f"New candidate articles found for Chondrosarcoma:  {len(hits_cs)}")

with open("scratch/prospective_harvest_pool.json", "w", encoding="utf-8") as f:
    json.dump({"ewing": list(hits_ew.values()), "chondrosarcoma": list(hits_cs.values())}, f, indent=2)
