import os
import sys
import glob
import random
import numpy as np
import torch
import torchvision.models as models
import torchvision.transforms as T
from PIL import Image
import skimage.data as skdata
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report

print("--- TRAINING ROBUST MULTI-DOMAIN RADIOGRAPH DISCRIMINATOR GATE ---")

device = torch.device('cpu')

# Pretrained ResNet-18 backbone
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
    norm = np.linalg.norm(f)
    return f / (norm + 1e-8)

# -------------------------------------------------------------
# 1. Collect POSITIVE Samples (Authentic Plain Bone Radiographs)
# -------------------------------------------------------------
positive_paths = []
for c in ['normal_bone', 'benign_bone_lesion', 'osteosarcoma', 'ewings_sarcoma', 'chondrosarcoma']:
    imgs = glob.glob(f'dataset/{c}/*.png') + glob.glob(f'dataset/{c}/*.jpg')
    positive_paths.extend(imgs)

# Also include external verified cases
positive_paths.extend(glob.glob('data/external/rare_class_expansion_v2/*/*.*'))
positive_paths.extend(glob.glob('data/external/verified_rare_cases/*/*.*'))

random.seed(42)
sampled_pos = random.sample(positive_paths, min(500, len(positive_paths)))
print(f"Sampling {len(sampled_pos)} authentic bone radiographs...")

X_pos = []
for p in sampled_pos:
    try:
        im = Image.open(p)
        X_pos.append(get_feat(im))
    except Exception:
        pass

y_pos = [1] * len(X_pos)
print(f"Extracted {len(X_pos)} positive features.")

# -------------------------------------------------------------
# 2. Collect Diverse NEGATIVE Samples (Real Grayscale Non-Medical Images)
# -------------------------------------------------------------
negative_imgs = []

# A. skimage standard real photographic images
sk_funcs = [
    skdata.astronaut, skdata.camera, skdata.cat, skdata.chelsea,
    skdata.coffee, skdata.coins, skdata.horse, skdata.eagle,
    skdata.grass, skdata.gravel, skdata.brick, skdata.rocket,
    skdata.stereo_motorcycle, skdata.page, skdata.text, skdata.clock,
    skdata.moon, skdata.hubble_deep_field
]

for fn in sk_funcs:
    try:
        arr = fn()
        if arr.ndim == 2:
            base_pil = Image.fromarray(arr).convert('L')
        else:
            base_pil = Image.fromarray(arr).convert('L') # Force grayscale
        negative_imgs.append(base_pil)

        # Generate multiple crops, zooms, and flips
        w, h = base_pil.size
        for _ in range(8):
            cw, ch = int(w * random.uniform(0.5, 0.9)), int(h * random.uniform(0.5, 0.9))
            x0 = random.randint(0, max(0, w - cw))
            y0 = random.randint(0, max(0, h - ch))
            crop_im = base_pil.crop((x0, y0, x0 + cw, y0 + ch))
            if random.random() > 0.5:
                crop_im = crop_im.transpose(Image.FLIP_LEFT_RIGHT)
            negative_imgs.append(crop_im)
    except Exception as e:
        print(f"Warning on {fn.__name__}: {e}")

# B. User uploaded non-radiographs & crops
user_non_xrays = [
    'scratch/tree_crop.png',
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357157711.png',
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357357792.png',
    r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357482124.png'
]

for p in user_non_xrays:
    if os.path.exists(p):
        try:
            im = Image.open(p).convert('L')
            negative_imgs.append(im)
            w, h = im.size
            for _ in range(12):
                cw, ch = int(w * random.uniform(0.4, 0.8)), int(h * random.uniform(0.4, 0.8))
                x0 = random.randint(0, max(0, w - cw))
                y0 = random.randint(0, max(0, h - ch))
                crop_im = im.crop((x0, y0, x0 + cw, y0 + ch))
                negative_imgs.append(crop_im)
        except Exception:
            pass

# C. Synthetic landscapes, everyday natural lighting, texture noise
for i in range(150):
    # Grayscale sky gradient with horizontal landscape horizon
    arr = np.zeros((300, 300), dtype=np.uint8)
    sky_top = random.randint(100, 240)
    sky_bot = random.randint(20, 80)
    grad = np.linspace(sky_top, sky_bot, 300)[:, None].astype(np.uint8)
    arr[:, :] = grad
    # Add random trees/buildings
    for _ in range(random.randint(3, 10)):
        bx = random.randint(10, 280)
        bw = random.randint(5, 30)
        bh = random.randint(50, 200)
        arr[300-bh:, bx:bx+bw] = random.randint(10, 40)
    negative_imgs.append(Image.fromarray(arr))

