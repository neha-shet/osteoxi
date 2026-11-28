import re

with open('frontend/investigational_5class/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

pattern = re.compile(r'<section\s+class="([^"]*)"\s+id="([^"]+)"[^>]*>(.*?)</section>', re.DOTALL)
matches = pattern.findall(html)

print(f"Found {len(matches)} sections with regex:")
for cls, sid, inner in matches:
    first_lines = [l.strip() for l in inner.strip().split('\n') if l.strip()][:8]
    print(f"\n=== ID: {sid} (class: {cls}) ===")
    print("  " + "\n  ".join(first_lines))
