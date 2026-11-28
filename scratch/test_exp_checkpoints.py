import os, sys
import torch
import torch.nn.functional as F
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import CLASS5_LABELS

test_images = [
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Bench Osteo', 'OSTEOSARCOMA'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Bench Ewing', 'EWING'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Bench Chondro', 'CHONDROSARCOMA'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Bench Benign', 'BENIGN'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Bench Normal', 'NORMAL'),
    ('scratch/real_user_1.png', 'Google Osteo 1', 'OSTEOSARCOMA'),
    ('scratch/real_user_2.png', 'Google Osteo 2', 'OSTEOSARCOMA'),
    ('scratch/real_user_3.png', 'Google Ewing 3', 'EWING'),
    ('scratch/real_user_4.png', 'Google Ewing 4', 'EWING'),
    ('scratch/real_user_5.png', 'Google Chondro 5', 'CHONDROSARCOMA')
]

ckpts = [
    'outputs/accuracy_experiments/EXP_B_BALANCED_SAMPLER/checkpoint.pth',
    'outputs/accuracy_experiments/EXP_C_CLASS_WEIGHTED_CE/checkpoint.pth',
    'outputs/accuracy_experiments/EXP_D_FOCAL_GAMMA2/checkpoint.pth',
    'outputs/accuracy_experiments/EXP_E_REALISTIC_AUGMENTATION/checkpoint.pth',
    'outputs/accuracy_experiments/EXP_F_WEIGHTED_CE_PLUS_BALANCED_SAMPLER/checkpoint.pth',
    'outputs/accuracy_experiments/EXP_G_RARE_CLASS_FINE_TUNING/EXP_G3_LAST_TWO_BLOCKS_SEED42/checkpoint.pth'
]

import torchvision.transforms as T
transform = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

for ckpt_path in ckpts:
    if not os.path.exists(ckpt_path): continue
    print(f"\n================ Testing: {os.path.basename(os.path.dirname(ckpt_path))} ================")
    try:
        data = torch.load(ckpt_path, map_location='cpu', weights_only=False)
        print("Keys:", list(data.keys()) if isinstance(data, dict) else type(data))
    except Exception as e:
        print(f"Error loading {ckpt_path}: {e}")
