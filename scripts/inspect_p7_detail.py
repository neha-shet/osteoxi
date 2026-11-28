import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('frontend/investigational_5class/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

m = re.search(r'<section[^>]+id=["\']phase-07-convergence["\'][^>]*>([\s\S]*?)</section>', html)
if m:
    lines = m.group(1).splitlines()
    print('Total lines in Phase 07:', len(lines))
    for i, l in enumerate(lines[:120]):
        print(f'{i+1:3d}: {l[:110]}')
