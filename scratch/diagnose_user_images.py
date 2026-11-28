import os
import glob
import requests
from PIL import Image

API = 'http://127.0.0.1:8001/investigational/5class'
p = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\*.*'

print("=== DIAGNOSING ALL USER UPLOADED IMAGES ===")
for f in sorted(glob.glob(p)):
    bname = os.path.basename(f)
    mime = 'image/png' if f.endswith('.png') else 'image/jpeg'
    with open(f, 'rb') as fp:
        res = requests.post(f'{API}/predict', files={'file': (bname, fp, mime)})
    if res.status_code == 200:
        d = res.json()
        pred = d['predicted_class']
        conf = d['confidence'] * 100
        probs = d['probabilities']
        p_str = f"Normal={probs['normal']*100:.1f}%, Benign={probs['benign']*100:.1f}%, Osteo={probs['osteosarcoma']*100:.1f}%, Ewing={probs['ewing']*100:.1f}%, Chondro={probs['chondrosarcoma']*100:.1f}%"
        print(f"[{bname}] -> {pred} ({conf:.1f}%) | {p_str}")
    else:
        err = res.json().get('detail', {})
        if isinstance(err, dict):
            print(f"[{bname}] -> REJECTED: {err.get('error_code')} ({err.get('message')})")
        else:
            print(f"[{bname}] -> REJECTED: {res.status_code} {str(err)[:80]}")
