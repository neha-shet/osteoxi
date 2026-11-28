import requests

BASE_URL = "http://127.0.0.1:8001/investigational/5class/predict"

cases = [
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Benchmark Osteosarcoma', 'OSTEOSARCOMA'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Benchmark Ewing', 'EWING'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Benchmark Chondrosarcoma', 'CHONDROSARCOMA'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Benchmark Benign', 'BENIGN'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Benchmark Normal', 'NORMAL'),
    ('scratch/user_osteo_fig1_card.png', 'Google Osteo 1 (Figure 1)', 'OSTEOSARCOMA'),
    ('scratch/user_osteo_lat_card.png', 'Google Osteo 2 (Lateral)', 'OSTEOSARCOMA'),
    ('scratch/user_ewing_femur_card.png', 'Google Ewing 3 (Femur)', 'EWING'),
    ('scratch/user_ewing_humerus_card.png', 'Google Ewing 4 (Humerus)', 'EWING'),
    ('scratch/user_chondro_hip_card.png', 'Google Chondro 5 (Hip)', 'CHONDROSARCOMA')
]

print("=== TESTING GOOGLE CARDS VIA HTTP ===")
for path, label, target in cases:
    with open(path, "rb") as f:
        resp = requests.post(BASE_URL, files={"file": (path, f.read(), "image/png")})
    if resp.status_code == 200:
        data = resp.json()
        pred = data["predicted_class"]
        conf = data["confidence"] * 100
        st = "PASS" if pred == target else "FAIL"
        print(f"[{st:4}] {label:30} -> {pred:15} ({conf:5.1f}%)")
    else:
        print(f"[ERR ] {label:30} -> HTTP {resp.status_code}: {resp.json().get('detail')}")
