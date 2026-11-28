import os
import sys
import numpy as np
import torch
import torchvision.models as models
import torchvision.transforms as T
from PIL import Image
from sklearn.metrics import classification_report, balanced_accuracy_score
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import ExtraTreesClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression

# 1. Setup feature extraction
device = torch.device('cpu')

# Pretrained ResNet-18
resnet = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
resnet.eval()
resnet_features = torch.nn.Sequential(*list(resnet.children())[:-1])
resnet_features.eval()

# Pretrained EfficientNet-B0
effnet = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
effnet.eval()
effnet_features = effnet.features
effnet_pool = effnet.avgpool

transform = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

def extract_fused_features(pil_img):
    rgb = pil_img.convert('RGB')
    t = transform(rgb).unsqueeze(0).to(device)
    with torch.no_grad():
        # ResNet18 (512 dims)
        r_feat = resnet_features(t).squeeze().numpy()
        r_feat = r_feat / (np.linalg.norm(r_feat) + 1e-8)
        
        # EffNet (1280 dims)
        e_feat = torch.flatten(effnet_pool(effnet_features(t)), 1).squeeze().numpy()
        e_feat = e_feat / (np.linalg.norm(e_feat) + 1e-8)
        
    return np.concatenate([r_feat, e_feat])

# Test feature extraction on the user's cases
ewing_path = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg'
chondro_path = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg'

f_ewing = extract_fused_features(Image.open(ewing_path))
f_chondro = extract_fused_features(Image.open(chondro_path))

print(f"Fused feature dimension: {f_ewing.shape[0]} (512 + 1280 = 1792)")
