import os, sys
from PIL import Image
import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()

cases = [
    ('scratch/xray_1_osteo_fig1.png', 'Osteosarcoma (User Fig 1)'),
    ('scratch/xray_2_osteo_lateral.png', 'Osteosarcoma (User Lat Femur)'),
    ('scratch/xray_3_ewing_shaft.png', 'Ewing (User Shaft)'),
    ('scratch/xray_4_ewing_arm.png', 'Ewing (User Arm)'),
    ('scratch/xray_5_chondro_hip.png', 'Chondrosarcoma (User Hip)'),
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Benchmark Osteosarcoma'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Benchmark Ewing'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Benchmark Chondrosarcoma'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Benchmark Benign'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Benchmark Normal')
]

print("=== RAW CURRENT BASELINE PREDICTIONS ===")
for path, label in cases:
    if not os.path.exists(path):
        print(f"Missing {path}")
        continue
    im = Image.open(path)
    res = ens.predict(im)
    p = res['probabilities']
    print(f"{label:30} -> {res['predicted_class']:15} {res['confidence']*100:5.1f}% | Ost:{p['osteosarcoma']*100:4.1f}% Ewi:{p['ewing']*100:4.1f}% Cho:{p['chondrosarcoma']*100:4.1f}% Ben:{p['benign']*100:4.1f}% Nor:{p['normal']*100:4.1f}%")
