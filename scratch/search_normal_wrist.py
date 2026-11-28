import urllib.request
import urllib.parse
import json

queries = [
    '("normal wrist" OR "healthy wrist") AND (radiograph OR "X-ray") AND OPEN_ACCESS:y',
    '("normal hand" OR "healthy hand") AND (radiograph OR "X-ray") AND OPEN_ACCESS:y',
    '("normal forearm" OR "normal radius") AND (radiograph OR "X-ray") AND OPEN_ACCESS:y',
    '("normal skeletal" OR "normal bone") AND (radiograph OR "plain radiograph") AND OPEN_ACCESS:y'
]

for q in queries:
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&pageSize=10"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as res:
            data = json.loads(res.read().decode("utf-8"))
            results = data.get("resultList", {}).get("result", [])
            print(f"Query: {q[:40]}... -> Hits: {len(results)}")
            for r in results[:3]:
                print("  ", r.get("pmcid"), "|", r.get("title")[:70])
    except Exception as e:
        print("Error:", e)
