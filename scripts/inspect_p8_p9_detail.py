import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('frontend/investigational_5class/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

m = re.search(r'<section[^>]+id=["\']phase-08-lesion3d["\'][^>]*>([\s\S]*?)</section>', html)
if m:
    lines = m.group(1).splitlines()
    print(f"=== phase-08-lesion3d (lines: {len(lines)}) ===")
    for i, l in enumerate(lines[:90]):
        print(f"{i+1:3d}: {l[:110]}")
