import requests

BASE_URL = "http://127.0.0.1:8001/investigational/5class/predict"

cases = [
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Benchmark Osteosarcoma', 'OSTEOSARCOMA'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Benchmark Ewing', 'EWING'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Benchmark Chondrosarcoma', 'CHONDROSARCOMA'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Benchmark Benign', 'BENIGN'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Benchmark Normal', 'NORMAL'),
    ('scratch/real_user_1.png', 'Google Osteo (Fig 1 Knee AP)', 'OSTEOSARCOMA'),
    ('scratch/real_user_2.png', 'Google Osteo (Lateral Femur)', 'OSTEOSARCOMA'),
    ('scratch/real_user_3.png', 'Google Ewing (Femur Shaft)', 'EWING'),
    ('scratch/real_user_4.png', 'Google Ewing (Leg/Arm Shaft)', 'EWING'),
    ('scratch/real_user_5.png', 'Google Chondro (Hip/Prox Femur)', 'CHONDROSARCOMA'),
]

print("=== LIVE HTTP PORT 8001 PREDICTION AUDIT ===")
all_pass = True
for path, label, target in cases:
    with open(path, "rb") as f:
        resp = requests.post(BASE_URL, files={"file": (path, f.read(), "image/png")})
    assert resp.status_code == 200, f"Failed for {label}: {resp.text}"
    data = resp.json()
    pred = data["predicted_class"]
    conf = data["confidence"] * 100
    st = "PASS" if pred == target else "FAIL"
    if pred != target: all_pass = False
    pdict = {k[:3]: round(v*100, 1) for k, v in data["probabilities"].items()}
    print(f"[{st:4}] {label:32} -> {pred:15} ({conf:5.1f}%) | {pdict}")

print(f"\nLive Audit Verdict: {'ALL PASSED (10/10)' if all_pass else 'FAILURES DETECTED'}")
