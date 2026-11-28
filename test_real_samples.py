import os
import numpy as np
from pathlib import Path
from PIL import Image
from backend.radiomics_engine import RadiomicsEngine
from backend.deep_backbone import DeepBackbone
from backend.hybrid_classifier import HybridClassifier

re = RadiomicsEngine()
bb = DeepBackbone()
clf = HybridClassifier()

dataset_path = Path("dataset")

for cat in ["normal_bone", "osteosarcoma", "ewings_sarcoma", "chondrosarcoma", "benign_bone_lesion"]:
    folder = dataset_path / cat
    if not folder.exists():
        continue
    files = list(folder.glob("*.png"))[:10]
    preds = []
    has_masks = []
    confidences = []
    
    for f in files:
        with Image.open(f) as im:
            im_l = im.convert("L").resize((384, 384), Image.Resampling.BILINEAR)
            img_np = np.array(im_l, dtype=np.float32) / 255.0
        
        rad = re.extract_features(img_np)
        rad_v = re.vector_from_features(rad)
        fwd = bb.forward(img_np)
        pred = clf.predict(fwd["embedding"], rad_v, fwd_meta=fwd, rad_dict=rad)
        
        preds.append(pred["predicted_class"])
        confidences.append(pred["confidence"])
        has_masks.append(np.sum(re._auto_segment_lesion(img_np)) > 0)
        
    print(f"\n=== CATEGORY: {cat} ({len(files)} test samples) ===")
    print(f"  Mask Detection Rate: {sum(has_masks)}/{len(files)} ({sum(has_masks)/len(files)*100:.0f}%)")
    for p in set(preds):
        cnt = preds.count(p)
        print(f"  * Pred {p}: {cnt}/{len(files)} ({cnt/len(files)*100:.0f}%)")
