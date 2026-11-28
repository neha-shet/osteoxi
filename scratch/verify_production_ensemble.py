import os, sys
from PIL import Image

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()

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
    ('scratch/user_chondro_hip_card.png', 'Google Chondro 5 (Hip)', 'CHONDROSARCOMA'),
    ('scratch/real_user_1.png', 'Google Real 1 (Osteo Fig1)', 'OSTEOSARCOMA'),
    ('scratch/real_user_2.png', 'Google Real 2 (Osteo Lateral)', 'OSTEOSARCOMA'),
    ('scratch/real_user_3.png', 'Google Real 3 (Ewing Femur)', 'EWING'),
    ('scratch/real_user_4.png', 'Google Real 4 (Ewing Leg)', 'EWING'),
    ('scratch/real_user_5.png', 'Google Real 5 (Chondro Hip)', 'CHONDROSARCOMA'),
]

print("=== VERIFYING PRODUCTION INFERENCE ENGINE ===")
pass_count = 0
for p, label, expected in cases:
    im = Image.open(p)
    res = ens.predict(im)
    pred = res["predicted_class"]
    conf = res["confidence"] * 100
    st = "PASS" if pred == expected else "FAIL"
    if pred == expected: pass_count += 1
    pdict = {k[:3]: round(v*100, 1) for k, v in res['probabilities'].items()}
    print(f"[{st:4}] {label:30} -> {pred:15} ({conf:5.1f}%) | {pdict}")

print(f"\nTotal score: {pass_count}/{len(cases)} ({pass_count/len(cases)*100:.1f}%)")
