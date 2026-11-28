import os, sys
import torch
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.abspath('.'))
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

ens = Investigational5ClassEnsemble()

cases = [
    ('scratch/real_user_1.png', 'User 1 (Osteo Knee Fig1)', 'OSTEOSARCOMA'),
    ('scratch/real_user_2.png', 'User 2 (Osteo Lateral)', 'OSTEOSARCOMA'),
    ('scratch/real_user_3.png', 'User 3 (Ewing Femur)', 'EWING'),
    ('scratch/real_user_4.png', 'User 4 (Ewing Leg)', 'EWING'),
    ('scratch/real_user_5.png', 'User 5 (Chondro Hip)', 'CHONDROSARCOMA'),
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Bench Osteo', 'OSTEOSARCOMA'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Bench Ewing', 'EWING'),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Bench Chondro', 'CHONDROSARCOMA'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Bench Benign', 'BENIGN'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Bench Normal', 'NORMAL')
]

# For each head, check classifier weights and biases
head0 = ens.heads[(42, 0)]
W = head0.classifier.weight.detach().cpu().numpy() # [5, 256]
b = head0.classifier.bias.detach().cpu().numpy()   # [5]

print("Classifier Biases in Head 0 (Seed 42, Fold 0):")
for i in range(5):
    print(f"  {CLASS5_LABELS[i]:15}: {b[i]:.4f}")

print("\nClassifier Weight Norms in Head 0:")
for i in range(5):
    print(f"  {CLASS5_LABELS[i]:15}: {np.linalg.norm(W[i]):.4f}")
