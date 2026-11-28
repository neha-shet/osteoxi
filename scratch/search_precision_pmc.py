import urllib.request, urllib.parse, json, re

def search_pmc_precision(q, label, max_hits=40):
    enc = urllib.parse.quote(q)
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={enc}&format=json&pageSize={max_hits}&resultType=core"
    req = urllib.request.Request(url, headers={"User-Agent": "OsteoXAI-Acquisition/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("resultList", {}).get("result", [])
    except Exception as e:
        print(f"Error {label}: {e}")
        return []

q_ew = '("Ewing sarcoma" OR "Ewing\'s sarcoma") AND ("initial radiograph" OR "plain radiograph showed" OR "anteroposterior radiograph" OR "lateral radiograph") AND ("osteolytic" OR "permeative" OR "periosteal") AND ("biopsy" OR "EWSR1") AND OPEN_ACCESS:Y'
q_cs = '("chondrosarcoma") AND ("initial radiograph" OR "plain radiograph showed" OR "anteroposterior radiograph" OR "lateral radiograph") AND ("calcification" OR "scalloping" OR "lytic") AND ("biopsy" OR "resection") AND OPEN_ACCESS:Y'

hits_ew = search_pmc_precision(q_ew, "Ewing High Precision", 30)
hits_cs = search_pmc_precision(q_cs, "Chondrosarcoma High Precision", 30)

print(f"Ewing hits: {len(hits_ew)}")
for h in hits_ew[:12]:
    print(f"  [{h.get('pmcid')}] {h.get('title')[:75]}")

print(f"\nChondrosarcoma hits: {len(hits_cs)}")
for h in hits_cs[:12]:
    print(f"  [{h.get('pmcid')}] {h.get('title')[:75]}")
