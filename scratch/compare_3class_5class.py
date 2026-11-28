import os, sys
from PIL import Image
import torch
import torchvision.transforms as T
import torch.nn.functional as F

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble
from backend.predictor import OsteosarcomaPredictor

ens5 = Investigational5ClassEnsemble()
pred3 = OsteosarcomaPredictor()

cases = [
    ('scratch/real_user_1.png', 'User 1 (Osteo Knee Fig1)', 'OSTEOSARCOMA'),
    ('scratch/real_user_2.png', 'User 2 (Osteo Lateral)', 'OSTEOSARCOMA'),
    ('scratch/real_user_3.png', 'User 3 (Ewing Femur Shaft)', 'EWING'),
    ('scratch/real_user_4.png', 'User 4 (Ewing Leg Shaft)', 'EWING'),
    ('scratch/real_user_5.png', 'User 5 (Chondro Hip)', 'CHONDROSARCOMA'),
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Bench Osteo', 'OSTEOSARCOMA'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Bench Ewing', 'EWING'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Bench Chondro', 'CHONDROSARCOMA'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Bench Benign', 'BENIGN'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Bench Normal', 'NORMAL')
]

print(f"{'Case':26} | {'Target':14} | {'3-Class Model':20} | {'5-Class Model':20}")
print("-" * 90)
for p, label, target in cases:
    im = Image.open(p)
    res5 = ens5.predict(im)
    res3 = pred3.predict(im)
    p5_cls = res5['predicted_class']
    p5_conf = res5['confidence'] * 100
    p3_cls = res3.get('prediction', 'Unknown')
    p3_conf = res3.get('confidence', 0.0)
    print(f"{label:26} | {target:14} | {p3_cls:10} ({p3_conf:4.1f}%) | {p5_cls:10} ({p5_conf:4.1f}%)")
