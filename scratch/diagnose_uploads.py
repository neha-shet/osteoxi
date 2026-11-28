import os
import sys
import glob
sys.path.insert(0, os.path.abspath('.'))
from PIL import Image
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()
uploads = sorted(glob.glob(r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\*.*'), key=os.path.getmtime, reverse=True)
print(f'Total uploaded files: {len(uploads)}')
for p in uploads[:30]:
    fn = os.path.basename(p)
    try:
        im = Image.open(p)
        res = ens.predict(im)
        pdict = res['probabilities']
        probs_str = (
            f"Norm:{pdict['normal']*100:.1f}%, "
            f"Beni:{pdict['benign']*100:.1f}%, "
            f"Osteo:{pdict['osteosarcoma']*100:.1f}%, "
            f"Ewing:{pdict['ewing']*100:.1f}%, "
            f"Chond:{pdict['chondrosarcoma']*100:.1f}%"
        )
        print(f"{fn:30s} -> {res['predicted_class']:15s} ({res['confidence']*100:5.1f}%) | {probs_str}")
    except Exception as e:
        print(f"{fn:30s} -> Error: {e}")
