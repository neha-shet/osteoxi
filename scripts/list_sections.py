import re

with open('frontend/investigational_5class/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

sections = re.findall(r'<section[^>]+id=["\']([^"\']+)["\']', html)
for s in sections:
    print("Section:", s)
