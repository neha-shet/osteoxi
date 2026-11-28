import urllib.request, re

def inspect_full_xml(pid):
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pid}/fullTextXML"
    req = urllib.request.Request(url, headers={"User-Agent": "OsteoXAI-Audit/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        xml = r.read().decode("utf-8", errors="replace")
    print(f"\n=== {pid} XML Figs ===")
    for m in re.finditer(r"<fig[^>]*>(.*?)</fig>", xml, re.DOTALL):
        fc = m.group(1)
        lbl = re.search(r"<label>(.*?)</label>", fc)
        cap = re.search(r"<caption>(.*?)</caption>", fc, re.DOTALL)
        lbl_t = lbl.group(1) if lbl else "FIG"
        cap_t = re.sub(r"<[^>]+>", "", cap.group(1)) if cap else ""
        print(f"  {lbl_t}: {cap_t[:140]}")

inspect_full_xml("PMC13552168")
inspect_full_xml("PMC13552156")
inspect_full_xml("PMC13244543")
