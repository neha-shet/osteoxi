import urllib.request, urllib.parse, json

def test_title_query(q, label):
    enc = urllib.parse.quote(q)
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={enc}&format=json&pageSize=30&resultType=core"
    req = urllib.request.Request(url, headers={"User-Agent": "OsteoXAI-Acquisition/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        hits = data.get("resultList", {}).get("result", [])
    print(f"\n=== {label}: {len(hits)} hits ===")
    for idx, h in enumerate(hits):
        pmcid = h.get("pmcid")
        title = h.get("title", "")
        journal = h.get("journalTitle", "")
        print(f"  {idx+1:2d}. [{pmcid}] {title[:75]} | {journal}")

q_ew = '(TITLE:"Ewing sarcoma" OR TITLE:"Ewing\'s sarcoma") AND ("radiograph" OR "plain X-ray" OR "plain film") AND OPEN_ACCESS:Y'
q_cs = 'TITLE:"chondrosarcoma" AND ("radiograph" OR "plain X-ray" OR "plain film") AND OPEN_ACCESS:Y'

test_title_query(q_ew, "TITLE Ewing Sarcoma with Radiograph")
test_title_query(q_cs, "TITLE Chondrosarcoma with Radiograph")
