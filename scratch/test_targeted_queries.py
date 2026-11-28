import urllib.request
import urllib.parse
import json
import re

def test_query(q, label):
    enc = urllib.parse.quote(q)
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={enc}&format=json&pageSize=25&resultType=core"
    req = urllib.request.Request(url, headers={"User-Agent": "OsteoXAI-Acquisition/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        hits = data.get("resultList", {}).get("result", [])
    print(f"\n=== {label}: {len(hits)} hits ===")
    for idx, h in enumerate(hits[:10]):
        pmcid = h.get("pmcid")
        title = h.get("title", "")
        journal = h.get("journalTitle", "")
        print(f"  {idx+1}. [{pmcid}] {title[:75]} | {journal}")

q_ew = '("Ewing sarcoma" OR "Ewing\'s sarcoma") AND ("radiograph" OR "plain X-ray" OR "plain film") AND ("biopsy" OR "EWSR1") AND ("femur" OR "tibia" OR "humerus" OR "pelvis" OR "fibula" OR "scapula") AND ("case report" OR "case series") AND OPEN_ACCESS:Y'
q_cs = '("chondrosarcoma") AND ("radiograph" OR "plain X-ray" OR "plain film") AND ("biopsy" OR "histopathology") AND ("femur" OR "tibia" OR "humerus" OR "pelvis" OR "scapula") AND ("case report" OR "case series") AND OPEN_ACCESS:Y'

test_query(q_ew, "EWING SARCOMA AP/LAT PROJECTIONS")
test_query(q_cs, "CHONDROSARCOMA AP/LAT PROJECTIONS")
