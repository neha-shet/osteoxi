import os
import sys
import io
import urllib.request
import zipfile
from PIL import Image
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

os.makedirs("scratch/screened_images", exist_ok=True)

eval_list = [
    # EWING
    ("PMC10090420", "fonc-13-1134324-g001.jpg", "Ewing - Clavicle"),
    ("PMC11285137", "13256_2024_4670_Fig1_HTML.jpg", "Ewing - Left ilium"),
    ("PMC9372841", "WJCC-10-7960-g001.jpg", "Ewing - Pelvis"),
    ("PMC10781019", "cureus-0015-00000050339-i01.jpg", "Ewing - Ischial tuberosity"),
    ("PMC11735376", "OS-17-288-g001.jpg", "Ewing - Talus-calcaneus"),
    
    # CHONDROSARCOMA
    ("PMC10823202", "cureus-0015-00000051251-i01.jpg", "Chondro - Right 4th Rib"),
    ("PMC11087689", "gr3.jpg", "Chondro - Femoral neck/leg"),
    ("PMC11471749", "gr2.jpg", "Chondro - Thorax/Spine"),
    ("PMC11625115", "gr2.jpg", "Chondro - Thoracolumbar Spine"),
    ("PMC10046282", "cancers-15-01703-g002.jpg", "Chondro - Humerus ACT"),
    ("PMC10046282", "cancers-15-01703-g005.jpg", "Chondro - Proximal Femur Gr2"),
    ("PMC10046282", "cancers-15-01703-g006.jpg", "Chondro - Calcaneus ACT"),
    ("PMC10046282", "cancers-15-01703-g011.jpg", "Chondro - Periosteal Humerus Gr1"),
    ("PMC10046282", "cancers-15-01703-g013.jpg", "Chondro - Dediff Humerus"),
    ("PMC10046282", "cancers-15-01703-g018.jpg", "Chondro - Scapula Gr2"),
    ("PMC10095313", "jcm-12-02506-g001.jpg", "Chondro - Proximal humerus"),
    ("PMC10095313", "jcm-12-02506-g002.jpg", "Chondro - Proximal humerus AP/Lat")
]

for pid, fname, desc in eval_list:
    supp_url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pid}/supplementaryFiles"
    req = urllib.request.Request(supp_url, headers={"User-Agent": "OsteoXAI-Acquisition/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            zbytes = resp.read()
        with zipfile.ZipFile(io.BytesIO(zbytes)) as z:
            matching = [n for n in z.namelist() if os.path.basename(n).lower() == fname.lower()]
            if matching:
                b = z.read(matching[0])
                im = Image.open(io.BytesIO(b))
                out_path = os.path.join("scratch/screened_images", f"{pid}_{fname}")
                im.save(out_path)
                
                arr = np.array(im.convert("RGB"))
                cdiff = float(np.mean(np.abs(arr[:, :, 0].astype(float) - arr[:, :, 1].astype(float))))
                print(f"[{pid}] {fname} ({desc}): size={im.size}, mode={im.mode}, color_diff={cdiff:.2f}")
            else:
                print(f"[{pid}] {fname} NOT found in zip")
    except Exception as e:
        print(f"[{pid}] Error: {e}")
