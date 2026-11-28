import urllib.request, urllib.parse, json, re

def search_pmc_precision(q, label, max_hits=25):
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

queries = {
    "Enchondroma": '("enchondroma") AND ("plain radiograph" OR "anteroposterior radiograph" OR "lateral radiograph") AND ("calcification" OR "lucent" OR "curettage") AND ("biopsy" OR "histopathology") AND OPEN_ACCESS:Y',
    "Osteochondroma": '("osteochondroma" OR "solitary osteochondroma") AND ("plain radiograph" OR "anteroposterior radiograph") AND ("exostosis" OR "cortex" OR "resection") AND OPEN_ACCESS:Y',
    "Non-Ossifying Fibroma": '("non-ossifying fibroma" OR "nonossifying fibroma" OR "fibrous cortical defect") AND ("plain radiograph" OR "anteroposterior radiograph") AND OPEN_ACCESS:Y',
    "Aneurysmal Bone Cyst": '("aneurysmal bone cyst") AND ("plain radiograph" OR "anteroposterior radiograph") AND ("curettage" OR "osteolytic") AND ("biopsy" OR "histopathology") AND OPEN_ACCESS:Y',
    "Giant Cell Tumor": '("giant cell tumor of bone") AND ("plain radiograph" OR "anteroposterior radiograph") AND ("epiphysis" OR "osteolytic" OR "curettage") AND OPEN_ACCESS:Y'
}

for subtype, q in queries.items():
    hits = search_pmc_precision(q, subtype, 15)
    print(f"\n=== {subtype.upper()} (Found {len(hits)}) ===")
    for h in hits[:8]:
        pmcid = h.get('pmcid', 'N/A')
        title = h.get('title', 'N/A')
        print(f"  [{pmcid}] {title[:80]}")
