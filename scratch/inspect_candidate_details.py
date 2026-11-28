import os
import sys
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8")

images_to_check = [
    ("outputs/rare_class_expansion/raw_candidates/PMC_OPEN_ACCESS/PMC13381017_fsurg-13-1864578-g001.jpg", "PMC13381017"),
    ("outputs/rare_class_expansion/quarantined/QUARANTINED_EW_PMC12593570_pelvis_arrow_annotated.png", "PMC12593570"),
    ("outputs/rare_class_expansion/quarantined/QUARANTINED_EW_PMC13369217_Fig_ 1.png", "PMC13369217"),
    ("outputs/rare_class_expansion/quarantined/QUARANTINED_CS_PMC12508602_Figure_1.png", "PMC12508602"),
    ("outputs/rare_class_expansion/quarantined/QUARANTINED_CS_PMC12731371_Figure_1.png", "PMC12731371"),
    ("outputs/rare_class_expansion/raw_candidates/PMC_OPEN_ACCESS/PMC13526366_rjag751f3.webp", "PMC13526366"),
    ("outputs/rare_class_expansion/quarantined/QUARANTINED_EW_PMC12832077_Figure_1.png", "PMC12832077"),
    ("outputs/rare_class_expansion/quarantined/QUARANTINED_EW_PMC12554943_FIGURE_1.png", "PMC12554943")
]

for p, pmcid in images_to_check:
    if os.path.exists(p):
        im = Image.open(p)
        print(f"[{pmcid}] {os.path.basename(p)}: {im.size}, mode={im.mode}, aspect={im.width/im.height:.2f}")
    else:
        print(f"[{pmcid}] NOT FOUND: {p}")
