import json
import urllib.request
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

check_pids = [
    ("PMC10090420", "Ewing"),
    ("PMC11285137", "Ewing"),
    ("PMC10781019", "Ewing"),
    ("PMC10823202", "Chondrosarcoma"),
    ("PMC11087689", "Chondrosarcoma"),
    ("PMC11471749", "Chondrosarcoma"),
    ("PMC11625115", "Chondrosarcoma"),
    ("PMC10046282", "Chondrosarcoma")
]

for pid, tumor_type in check_pids:
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pid}/fullTextXML"
    req = urllib.request.Request(url, headers={"User-Agent": "OsteoXAI-Acquisition/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        xml = resp.read().decode("utf-8", errors="replace")
    
    # Check pathology & age/sex
    diag_m = re.findall(r"(biopsy[^.\n]*|histopathol[^.\n]*|ewsr1[^.\n]*|cd99[^.\n]*)", xml, re.I)
    age_sex_m = re.findall(r"(\d+[\s-]year[\s-]old\s+(?:male|female|boy|girl|man|woman))", xml, re.I)
    
    print(f"\n==================== {pid} ({tumor_type}) ====================")
    print(f"Demographics: {set(age_sex_m)}")
    print(f"Pathology snippets (first 2):")
    for s in diag_m[:2]:
        print(f"  - {s[:120]}")
