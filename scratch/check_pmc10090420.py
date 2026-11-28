import urllib.request, re, sys
sys.stdout.reconfigure(encoding="utf-8")

url = "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10090420/fullTextXML"
with urllib.request.urlopen(url, timeout=15) as resp:
    xml = resp.read().decode("utf-8", errors="replace")

figs = re.finditer(r"<fig[^>]*id=[\"']?([^\"'>\s]+)[\"']?[^>]*>(.*?)</fig>", xml, re.DOTALL)
for m in figs:
    fc = m.group(2)
    lbl_m = re.search(r"<label>(.*?)</label>", fc)
    cap_m = re.search(r"<caption>(.*?)</caption>", fc, re.DOTALL)
    lbl = re.sub(r"<[^>]+>", "", lbl_m.group(1)).strip() if lbl_m else ""
    cap = re.sub(r"<[^>]+>", "", cap_m.group(1)).strip() if cap_m else ""
    print(f"PMC10090420 {lbl}:\n{cap}\n")
