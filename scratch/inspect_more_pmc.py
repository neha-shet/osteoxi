import urllib.request, re

def inspect_pmc(pid):
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pid}/fullTextXML"
    req = urllib.request.Request(url, headers={"User-Agent": "OsteoXAI-Audit/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            xml = r.read().decode("utf-8", errors="replace")
        print(f"\n=== {pid} Figures ===")
        for m in re.finditer(r"<fig[^>]*>(.*?)</fig>", xml, re.DOTALL):
            fc = m.group(1)
            lbl = re.search(r"<label>(.*?)</label>", fc)
            cap = re.search(r"<caption>(.*?)</caption>", fc, re.DOTALL)
            lbl_t = lbl.group(1) if lbl else "FIG"
            cap_t = re.sub(r"<[^>]+>", "", cap.group(1)) if cap else ""
            print(f"  {lbl_t}: {cap_t[:140]}")
    except Exception as e:
        print(f"Error {pid}: {e}")

for pid in ["PMC13381017", "PMC12731371", "PMC12377175", "PMC13348417"]:
    inspect_pmc(pid)
