import os
import sys
import glob
sys.path.insert(0, os.path.abspath('.'))
from PIL import Image
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()
uploads = sorted(glob.glob(r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\*.*'))
print("=== EVALUATING REAL USER UPLOADED RADIOGRAPHS ===")
for p in uploads:
    fn = os.path.basename(p)
    if not fn.lower().endswith(('.jpg', '.png', '.jpeg')):
        continue
    im = Image.open(p)
    # UI screenshots are wide aspect ratios (1024x576 or 1024x614 or small thumbs)
    if im.size in [(1024, 576), (1024, 614), (320, 180), (320, 192)]:
        continue
    res = ens.predict(im)
    pdict = res['probabilities']
    probs_str = (
        f"Norm:{pdict['normal']*100:5.1f}%, "
        f"Beni:{pdict['benign']*100:5.1f}%, "
        f"Osteo:{pdict['osteosarcoma']*100:5.1f}%, "
        f"Ewing:{pdict['ewing']*100:5.1f}%, "
        f"Chond:{pdict['chondrosarcoma']*100:5.1f}%"
    )
    print(f"{fn:28s} {str(im.size):12s} -> {res['predicted_class']:15s} ({res['confidence']*100:5.1f}%) | {probs_str}")
