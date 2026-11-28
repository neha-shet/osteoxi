import os
import sys
import io
import urllib.request
import zipfile
from PIL import Image
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

os.makedirs("data/external/benign_expansion", exist_ok=True)
os.makedirs("data/external/rare_class_expansion_v2/chondrosarcoma", exist_ok=True)
os.makedirs("data/external/rare_class_expansion_v2/ewing", exist_ok=True)

# List of verified open-access cases with plain radiographs
curated_cases = [
    # --- BENIGN CASES ---
    # Enchondroma
    ("PMC13348420", "F1.jpg", "benign", "Enchondroma_Distal_Femur"),
    ("PMC13348417", "F1.jpg", "benign", "Enchondroma_Proximal_Humerus"),
    # Osteochondroma
    ("PMC13348451", "F1.jpg", "benign", "Osteochondroma_Femoral_Neck"),
    ("PMC13523417", "F1.jpg", "benign", "Osteochondroma_Femur"),
    ("PMC11810139", "F1.jpg", "benign", "Osteochondroma_Forearm"),
    # Non-Ossifying Fibroma (NOF)
    ("PMC13183785", "F1.jpg", "benign", "NOF_Child_Femur"),
    ("PMC13248598", "F1.jpg", "benign", "NOF_Child_Tibia"),
    ("PMC12972946", "F1.jpg", "benign", "NOF_Adolescent_Knee"),
    # Aneurysmal Bone Cyst (ABC) / Simple Bone Cyst (SBC)
    ("PMC13162021", "F1.jpg", "benign", "ABC_Cuneiform"),
    ("PMC12623357", "F1.jpg", "benign", "ABC_Proximal_Humerus"),
    ("PMC12661098", "F1.jpg", "benign", "ABC_Spine"),
    # Giant Cell Tumor (GCTB - benign)
    ("PMC13205569", "F1.jpg", "benign", "GCTB_Olecranon"),
    ("PMC13382286", "F1.jpg", "benign", "GCTB_Distal_Femur"),
    ("PMC12328969", "F1.jpg", "benign", "GCTB_Proximal_Tibia"),

    # --- CHONDROSARCOMA CASES (PMC10046282 series + others) ---
    ("PMC10046282", "cancers-15-01703-g002.jpg", "chondrosarcoma", "CS_Humerus_ACT"),
    ("PMC10046282", "cancers-15-01703-g003.jpg", "chondrosarcoma", "CS_Distal_Femur_ACT"),
    ("PMC10046282", "cancers-15-01703-g004.jpg", "chondrosarcoma", "CS_Humerus_ACT_Long"),
    ("PMC10046282", "cancers-15-01703-g005.jpg", "chondrosarcoma", "CS_Proximal_Femur_Gr2"),
    ("PMC10046282", "cancers-15-01703-g006.jpg", "chondrosarcoma", "CS_Calcaneus_ACT"),
    ("PMC10046282", "cancers-15-01703-g008.jpg", "chondrosarcoma", "CS_Rib_Peripheral"),
    ("PMC10046282", "cancers-15-01703-g011.jpg", "chondrosarcoma", "CS_Humerus_Periosteal"),
    ("PMC10046282", "cancers-15-01703-g013.jpg", "chondrosarcoma", "CS_Humerus_Dedifferentiated"),
    ("PMC10046282", "cancers-15-01703-g018.jpg", "chondrosarcoma", "CS_Scapula_Gr2"),
    ("PMC10046282", "cancers-15-01703-g019.jpg", "chondrosarcoma", "CS_Humerus_Intramedullary"),
    ("PMC10095313", "jcm-12-02506-g001.jpg", "chondrosarcoma", "CS_Humerus_Review1"),
    ("PMC10095313", "jcm-12-02506-g002.jpg", "chondrosarcoma", "CS_Humerus_Review2"),
    ("PMC10823202", "cureus-0015-00000051251-i01.jpg", "chondrosarcoma", "CS_Rib4"),
    ("PMC11087689", "gr3.jpg", "chondrosarcoma", "CS_Femur_Degenerated"),

    # --- EWING SARCOMA CASES ---
    ("PMC10090420", "fonc-13-1134324-g001.jpg", "ewing", "EW_Clavicle"),
    ("PMC9372841", "WJCC-10-7960-g001.jpg", "ewing", "EW_Pelvis_Femur"),
    ("PMC11285137", "13256_2024_4670_Fig1_HTML.jpg", "ewing", "EW_Iliac"),
    ("PMC11735376", "OS-17-288-g001.jpg", "ewing", "EW_Talus_Calcaneus"),
]

downloaded = 0
for pid, fname, target_class, desc in curated_cases:
    if target_class == "benign":
        out_dir = "data/external/benign_expansion"
    elif target_class == "chondrosarcoma":
        out_dir = "data/external/rare_class_expansion_v2/chondrosarcoma"
    else:
        out_dir = "data/external/rare_class_expansion_v2/ewing"

    target_name = f"{pid}_{fname}"
    target_path = os.path.join(out_dir, target_name)
    if os.path.exists(target_path):
        print(f"Already exists: {target_path}")
        downloaded += 1
        continue

    # Also check if it was already downloaded in scratch/screened_images
    screened_path = os.path.join("scratch/screened_images", f"{pid}_{fname}")
    if os.path.exists(screened_path):
        im = Image.open(screened_path)
        im.save(target_path)
        print(f"Copied from screened: {target_name} -> {out_dir}")
        downloaded += 1
        continue

    supp_url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pid}/supplementaryFiles"
    req = urllib.request.Request(supp_url, headers={"User-Agent": "OsteoXAI-Acquisition/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            zbytes = resp.read()
        with zipfile.ZipFile(io.BytesIO(zbytes)) as z:
            # Look for exact or case-insensitive match
            matching = [n for n in z.namelist() if os.path.basename(n).lower() == fname.lower()]
            if not matching:
                # Try finding any figure 1/2 if fname is F1.jpg
                matching = [n for n in z.namelist() if n.lower().endswith(('.jpg', '.jpeg', '.png')) and ('fig1' in n.lower() or 'f1' in n.lower() or 'fig01' in n.lower())]
            
            if matching:
                b = z.read(matching[0])
                im = Image.open(io.BytesIO(b))
                im.save(target_path)
                w, h = im.size
                print(f"Downloaded: {target_name} ({desc}): size=({w}, {h}) -> {out_dir}")
                downloaded += 1
            else:
                print(f"[{pid}] {fname} not found in zip. Zip contents: {[os.path.basename(x) for x in z.namelist()[:5]]}")
    except Exception as e:
        print(f"[{pid}] Download error: {e}")

print(f"\nDone! Total cases ready: {downloaded}/{len(curated_cases)}")
