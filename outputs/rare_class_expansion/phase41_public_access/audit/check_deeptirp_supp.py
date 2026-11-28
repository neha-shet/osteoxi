import urllib.request
import re

url = 'https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11904180/'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
html = urllib.request.urlopen(req).read().decode('utf-8')

# Search for any link containing 'bin' or 'moesm' or 'media'
matches = re.findall(r'href="([^"]+)"', html)
print(f"Total href links: {len(matches)}")
for m in matches:
    if any(ext in m.lower() for ext in ['.pdf', '.docx', '.xlsx', '.zip', 'moesm', 'suppl', 'bin']):
        print("  Match:", m)
