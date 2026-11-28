import requests

BASE_URL = "http://127.0.0.1:8001/investigational/5class/predict"

cases = [
    ('scratch/real_user_1.png', 'real_user_1 (Osteo Fig1 AP)', 'OSTEOSARCOMA'),
    ('scratch/real_user_2.png', 'real_user_2 (Osteo Lat)', 'OSTEOSARCOMA'),
    ('scratch/real_user_3.png', 'real_user_3 (Ewing Femur)', 'EWING'),
    ('scratch/real_user_4.png', 'real_user_4 (Ewing Leg)', 'EWING'),
    ('scratch/real_user_5.png', 'real_user_5 (Chondro Hip)', 'CHONDROSARCOMA'),
]

for p, l, t in cases:
    with open(p, "rb") as f:
        resp = requests.post(BASE_URL, files={"file": (p, f.read(), "image/png")})
    if resp.status_code == 200:
        data = resp.json()
        print(f"[PASS] {l:30} -> {data['predicted_class']:15} ({data['confidence']*100:.1f}%)")
    else:
        err = resp.json().get('detail', {})
        print(f"[ERR ] {l:30} -> {err.get('error_code')} ({err.get('message')})")
