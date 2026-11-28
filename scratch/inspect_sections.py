import re

with open('frontend/investigational_5class/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

sections = re.findall(r'<section[^>]*id="([^"]+)"[^>]*>', content)
print("Sections found:", len(sections))
for s in sections:
    print(" -", s)
