import os
import sys
import glob
sys.path.insert(0, os.path.abspath('.'))
from PIL import Image
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()

test_sets = {
    "SAMPLE_CASES": glob.glob("frontend/assets/sample_cases/*.*"),
    "BENIGN_EXPANSION": glob.glob("data/external/benign_expansion/*.*"),
    "NORMAL_EXPANSION (first 40)": glob.glob("data/external/normal_expansion/*.*")[:40],
    "EWING_EXPANSION_V2": glob.glob("data/external/rare_class_expansion_v2/ewing/*.*"),
    "CHONDRO_EXPANSION_V2": glob.glob("data/external/rare_class_expansion_v2/chondrosarcoma/*.*"),
    "VERIFIED_EWING": glob.glob("data/external/verified_rare_cases/ewing/*.*"),
    "VERIFIED_CHONDRO": glob.glob("data/external/verified_rare_cases/chondrosarcoma/*.*"),
}

print("================================================================================")
print("AUDITING CURRENT 25-CHECKPOINT ENSEMBLE ACROSS ALL TEST SETS")
print("================================================================================")

for set_name, files in test_sets.items():
    print(f"\n--- {set_name} ({len(files)} files) ---")
    pred_counts = {}
    for p in files:
        fn = os.path.basename(p)
        try:
            im = Image.open(p)
            res = ens.predict(im)
            pred = res["predicted_class"]
            conf = res["confidence"]
            pred_counts[pred] = pred_counts.get(pred, 0) + 1
            if len(files) <= 10 or pred not in set_name.upper():
                pdict = res['probabilities']
                probs = f"N:{pdict['normal']*100:4.1f}% B:{pdict['benign']*100:4.1f}% O:{pdict['osteosarcoma']*100:4.1f}% E:{pdict['ewing']*100:4.1f}% C:{pdict['chondrosarcoma']*100:4.1f}%"
                print(f"  {fn:40s} -> {pred:15s} ({conf*100:5.1f}%) | {probs}")
        except Exception as e:
            print(f"  {fn:40s} -> ERROR: {e}")
    print(f"Summary for {set_name}: {pred_counts}")
