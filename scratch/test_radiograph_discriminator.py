import os
import sys
import glob
import random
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

def get_embedding(img_pil):
    rgb = img_pil.convert('RGB')
    t = transform(rgb).unsqueeze(0).to(device)
    with torch.no_grad():
        f = backbone(t).squeeze().numpy()
    norm = np.linalg.norm(f)
    return f / (norm + 1e-8)

# Sample 100 radiographs from dataset across all classes
all_xrays = []
for c in ['normal_bone', 'benign_bone_lesion', 'osteosarcoma', 'ewings_sarcoma', 'chondrosarcoma']:
    imgs = glob.glob(f'dataset/{c}/*.png') + glob.glob(f'dataset/{c}/*.jpg')
    all_xrays.extend(imgs)

random.seed(42)
sample_xrays = random.sample(all_xrays, 80)
ref_embeddings = [get_embedding(Image.open(p)) for p in sample_xrays]
bone_xray_prototype = np.mean(ref_embeddings, axis=0)
bone_xray_prototype /= np.linalg.norm(bone_xray_prototype)

# Save prototype for fast loading in input_validator
np.save('backend/weights/bone_xray_prototype.npy', bone_xray_prototype)
print("Saved bone_xray_prototype.npy")

# Test on remaining radiographs
test_xrays = random.sample(all_xrays, 50)
xray_sims = [np.dot(get_embedding(Image.open(p)), bone_xray_prototype) for p in test_xrays]
print(f"X-ray Similarity: Min={min(xray_sims):.3f}, Mean={np.mean(xray_sims):.3f}, Max={max(xray_sims):.3f}")

# Test on user tree image
tree_img = Image.open('scratch/tree_crop.png')
tree_sim = np.dot(get_embedding(tree_img), bone_xray_prototype)
print(f"Tree Photo Similarity: {tree_sim:.3f}")

# Test on user clinical cases
ewing_img = Image.open(r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg')
chondro_img = Image.open(r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg')
print(f"User Ewing Case Similarity: {np.dot(get_embedding(ewing_img), bone_xray_prototype):.3f}")
print(f"User Chondrosarcoma Case Similarity: {np.dot(get_embedding(chondro_img), bone_xray_prototype):.3f}")
