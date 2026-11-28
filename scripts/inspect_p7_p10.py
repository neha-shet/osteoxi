import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

with open('frontend/investigational_5class/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

for sid in ['phase-07-convergence', 'phase-08-lesion3d', 'phase-09-decision', 'phase-10-report']:
    m = re.search(r'<section[^>]+id="' + sid + r'"[^>]*>([\s\S]*?)</section>', html)
    if m:
        print(f"=== {sid} ===")
        print(m.group(1)[:400])
        print("...")
    else:
        print(f"=== {sid} NOT FOUND ===")
