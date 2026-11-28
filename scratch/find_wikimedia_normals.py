import urllib.request
import urllib.parse
import json

query = '"X-ray of normal"'
url = f"https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrsearch={urllib.parse.quote(query)}&gsrnamespace=6&gsrlimit=50&prop=imageinfo&iiprop=url|mime&format=json"
req = urllib.request.Request(url, headers={"User-Agent": "OsteoXAI-Research/1.0 (medical-ai@research.edu)"})
try:
    with urllib.request.urlopen(req, timeout=15) as res:
        data = json.loads(res.read().decode("utf-8"))
        pages = data.get("query", {}).get("pages", {})
        print(f"Total normal X-ray files found: {len(pages)}")
        for pid, p in pages.items():
            title = p.get("title")
            info = p.get("imageinfo", [{}])[0]
            mime = info.get("mime", "")
            if "image" in mime and "svg" not in mime:
                print(f"{title} | {info.get('url')}")
except Exception as e:
    print("Error:", e)
