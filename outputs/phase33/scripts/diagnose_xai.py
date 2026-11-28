import sys
import os
import torch
import numpy as np
import pandas as pd
from PIL import Image
import torchvision.models as models

project_root = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
sys.path.insert(0, os.path.join(project_root, "outputs", "phase31", "scripts"))
sys.path.insert(0, project_root)

from ablation_harness import BoneTumorHead5Class
from backend.gradcam_pp import GradCAMPlusPlus
from dataset_5class import get_default_transform, CLASS5_LABELS

df = pd.read_csv(os.path.join(project_root, "outputs", "phase31", "manifests", "cv_groups.csv"))
sample_p = df[df["class_5"] == 2]["image_path"].iloc[0]
print("Sample image:", sample_p)

base = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
head = BoneTumorHead5Class(in_features=1280, num_classes=5, dropout_p=0.0)
ckpt = torch.load(os.path.join(project_root, "outputs", "phase31", "checkpoints", "ensemble", "cnn_seed42_fold0.pth"), map_location="cpu")
head.load_state_dict(ckpt["state_dict"])

class EfficientNet5Class(torch.nn.Module):
    def __init__(self, feats, pool, h):
        super().__init__()
        self.features = feats
        self.avgpool = pool
        self.head = h
        self.target_layer = self.features[8]
    def forward(self, x):
        f = self.features(x)
        p = torch.flatten(self.avgpool(f), 1)
        return self.head(p)

model = EfficientNet5Class(base.features, base.avgpool, head).eval()
cam_engine = GradCAMPlusPlus(model, target_layer=model.target_layer)

raw_img = Image.open(os.path.join(project_root, sample_p)).convert("RGB")
transform = get_default_transform(224, is_train=False)
x = transform(raw_img).unsqueeze(0)

# Run for all 5 classes
cams = {}
grad_norms = {}
gradients_dict = {}
weights_pp_dict = {}

for c in range(5):
    res = cam_engine.generate(x, target_class=c, orig_size=(224, 224))
    cam = res["grad_cam_pp"]
    cams[c] = cam
    g = cam_engine.gradients
    gradients_dict[c] = g.detach().cpu().numpy()
    grad_norms[c] = float(torch.norm(g).item())
    l_val = res["logits"][c]
    p_val = res["probabilities"][c]
    print(f"Class {c} ({CLASS5_LABELS[c]:14s}) | Logit: {l_val:.4f} | Prob: {p_val:.4f} | Grad Norm: {grad_norms[c]:.4f} | CAM mean: {np.mean(cam):.4f}, max: {np.max(cam):.4f}")

# Pairwise correlation between CAMs
print("\nPairwise Pearson Correlation between CAMs of different target classes:")
for i in range(5):
    for j in range(i+1, 5):
        r = np.corrcoef(cams[i].flatten(), cams[j].flatten())[0, 1]
        print(f"  Target {CLASS5_LABELS[i]:14s} vs Target {CLASS5_LABELS[j]:14s}: CAM r = {r:.4f}")

# Pairwise correlation between GRADIENTS
print("\nPairwise Cosine Similarity between GRADIENTS of different target classes:")
for i in range(5):
    for j in range(i+1, 5):
        gi = gradients_dict[i].flatten()
        gj = gradients_dict[j].flatten()
        cos_sim = np.dot(gi, gj) / (np.linalg.norm(gi) * np.linalg.norm(gj) + 1e-9)
        print(f"  Gradients {CLASS5_LABELS[i]:14s} vs {CLASS5_LABELS[j]:14s}: cosine sim = {cos_sim:.4f}")
