import re

with open('frontend/investigational_5class/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

for pid in ['phase-04-target', 'phase-07-convergence', 'phase-08-lesion3d', 'phase-09-decision', 'phase-10-report']:
    m = re.search(r'<section[^>]+id=["\']' + pid + r'["\'][^>]*>([\s\S]*?)</section>', html)
    if m:
        content = m.group(1)
        imgs = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', content)
        print(f"=== {pid} ===")
        print(f"Content length: {len(content)}, Images: {imgs}")
        # print first 500 chars
        print(content[:400].strip())
        print("...\n")
    else:
        print(f"=== {pid} NOT FOUND ===\n")
