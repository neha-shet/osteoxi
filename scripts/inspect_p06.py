import re

with open('frontend/investigational_5class/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

m = re.search(r'<section[^>]+id="phase-06-explain"[^>]*>([\s\S]*?)</section>', html)
if m:
    print(m.group(1)[:2000])
else:
    print("Not found")
