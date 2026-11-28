import os
import sys
import io
import urllib.request
import zipfile
from PIL import Image
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

os.makedirs("data/external/benign_expansion", exist_ok=True)

benign_articles = [
    # PMC ID, figure hint, subtype, description
    ("PMC13348420", ["g001", "g002"], "Enchondroma", "Distal femur enchondroma mimicking chondrosarcoma"),
    ("PMC13348417", ["g001", "g002"], "Enchondroma", "Proximal humerus enchondroma"),
    ("PMC13348451", ["g001", "g002"], "Osteochondroma", "Femoral neck exostosis"),
    ("PMC13523417", ["g001", "g002"], "Osteochondroma", "Femoral neck osteochondroma"),
    ("PMC11810139", ["g001", "g002", "fig1"], "Osteochondroma", "Forearm osteochondromas"),
    ("PMC13183785", ["g001", "g002"], "NonOssifyingFibroma", "NOF pediatric femur"),
    ("PMC13248598", ["g001", "g002"], "NonOssifyingFibroma", "NOF pediatric proximal tibia"),
    ("PMC12972946", ["g001", "g002"], "NonOssifyingFibroma", "NOF adolescent knee"),
    ("PMC13162021", ["g001", "g002"], "AneurysmalBoneCyst", "ABC lateral cuneiform"),
    ("PMC12623357", ["g001", "g002", "fig1"], "AneurysmalBoneCyst", "ABC proximal humerus"),
    ("PMC13205569", ["g001", "g002"], "GiantCellTumor", "GCT olecranon"),
    ("PMC13382286", ["g001", "g002"], "GiantCellTumor", "GCT distal femur"),
    ("PMC12328969", ["g001", "g002"], "GiantCellTumor", "GCT proximal tibia"),
]

print(f"Beginning download of {len(benign_articles)} verified benign cases...", flush=True)

for pid, hints, subtype, desc in benign_articles:
    supp_url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pid}/supplementaryFiles"
    req = urllib.request.Request(supp_url, headers={"User-Agent": "OsteoXAI-Acquisition/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            zbytes = resp.read()
        with zipfile.ZipFile(io.BytesIO(zbytes)) as z:
            names = z.namelist()
            # Find candidate images
            candidates = [n for n in names if n.lower().endswith(('.jpg', '.jpeg', '.png'))]
            matched = []
            for h in hints:
                for c in candidates:
                    base = os.path.basename(c).lower()
                    if h.lower() in base:
                        matched.append(c)
            # If no hint matched, take first 2 jpg images
            if not matched and candidates:
                matched = candidates[:2]
            
            for m in set(matched):
                b = z.read(m)
                im = Image.open(io.BytesIO(b))
                # Check that it's a reasonably sized image and not a tiny icon
                w, h = im.size
                if w >= 200 and h >= 200:
                    arr = np.array(im.convert("RGB"))
                    cdiff = float(np.mean(np.abs(arr[:, :, 0].astype(float) - arr[:, :, 1].astype(float))))
                    # Save if grayscale-leaning (cdiff < 35) or will be converted
                    out_fname = f"BENIGN_{subtype}_{pid}_{os.path.basename(m)}"
                    out_path = os.path.join("data/external/benign_expansion", out_fname)
                    im.save(out_path)
                    print(f"  [SAVED] {out_fname}: size=({w}, {h}), color_diff={cdiff:.1f} ({desc})", flush=True)
    except Exception as e:
        print(f"  [ERROR] {pid} ({subtype}): {e}", flush=True)

files = os.listdir("data/external/benign_expansion")
print(f"\nCompleted! Total benign expansion images saved: {len(files)}", flush=True)