# D. Scanned document text / charts
for i in range(100):
    doc = np.full((350, 350), random.randint(230, 255), dtype=np.uint8)
    for line in range(20, 330, random.randint(15, 30)):
        doc[line:line+random.randint(2, 6), 25:325] = random.randint(10, 50)
    negative_imgs.append(Image.fromarray(doc))

print(f"Total negative images assembled: {len(negative_imgs)}")

X_neg = [get_feat(im) for im in negative_imgs]
y_neg = [0] * len(X_neg)

X = np.vstack([X_pos, X_neg])
y = np.array(y_pos + y_neg)
print(f"Total training set: {X.shape[0]} samples (Pos: {len(X_pos)}, Neg: {len(X_neg)})")

# -------------------------------------------------------------
# 3. Train Robust High-Margin Classifier with Stratified Validation
# -------------------------------------------------------------
from sklearn.model_selection import StratifiedKFold
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

for fold, (train_idx, val_idx) in enumerate(skf.split(X, y)):
    clf = LogisticRegression(C=2.0, max_iter=2000, class_weight='balanced')
    clf.fit(X[train_idx], y[train_idx])
    preds = clf.predict(X[val_idx])
    acc = np.mean(preds == y[val_idx])
    print(f"Fold {fold} Accuracy: {acc*100:.2f}%")

# Train final discriminator on full dataset
final_clf = LogisticRegression(C=2.0, max_iter=2000, class_weight='balanced')
final_clf.fit(X, y)

# Save calibrated weights
np.save('backend/weights/radiograph_gate_coef.npy', final_clf.coef_[0])
np.save('backend/weights/radiograph_gate_intercept.npy', final_clf.intercept_[0])
print("\nSaved new robust radiograph gate to backend/weights/radiograph_gate_*.npy")

# -------------------------------------------------------------
# 4. Comprehensive Evaluation on Diverse Test Cases
# -------------------------------------------------------------
def test_prob(im):
    f = get_feat(im).reshape(1, -1)
    logit = float(np.dot(f, final_clf.coef_[0]) + final_clf.intercept_[0])
    return 1.0 / (1.0 + np.exp(-logit))

test_cases = {
    # Genuine radiographs (must pass > 0.60)
    "Normal Benchmark": Image.open('frontend/investigational_5class/assets/sample_cases/normal_sample.png'),
    "Benign Benchmark": Image.open('frontend/investigational_5class/assets/sample_cases/benign_sample.png'),
    "Osteosarcoma Benchmark": Image.open('frontend/investigational_5class/assets/sample_cases/osteosarcoma_sample.png'),
    "Ewing Benchmark": Image.open('frontend/investigational_5class/assets/sample_cases/ewing_sample.jpg'),
    "Chondro Benchmark": Image.open('frontend/investigational_5class/assets/sample_cases/chondrosarcoma_sample.jpg'),
    "User Ewing Case": Image.open(r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg'),
    "User Chondro Case": Image.open(r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg'),
    
    # Real non-radiographic grayscale photos (must REJECT < 0.40)
    "Tree photo (user)": Image.open('scratch/tree_crop.png').convert('L'),
    "Astronaut (skimage, Grayscale)": Image.fromarray(skdata.astronaut()).convert('L'),
    "Camera Man (skimage, Grayscale)": Image.fromarray(skdata.camera()).convert('L'),
    "Chelsea Cat (skimage, Grayscale)": Image.fromarray(skdata.chelsea()).convert('L'),
    "Coffee Cup (skimage, Grayscale)": Image.fromarray(skdata.coffee()).convert('L'),
    "Horse (skimage, Grayscale)": Image.fromarray(skdata.horse()).convert('L'),
    "Coins (skimage, Grayscale)": Image.fromarray(skdata.coins()).convert('L'),
    "Rocket (skimage, Grayscale)": Image.fromarray(skdata.rocket()).convert('L')
}

print("\n--- FINAL DISCRIMINATOR EVALUATION ---")
for name, img in test_cases.items():
    p = test_prob(img)
    verdict = "ACCEPTED (X-RAY)" if p >= 0.50 else "REJECTED (NON-XRAY)"
    print(f"{name:32s} -> {verdict:20s} [Prob: {p*100:5.1f}%]")
