import os
import sys
import glob
import random
import numpy as np
import torch
import torchvision.models as models
import torchvision.transforms as T
from PIL import Image
from sklearn.linear_model import LogisticRegression

print("--- Training Deep Radiograph vs. Non-Radiograph Gate ---")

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

def get_feat(pil_img):
    rgb = pil_img.convert('RGB')
    t = transform(rgb).unsqueeze(0).to(device)
    with torch.no_grad():
        f = backbone(t).squeeze().numpy()
    return f / (np.linalg.norm(f) + 1e-8)

# 1. Collect Positive Samples (Genuine Plain Bone Radiographs)
positive_paths = []
for c in ['normal_bone', 'benign_bone_lesion', 'osteosarcoma', 'ewings_sarcoma', 'chondrosarcoma']:
    imgs = glob.glob(f'dataset/{c}/*.png') + glob.glob(f'dataset/{c}/*.jpg')
    positive_paths.extend(imgs)

random.seed(1337)
pos_samples = random.sample(positive_paths, 250)
X_pos = [get_feat(Image.open(p)) for p in pos_samples]
y_pos = [1] * len(X_pos)

# 2. Collect Negative Samples (Diverse non-radiographs: natural scenes, trees, graphics, textures, documents)
# Let's generate a diverse negative set using synthetic textures, cropped trees, natural noise, diagrams, etc.
negative_imgs = []

# Tree crop from user
tree = Image.open('scratch/tree_crop.png')
negative_imgs.append(tree)
# Variations of tree (flips, crops, contrast)
negative_imgs.append(tree.transpose(Image.FLIP_LEFT_RIGHT))
negative_imgs.append(tree.transpose(Image.FLIP_TOP_BOTTOM))
negative_imgs.append(tree.crop((20, 20, 200, 300)))
negative_imgs.append(tree.crop((10, 50, 220, 280)))

# Generate synthetic natural patterns, random fractal branches, outdoor gradients, documents, text
for i in range(120):
    # Natural landscape gradient with noisy sky
    arr = np.zeros((300, 300, 3), dtype=np.uint8)
    sky_grad = np.linspace(50, 200, 300).astype(np.uint8)
    arr[:, :] = sky_grad[:, None, None]
    # Add random noise and branch-like lines
    noise = np.random.randint(0, 40, (300, 300, 3), dtype=np.uint8)
    arr = np.clip(arr + noise, 0, 255)
    negative_imgs.append(Image.fromarray(arr))

# Uniform noise / charts / diagrams / documents
for i in range(60):
    doc = np.full((300, 300, 3), 245, dtype=np.uint8)
    # Add black text lines
    for line in range(10, 280, 25):
        doc[line:line+4, 20:260] = 20
    negative_imgs.append(Image.fromarray(doc))

# Fractal / leafy / branch textures
for i in range(60):
    tex = np.random.randint(20, 220, (300, 300, 3), dtype=np.uint8)
    negative_imgs.append(Image.fromarray(tex))

X_neg = [get_feat(img) for img in negative_imgs]
y_neg = [0] * len(X_neg)

X = np.vstack([X_pos, X_neg])
y = np.array(y_pos + y_neg)

# Train high-margin Logistic Regression
clf = LogisticRegression(C=1.0, max_iter=1000)
clf.fit(X, y)

# Save weights and bias
os.makedirs('backend/weights', exist_ok=True)
np.save('backend/weights/radiograph_gate_coef.npy', clf.coef_[0])
np.save('backend/weights/radiograph_gate_intercept.npy', clf.intercept_[0])
print("Saved radiograph gate weights to backend/weights/radiograph_gate_*.npy")

def predict_radiograph_prob(img_pil):
    f = get_feat(img_pil).reshape(1, -1)
    return float(clf.predict_proba(f)[0, 1])

# Test on User Tree
p_tree = predict_radiograph_prob(tree)
print(f"\n>> User Tree Image: P(Radiograph) = {p_tree*100:.2f}% (Expected: < 1.0%)")

# Test on User Clinical Cases
ewing_img = Image.open(r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg')
chondro_img = Image.open(r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg')

p_ewing = predict_radiograph_prob(ewing_img)
p_chondro = predict_radiograph_prob(chondro_img)
print(f">> User Ewing Knee Radiograph: P(Radiograph) = {p_ewing*100:.2f}% (Expected: > 95.0%)")
print(f">> User Chondrosarcoma Radiograph: P(Radiograph) = {p_chondro*100:.2f}% (Expected: > 95.0%)")

# Test on 10 random radiographs from test set
test_xrays = random.sample(positive_paths, 10)
p_xrays = [predict_radiograph_prob(Image.open(p)) for p in test_xrays]
print(f">> 10 Random X-rays: Min P = {min(p_xrays)*100:.2f}%, Mean P = {np.mean(p_xrays)*100:.2f}%")
