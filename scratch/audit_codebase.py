import os
import re

search_patterns = [
    r'NUM_CLASSES\s*=\s*3',
    r'num_classes\s*=\s*3',
    r'num_classes:\s*int\s*=\s*3',
    r'SUBTYPE_TO_3CLASS',
    r'NORMAL.*BENIGN.*MALIGNANT',
    r'Linear\(.*,\s*3\)',
    r'classes\s*=\s*3',
    r'3_class',
    r'CLASS_NAMES\s*=\s*\[',
    r'CLASSES\s*=\s*\['
]

compiled = [re.compile(p, re.IGNORECASE) for p in search_patterns]

results = []
for root, dirs, files in os.walk('.'):
    if any(x in root for x in ['.git', '__pycache__', 'outputs/phase31/cache', '.gemini', 'outputs/splits']):
        continue
    for f in files:
        if f.endswith('.py'):
            path = os.path.join(root, f).replace('\\', '/')
            try:
                with open(path, 'r', encoding='utf-8', errors='ignore') as infile:
                    for line_no, line in enumerate(infile, 1):
                        line_str = line.strip()
                        for c in compiled:
                            if c.search(line_str):
                                results.append((path, line_no, line_str))
                                break
            except Exception as e:
                pass

print(f"Found {len(results)} occurrences across codebase.")
with open('scratch/code_audit_raw.txt', 'w', encoding='utf-8') as out:
    for path, line_no, line_str in results:
        out.write(f"{path}:{line_no} -> {line_str}\n")

# Group by file
files_map = {}
for path, line_no, line_str in results:
    if path not in files_map:
        files_map[path] = []
    files_map[path].append((line_no, line_str))

for f, matches in list(files_map.items())[:15]:
    print(f"\n{f} ({len(matches)} occurrences):")
    for l_no, l_txt in matches[:4]:
        print(f"  L{l_no}: {l_txt[:80]}")
