import os
import sys
import numpy as np
import torch
import torchvision.models as models
import torchvision.transforms as T
from PIL import Image

device = torch.device('cpu')

# Pretrained ResNet-18 feature extractor
resnet = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
resnet.eval()
backbone = torch.nn.Sequential(*list(resnet.children())[:-1])
backbone.eval()

transform = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

coef = np.load('backend/weights/radiograph_gate_coef.npy')
intercept = np.load('backend/weights/radiograph_gate_intercept.npy')

def is_radiograph(img_pil):
    rgb = img_pil.convert('RGB')
    t = transform(rgb).unsqueeze(0).to(device)
    with torch.no_grad():
        f = backbone(t).squeeze().numpy()
    f = f / (np.linalg.norm(f) + 1e-8)
    logit = float(np.dot(f, coef) + intercept)
    prob = 1.0 / (1.0 + np.exp(-logit))
    return prob >= 0.70, prob

cases = {
    'Tree crop (BW Photo)': Image.open('scratch/tree_crop.png'),
    'User Ewing Case': Image.open(r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg'),
    'User Chondrosarcoma Case': Image.open(r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg'),
    'Normal Benchmark': Image.open('frontend/investigational_5class/assets/sample_cases/normal_sample.png'),
    'Benign Benchmark': Image.open('frontend/investigational_5class/assets/sample_cases/benign_sample.png'),
    'Osteosarcoma Benchmark': Image.open('frontend/investigational_5class/assets/sample_cases/osteosarcoma_sample.png'),
    'Ewing Benchmark': Image.open('frontend/investigational_5class/assets/sample_cases/ewing_sample.jpg'),
    'Chondrosarcoma Benchmark': Image.open('frontend/investigational_5class/assets/sample_cases/chondrosarcoma_sample.jpg')
}

for name, img in cases.items():
    passed, p = is_radiograph(img)
    print(f"{name:30s} -> Radiograph: {passed!s:5s} (Prob = {p*100:.1f}%)")
