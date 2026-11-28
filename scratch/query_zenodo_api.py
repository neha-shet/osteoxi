import urllib.request, json, urllib.parse

def search_zenodo(q):
    url = f"https://zenodo.org/api/records?q={urllib.parse.quote(q)}&size=10"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            total = data.get("hits", {}).get("total", 0)
            print(f"=== Query: '{q}' -> Hits: {total} ===")
            for hit in data.get("hits", {}).get("hits", [])[:5]:
                meta = hit.get("metadata", {})
                doi = hit.get("doi", "")
                title = meta.get("title", "")
                rec_type = meta.get("resource_type", {}).get("type", "")
                files = [f.get("key", "") for f in hit.get("files", [])]
                print(f" - [{rec_type}] {title}")
                print(f"   DOI: {doi} | Files: {len(files)} files ({files[:3]})")
    except Exception as e:
        print(f"Error querying Zenodo for {q}: {e}")

search_zenodo('"Ewing sarcoma" radiograph')
search_zenodo('"Ewing sarcoma" X-ray')
search_zenodo('chondrosarcoma radiograph')
search_zenodo('"bone tumor" radiograph dataset')
