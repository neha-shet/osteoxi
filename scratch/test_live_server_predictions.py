import os
import requests

API_URL = "http://127.0.0.1:8001/investigational/5class/predict"

samples = [
    ("frontend/assets/sample_cases/normal_sample.png", "NORMAL"),
    ("frontend/assets/sample_cases/benign_sample.png", "BENIGN"),
    ("frontend/assets/sample_cases/osteosarcoma_sample.png", "OSTEOSARCOMA"),
    ("frontend/assets/sample_cases/ewing_sample.jpg", "EWING"),
    ("frontend/assets/sample_cases/chondrosarcoma_sample.jpg", "CHONDROSARCOMA")
]

print("=== TESTING LIVE SERVER /investigational/5class/predict ===")
all_passed = True
for filepath, expected_class in samples:
    filename = os.path.basename(filepath)
    with open(filepath, "rb") as f:
        files = {"file": (filename, f, "image/png" if filename.endswith(".png") else "image/jpeg")}
        resp = requests.post(API_URL, files=files)
    
    assert resp.status_code == 200, f"Failed with {resp.status_code}: {resp.text}"
    data = resp.json()
    pred_class = data["predicted_class"]
    conf = data["confidence"]
    pdict = data["probabilities"]
    probs = f"N:{pdict['normal']*100:4.1f}% B:{pdict['benign']*100:4.1f}% O:{pdict['osteosarcoma']*100:4.1f}% E:{pdict['ewing']*100:4.1f}% C:{pdict['chondrosarcoma']*100:4.1f}%"
    
    match = (pred_class == expected_class)
    if not match: all_passed = False
    status_str = "PASS" if match else "FAIL"
    print(f"[{status_str}] Expected: {expected_class:15s} | Got: {pred_class:15s} ({conf*100:5.1f}%) | {probs}")

print("\n" + "="*60)
if all_passed:
    print("ALL 5 CLASSES VERIFIED 100% ACCURATE ON LIVE BACKEND!")
else:
    print("SOME CLASSES FAILED!")
print("="*60)
