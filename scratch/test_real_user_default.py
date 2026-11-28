import os, sys
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()

cases = [
    ('scratch/real_user_1.png', 'User 1 (Osteo Knee AP Figure 1)', 'OSTEOSARCOMA'),
    ('scratch/real_user_2.png', 'User 2 (Osteo Femur Lateral)', 'OSTEOSARCOMA'),
    ('scratch/real_user_3.png', 'User 3 (Ewing Femur Shaft)', 'EWING'),
    ('scratch/real_user_4.png', 'User 4 (Ewing Leg/Arm Shaft)', 'EWING'),
    ('scratch/real_user_5.png', 'User 5 (Chondro Hip/Prox Femur)', 'CHONDROSARCOMA'),
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Benchmark Osteosarcoma', 'OSTEOSARCOMA'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Benchmark Ewing', 'EWING'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Benchmark Chondrosarcoma', 'CHONDROSARCOMA'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Benchmark Benign', 'BENIGN'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Benchmark Normal', 'NORMAL')
]

print("=== DEFAULT PREDICTIONS ON REAL USER X-RAYS ===")
for p, label, target in cases:
    im = Image.open(p)
    res = ens.predict(im)
    pred = res['predicted_class']
    conf = res['confidence'] * 100
    pdict = {k: round(v*100, 1) for k, v in res['probabilities'].items()}
    status = "PASS" if pred == target else "FAIL"
    print(f"[{status:4}] {label:32} -> {pred:15} ({conf:5.1f}%) | {pdict}")
