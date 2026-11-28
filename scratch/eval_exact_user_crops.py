import os, sys
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

ens = Investigational5ClassEnsemble()

cases = [
    ('scratch/user_osteo_fig1_exact.png', 'Osteosarcoma Fig 1 (Exact)'),
    ('scratch/user_osteo_lat_exact.png', 'Osteosarcoma Lat (Exact)'),
    ('scratch/user_ewing_femur_exact.png', 'Ewing Femur (Exact)'),
    ('scratch/user_ewing_humerus_exact.png', 'Ewing Humerus (Exact)'),
    ('scratch/user_chondro_hip_exact.png', 'Chondrosarcoma Hip (Exact)'),
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Benchmark Osteosarcoma'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Benchmark Ewing'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Benchmark Chondrosarcoma'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Benchmark Benign'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Benchmark Normal')
]

for p, l in cases:
    im = Image.open(p)
    res = ens.predict(im)
    pdict = {k: round(v*100, 1) for k, v in res['probabilities'].items()}
    cls_name = res['predicted_class']
    conf = res['confidence'] * 100
    print(f"{l:32} -> {cls_name:15} ({conf:5.1f}%) | {pdict}")
