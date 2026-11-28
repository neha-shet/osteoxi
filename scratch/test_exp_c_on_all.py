import os, sys
import torch
import torch.nn.functional as F
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.deep_backbone import BoneTumorEfficientNetB0
from backend.investigational_5class.inference_5class import CLASS5_LABELS

# Load EXP_C checkpoint
ckpt_path = 'outputs/accuracy_experiments/EXP_C_CLASS_WEIGHTED_CE/checkpoint.pth'
ckpt = torch.load(ckpt_path, map_location='cpu', weights_only=False)

bb = BoneTumorEfficientNetB0()
# Check if state_dict is in ckpt
if 'state_dict' in ckpt:
    state = ckpt['state_dict']
elif 'model' in ckpt:
    state = ckpt['model']
else:
    state = ckpt

# Filter or load state
missing, unexpected = bb.load_state_dict(state, strict=False)
bb.eval()
print("Loaded EXP_C. Missing keys:", len(missing), "Unexpected keys:", len(unexpected))

import torchvision.transforms as T
tf = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

cases = [
    ('frontend/assets/sample_cases/osteosarcoma_sample.png', 'Bench Ost', 'Osteosarcoma'),
    ('frontend/assets/sample_cases/ewing_sample.jpg', 'Bench Ewi', "Ewing's Sarcoma"),
    ('frontend/assets/sample_cases/chondrosarcoma_sample.jpg', 'Bench Cho', 'Chondrosarcoma'),
    ('frontend/assets/sample_cases/benign_sample.png', 'Bench Ben', 'Benign Bone Lesion'),
    ('frontend/assets/sample_cases/normal_sample.png', 'Bench Nor', 'Normal Bone'),
    ('scratch/real_user_1.png', 'Google Ost1', 'Osteosarcoma'),
    ('scratch/real_user_2.png', 'Google Ost2', 'Osteosarcoma'),
    ('scratch/real_user_3.png', 'Google Ewi3', "Ewing's Sarcoma"),
    ('scratch/real_user_4.png', 'Google Ewi4', "Ewing's Sarcoma"),
    ('scratch/real_user_5.png', 'Google Cho5', 'Chondrosarcoma')
]

classes = bb.CLASSES_MULTI # ['Osteosarcoma', "Ewing's Sarcoma", 'Chondrosarcoma', 'Benign Bone Lesion', 'Normal Bone']

for p, label, expected in cases:
    im = Image.open(p).convert('RGB')
    t = tf(im).unsqueeze(0)
    with torch.no_grad():
        feat = bb.features(t)
        pooled = torch.flatten(bb.avgpool(feat), 1)
        logits = bb.multiclass_classifier(pooled)
        probs = F.softmax(logits, dim=-1).numpy()[0]
        idx = probs.argmax()
        pred_name = classes[idx]
        ok = "PASS" if pred_name == expected else "FAIL"
        p_str = ' '.join([f'{classes[i][:4]}:{probs[i]*100:4.1f}%' for i in range(5)])
        print(f"[{ok:4}] {label:14} -> {pred_name:20} ({probs[idx]*100:5.1f}%) | {p_str}")
