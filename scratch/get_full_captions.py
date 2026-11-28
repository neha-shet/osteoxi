import urllib.request, re, sys
sys.stdout.reconfigure(encoding="utf-8")

def print_fig_cap(pid, fnum):
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pid}/fullTextXML"
    with urllib.request.urlopen(url, timeout=15) as resp:
        xml = resp.read().decode("utf-8", errors="replace")
    figs = re.finditer(r"<fig[^>]*id=[\"']?([^\"'>\s]+)[\"']?[^>]*>(.*?)</fig>", xml, re.DOTALL)
    for m in figs:
        fc = m.group(2)
        lbl_m = re.search(r"<label>(.*?)</label>", fc)
        cap_m = re.search(r"<caption>(.*?)</caption>", fc, re.DOTALL)
        lbl = re.sub(r"<[^>]+>", "", lbl_m.group(1)).strip() if lbl_m else ""
        cap = re.sub(r"<[^>]+>", "", cap_m.group(1)).strip() if cap_m else ""
        if fnum.lower() in lbl.lower():
            print(f"[{pid}] {lbl}:\n{cap}\n")

print_fig_cap("PMC10090420", "Figure 1")
print_fig_cap("PMC10823202", "Figure 1")
print_fig_cap("PMC11087689", "Fig. 3")
print_fig_cap("PMC10046282", "Figure 2")
print_fig_cap("PMC11471749", "Fig. 2")
print_fig_cap("PMC11625115", "Fig. 2")
print_fig_cap("PMC10781019", "Figure 1")
print_fig_cap("PMC11285137", "Fig. 1")
