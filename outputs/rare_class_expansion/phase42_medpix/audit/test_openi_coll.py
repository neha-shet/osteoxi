import urllib.request
import json

for c in ['mpx', 'medpix', 'pmc']:
    url = f'https://openi.nlm.nih.gov/api/search?query=Ewing%20sarcoma&it=xg&coll={c}&m=1&n=5'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            print(f"coll={c} total: {data.get('total')}")
            for item in data.get('list', [])[:3]:
                print(" ", item.get('title'), item.get('imgLarge'))
    except Exception as e:
        print(f"coll={c} error:", e)
