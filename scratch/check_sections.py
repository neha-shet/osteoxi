import re

html = open('frontend/investigational_5class/index.html', encoding='utf-8').read()
sections = re.findall(r'<section[^>]*id="([^"]+)"[^>]*>', html)
top_nav = re.findall(r'<li class="nav-section-item[^"]*" data-target="([^"]+)">', html)
rail_nav = re.findall(r'<li class="chapter-nav-item[^"]*" data-chapter="([^"]+)" data-target="([^"]+)">', html)

print(f"Total sections: {len(sections)}")
for i, s in enumerate(sections, 1):
    print(f"  Section {i:02d}: {s}")

print(f"\nTop nav items: {len(top_nav)}")
for i, t in enumerate(top_nav, 1):
    print(f"  Top nav {i:02d}: {t}")

print(f"\nRail items: {len(rail_nav)}")
for ch, r in rail_nav:
    print(f"  Rail {ch}: {r}")

assert len(sections) == 12, "Must be 12 sections"
assert len(top_nav) == 12, "Must be 12 top nav items"
assert len(rail_nav) == 12, "Must be 12 rail items"
for i in range(12):
    assert sections[i] == top_nav[i], f"Mismatch at {i}: {sections[i]} != {top_nav[i]}"
    assert sections[i] == rail_nav[i][1], f"Mismatch at {i}: {sections[i]} != {rail_nav[i][1]}"
print("\nALL 12 SECTIONS, TOP NAV ITEMS, AND RAIL ITEMS MATCH 1:1 PERFECTLY!")
